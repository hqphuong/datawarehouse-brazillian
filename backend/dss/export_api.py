"""CSV & ZIP exports for Power BI (``/api/export/*``).

Consistent with the rest of the BI/OLAP/DSS endpoints (``/api/dashboard/*``,
``/api/olap/*``, ``/api/dss/*``), these endpoints are accessible without a
separate session cookie so users can download directly from the Dashboard UI
or connect Power BI Desktop via ``Get Data -> Web``.
"""

from __future__ import annotations

import csv
import io
import math
import re
import zipfile
from pathlib import Path

from flask import Blueprint, Response, current_app, request

from . import bi_repo as repo
from .api_errors import ApiError, register_error_handlers

bp = Blueprint("export", __name__, url_prefix="/api/export")
register_error_handlers(bp)

ROOT = Path(__file__).resolve().parents[2]
POWERBI_TEMPLATE_PATH = ROOT / "reports" / "olist_powerbi.pbit"


def _year_arg() -> str:
    """``all`` hoặc một năm bốn chữ số (2016–2018 trong dữ liệu hiện tại)."""
    value = (request.args.get("year") or "all").strip()
    if value == "all":
        return value
    if not re.fullmatch(r"\d{4}", value):
        raise ApiError("year chỉ nhận all hoặc một năm có 4 chữ số")
    return value


def _cell(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return ""
    return value


def _csv_bytes(columns, rows) -> bytes:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(columns)
    for row in rows:
        writer.writerow([_cell(row.get(column)) for column in columns])
    return buffer.getvalue().encode("utf-8")


def _csv_response(columns, rows, filename: str) -> Response:
    return Response(
        _csv_bytes(columns, rows),
        content_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Access-Control-Expose-Headers": "Content-Disposition",
        },
    )


def _powerbi_readme(year: str) -> str:
    return f"""HUONG DAN IMPORT DU LIEU OLIST VAO POWER BI DESKTOP
===================================================
Pham vi xuat: year = {year}

1. DANH SACH FILE TRONG GOI ZIP
-------------------------------
A) Che do don gian - Khop 100% KPI tren BI Dashboard & DSS (hat don-tuyen):
   - order_route_{year}.csv : 1 dong = 1 (don hang, tuyen), da loai cac ban ghi
     co giai doan am; dung de doi chieu ty le tre & 3 giai doan voi Dashboard/DSS.
   - dim_time.csv           : Bang thoi gian chuan (Date Table).

B) Che do Star Schema day du - Truy van da chieu tuong duong OLAP (hat san pham):
   - fact_delivery_sla_{year}.csv : Bang Fact trung tam (Order Item grain).
   - dim_time.csv                 : Chieu thoi gian (time_id).
   - dim_location.csv             : Chieu dia diem + toa do lat/lng (location_id).
   - dim_product.csv              : Chieu san pham & danh muc (product_id).
   - dim_seller.csv               : Chieu nguoi ban (seller_id).

2. CACH IMPORT NHANH VAO POWER BI DESKTOP
-----------------------------------------
- Giai nen file ZIP vao mot thu muc rieng (vi du: C:\\Olist_PowerBI\\).
- Mo Power BI Desktop -> Home -> Get Data -> Text/CSV (chon tung file can dung).
  (Luu y: File Origin = 65001: Unicode (UTF-8), Delimiter = Comma.)
- Trong Power Query Editor, kiem tra kieu du lieu:
  * location_id, zip_code_prefix, customer_location_id, seller_location_id: Text
    (de giu so 0 o dau ma buu chinh Brazil, vi du "01151").
  * order_date, full_date: Date.
  * is_late, has_logistics_complaint: True/False.

3. NOI QUAN HE (MODEL VIEW)
---------------------------
- Neu dung order_route_{year}.csv:
  * order_route[order_date] (Many) -> dim_time[full_date] (One)
- Neu dung Star Schema day du (fact_delivery_sla_{year}.csv):
  * fact_delivery_sla[time_id]              -> dim_time[time_id]
  * fact_delivery_sla[product_id]           -> dim_product[product_id]
  * fact_delivery_sla[seller_id]            -> dim_seller[seller_id]
  * fact_delivery_sla[customer_location_id] -> dim_location[location_id] (Active)
  * fact_delivery_sla[seller_location_id]   -> dim_location[location_id] (Inactive)
    (hoac dung USERELATIONSHIP trong DAX khi phan tich theo bang nguoi ban).

4. CONG THUC DAX GOI Y (cho bang order_route)
---------------------------------------------
Tong don-tuyen = COUNTROWS(order_route)
So don tre     = CALCULATE(COUNTROWS(order_route), order_route[is_late] = TRUE())
Ty le giao tre = DIVIDE([So don tre], [Tong don-tuyen], 0)
Thoi gian giao TB (ngay) = AVERAGE(order_route[total_lead_days])
Duyet TB (ngay)          = AVERAGE(order_route[approval_days])
Chuan bi TB (ngay)       = AVERAGE(order_route[prep_days])
Van chuyen TB (ngay)     = AVERAGE(order_route[transit_days])
"""


