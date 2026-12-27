
import folium
import streamlit as st
from utils.i18n import setup_language, install_translations
import plotly.express as px

from streamlit_folium import st_folium
from utils.database import read_sql
from utils.queries import NETWORK_HUBS_QUERY

st.set_page_config(
    page_title="Network Hubs",
    page_icon="🔗",
    layout="wide",
)

install_translations()
setup_language()

st.title("🔗 Network Hubs Analysis")
st.caption(
    "Identify the most connected stops in Alexandria's "
    "historical public transport network | 2023–2024"
)

try:
    # -----------------------------------------
    # 1. Load network hubs
    # -----------------------------------------

    hubs = read_sql(NETWORK_HUBS_QUERY)

    if hubs.empty:
        st.warning("No network hub data available.")
        st.stop()

    total_hubs = read_sql("""
        SELECT COUNT(*) AS total
        FROM analytics.v_network_hubs
    """).iloc[0]["total"]

    # -----------------------------------------
    # 2. KPI Metrics
    # -----------------------------------------

    col1, col2, col3 = st.columns(3)

    col1.metric("Analyzed Stops", int(total_hubs))

    col2.metric(
        "Highest Route Connectivity",
        int(hubs["route_count"].max()),
    )

    col3.metric(
        "Average Routes (Top 30)",
        f"{hubs['route_count'].mean():.2f}",
    )

    st.divider()

    # -----------------------------------------
    # 3. Ranking Chart
    # -----------------------------------------

    st.subheader("Top 30 Most Connected Stops")

    chart_data = hubs.sort_values(
        "route_count",
        ascending=True,
    )

    fig = px.bar(
        chart_data,
        x="route_count",
        y="stop_name",
        orientation="h",
        color="route_count",
        hover_data=["stop_id", "trip_count"],
        labels={
            "route_count": "Number of Routes",
            "stop_name": "Stop",
            "trip_count": "Number of Trips",
        },
        title="Stop Connectivity Ranking",
    )

    fig.update_layout(
        height=750,
        yaxis_title=None,
        xaxis_title="Number of Routes",
        showlegend=False,
    )

    st.plotly_chart(fig, width="stretch")

    st.divider()

    # -----------------------------------------
    # 4. Interactive Map
    # -----------------------------------------

    st.subheader("Geographic Distribution of Network Hubs")

    center_lat = hubs["latitude"].mean()
    center_lon = hubs["longitude"].mean()

    network_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=11,
        tiles="OpenStreetMap",
    )

    for _, hub in hubs.iterrows():

        radius = 5 + hub["route_count"] * 0.35

        folium.CircleMarker(
            location=[
                hub["latitude"],
                hub["longitude"],
            ],
            radius=radius,
            color="#1565C0",
            fill=True,
            fill_color="#2196F3",
            fill_opacity=0.65,
            tooltip=(
                f"{hub['stop_name']} | "
                f"Routes: {hub['route_count']} | "
                f"Trips: {hub['trip_count']}"
            ),
            popup=(
                f"<b>{hub['stop_name']}</b><br>"
                f"Stop ID: {hub['stop_id']}<br>"
                f"Routes: {hub['route_count']}<br>"
                f"Trips: {hub['trip_count']}"
            ),
        ).add_to(network_map)

    st_folium(
        network_map,
        width=None,
        height=600,
        returned_objects=[],
    )

    st.divider()

    # -----------------------------------------
    # 5. Detailed Ranking Table
    # -----------------------------------------

    st.subheader("Network Hubs Ranking Table")

    display_data = hubs[
        [
            "stop_id",
            "stop_name",
            "route_count",
            "trip_count",
            "latitude",
            "longitude",
        ]
    ].copy()

    display_data.insert(
        0,
        "Rank",
        range(1, len(display_data) + 1),
    )

    st.dataframe(
        display_data.rename(
            columns={
                "stop_id": "Stop ID",
                "stop_name": "Stop Name",
                "route_count": "Routes",
                "trip_count": "Trips",
                "latitude": "Latitude",
                "longitude": "Longitude",
            }
        ),
        width="stretch",
        hide_index=True,
    )

    # -----------------------------------------
    # 6. Interpretation
    # -----------------------------------------

    st.divider()

    top_hub = hubs.iloc[0]

    st.subheader("Key Finding")

    if st.session_state.get("language") == "Arabic":
        st.info(f"""
        أكثر موقف اتصالاً ضمن أفضل ٣٠ موقفاً هو **{top_hub['stop_name']}**.

        - معرّف الموقف: {top_hub['stop_id']}
        - الخطوط المتصلة: {top_hub['route_count']}
        - الرحلات المرتبطة: {top_hub['trip_count']}

        يقيس اتصال الشبكة عدد خطوط GTFS الفريدة التي تخدم الموقف، ولا يقيس مباشرة حجم الطلب أو عمليات انتقال الركاب الفعلية.
        """)
    else:
        st.info(f"""
        The most connected stop in the displayed Top 30 is **{top_hub['stop_name']}**.

        - Stop ID: {top_hub['stop_id']}
        - Connected Routes: {top_hub['route_count']}
        - Associated Trips: {top_hub['trip_count']}

        Route connectivity measures how many distinct GTFS routes serve a stop. It does not directly measure passenger demand or actual passenger transfers.
        """)

except Exception as error:
    st.error(f"Unable to load network hub analysis: {error}")
