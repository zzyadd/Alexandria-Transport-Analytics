import json

import folium
from folium.plugins import MarkerCluster
import pandas as pd
import plotly.express as px
import streamlit as st
from utils.i18n import setup_language, install_translations, t
from streamlit_folium import st_folium

from utils.database import read_sql
from utils.queries import (
    COVERAGE_BUFFER_QUERY,
    COVERAGE_GRID_QUERY,
    COVERAGE_STOPS_QUERY,
    COVERAGE_SUMMARY_QUERY,
)

st.set_page_config(
    page_title="Coverage Analysis",
    page_icon="📍",
    layout="wide",
)

install_translations()
setup_language()

st.title("📍 Transportation Coverage Analysis")
st.caption(
    "Spatial distribution and estimated stop proximity "
    "| Historical GTFS dataset: 2023–2024"
)

DENSITY_ORDER = [
    "Low (1–2)",
    "Moderate (3–5)",
    "High (6–8)",
    "Very High (9+)",
]

DENSITY_COLORS = {
    "Low (1–2)": "#d73027",
    "Moderate (3–5)": "#fc8d59",
    "High (6–8)": "#fee08b",
    "Very High (9+)": "#1a9850",
}


def get_density_category(count: int) -> str:
    if count <= 2:
        return "Low (1–2)"
    if count <= 5:
        return "Moderate (3–5)"
    if count <= 8:
        return "High (6–8)"
    return "Very High (9+)"


# --------------------------------------------------
# 1. Load data
# --------------------------------------------------
@st.cache_data(ttl=600)
def load_coverage_data():
    summary = read_sql(COVERAGE_SUMMARY_QUERY)
    grid = read_sql(COVERAGE_GRID_QUERY)
    buffer = read_sql(COVERAGE_BUFFER_QUERY)
    stops = read_sql(COVERAGE_STOPS_QUERY)
    return summary, grid, buffer, stops


try:
    summary, grid, buffer, stops = load_coverage_data()
except Exception as error:
    st.error(f"Unable to load coverage data: {error}")
    st.stop()

if summary.empty or grid.empty or stops.empty:
    st.warning("Coverage data is empty.")
    st.stop()


# --------------------------------------------------
# 2. Summary metrics
# --------------------------------------------------
metrics = summary.iloc[0]

total_stops = int(metrics["total_stops"])
occupied_cells = int(metrics["occupied_cells"])
avg_stops = float(metrics["avg_stops_per_cell"])
max_stops = int(metrics["max_stops_per_cell"])
low_density = int(metrics["low_density_cells"])

has_buffer_geom = (
    not buffer.empty
    and "geometry" in buffer.columns
    and pd.notna(buffer.iloc[0]["geometry"])
)
coverage_area = (
    float(buffer.iloc[0]["coverage_area_km2"])
    if not buffer.empty and "coverage_area_km2" in buffer.columns and pd.notna(buffer.iloc[0]["coverage_area_km2"])
    else 0.0
)

st.subheader("Coverage Overview")

kpi_1, kpi_2, kpi_3, kpi_4 = st.columns(4)
kpi_1.metric("Total Stops", f"{total_stops:,}")
kpi_2.metric("Occupied 1 km Cells", f"{occupied_cells:,}")
kpi_3.metric("Average Stops / Cell", f"{avg_stops:.2f}")
kpi_4.metric("Maximum Stops / Cell", f"{max_stops:,}")

sec_1, sec_2 = st.columns(2, gap="large")
sec_1.metric("Low-Density Cells (≤ 2 stops)", f"{low_density:,}")
sec_2.metric("Combined 500 m Buffer Area", f"{coverage_area:,.2f} km²")

st.divider()


# --------------------------------------------------
# 3. Spatial density analysis
# --------------------------------------------------
st.subheader("Stop Density Distribution")

grid = grid.copy()
grid["density_category"] = grid["stop_count"].astype(int).apply(get_density_category)

