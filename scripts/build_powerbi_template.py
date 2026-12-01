"""Sinh/cập nhật file Power BI Template (``reports/olist_powerbi.pbit``) và
cập nhật bố cục báo cáo cho ``reports/olist_powerbi.pbix``.

Tính năng:
- 2 tham số Power Query: ``ApiBaseUrl`` (mặc định ``http://127.0.0.1:8000``) và
  ``Year`` (mặc định ``all``, danh sách ``all/2016/2017/2018``).
- 6 bảng dữ liệu đầy đủ kiểu (UTF-8, locale ``en-US``, giữ mã bưu chính dạng Text):
  ``order_route``, ``dim_time``, ``fact_delivery_sla``, ``dim_location``,
  ``dim_product``, ``dim_seller``.
- 6 quan hệ Star Schema (5 active + 1 inactive cho ``seller_location_id``).
- 12 Measure DAX chuẩn (7 cho ``order_route`` khớp Dashboard/DSS, 5 cho
  ``fact_delivery_sla`` khớp OLAP).
- 2 trang báo cáo đã căn chỉnh bố cục gọn gàng (Slicer Dropdown, KPI Card không
  bị khuất nhãn, lọc tháng mẫu nhỏ <50 đơn & thanh toán rỗng, bảng OLAP đủ rộng
  hiển thị trọn vẹn mọi cột).

Chạy lại bất cứ khi nào cần cập nhật template & báo cáo:
    python scripts/build_powerbi_template.py
"""

from __future__ import annotations

import json
import uuid
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "reports" / "olist_powerbi.pbit"
PBIX_PATH = ROOT / "reports" / "olist_powerbi.pbix"


def _guid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"olist-dss-pbit:{seed}"))


def _col(
    name: str,
    data_type: str,
    *,
    summarize: str = "none",
    format_string: str | None = None,
    is_key: bool = False,
) -> dict:
    col: dict = {
        "name": name,
        "dataType": data_type,
        "sourceColumn": name,
        "summarizeBy": summarize,
        "annotations": [{"name": "SummarizationSetBy", "value": "Automatic"}],
    }
    if format_string:
        col["formatString"] = format_string
    if is_key:
        col["isKey"] = True
    return col


def _measure(name: str, expression: str, format_string: str) -> dict:
    return {
        "name": name,
        "expression": expression,
        "formatString": format_string,
        "lineageTag": _guid(f"measure:{name}"),
    }


def _m_csv_lines(
    relative_path: str,
    type_pairs: list[tuple[str, str]],
    *,
    with_year: bool = False,
) -> list[str]:
    if with_year:
        web_call = (
            f'Web.Contents(ApiBaseUrl, [RelativePath = "{relative_path}", '
            f"Query = [year = Year]])"
        )
    else:
        web_call = f'Web.Contents(ApiBaseUrl, [RelativePath = "{relative_path}"])'
    typed_entries = ", ".join(f'{{"{col}", {m_type}}}' for col, m_type in type_pairs)
    return [
        "let",
        f'    Source = Csv.Document({web_call}, [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
        "    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),",
        f'    Typed = Table.TransformColumnTypes(Headers, {{{typed_entries}}}, "en-US")',
        "in",
        "    Typed",
    ]


def _table(
    name: str,
    columns: list[dict],
    m_lines: list[str],
    *,
    measures: list[dict] | None = None,
    data_category: str | None = None,
) -> dict:
    tagged_columns = [
        {**col, "lineageTag": _guid(f"col:{name}.{col['name']}")}
        for col in columns
    ]
    tbl: dict = {
        "name": name,
        "lineageTag": _guid(f"table:{name}"),
        "columns": tagged_columns,
        "partitions": [
            {
                "name": name,
                "mode": "import",
                "source": {
                    "type": "m",
                    "expression": m_lines,
                },
            }
        ],
        "annotations": [{"name": "PBI_ResultType", "value": "Table"}],
    }
    if measures:
        tbl["measures"] = measures
    if data_category:
        tbl["dataCategory"] = data_category
    return tbl


def _relationship(
    from_table: str,
    from_col: str,
    to_table: str,
    to_col: str,
    *,
    active: bool = True,
) -> dict:
    rel: dict = {
        "name": _guid(f"rel:{from_table}.{from_col}->{to_table}.{to_col}"),
        "fromTable": from_table,
        "fromColumn": from_col,
        "toTable": to_table,
        "toColumn": to_col,
    }
    if not active:
        rel["isActive"] = False
    return rel


