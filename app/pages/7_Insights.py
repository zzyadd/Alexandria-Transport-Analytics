import json

import folium
import pandas as pd
import streamlit as st
from utils.i18n import setup_language, install_translations, t
import plotly.express as px
from streamlit_folium import st_folium

from utils.database import read_sql
from utils.queries import (
    ALL_STOPS_CONNECTIVITY_QUERY,
    COVERAGE_GRID_QUERY,
    COVERAGE_SUMMARY_QUERY,
    NETWORK_HUBS_QUERY,
    OVERVIEW_QUERY,
    REDUNDANCY_BAND_COUNTS_QUERY,
    ROUTE_OVERLAP_PAIRS_QUERY,
    ROUTE_SHAPES_BY_REDUNDANCY_QUERY,
    TERMINALS_QUERY,
)

st.set_page_config(
    page_title="Insights & Findings",
    page_icon="📌",
    layout="wide",
)

install_translations()
setup_language()

st.title("📌 Insights & Findings")
st.caption(
    "Every result from the Alexandria transport analytics — "
    "charts and map | Historical GTFS data: 2023–2024"
)

# Design tokens (Alexandria Mobility palette)
NAVY = "#102A43"
BLUE = "#176B87"
TEAL = "#22A6A1"
AMBER = "#F4B942"
BAND_COLORS = {
    "Highly Redundant": AMBER,
    "Moderately Redundant": BLUE,
    "Partially Shared": TEAL,
    "Mostly Unique": "#9FB3C8",
}

