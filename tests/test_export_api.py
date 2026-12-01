"""Tests cho các endpoint xuất CSV & gói ZIP phục vụ Power BI."""

from __future__ import annotations

import csv
import gzip
import io
import json
import xml.etree.ElementTree as ET
import zipfile

import psycopg2
import pytest

from dss import bi_repo as repo
from dss import db
from dss import export_api
from dss.app import create_app

ORDER_ROUTE_HEADER = list(repo.ORDER_ROUTE_COLUMNS)
FACT_HEADER = list(repo.FACT_DELIVERY_SLA_COLUMNS)
DIM_TIME_HEADER = list(repo.DIM_TIME_COLUMNS)
DIM_LOCATION_HEADER = list(repo.DIM_LOCATION_COLUMNS)
DIM_PRODUCT_HEADER = list(repo.DIM_PRODUCT_COLUMNS)
DIM_SELLER_HEADER = list(repo.DIM_SELLER_COLUMNS)


@pytest.fixture(scope="module")
def app():
    return create_app({"TESTING": True})


@pytest.fixture()
def client(app):
    """Client ẩn danh (export đồng bộ với các API BI/OLAP/DSS, không cần login)."""
    return app.test_client()


def _fake_rows(columns, count):
    template = {column: None for column in columns}
    return [
        {
            **template,
            columns[0]: f"id_{i:06d}",
            **(
                {"is_late": i % 2 == 0, "delay_days": float("nan") if i == 1 else 1.5}
                if "is_late" in template
                else {}
            ),
        }
        for i in range(count)
    ]


def test_order_route_csv_header_and_all_year_row_count(client, monkeypatch):
    monkeypatch.setattr(
        repo,
        "fetch_order_routes",
        lambda year="all": _fake_rows(ORDER_ROUTE_HEADER, 95591),
    )
    res = client.get("/api/export/order-route.csv?year=all")
    assert res.status_code == 200
    assert res.headers["Content-Disposition"] == (
        'attachment; filename="order_route_all.csv"'
    )
    assert res.headers["Content-Type"].startswith("text/csv; charset=utf-8")

    rows = list(csv.reader(io.StringIO(res.data.decode("utf-8"))))
    assert rows[0] == ORDER_ROUTE_HEADER
    assert len(rows) - 1 == 95591
    assert rows[1][0] == "id_000000"
    # bool serialized as lowercase true/false; NaN serialized as empty cell
    is_late_idx = ORDER_ROUTE_HEADER.index("is_late")
    delay_idx = ORDER_ROUTE_HEADER.index("delay_days")
    assert rows[1][is_late_idx] == "true"
    assert rows[2][is_late_idx] == "false"
    assert rows[2][delay_idx] == ""


def test_order_route_csv_uses_selected_year(client, monkeypatch):
    captured = {}

    def fake(year="all"):
        captured["year"] = year
        return _fake_rows(ORDER_ROUTE_HEADER, 2)

    monkeypatch.setattr(repo, "fetch_order_routes", fake)
    res = client.get("/api/export/order-route.csv?year=2017")
    assert res.status_code == 200
    assert captured["year"] == "2017"
    assert "order_route_2017.csv" in res.headers["Content-Disposition"]


def test_fact_delivery_sla_csv_header_and_year(client, monkeypatch):
    captured = {}

    def fake(year="all"):
        captured["year"] = year
        return _fake_rows(FACT_HEADER, 5)

    monkeypatch.setattr(repo, "fetch_fact_delivery_sla", fake)
    res = client.get("/api/export/fact-delivery-sla.csv?year=2018")
    assert res.status_code == 200
    assert captured["year"] == "2018"
    assert res.headers["Content-Disposition"] == (
        'attachment; filename="fact_delivery_sla_2018.csv"'
    )
    rows = list(csv.reader(io.StringIO(res.data.decode("utf-8"))))
    assert rows[0] == FACT_HEADER
    assert len(rows) - 1 == 5