def build_data_model_schema() -> dict:
    order_route_cols = [
        _col("order_id", "string"),
        _col("order_date", "dateTime", format_string="Short Date"),
        _col("seller_state", "string"),
        _col("customer_state", "string"),
        _col("route", "string"),
        _col("year", "int64"),
        _col("quarter", "int64"),
        _col("month", "int64"),
        _col("approval_days", "double", summarize="average", format_string="0.00"),
        _col("prep_days", "double", summarize="average", format_string="0.00"),
        _col("transit_days", "double", summarize="average", format_string="0.00"),
        _col("delay_days", "double", summarize="average", format_string="0.00"),
        _col("total_lead_days", "double", summarize="average", format_string="0.00"),
        _col("promise_days", "double", summarize="average", format_string="0.00"),
        _col("is_late", "boolean"),
        _col("payment_type", "string"),
        _col("review_score", "int64", summarize="average"),
    ]
    order_route_m = _m_csv_lines(
        "/api/export/order-route.csv",
        [
            ("order_id", "type text"),
            ("order_date", "type date"),
            ("seller_state", "type text"),
            ("customer_state", "type text"),
            ("route", "type text"),
            ("year", "Int64.Type"),
            ("quarter", "Int64.Type"),
            ("month", "Int64.Type"),
            ("approval_days", "type number"),
            ("prep_days", "type number"),
            ("transit_days", "type number"),
            ("delay_days", "type number"),
            ("total_lead_days", "type number"),
            ("promise_days", "type number"),
            ("is_late", "type logical"),
            ("payment_type", "type text"),
            ("review_score", "Int64.Type"),
        ],
        with_year=True,
    )
    order_route_measures = [
        _measure("Tong don-tuyen", "COUNTROWS('order_route')", "#,0"),
        _measure(
            "So don tre",
            "CALCULATE(COUNTROWS('order_route'), 'order_route'[is_late] = TRUE())",
            "#,0",
        ),
        _measure(
            "Ty le giao tre",
            "DIVIDE([So don tre], [Tong don-tuyen], 0)",
            "0.00%",
        ),
        _measure(
            "Thoi gian giao TB",
            "AVERAGE('order_route'[total_lead_days])",
            "0.00",
        ),
        _measure("Duyet TB", "AVERAGE('order_route'[approval_days])", "0.00"),
        _measure("Chuan bi TB", "AVERAGE('order_route'[prep_days])", "0.00"),
        _measure("Van chuyen TB", "AVERAGE('order_route'[transit_days])", "0.00"),
    ]

    dim_time_cols = [
        _col("time_id", "int64"),
        _col("full_date", "dateTime", format_string="Short Date", is_key=True),
        _col("month", "int64"),
        _col("year", "int64"),
        _col("quarter", "int64"),
        _col("day_of_week", "string"),
    ]
    dim_time_m = _m_csv_lines(
        "/api/export/dim-time.csv",
        [
            ("time_id", "Int64.Type"),
            ("full_date", "type date"),
            ("month", "Int64.Type"),
            ("year", "Int64.Type"),
            ("quarter", "Int64.Type"),
            ("day_of_week", "type text"),
        ],
    )

    fact_cols = [
        _col("order_id", "string"),
        _col("order_item_id", "int64"),
        _col("product_id", "string"),
        _col("seller_id", "string"),
        _col("customer_location_id", "string"),
        _col("seller_location_id", "string"),
        _col("time_id", "int64"),
        _col("payment_type", "string"),
        _col("price", "double", summarize="sum", format_string="#,0.00"),
        _col("freight_value", "double", summarize="sum", format_string="#,0.00"),
        _col("shipping_limit_date", "dateTime", format_string="General Date"),
        _col("approval_time_days", "double", summarize="average", format_string="0.00"),
        _col("seller_prep_time_days", "double", summarize="average", format_string="0.00"),
        _col("carrier_transit_time_days", "double", summarize="average", format_string="0.00"),
        _col("delay_days", "double", summarize="average", format_string="0.00"),
        _col("total_lead_days", "double", summarize="average", format_string="0.00"),
        _col("promise_days", "double", summarize="average", format_string="0.00"),
        _col("distance_km", "double", summarize="average", format_string="#,0.0"),
        _col("review_score", "int64", summarize="average"),
        _col("has_logistics_complaint", "boolean"),
        _col("is_late", "boolean"),
    ]
    fact_m = _m_csv_lines(
        "/api/export/fact-delivery-sla.csv",
        [
            ("order_id", "type text"),
            ("order_item_id", "Int64.Type"),
            ("product_id", "type text"),
            ("seller_id", "type text"),
            ("customer_location_id", "type text"),
            ("seller_location_id", "type text"),
            ("time_id", "Int64.Type"),
            ("payment_type", "type text"),
            ("price", "type number"),
            ("freight_value", "type number"),
            ("shipping_limit_date", "type datetime"),
            ("approval_time_days", "type number"),
            ("seller_prep_time_days", "type number"),
            ("carrier_transit_time_days", "type number"),
            ("delay_days", "type number"),
            ("total_lead_days", "type number"),
            ("promise_days", "type number"),
            ("distance_km", "type number"),
            ("review_score", "Int64.Type"),
            ("has_logistics_complaint", "type logical"),
            ("is_late", "type logical"),
        ],
        with_year=True,
    )
    fact_measures = [
        _measure("Tong dong san pham", "COUNTROWS('fact_delivery_sla')", "#,0"),
        _measure("Tong doanh thu (GMV)", "SUM('fact_delivery_sla'[price])", "#,0.00"),
        _measure("Tong phi van chuyen", "SUM('fact_delivery_sla'[freight_value])", "#,0.00"),
        _measure("Diem danh gia TB", "AVERAGE('fact_delivery_sla'[review_score])", "0.00"),
        _measure(
            "Ty le tre (OLAP)",
            "DIVIDE(CALCULATE(COUNTROWS('fact_delivery_sla'), 'fact_delivery_sla'[is_late] = TRUE()), COUNTROWS('fact_delivery_sla'), 0)",
            "0.00%",
        ),
    ]

    dim_location_cols = [
        _col("location_id", "string"),
        _col("zip_code_prefix", "string"),
        _col("city", "string"),
        _col("state", "string"),
        _col("latitude", "double"),
        _col("longitude", "double"),
    ]
    dim_location_m = _m_csv_lines(
        "/api/export/dim-location.csv",
        [
            ("location_id", "type text"),
            ("zip_code_prefix", "type text"),
            ("city", "type text"),
            ("state", "type text"),
            ("latitude", "type number"),
            ("longitude", "type number"),
        ],
    )

    dim_product_cols = [
        _col("product_id", "string"),
        _col("category_name_english", "string"),
        _col("weight_g", "double", summarize="average", format_string="#,0"),
        _col("volume_cm3", "double", summarize="average", format_string="#,0"),
    ]
    dim_product_m = _m_csv_lines(
        "/api/export/dim-product.csv",
        [
            ("product_id", "type text"),
            ("category_name_english", "type text"),
            ("weight_g", "type number"),
            ("volume_cm3", "type number"),
        ],
    )

    dim_seller_cols = [
        _col("seller_id", "string"),
        _col("location_id", "string"),
        _col("city", "string"),
        _col("state", "string"),
    ]
    dim_seller_m = _m_csv_lines(
        "/api/export/dim-seller.csv",
        [
            ("seller_id", "type text"),
            ("location_id", "type text"),
            ("city", "type text"),
            ("state", "type text"),
        ],
    )

    expressions = [
        {
            "name": "ApiBaseUrl",
            "kind": "m",
            "expression": (
                '"http://127.0.0.1:8000" meta '
                '[IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
            ),
            "lineageTag": _guid("param:ApiBaseUrl"),
            "annotations": [{"name": "PBI_ResultType", "value": "Text"}],
        },
        {
            "name": "Year",
            "kind": "m",
            "expression": (
                '"all" meta [IsParameterQuery=true, List={"all", "2016", "2017", "2018"}, '
                'DefaultValue="all", Type="Text", IsParameterQueryRequired=true]'
            ),
            "lineageTag": _guid("param:Year"),
            "annotations": [{"name": "PBI_ResultType", "value": "Text"}],
        },
    ]

    tables = [
        _table("order_route", order_route_cols, order_route_m, measures=order_route_measures),
        _table("dim_time", dim_time_cols, dim_time_m, data_category="Time"),
        _table("fact_delivery_sla", fact_cols, fact_m, measures=fact_measures),
        _table("dim_location", dim_location_cols, dim_location_m),
        _table("dim_product", dim_product_cols, dim_product_m),
        _table("dim_seller", dim_seller_cols, dim_seller_m),
    ]

    relationships = [
        _relationship("order_route", "order_date", "dim_time", "full_date"),
        _relationship("fact_delivery_sla", "time_id", "dim_time", "time_id"),
        _relationship("fact_delivery_sla", "product_id", "dim_product", "product_id"),
        _relationship("fact_delivery_sla", "seller_id", "dim_seller", "seller_id"),
        _relationship("fact_delivery_sla", "customer_location_id", "dim_location", "location_id"),
        _relationship(
            "fact_delivery_sla",
            "seller_location_id",
            "dim_location",
            "location_id",
            active=False,
        ),
    ]

    query_order = [
        "ApiBaseUrl",
        "Year",
        "order_route",
        "dim_time",
        "fact_delivery_sla",
        "dim_location",
        "dim_product",
        "dim_seller",
    ]

    return {
        "name": "OlistLogisticsModel",
        "compatibilityLevel": 1550,
        "model": {
            "culture": "en-US",
            "dataAccessOptions": {
                "legacyRedirects": True,
                "returnErrorValuesAsNull": True,
            },
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "sourceQueryCulture": "en-US",
            "tables": tables,
            "relationships": relationships,
            "expressions": expressions,
            "annotations": [
                {"name": "PBI_QueryOrder", "value": json.dumps(query_order)},
                {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"},
            ],
        },
    }


def _col_select(alias: str, entity: str, prop: str) -> dict:
    return {
        "Column": {
            "Expression": {"SourceRef": {"Source": alias}},
            "Property": prop,
        },
        "Name": f"{entity}.{prop}",
    }


def _meas_select(alias: str, entity: str, prop: str) -> dict:
    return {
        "Measure": {
            "Expression": {"SourceRef": {"Source": alias}},
            "Property": prop,
        },
        "Name": f"{entity}.{prop}",
    }


def _vc_objects(title: str | None) -> dict:
    objs: dict = {
        "background": [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}},
                    "transparency": {"expr": {"Literal": {"Value": "0D"}}},
                }
            }
        ],
        "border": [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#CBD5E1'"}}}}},
                    "radius": {"expr": {"Literal": {"Value": "6D"}}},
                }
            }
        ],
    }
    if title:
        objs["title"] = [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "text": {"expr": {"Literal": {"Value": f"'{title}'"}}},
                    "fontSize": {"expr": {"Literal": {"Value": "11D"}}},
                    "fontColor": {
                        "solid": {"color": {"expr": {"Literal": {"Value": "'#0F172A'"}}}}
                    },
                }
            }
        ]
    return objs