density_counts = (
    grid["density_category"]
    .value_counts()
    .reindex(DENSITY_ORDER, fill_value=0)
    .rename_axis("Density Level")
    .reset_index(name="Number of Cells")
)

fig = px.bar(
    density_counts,
    x="Density Level",
    y="Number of Cells",
    color="Density Level",
    category_orders={"Density Level": DENSITY_ORDER},
    color_discrete_map=DENSITY_COLORS,
    title="Number of 1 km Cells by Stop Density",
    text="Number of Cells",
)

fig.update_layout(
    showlegend=False,
    xaxis_title="Stop Density Tier",
    yaxis_title="Number of Cells",
)
fig.update_traces(textposition="outside")

st.plotly_chart(fig, width="stretch")

st.divider()


# --------------------------------------------------
# 4. Coverage map
# --------------------------------------------------
st.subheader("Interactive Coverage Map")

st.markdown(
    """
    **Map layers:**
- **Stop Density Grid:** 1 km cells colored by stop count (`Low 1–2`, `Moderate 3–5`, `High 6–8`, `Very High 9+`).
- **500 m Proximity Coverage:** Dissolved 500 m buffers around stops (off by default to keep initial view clear).
- **Individual Stops (Clustered):** Clustered stop markers (off by default for fast map rendering).
    """
)

center_lat = float(stops["latitude"].mean())
center_lon = float(stops["longitude"].mean())

coverage_map = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=12,
    tiles="OpenStreetMap",
)

# 1 km density grid layer
grid_features = []
for row in grid.itertuples(index=False):
    stop_count = int(row.stop_count)
    category = get_density_category(stop_count)
    grid_features.append({
        "type": "Feature",
        "geometry": json.loads(row.geometry),
        "properties": {
            "stop_count": stop_count,
            "grid_x": int(row.grid_x),
            "grid_y": int(row.grid_y),
            "color": DENSITY_COLORS[category],
        },
    })

grid_geojson = {
    "type": "FeatureCollection",
    "features": grid_features,
}

grid_layer = folium.FeatureGroup(
    name=t("Stop Density Grid (1 km)"),
    show=True,
)

folium.GeoJson(
    grid_geojson,
    style_function=lambda feature: {
        "fillColor": feature["properties"]["color"],
        "color": "#555555",
        "weight": 0.75,
        "fillOpacity": 0.55,
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["stop_count", "grid_x", "grid_y"],
        aliases=["Number of Stops:", "Grid X:", "Grid Y:"],
    ),
).add_to(grid_layer)

grid_layer.add_to(coverage_map)

# 500 m buffer layer
if has_buffer_geom:
    buffer_layer = folium.FeatureGroup(
        name=t("500 m Proximity Coverage"),
        show=False,
    )
    buffer_geometry = json.loads(buffer.iloc[0]["geometry"])
    folium.GeoJson(
        buffer_geometry,
        style_function=lambda feature: {
            "fillColor": "#3186cc",
            "color": "#1769aa",
            "weight": 1,
            "fillOpacity": 0.2,
        },
        tooltip="Estimated 500 m proximity around stops",
    ).add_to(buffer_layer)
    buffer_layer.add_to(coverage_map)

# Clustered individual stops layer
stop_layer = folium.FeatureGroup(
    name=t("Individual Stops (Clustered)"),
    show=False,
)
marker_cluster = MarkerCluster().add_to(stop_layer)

for stop in stops.itertuples(index=False):
    folium.CircleMarker(
        location=[float(stop.latitude), float(stop.longitude)],
        radius=4,
        color="#202020",
        weight=1,
        fill=True,
        fill_color="#ffffff",
        fill_opacity=0.9,
        tooltip=f"{stop.stop_name} | ID: {stop.stop_id}",
    ).add_to(marker_cluster)

stop_layer.add_to(coverage_map)

folium.LayerControl(collapsed=False).add_to(coverage_map)