@bp.get("/order-route.csv")
def order_route_csv():
    year = _year_arg()
    current_app.logger.info("Exporting order-route CSV for year=%s", year)
    return _csv_response(
        repo.ORDER_ROUTE_COLUMNS,
        repo.fetch_order_routes(year),
        f"order_route_{year}.csv",
    )


@bp.get("/fact-delivery-sla.csv")
def fact_delivery_sla_csv():
    year = _year_arg()
    current_app.logger.info("Exporting fact-delivery-sla CSV for year=%s", year)
    return _csv_response(
        repo.FACT_DELIVERY_SLA_COLUMNS,
        repo.fetch_fact_delivery_sla(year),
        f"fact_delivery_sla_{year}.csv",
    )


@bp.get("/dim-time.csv")
def dim_time_csv():
    current_app.logger.info("Exporting dim-time CSV")
    return _csv_response(repo.DIM_TIME_COLUMNS, repo.fetch_dim_time(), "dim_time.csv")


@bp.get("/dim-location.csv")
def dim_location_csv():
    current_app.logger.info("Exporting dim-location CSV")
    return _csv_response(
        repo.DIM_LOCATION_COLUMNS, repo.fetch_dim_location(), "dim_location.csv"
    )


@bp.get("/dim-product.csv")
def dim_product_csv():
    current_app.logger.info("Exporting dim-product CSV")
    return _csv_response(
        repo.DIM_PRODUCT_COLUMNS, repo.fetch_dim_product(), "dim_product.csv"
    )


@bp.get("/dim-seller.csv")
def dim_seller_csv():
    current_app.logger.info("Exporting dim-seller CSV")
    return _csv_response(
        repo.DIM_SELLER_COLUMNS, repo.fetch_dim_seller(), "dim_seller.csv"
    )


@bp.get("/powerbi-bundle.zip")
def powerbi_bundle_zip():
    year = _year_arg()
    current_app.logger.info("Exporting Power BI ZIP bundle for year=%s", year)
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            f"order_route_{year}.csv",
            _csv_bytes(repo.ORDER_ROUTE_COLUMNS, repo.fetch_order_routes(year)),
        )
        zf.writestr(
            f"fact_delivery_sla_{year}.csv",
            _csv_bytes(
                repo.FACT_DELIVERY_SLA_COLUMNS, repo.fetch_fact_delivery_sla(year)
            ),
        )
        zf.writestr(
            "dim_time.csv",
            _csv_bytes(repo.DIM_TIME_COLUMNS, repo.fetch_dim_time()),
        )
        zf.writestr(
            "dim_location.csv",
            _csv_bytes(repo.DIM_LOCATION_COLUMNS, repo.fetch_dim_location()),
        )
        zf.writestr(
            "dim_product.csv",
            _csv_bytes(repo.DIM_PRODUCT_COLUMNS, repo.fetch_dim_product()),
        )
        zf.writestr(
            "dim_seller.csv",
            _csv_bytes(repo.DIM_SELLER_COLUMNS, repo.fetch_dim_seller()),
        )
        zf.writestr(
            "README_PowerBI.txt",
            _powerbi_readme(year).encode("utf-8"),
        )
    filename = f"olist_powerbi_{year}.zip"
    return Response(
        archive.getvalue(),
        content_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Access-Control-Expose-Headers": "Content-Disposition",
        },
    )


@bp.get("/powerbi-template.pbit")
def powerbi_template_pbit():
    if not POWERBI_TEMPLATE_PATH.is_file():
        raise ApiError(
            "Chưa có file mẫu Power BI (reports/olist_powerbi.pbit). "
            "Hãy tạo và lưu file .pbit vào thư mục reports/ trước khi tải.",
            404,
        )
    current_app.logger.info("Exporting Power BI template %s", POWERBI_TEMPLATE_PATH)
    return Response(
        POWERBI_TEMPLATE_PATH.read_bytes(),
        content_type="application/octet-stream",
        headers={
            "Content-Disposition": 'attachment; filename="olist_powerbi.pbit"',
            "Access-Control-Expose-Headers": "Content-Disposition",
        },
    )