def _slicer_objects() -> dict:
    return {
        "data": [
            {
                "properties": {
                    "mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}
                }
            }
        ],
        "header": [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }
            }
        ],
    }


def _card_objects(accent_color: str = "#0F172A") -> dict:
    return {
        "categoryLabels": [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }
            }
        ],
        "labels": [
            {
                "properties": {
                    "fontSize": {"expr": {"Literal": {"Value": "28D"}}},
                    "color": {
                        "solid": {
                            "color": {"expr": {"Literal": {"Value": f"'{accent_color}'"}}}
                        }
                    },
                }
            }
        ],
    }


def _trend_min_orders_filter() -> list[dict]:
    return [
        {
            "name": "FilterTrendMin50",
            "expression": {
                "Measure": {
                    "Expression": {"SourceRef": {"Entity": "order_route"}},
                    "Property": "Tong don-tuyen",
                }
            },
            "filter": {
                "Version": 2,
                "From": [{"Name": "o", "Entity": "order_route", "Type": 0}],
                "Where": [
                    {
                        "Condition": {
                            "Comparison": {
                                "ComparisonKind": 2,
                                "Left": {
                                    "Measure": {
                                        "Expression": {"SourceRef": {"Source": "o"}},
                                        "Property": "Tong don-tuyen",
                                    }
                                },
                                "Right": {"Literal": {"Value": "50D"}},
                            }
                        }
                    }
                ],
            },
            "type": "Advanced",
            "howCreated": 0,
        }
    ]