coverage_map.fit_bounds([
    [float(stops["latitude"].min()), float(stops["longitude"].min())],
    [float(stops["latitude"].max()), float(stops["longitude"].max())],
])

st_folium(
    coverage_map,
    width="stretch",
    height=650,
    returned_objects=[],
)

st.divider()


# --------------------------------------------------
# 5. Coverage interpretation & details
# --------------------------------------------------
st.subheader("Coverage Insights")

obs_left, obs_right = st.columns(2, gap="large")

with obs_left:
    if st.session_state.get("language") == "Arabic":
        st.markdown("**ملاحظات الكثافة**")
        st.write(f"""
- تحتوي الشبكة على **{total_stops:,} موقفاً**.
- تشغل المواقف **{occupied_cells:,} خلية شبكية** طول ضلعها كيلومتر واحد.
- متوسط الكثافة **{avg_stops:.2f} موقف لكل خلية مشغولة**.
- أعلى كثافة مرصودة هي **{max_stops:,} موقفاً في خلية واحدة**.
        """)
    else:
        st.markdown("**Density observations**")
        st.write(f"""
- The network contains **{total_stops:,} stops**.
- Stops occupy **{occupied_cells:,} one-kilometer grid cells**.
- Average density is **{avg_stops:.2f} stops per occupied cell**.
- Highest observed density is **{max_stops:,} stops in a single cell**.
        """)

with obs_right:
    if st.session_state.get("language") == "Arabic":
        st.markdown("**ملاحظات القرب المكاني**")
        st.write(f"""
- تغطي نطاقات ٥٠٠ متر حول المواقف مساحة تقارب **{coverage_area:,.2f} كم²**.
- تحتوي **{low_density:,} خلية مشغولة** على موقفين أو أقل.
        """)
    else:
        st.markdown("**Spatial proximity observations**")
        st.write(f"""
- Combined 500 m stop buffers cover approximately **{coverage_area:,.2f} km²**.
- **{low_density:,} occupied cells** contain two stops or fewer.
        """)

if st.session_state.get("language") == "Arabic":
    st.info("""
    **ملاحظات التفسير والمنهجية**

    - **نظام الإحداثيات:** الإحداثيات الأصلية EPSG:4326؛ وحسابات المسافة والمساحة باستخدام EPSG:32635 (منطقة UTM 35N).
    - تم استبعاد الخلايا التي لا تحتوي على مواقف من إحصاءات الكثافة.
    - الخلايا منخفضة الكثافة ليست بالضرورة مناطق محرومة من الخدمة.
    - تمثل نطاقات ٥٠٠ متر قرباً بخط مستقيم، وليس مسافة مشي أو زمن رحلة عبر شبكة الطرق.
    - مساحة اتحاد النطاقات ليست نسبة من إجمالي مساحة الإسكندرية أو حدودها الرسمية.
    - تعكس البيانات خدمة GTFS تاريخية من ٢٠٢٣–٢٠٢٤ وليست تشغيلًا مباشراً.
    """)
else:
    st.info("""
    **Interpretation & methodology notes**

    - **CRS:** Source coordinates in EPSG:4326; distance and area calculations in EPSG:32635 (UTM Zone 35N).
    - Grid cells with zero stops are excluded from density statistics.
    - Low-density cells are not necessarily underserved areas.
    - 500 m buffers represent straight-line proximity, not walking distance or network travel time.
    - Buffer union area is not a percentage of Alexandria's total or official boundary area.
    - Dataset reflects historical GTFS data (2023–2024), not live operations.
    """)

with st.expander("View Grid-Level Data"):
    display_grid = (
        grid[["grid_x", "grid_y", "stop_count", "density_category"]]
        .sort_values("stop_count", ascending=False)
        .rename(
            columns={
                "grid_x": "Grid X (UTM)",
                "grid_y": "Grid Y (UTM)",
                "stop_count": "Stop Count",
                "density_category": "Density Category",
            }
        )
    )

    st.dataframe(
        display_grid,
        width="stretch",
        hide_index=True,
    )