@pytest.mark.parametrize(
    ("endpoint", "repo_fn", "header", "filename", "count"),
    [
        ("/api/export/dim-time.csv", "fetch_dim_time", DIM_TIME_HEADER, "dim_time.csv", 612),
        (
            "/api/export/dim-location.csv",
            "fetch_dim_location",
            DIM_LOCATION_HEADER,
            "dim_location.csv",
            10,
        ),
        (
            "/api/export/dim-product.csv",
            "fetch_dim_product",
            DIM_PRODUCT_HEADER,
            "dim_product.csv",
            10,
        ),
        (
            "/api/export/dim-seller.csv",
            "fetch_dim_seller",
            DIM_SELLER_HEADER,
            "dim_seller.csv",
            10,
        ),
    ],
)
def test_dim_csv_endpoints(client, monkeypatch, endpoint, repo_fn, header, filename, count):
    monkeypatch.setattr(repo, repo_fn, lambda: _fake_rows(header, count))
    res = client.get(endpoint)
    assert res.status_code == 200
    assert res.headers["Content-Disposition"] == f'attachment; filename="{filename}"'
    rows = list(csv.reader(io.StringIO(res.data.decode("utf-8"))))
    assert rows[0] == header
    assert len(rows) - 1 == count


def test_powerbi_bundle_zip_contains_all_tables_and_readme(client, monkeypatch):
    monkeypatch.setattr(
        repo, "fetch_order_routes", lambda year="all": _fake_rows(ORDER_ROUTE_HEADER, 3)
    )
    monkeypatch.setattr(
        repo, "fetch_fact_delivery_sla", lambda year="all": _fake_rows(FACT_HEADER, 4)
    )
    monkeypatch.setattr(
        repo, "fetch_dim_time", lambda: _fake_rows(DIM_TIME_HEADER, 2)
    )
    monkeypatch.setattr(
        repo, "fetch_dim_location", lambda: _fake_rows(DIM_LOCATION_HEADER, 2)
    )
    monkeypatch.setattr(
        repo, "fetch_dim_product", lambda: _fake_rows(DIM_PRODUCT_HEADER, 2)
    )
    monkeypatch.setattr(
        repo, "fetch_dim_seller", lambda: _fake_rows(DIM_SELLER_HEADER, 2)
    )

    res = client.get("/api/export/powerbi-bundle.zip?year=2017")
    assert res.status_code == 200
    assert res.headers["Content-Type"] == "application/zip"
    assert res.headers["Content-Disposition"] == (
        'attachment; filename="olist_powerbi_2017.zip"'
    )

    with zipfile.ZipFile(io.BytesIO(res.data)) as zf:
        names = set(zf.namelist())
        assert names == {
            "order_route_2017.csv",
            "fact_delivery_sla_2017.csv",
            "dim_time.csv",
            "dim_location.csv",
            "dim_product.csv",
            "dim_seller.csv",
            "README_PowerBI.txt",
        }
        order_rows = list(csv.reader(io.StringIO(zf.read("order_route_2017.csv").decode("utf-8"))))
        assert order_rows[0] == ORDER_ROUTE_HEADER
        assert len(order_rows) - 1 == 3
        readme = zf.read("README_PowerBI.txt").decode("utf-8")
        assert "year = 2017" in readme


def test_export_works_without_login(app, monkeypatch):
    monkeypatch.setattr(repo, "fetch_dim_time", lambda: _fake_rows(DIM_TIME_HEADER, 1))
    res = app.test_client().get("/api/export/dim-time.csv")
    assert res.status_code == 200


def test_powerbi_template_returns_404_when_missing(client, monkeypatch, tmp_path):
    monkeypatch.setattr(
        export_api, "POWERBI_TEMPLATE_PATH", tmp_path / "missing.pbit"
    )
    res = client.get("/api/export/powerbi-template.pbit")
    assert res.status_code == 404
    assert "olist_powerbi.pbit" in res.get_json()["message"]


def test_powerbi_template_downloads_file_when_present(client, monkeypatch, tmp_path):
    fake_pbit = tmp_path / "olist_powerbi.pbit"
    fake_pbit.write_bytes(b"PK\x03\x04fake-pbit-content")
    monkeypatch.setattr(export_api, "POWERBI_TEMPLATE_PATH", fake_pbit)

    res = client.get("/api/export/powerbi-template.pbit")
    assert res.status_code == 200
    assert res.headers["Content-Disposition"] == (
        'attachment; filename="olist_powerbi.pbit"'
    )
    assert res.data == b"PK\x03\x04fake-pbit-content"