def _valid_payment_filter() -> list[dict]:
    return [
        {
            "name": "FilterValidPayment",
            "expression": {
                "Column": {
                    "Expression": {"SourceRef": {"Entity": "order_route"}},
                    "Property": "payment_type",
                }
            },
            "filter": {
                "Version": 2,
                "From": [{"Name": "o", "Entity": "order_route", "Type": 0}],
                "Where": [
                    {
                        "Condition": {
                            "In": {
                                "Expressions": [
                                    {
                                        "Column": {
                                            "Expression": {"SourceRef": {"Source": "o"}},
                                            "Property": "payment_type",
                                        }
                                    }
                                ],
                                "Values": [
                                    [{"Literal": {"Value": "'credit_card'"}}],
                                    [{"Literal": {"Value": "'boleto'"}}],
                                    [{"Literal": {"Value": "'voucher'"}}],
                                    [{"Literal": {"Value": "'debit_card'"}}],
                                ],
                            }
                        }
                    }
                ],
            },
            "type": "Categorical",
            "howCreated": 0,
        }
    ]


def _visual_container(
    name: str,
    *,
    x: float,
    y: float,
    w: float,
    h: float,
    z: int,
    visual_type: str,
    projections: dict,
    from_sources: list[dict],
    selects: list[dict],
    title: str | None = None,
    order_by: list[dict] | None = None,
    objects: dict | None = None,
    filters: list[dict] | None = None,
    column_headers: dict[str, str] | None = None,
) -> dict:
    proto: dict = {"Version": 2, "From": from_sources, "Select": selects}
    if order_by:
        proto["OrderBy"] = order_by
    single_visual: dict = {
        "visualType": visual_type,
        "projections": projections,
        "prototypeQuery": proto,
        "drillFilterOtherVisuals": True,
        "vcObjects": _vc_objects(title),
    }
    if objects:
        single_visual["objects"] = objects
    if column_headers:
        single_visual["columnProperties"] = {
            query_ref: {"displayName": label}
            for query_ref, label in column_headers.items()
        }
    config = {
        "name": _guid(f"visual:{name}").replace("-", "")[:20],
        "layouts": [
            {
                "id": 0,
                "position": {
                    "x": x,
                    "y": y,
                    "z": z,
                    "width": w,
                    "height": h,
                    "tabOrder": z,
                },
            }
        ],
        "singleVisual": single_visual,
    }
    return {
        "x": x,
        "y": y,
        "z": z,
        "width": w,
        "height": h,
        "config": json.dumps(config, ensure_ascii=False),
        "filters": json.dumps(filters or [], ensure_ascii=False),
    }


def _card(
    name: str,
    entity: str,
    measure: str,
    title: str,
    x: float,
    y: float,
    w: float,
    h: float,
    z: int,
    *,
    accent: str = "#0F172A",
) -> dict:
    alias = entity[0]
    return _visual_container(
        name,
        x=x,
        y=y,
        w=w,
        h=h,
        z=z,
        visual_type="card",
        projections={"Values": [{"queryRef": f"{entity}.{measure}"}]},
        from_sources=[{"Name": alias, "Entity": entity, "Type": 0}],
        selects=[_meas_select(alias, entity, measure)],
        title=title,
        objects=_card_objects(accent),
    )


def _slicer(
    name: str,
    entity: str,
    prop: str,
    title: str,
    x: float,
    y: float,
    w: float,
    h: float,
    z: int,
) -> dict:
    alias = entity[0]
    return _visual_container(
        name,
        x=x,
        y=y,
        w=w,
        h=h,
        z=z,
        visual_type="slicer",
        projections={"Values": [{"queryRef": f"{entity}.{prop}", "active": True}]},
        from_sources=[{"Name": alias, "Entity": entity, "Type": 0}],
        selects=[_col_select(alias, entity, prop)],
        title=title,
        objects=_slicer_objects(),
    )