try:
    overview = read_sql(OVERVIEW_QUERY).iloc[0]
    stops_all = read_sql(ALL_STOPS_CONNECTIVITY_QUERY)
    shapes = read_sql(ROUTE_SHAPES_BY_REDUNDANCY_QUERY)
    grid = read_sql(COVERAGE_GRID_QUERY)
    coverage = read_sql(COVERAGE_SUMMARY_QUERY).iloc[0]
    bands = read_sql(REDUNDANCY_BAND_COUNTS_QUERY)
    hubs = read_sql(NETWORK_HUBS_QUERY)
    pairs = read_sql(ROUTE_OVERLAP_PAIRS_QUERY)
    terminals = read_sql(TERMINALS_QUERY)

    if stops_all.empty or shapes.empty:
        st.warning("Insufficient data to build the insights view.")
        st.stop()

    band_map = dict(zip(bands["redundancy_band"], bands["routes"]))
    highly = int(band_map.get("Highly Redundant", 0))
    multi_route_stops = int((stops_all["route_count"] > 1).sum())

    # -----------------------------------------
    # 1. Headline KPIs
    # -----------------------------------------

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Routes", int(overview["total_routes"]))
    col2.metric("Stops", int(overview["total_stops"]))
    col3.metric("Trips", int(overview["total_trips"]))
    col4.metric("Terminals", int(overview["total_terminals"]))
    col5.metric(
        "Highly redundant routes",
        f"{highly} / {len(bands) and int(bands['routes'].sum())}",
        help="Routes with ≥80% of stops shared with other routes",
    )

    # -----------------------------------------
    # 2. Alexandria Insight Map
    # -----------------------------------------

    st.subheader("Alexandria Insight Map")
    st.caption(
        "Toggle layers: stop connectivity, routes colored by "
        "redundancy band, 1 km² coverage grid, terminals"
    )

    transport_map = folium.Map(
        location=[31.1995, 29.9291],
        zoom_start=11,
        tiles="OpenStreetMap",
    )

    # --- Layer: stop connectivity ---
    connectivity_layer = folium.FeatureGroup(
        name="Stop connectivity (all 441 stops)",
        show=True,
    )
    max_routes = int(stops_all["route_count"].max())
    for _, stop in stops_all.iterrows():
        rc = int(stop["route_count"])
        if rc >= max_routes * 0.5:
            color = NAVY
        elif rc >= max_routes * 0.25:
            color = BLUE
        elif rc > 1:
            color = TEAL
        else:
            color = "#C7D3DF"
        folium.CircleMarker(
            location=[stop["latitude"], stop["longitude"]],
            radius=3 + (rc**0.5) * 1.6,
            color=color,
            weight=1,
            fill=True,
            fill_opacity=0.75,
            tooltip=(
                f"{stop['stop_name']} — {rc} routes, "
                f"{int(stop['trip_count'])} trips"
            ),
        ).add_to(connectivity_layer)
    connectivity_layer.add_to(transport_map)

    # --- Layer: routes by redundancy band ---
    redundancy_layer = folium.FeatureGroup(
        name="Routes by redundancy band",
        show=True,
    )
    for _, shape in shapes.iterrows():
        if pd.isna(shape["geometry"]):
            continue
        band = shape["redundancy_band"]
        folium.GeoJson(
            json.loads(shape["geometry"]),
            tooltip=(
                f"{shape['route_short_name']} — {band} "
                f"({shape['pct_shared_stops']:.0f}% stops shared)"
            ),
            style_function=lambda feature, c=BAND_COLORS.get(band, "#999"): {
                "color": c,
                "weight": 3,
                "opacity": 0.7,
            },
        ).add_to(redundancy_layer)
    redundancy_layer.add_to(transport_map)

    # --- Layer: coverage grid ---
    coverage_layer = folium.FeatureGroup(
        name="Stop density grid (1 km² cells)",
        show=False,
    )
    max_cell = int(grid["stop_count"].max()) if not grid.empty else 1
    for _, cell in grid.iterrows():
        intensity = cell["stop_count"] / max_cell
        color = f"#{int(244 - 200 * intensity):02x}{int(185 - 140 * intensity):02x}{int(66 + 100 * intensity):02x}"
        folium.GeoJson(
            json.loads(cell["geometry"]),
            tooltip=f"{int(cell['stop_count'])} stops in this 1 km² cell",
            style_function=lambda feature, c=color: {
                "color": c,
                "weight": 1,
                "fillColor": c,
                "fillOpacity": 0.45,
            },
        ).add_to(coverage_layer)
    coverage_layer.add_to(transport_map)

    # --- Layer: terminals ---
    terminals_layer = folium.FeatureGroup(
        name=t("Bus terminals"),
        show=False,
    )
    for _, terminal in terminals.iterrows():
        if pd.isna(terminal["geometry"]):
            continue
        folium.GeoJson(
            {
                "type": "Feature",
                "geometry": json.loads(terminal["geometry"]),
                "properties": {"name": terminal["name"]},
            },
            style_function=lambda feature: {
                "color": "#2E7D32",
                "weight": 2,
                "fillColor": "#66BB6A",
                "fillOpacity": 0.2,
            },
            tooltip=terminal["name"],
        ).add_to(terminals_layer)
    terminals_layer.add_to(transport_map)

    folium.LayerControl(collapsed=False).add_to(transport_map)

    st_folium(
        transport_map,
        width=None,
        height=620,
        returned_objects=[],
    )

    st.caption(
        "**Reading the map:** large navy/blue dots = stops served by "
        "many routes (hubs). Amber lines = highly redundant routes "
        "(≥80% shared stops), blue = moderate, teal = partial. "
        "Toggle the grid layer for 1 km² stop-density cells."
    )

    st.divider()

    # -----------------------------------------
    # 3. Findings charts
    # -----------------------------------------

    left, right = st.columns(2)

    with left:
        st.subheader("Redundancy Distribution")
        band_df = (
            bands.set_index("redundancy_band")
            .reindex(list(BAND_COLORS.keys()))
            .fillna(0)
            .reset_index()
        )
        fig = px.bar(
            band_df,
            x="redundancy_band",
            y="routes",
            color="redundancy_band",
            color_discrete_map=BAND_COLORS,
            labels={"routes": "Routes", "redundancy_band": ""},
            text="routes",
        )
        fig.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig, width="stretch")

    with right:
        st.subheader("Top Connected Stops (Hubs)")
        hub_df = hubs.head(10).rename(
            columns={"stop_name": "Stop", "route_count": "Routes"}
        )
        fig2 = px.bar(
            hub_df,
            x="Routes",
            y="Stop",
            orientation="h",
            color_discrete_sequence=[BLUE],
        )
        fig2.update_layout(yaxis={"categoryorder": "total ascending"}, height=300)
        st.plotly_chart(fig2, width="stretch")

    st.divider()

    # -----------------------------------------
    # 4. All findings — consolidated
    # -----------------------------------------

    st.subheader("All Findings")

    findings_en = [
        (
            "1. Network scale",
            f"{int(overview['total_routes'])} routes, "
            f"{int(overview['total_stops'])} stops, "
            f"{int(overview['total_trips'])} trips, "
            f"{int(overview['total_terminals'])} terminals — "
            "a mid-size formal+informal network.",
        ),
        (
            "2. Extreme corridor duplication",
            f"{highly} of {int(bands['routes'].sum())} routes "
            f"({highly / int(bands['routes'].sum()) * 100:.0f}%) share "
            f"≥80% of their stops with other routes; 59 routes share "
            "100%. Top pair: Microbus ↔ Minibus 25 (82 shared stops). "
            "Formal buses and informal microbus/minibus serve the "
            "same corridors.",
        ),
        (
            "3. Connectivity is concentrated",
            f"{multi_route_stops} of {len(stops_all)} stops "
            f"({multi_route_stops / len(stops_all) * 100:.0f}%) are "
            f"served by more than one route; the busiest stop is "
            f"served by {int(stops_all['route_count'].max())} routes. "
            "Navy dots on the map mark the hubs.",
        ),
        (
            "4. Coverage is spatially uneven",
            f"The 1 km² grid has {int(coverage['occupied_cells'])} "
            f"occupied cells, averaging {coverage['avg_stops_per_cell']} "
            f"stops/cell, peaking at {int(coverage['max_stops_per_cell'])} "
            f"— density is concentrated, not uniform.",
        ),
        (
            "5. Observed frequency is a small dated sample",
            "121 field observations from 5–15 Dec 2022 with "
            "probabilistic route matching (86 unique / 16 multiple / "
            "19 unmatched). Useful for spot checks, not trends.",
        ),
        (
            "6. Data quality is good but incomplete",
            "441 GTFS stops vs 440 GeoJSON stops; 431 mapped "
            "(419 exact, 12 approximate), 10 unmapped pending review.",
        ),
    ]

    findings_ar = [
        ("١. حجم الشبكة", f"{int(overview['total_routes'])} خطاً، و{int(overview['total_stops'])} موقفاً، و{int(overview['total_trips'])} رحلة، و{int(overview['total_terminals'])} محطة نهائية — شبكة متوسطة الحجم تجمع بين النقل الرسمي وغير الرسمي."),
        ("٢. تداخل كبير في المحاور", f"{highly} من أصل {int(bands['routes'].sum())} خطاً ({highly / int(bands['routes'].sum()) * 100:.0f}٪) تشترك في ٨٠٪ أو أكثر من مواقفها مع خطوط أخرى؛ و٥٩ خطاً تشترك في جميع مواقفها. أكثر زوج متداخل هو Microbus ↔ Minibus 25 بعدد ٨٢ موقفاً مشتركاً."),
        ("٣. تركز الاتصال في مواقف محددة", f"{multi_route_stops} من أصل {len(stops_all)} موقفاً ({multi_route_stops / len(stops_all) * 100:.0f}٪) تخدمها أكثر من خط؛ وأكثر موقف ازدحاماً تخدمه {int(stops_all['route_count'].max())} خطوط. النقاط الكحلية على الخريطة تمثل المحاور."),
        ("٤. التغطية المكانية غير متساوية", f"تحتوي شبكة الكيلومتر المربع على {int(coverage['occupied_cells'])} خلية مشغولة، بمتوسط {coverage['avg_stops_per_cell']} موقفاً لكل خلية، وبحد أقصى {int(coverage['max_stops_per_cell'])} مواقف في خلية واحدة — الكثافة مركزة وليست موزعة بالتساوي."),
        ("٥. بيانات التردد عينة صغيرة ومؤرخة", "تم تسجيل ١٢١ ملاحظة ميدانية خلال ٥–١٥ ديسمبر ٢٠٢٢ مع مطابقة احتمالية للخطوط (٨٦ فريدة / ١٦ متعددة / ١٩ غير مطابقة). تصلح للفحص الموضعي، وليس لتحليل الاتجاهات الزمنية."),
        ("٦. جودة البيانات جيدة لكنها غير مكتملة", "يوجد ٤٤١ موقفاً في GTFS مقابل ٤٤٠ في GeoJSON؛ تم ربط ٤٣١ موقفاً (٤١٩ ربطاً دقيقاً و١٢ تقريبياً)، بينما لا يزال ١٠ مواقف بحاجة إلى مراجعة."),
    ]

    findings = findings_ar if st.session_state.get("language") == "Arabic" else findings_en

    for title, body in findings:
        st.markdown(f"**{title}** — {body}")

    if st.session_state.get("language") == "Arabic":
        st.info("**القيود:** لقطة تاريخية للبيانات (٢٠٢٣–٢٠٢٤)، ولا تتضمن بيانات للركاب أو السكان. تم قياس التكرار على مستوى الموقف فقط، مع تجاهل الاتجاه والجدول والتعرفة. التفاصيل الكاملة في `docs/FINDINGS.md`.")
    else:
        st.info("**Limitations:** historical snapshot (2023–2024), no ridership or population data, redundancy measured at stop level (ignores direction/schedule/fares). Full detail in `docs/FINDINGS.md`.")

except Exception as exc:
    st.error(f"Failed to load insights: {exc}")