def test_powerbi_report_pbix_returns_404_when_missing(client, monkeypatch, tmp_path):
    monkeypatch.setattr(
        export_api, "POWERBI_REPORT_PATH", tmp_path / "missing.pbix"
    )
    res = client.get("/api/export/powerbi-report.pbix")
    assert res.status_code == 404
    assert "olist_powerbi.pbix" in res.get_json()["message"]


def test_powerbi_report_pbix_downloads_file_when_present(client, monkeypatch, tmp_path):
    fake_pbix = tmp_path / "olist_powerbi.pbix"
    fake_pbix.write_bytes(b"PK\x03\x04fake-pbix-content")
    monkeypatch.setattr(export_api, "POWERBI_REPORT_PATH", fake_pbix)

    res = client.get("/api/export/powerbi-report.pbix")
    assert res.status_code == 200
    assert res.headers["Content-Disposition"] == (
        'attachment; filename="olist_powerbi.pbix"'
    )
    assert res.data == b"PK\x03\x04fake-pbix-content"


def test_csv_export_supports_gzip_compression(client, monkeypatch):
    monkeypatch.setattr(
        repo, "fetch_dim_time", lambda: _fake_rows(DIM_TIME_HEADER, 25)
    )
    res = client.get(
        "/api/export/dim-time.csv",
        headers={"Accept-Encoding": "gzip, deflate"},
    )
    assert res.status_code == 200
    assert res.headers.get("Content-Encoding") == "gzip"
    decoded = gzip.decompress(res.data).decode("utf-8")
    rows = list(csv.reader(io.StringIO(decoded)))
    assert rows[0] == DIM_TIME_HEADER
    assert len(rows) - 1 == 25


def test_generated_powerbi_template_structure_is_valid(client):
    """Kiểm tra file reports/olist_powerbi.pbit thật có đủ cấu trúc OPC/TMSL/Layout hợp lệ."""
    res = client.get("/api/export/powerbi-template.pbit")
    assert res.status_code == 200
    assert res.headers["Content-Disposition"] == (
        'attachment; filename="olist_powerbi.pbit"'
    )

    with zipfile.ZipFile(io.BytesIO(res.data)) as zf:
        names = set(zf.namelist())
        assert {
            "[Content_Types].xml",
            "Version",
            "Settings",
            "Metadata",
            "DataModelSchema",
            "DiagramLayout",
            "Report/Layout",
        }.issubset(names)

        # XML manifest hợp lệ
        ET.fromstring(zf.read("[Content_Types].xml").decode("utf-8-sig"))

        # Version và các phần JSON UTF-16LE không BOM
        assert zf.read("Version").decode("utf-16-le") == "1.28"
        json.loads(zf.read("Settings").decode("utf-16-le"))
        json.loads(zf.read("Metadata").decode("utf-16-le"))
        json.loads(zf.read("DiagramLayout").decode("utf-16-le"))
        schema = json.loads(zf.read("DataModelSchema").decode("utf-16-le"))
        layout = json.loads(zf.read("Report/Layout").decode("utf-16-le"))

    model = schema["model"]
    tables = {t["name"]: t for t in model["tables"]}
    assert set(tables.keys()) == {
        "order_route",
        "dim_time",
        "fact_delivery_sla",
        "dim_location",
        "dim_product",
        "dim_seller",
    }

    # Kiểm tra tên cột khớp 100% với bi_repo
    assert [c["name"] for c in tables["order_route"]["columns"]] == ORDER_ROUTE_HEADER
    assert [c["name"] for c in tables["fact_delivery_sla"]["columns"]] == FACT_HEADER
    assert [c["name"] for c in tables["dim_time"]["columns"]] == DIM_TIME_HEADER
    assert [c["name"] for c in tables["dim_location"]["columns"]] == DIM_LOCATION_HEADER
    assert [c["name"] for c in tables["dim_product"]["columns"]] == DIM_PRODUCT_HEADER
    assert [c["name"] for c in tables["dim_seller"]["columns"]] == DIM_SELLER_HEADER

    # Kiểm tra toàn bộ lineageTag là duy nhất trên toàn model
    lineage_tags = [e["lineageTag"] for e in model["expressions"]]
    for tbl in model["tables"]:
        lineage_tags.append(tbl["lineageTag"])
        lineage_tags.extend(c["lineageTag"] for c in tbl["columns"])
        lineage_tags.extend(m["lineageTag"] for m in tbl.get("measures", []))
    assert len(lineage_tags) == len(set(lineage_tags))

    # Kiểm tra mọi relationship và visual reference đều khớp bảng/cột/measure thật
    valid_refs = set()
    for tname, tbl in tables.items():
        for col in tbl["columns"]:
            valid_refs.add(f"{tname}.{col['name']}")
        for meas in tbl.get("measures", []):
            valid_refs.add(f"{tname}.{meas['name']}")
    for rel in model["relationships"]:
        assert f"{rel['fromTable']}.{rel['fromColumn']}" in valid_refs
        assert f"{rel['toTable']}.{rel['toColumn']}" in valid_refs

    assert len(layout["sections"]) == 2
    for section in layout["sections"]:
        for vc in section["visualContainers"]:
            cfg = json.loads(vc["config"])
            for role_items in cfg["singleVisual"]["projections"].values():
                for item in role_items:
                    assert item["queryRef"] in valid_refs