def build_report_layout() -> dict:
    # Page 1: Tổng quan SLA (order_route + dim_time)
    page1_visuals = [
        _slicer("p1_year", "dim_time", "year", "Lọc theo năm", 16, 12, 188, 92, 0),
        _card("p1_orders", "order_route", "Tong don-tuyen", "Tổng đơn-tuyến", 216, 12, 253, 92, 1),
        _card(
            "p1_late_rate",
            "order_route",
            "Ty le giao tre",
            "Tỷ lệ giao trễ",
            481,
            12,
            253,
            92,
            2,
            accent="#C2410C",
        ),
        _card("p1_lead", "order_route", "Thoi gian giao TB", "Thời gian giao TB (ngày)", 746, 12, 253, 92, 3),
        _card("p1_transit", "order_route", "Van chuyen TB", "Vận chuyển TB (ngày)", 1011, 12, 253, 92, 4),
        _visual_container(
            "p1_trend",
            x=16,
            y=116,
            w=618,
            h=286,
            z=5,
            visual_type="lineChart",
            projections={
                "Category": [
                    {"queryRef": "dim_time.year", "active": True},
                    {"queryRef": "dim_time.month", "active": True},
                ],
                "Y": [{"queryRef": "order_route.Ty le giao tre"}],
            },
            from_sources=[
                {"Name": "d", "Entity": "dim_time", "Type": 0},
                {"Name": "o", "Entity": "order_route", "Type": 0},
            ],
            selects=[
                _col_select("d", "dim_time", "year"),
                _col_select("d", "dim_time", "month"),
                _meas_select("o", "order_route", "Ty le giao tre"),
            ],
            title="Xu hướng tỷ lệ giao trễ theo tháng (≥ 50 đơn)",
            filters=_trend_min_orders_filter(),
        ),
        _visual_container(
            "p1_routes",
            x=646,
            y=116,
            w=618,
            h=286,
            z=6,
            visual_type="tableEx",
            projections={
                "Values": [
                    {"queryRef": "order_route.route"},
                    {"queryRef": "order_route.Tong don-tuyen"},
                    {"queryRef": "order_route.So don tre"},
                    {"queryRef": "order_route.Ty le giao tre"},
                    {"queryRef": "order_route.Van chuyen TB"},
                ]
            },
            from_sources=[{"Name": "o", "Entity": "order_route", "Type": 0}],
            selects=[
                _col_select("o", "order_route", "route"),
                _meas_select("o", "order_route", "Tong don-tuyen"),
                _meas_select("o", "order_route", "So don tre"),
                _meas_select("o", "order_route", "Ty le giao tre"),
                _meas_select("o", "order_route", "Van chuyen TB"),
            ],
            order_by=[
                {
                    "Direction": 2,
                    "Expression": {
                        "Measure": {
                            "Expression": {"SourceRef": {"Source": "o"}},
                            "Property": "Tong don-tuyen",
                        }
                    },
                }
            ],
            title="Chi tiết giao trễ theo tuyến",
            column_headers={
                "order_route.route": "Tuyến",
                "order_route.Tong don-tuyen": "Đơn-tuyến",
                "order_route.So don tre": "Đơn trễ",
                "order_route.Ty le giao tre": "Tỷ lệ trễ",
                "order_route.Van chuyen TB": "Vận chuyển TB",
            },
        ),
        _visual_container(
            "p1_state_bar",
            x=16,
            y=414,
            w=618,
            h=292,
            z=7,
            visual_type="clusteredBarChart",
            projections={
                "Category": [{"queryRef": "order_route.customer_state", "active": True}],
                "Y": [{"queryRef": "order_route.Ty le giao tre"}],
            },
            from_sources=[{"Name": "o", "Entity": "order_route", "Type": 0}],
            selects=[
                _col_select("o", "order_route", "customer_state"),
                _meas_select("o", "order_route", "Ty le giao tre"),
            ],
            order_by=[
                {
                    "Direction": 2,
                    "Expression": {
                        "Measure": {
                            "Expression": {"SourceRef": {"Source": "o"}},
                            "Property": "Ty le giao tre",
                        }
                    },
                }
            ],
            title="Tỷ lệ giao trễ theo bang khách hàng",
        ),
        _visual_container(
            "p1_stages",
            x=646,
            y=414,
            w=618,
            h=292,
            z=8,
            visual_type="clusteredColumnChart",
            projections={
                "Category": [{"queryRef": "order_route.payment_type", "active": True}],
                "Y": [
                    {"queryRef": "order_route.Duyet TB"},
                    {"queryRef": "order_route.Chuan bi TB"},
                    {"queryRef": "order_route.Van chuyen TB"},
                ],
            },
            from_sources=[{"Name": "o", "Entity": "order_route", "Type": 0}],
            selects=[
                _col_select("o", "order_route", "payment_type"),
                _meas_select("o", "order_route", "Duyet TB"),
                _meas_select("o", "order_route", "Chuan bi TB"),
                _meas_select("o", "order_route", "Van chuyen TB"),
            ],
            title="Thời gian TB 3 giai đoạn theo phương thức thanh toán (ngày)",
            filters=_valid_payment_filter(),
        ),
    ]

    # Page 2: Truy vấn OLAP (Star Schema 5 bảng)
    page2_visuals = [
        _slicer("p2_year", "dim_time", "year", "Năm", 16, 12, 180, 92, 0),
        _slicer("p2_sstate", "dim_seller", "state", "Bang người bán", 208, 12, 200, 92, 1),
        _slicer("p2_cstate", "dim_location", "state", "Bang khách hàng", 420, 12, 200, 92, 2),
        _card(
            "p2_gmv",
            "fact_delivery_sla",
            "Tong doanh thu (GMV)",
            "Tổng doanh thu (R$)",
            636,
            12,
            308,
            92,
            3,
            accent="#0F766E",
        ),
        _card(
            "p2_review",
            "fact_delivery_sla",
            "Diem danh gia TB",
            "Điểm đánh giá TB",
            956,
            12,
            308,
            92,
            4,
        ),
        _visual_container(
            "p2_matrix",
            x=16,
            y=116,
            w=500,
            h=590,
            z=5,
            visual_type="pivotTable",
            projections={
                "Rows": [{"queryRef": "dim_product.category_name_english", "active": True}],
                "Columns": [{"queryRef": "dim_time.quarter", "active": True}],
                "Values": [{"queryRef": "fact_delivery_sla.Ty le tre (OLAP)"}],
            },
            from_sources=[
                {"Name": "p", "Entity": "dim_product", "Type": 0},
                {"Name": "t", "Entity": "dim_time", "Type": 0},
                {"Name": "f", "Entity": "fact_delivery_sla", "Type": 0},
            ],
            selects=[
                _col_select("p", "dim_product", "category_name_english"),
                _col_select("t", "dim_time", "quarter"),
                _meas_select("f", "fact_delivery_sla", "Ty le tre (OLAP)"),
            ],
            title="Ma trận OLAP: Tỷ lệ trễ theo danh mục × quý",
            column_headers={
                "dim_product.category_name_english": "Danh mục",
                "dim_time.quarter": "Quý",
                "fact_delivery_sla.Ty le tre (OLAP)": "Tỷ lệ trễ",
            },
        ),
        _visual_container(
            "p2_cat_table",
            x=528,
            y=116,
            w=736,
            h=590,
            z=6,
            visual_type="tableEx",
            projections={
                "Values": [
                    {"queryRef": "dim_product.category_name_english"},
                    {"queryRef": "fact_delivery_sla.Tong dong san pham"},
                    {"queryRef": "fact_delivery_sla.Tong doanh thu (GMV)"},
                    {"queryRef": "fact_delivery_sla.Tong phi van chuyen"},
                    {"queryRef": "fact_delivery_sla.Ty le tre (OLAP)"},
                    {"queryRef": "fact_delivery_sla.Diem danh gia TB"},
                ]
            },
            from_sources=[
                {"Name": "p", "Entity": "dim_product", "Type": 0},
                {"Name": "f", "Entity": "fact_delivery_sla", "Type": 0},
            ],
            selects=[
                _col_select("p", "dim_product", "category_name_english"),
                _meas_select("f", "fact_delivery_sla", "Tong dong san pham"),
                _meas_select("f", "fact_delivery_sla", "Tong doanh thu (GMV)"),
                _meas_select("f", "fact_delivery_sla", "Tong phi van chuyen"),
                _meas_select("f", "fact_delivery_sla", "Ty le tre (OLAP)"),
                _meas_select("f", "fact_delivery_sla", "Diem danh gia TB"),
            ],
            order_by=[
                {
                    "Direction": 2,
                    "Expression": {
                        "Measure": {
                            "Expression": {"SourceRef": {"Source": "f"}},
                            "Property": "Tong doanh thu (GMV)",
                        }
                    },
                }
            ],
            title="Tổng hợp theo danh mục sản phẩm (Star Schema)",
            column_headers={
                "dim_product.category_name_english": "Danh mục",
                "fact_delivery_sla.Tong dong san pham": "Số dòng",
                "fact_delivery_sla.Tong doanh thu (GMV)": "GMV (R$)",
                "fact_delivery_sla.Tong phi van chuyen": "Phí VC (R$)",
                "fact_delivery_sla.Ty le tre (OLAP)": "Tỷ lệ trễ",
                "fact_delivery_sla.Diem danh gia TB": "Điểm TB",
            },
        ),
    ]

    report_config = {
        "version": "5.59",
        "themeCollection": {
            "baseTheme": {
                "name": "CY24SU06",
                "version": "5.59",
                "type": 2,
            }
        },
        "activeSectionIndex": 0,
        "defaultDrillFilterOtherVisuals": True,
        "linguisticSchemaSyncVersion": 0,
        "settings": {
            "useNewFilterPaneExperience": True,
            "allowChangeFilterTypes": True,
            "useStylableVisualContainerHeader": True,
            "queryLimitOption": 6,
            "exportDataMode": 1,
            "useDefaultAggregateDisplayName": True,
        },
        "objects": {
            "section": [
                {
                    "properties": {
                        "verticalAlignment": {
                            "expr": {"Literal": {"Value": "'Top'"}}
                        }
                    }
                }
            ]
        },
    }

    resource_packages = [
        {
            "resourcePackage": {
                "disabled": False,
                "items": [
                    {
                        "id": 0,
                        "name": "CY24SU06",
                        "path": "BaseThemes/CY24SU06.json",
                        "type": 202,
                    }
                ],
                "name": "SharedResources",
                "type": 2,
            }
        }
    ]

    page_bg = json.dumps(
        {
            "objects": {
                "background": [
                    {
                        "properties": {
                            "color": {
                                "solid": {"color": {"expr": {"Literal": {"Value": "'#F8FAFC'"}}}}
                            },
                            "transparency": {"expr": {"Literal": {"Value": "0D"}}},
                        }
                    }
                ]
            }
        },
        ensure_ascii=False,
    )

    return {
        "config": json.dumps(report_config, ensure_ascii=False),
        "id": 0,
        "layoutOptimization": 0,
        "resourcePackages": resource_packages,
        "sections": [
            {
                "config": page_bg,
                "displayName": "Tổng quan SLA",
                "displayOption": 1,
                "filters": "[]",
                "height": 720.0,
                "name": "ReportSectionOverview",
                "ordinal": 0,
                "visualContainers": page1_visuals,
                "width": 1280.0,
            },
            {
                "config": page_bg,
                "displayName": "Truy vấn OLAP",
                "displayOption": 1,
                "filters": "[]",
                "height": 720.0,
                "name": "ReportSectionOlap",
                "ordinal": 1,
                "visualContainers": page2_visuals,
                "width": 1280.0,
            },
        ],
    }


def build_base_theme() -> dict:
    return {
        "name": "CY24SU06",
        "dataColors": [
            "#0F766E",
            "#C2410C",
            "#1D4ED8",
            "#D97706",
            "#7C3AED",
            "#0891B2",
            "#475569",
            "#DC2626",
        ],
        "foreground": "#252423",
        "foregroundNeutralSecondary": "#605E5C",
        "foregroundNeutralTertiary": "#B3B0AD",
        "background": "#FFFFFF",
        "backgroundLight": "#F3F2F1",
        "backgroundNeutral": "#C8C6C4",
        "tableAccent": "#0F766E",
        "good": "#1AAB40",
        "neutral": "#D9B300",
        "bad": "#D64550",
        "maximum": "#0F766E",
        "center": "#D9B300",
        "minimum": "#DEEFFF",
        "null": "#FF7F48",
        "textClasses": {
            "callout": {"fontSize": 28, "fontFace": "DIN", "color": "#0F172A"},
            "title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": "#0F172A"},
            "header": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": "#334155"},
            "label": {"fontSize": 10, "fontFace": "Segoe UI", "color": "#334155"},
        },
    }


def build_diagram_layout() -> dict:
    positions = [
        ("order_route", 40, 40, 240, 360),
        ("dim_time", 360, 40, 220, 220),
        ("fact_delivery_sla", 680, 180, 260, 420),
        ("dim_product", 360, 340, 220, 180),
        ("dim_location", 1020, 80, 220, 220),
        ("dim_seller", 1020, 360, 220, 180),
    ]
    nodes = [
        {
            "location": {"x": x, "y": y},
            "nodeIndex": name,
            "nodeLineageTag": _guid(f"table:{name}"),
            "size": {"height": h, "width": w},
            "zIndex": idx,
        }
        for idx, (name, x, y, w, h) in enumerate(positions)
    ]
    return {
        "version": "1.1.0",
        "diagrams": [
            {
                "ordinal": 0,
                "scrollPosition": {"x": 0, "y": 0},
                "nodes": nodes,
                "name": "All tables",
                "zoomValue": 100,
                "pinKeyFieldsToTop": False,
                "showExtraHeaderInfo": False,
                "hideKeyFieldsWhenCollapsed": False,
                "tablesLocked": False,
            }
        ],
        "selectedDiagram": "All tables",
        "defaultDiagram": "All tables",
    }