@pytest.mark.parametrize(
    "url",
    [
        "/api/export/order-route.csv?year=foo",
        "/api/export/fact-delivery-sla.csv?year=20",
        "/api/export/powerbi-bundle.zip?year=bad",
    ],
)
def test_export_rejects_invalid_year(client, url):
    res = client.get(url)
    assert res.status_code == 400


def test_view_matches_dss_order_route_count_in_postgres():
    """Tích tất cả kỳ phải đúng 95.591 đơn-tuyến (95.082 đơn)."""
    try:
        repo.ensure_order_route_view()
        row = db.fetch_one("SELECT COUNT(*) AS n FROM v_order_route")
    except psycopg2.Error as exc:
        pytest.skip(f"PostgreSQL không sẵn sàng: {exc}")
    assert row["n"] == 95591


def test_star_schema_exports_run_against_postgres():
    """Xác minh truy vấn SQL và PostgreSQL COPY cho Fact + 4 Dim chạy đúng trên PostgreSQL thật."""
    try:
        dim_time = repo.fetch_dim_time()
        dim_location = repo.fetch_dim_location()
        dim_product = repo.fetch_dim_product()
        dim_seller = repo.fetch_dim_seller()
        fact_2016 = repo.fetch_fact_delivery_sla("2016")
        copy_order_route = repo.export_order_routes_csv("2016")
        copy_fact = repo.export_fact_delivery_sla_csv("2016")
        copy_dim_time = repo.export_dim_time_csv()
    except psycopg2.Error as exc:
        pytest.skip(f"PostgreSQL không sẵn sàng: {exc}")
    assert len(dim_time) > 0
    assert len(dim_location) > 0
    assert len(dim_product) > 0
    assert len(dim_seller) > 0
    assert len(fact_2016) > 0
    assert set(fact_2016[0].keys()) == set(FACT_HEADER)

    or_rows = list(csv.reader(io.StringIO(copy_order_route.decode("utf-8"))))
    assert or_rows[0] == ORDER_ROUTE_HEADER
    assert or_rows[1][ORDER_ROUTE_HEADER.index("is_late")] in {"true", "false"}

    fact_rows = list(csv.reader(io.StringIO(copy_fact.decode("utf-8"))))
    assert fact_rows[0] == FACT_HEADER
    assert len(fact_rows) - 1 == len(fact_2016)
    assert fact_rows[1][FACT_HEADER.index("is_late")] in {"true", "false"}

    dt_rows = list(csv.reader(io.StringIO(copy_dim_time.decode("utf-8"))))
    assert dt_rows[0] == DIM_TIME_HEADER
    assert len(dt_rows) - 1 == len(dim_time)