def build_content_types_xml() -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="json" ContentType="" />'
        '<Override PartName="/Version" ContentType="" />'
        '<Override PartName="/DataModelSchema" ContentType="" />'
        '<Override PartName="/DiagramLayout" ContentType="" />'
        '<Override PartName="/Report/Layout" ContentType="" />'
        '<Override PartName="/Settings" ContentType="application/json" />'
        '<Override PartName="/Metadata" ContentType="application/json" />'
        '<Override PartName="/Report/StaticResources/SharedResources/BaseThemes/CY24SU06.json" ContentType="" />'
        "</Types>"
    )


def _utf16le_json(payload: dict) -> bytes:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-16-le")


def build_pbit(
    output_path: Path = OUTPUT_PATH,
    base_pbit: Path | None = None,
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if base_pbit is None:
        default_base = ROOT / "reports" / "blank.pbit"
        if default_base.is_file():
            base_pbit = default_base

    if base_pbit and base_pbit.is_file():
        with zipfile.ZipFile(base_pbit, mode="r") as src:
            base_files = {
                name: src.read(name)
                for name in src.namelist()
                if name != "SecurityBindings"
            }
        if "[Content_Types].xml" in base_files:
            ct = base_files["[Content_Types].xml"].decode("utf-8-sig")
            ct = ct.replace(
                '<Override PartName="/SecurityBindings" ContentType="" />', ""
            )
            base_files["[Content_Types].xml"] = ct.encode("utf-8-sig")
        base_schema = json.loads(base_files["DataModelSchema"].decode("utf-16-le"))
        new_schema = build_data_model_schema()
        if "compatibilityLevel" in base_schema:
            new_schema["compatibilityLevel"] = base_schema["compatibilityLevel"]
        base_layout = json.loads(base_files["Report/Layout"].decode("utf-16-le"))
        new_layout = build_report_layout()
        base_layout["sections"] = new_layout["sections"]
        base_files["DataModelSchema"] = _utf16le_json(new_schema)
        base_files["DiagramLayout"] = _utf16le_json(build_diagram_layout())
        base_files["Report/Layout"] = _utf16le_json(base_layout)
        with zipfile.ZipFile(output_path, mode="w", compression=zipfile.ZIP_DEFLATED) as dst:
            for name, content in base_files.items():
                dst.writestr(name, content)
        return output_path

    settings = {
        "Version": 4,
        "ReportSettings": {"IsRelationshipEditPaneEnabled": True},
        "QueriesSettings": {
            "TypeDetectionEnabled": True,
            "RelationshipImportEnabled": True,
            "Version": "2.124.0.0",
        },
    }
    metadata = {
        "Version": 5,
        "AutoCreatedRelationships": [],
        "FileDescription": (
            "Olist Logistics BI & OLAP Power BI Template — "
            "6 bang Star Schema + 12 Measure DAX + 2 trang bao cao mau."
        ),
    }

    with zipfile.ZipFile(output_path, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", build_content_types_xml().encode("utf-8-sig"))
        zf.writestr("Version", "1.28".encode("utf-16-le"))
        zf.writestr("Settings", _utf16le_json(settings))
        zf.writestr("Metadata", _utf16le_json(metadata))
        zf.writestr("DataModelSchema", _utf16le_json(build_data_model_schema()))
        zf.writestr("DiagramLayout", _utf16le_json(build_diagram_layout()))
        zf.writestr("Report/Layout", _utf16le_json(build_report_layout()))
        zf.writestr(
            "Report/StaticResources/SharedResources/BaseThemes/CY24SU06.json",
            json.dumps(build_base_theme(), ensure_ascii=False).encode("utf-8"),
        )
    return output_path


def _pbir_filter_from_legacy(legacy_filter: dict) -> dict:
    return {
        "name": legacy_filter["name"],
        "field": legacy_filter["expression"],
        "type": legacy_filter["type"],
        "filter": legacy_filter["filter"],
        "howCreated": "User",
    }


def update_pbix_layout(pbix_path: Path = PBIX_PATH) -> Path | None:
    """Cập nhật bố cục PBIR (vị trí, dropdown slicer, card không cắt chữ, filter,
    cột hiển thị trọn vẹn) trực tiếp trong ``reports/olist_powerbi.pbix`` mà vẫn
    giữ nguyên toàn bộ ``DataModel`` đã nén sẵn.
    """
    if not pbix_path.is_file():
        return None

    layout = build_report_layout()
    sections_by_name = {s["name"]: s for s in layout["sections"]}
    visual_by_id: dict[str, tuple[dict, dict]] = {}
    for sec in layout["sections"]:
        for vc in sec["visualContainers"]:
            cfg = json.loads(vc["config"])
            visual_by_id[cfg["name"]] = (vc, cfg)

    with zipfile.ZipFile(pbix_path, mode="r") as src:
        compress_map = {info.filename: info.compress_type for info in src.infolist()}
        entries = {
            name: src.read(name)
            for name in src.namelist()
            if name != "SecurityBindings"
        }

    if "[Content_Types].xml" in entries:
        ct = entries["[Content_Types].xml"].decode("utf-8-sig")
        ct = ct.replace('<Override PartName="/SecurityBindings" ContentType="" />', "")
        entries["[Content_Types].xml"] = ct.encode("utf-8-sig")

    for name in list(entries.keys()):
        if name.endswith("/page.json"):
            page = json.loads(entries[name].decode("utf-8"))
            sec = sections_by_name.get(page.get("name"))
            if sec:
                page["displayName"] = sec["displayName"]
                page["objects"] = {
                    "background": [
                        {
                            "properties": {
                                "color": {
                                    "solid": {
                                        "color": {"expr": {"Literal": {"Value": "'#F8FAFC'"}}}
                                    }
                                },
                                "transparency": {"expr": {"Literal": {"Value": "0D"}}},
                            }
                        }
                    ]
                }
                entries[name] = json.dumps(page, ensure_ascii=False).encode("utf-8")
        elif name.endswith("/visual.json"):
            vdoc = json.loads(entries[name].decode("utf-8"))
            vid = vdoc.get("name")
            if vid not in visual_by_id:
                continue
            vc, cfg = visual_by_id[vid]
            sv = cfg["singleVisual"]
            pos = cfg["layouts"][0]["position"]
            vdoc["position"] = {
                "x": pos["x"],
                "y": pos["y"],
                "z": pos["z"] * 1000,
                "height": pos["height"],
                "width": pos["width"],
                "tabOrder": pos["tabOrder"] * 1000,
            }
            vdoc["visual"]["visualContainerObjects"] = sv["vcObjects"]
            if "objects" in sv:
                vdoc["visual"]["objects"] = sv["objects"]
            else:
                vdoc["visual"].pop("objects", None)

            col_headers = sv.get("columnProperties") or {}
            if col_headers:
                for role in vdoc["visual"].get("query", {}).get("queryState", {}).values():
                    for proj in role.get("projections", []):
                        entry = col_headers.get(proj.get("queryRef"))
                        label = entry.get("displayName") if isinstance(entry, dict) else entry
                        if label:
                            proj["displayName"] = label

            legacy_filters = json.loads(vc.get("filters") or "[]")
            if legacy_filters:
                vdoc["filterConfig"] = {
                    "filters": [_pbir_filter_from_legacy(f) for f in legacy_filters]
                }
            else:
                vdoc.pop("filterConfig", None)

            entries[name] = json.dumps(vdoc, ensure_ascii=False).encode("utf-8")

    tmp_path = pbix_path.with_suffix(".pbix.tmp")
    with zipfile.ZipFile(tmp_path, mode="w", compression=zipfile.ZIP_DEFLATED) as dst:
        for name, content in entries.items():
            dst.writestr(
                name,
                content,
                compress_type=compress_map.get(name, zipfile.ZIP_DEFLATED),
            )
    tmp_path.replace(pbix_path)
    return pbix_path


if __name__ == "__main__":
    pbit = build_pbit()
    print(f"Generated {pbit} ({pbit.stat().st_size:,} bytes)")
    pbix = update_pbix_layout()
    if pbix:
        print(f"Updated {pbix} ({pbix.stat().st_size:,} bytes)")
