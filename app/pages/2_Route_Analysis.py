
import streamlit as st

from utils.database import read_sql
from utils.queries import (
    ROUTE_LIST_QUERY,
    ROUTE_DIRECTION_SUMMARY_QUERY,
    ROUTE_DIRECTION_STOPS_QUERY,
    ROUTE_DIRECTION_SHAPES_QUERY,
)
from utils.i18n import setup_language, install_translations

st.set_page_config(
    page_title="Route Analysis",
    page_icon="📊",
    layout="wide",
)

install_translations()
setup_language()

st.title("📊 Route Analysis")
st.caption(
    "Analyze route directions, stop sequences, and route geometry "
    "| Historical data: 2023–2024"
)

try:
    # -----------------------------------------
    # 1. Load available routes
    # -----------------------------------------

    routes = read_sql(ROUTE_LIST_QUERY)

    if routes.empty:
        st.warning("No routes found.")
        st.stop()

    selected_route_id = st.selectbox(
        "Select a route",
        options=routes["route_id"].tolist(),
        format_func=lambda rid: (
            f"{routes.loc[routes['route_id'] == rid, 'route_short_name'].iloc[0]} "
            f"— "
            f"{routes.loc[routes['route_id'] == rid, 'route_long_name'].iloc[0]}"
        ),
    )

    selected_route = routes[
        routes["route_id"] == selected_route_id
    ].iloc[0]

    st.subheader(
        f"{selected_route['route_short_name']} — "
        f"{selected_route['route_long_name']}"
    )

    # -----------------------------------------
    # 2. Load direction summaries
    # -----------------------------------------

    summary = read_sql(
        ROUTE_DIRECTION_SUMMARY_QUERY,
        {"route_id": selected_route_id},
    )

    if summary.empty:
        st.warning("No analysis data available for this route.")
        st.stop()

    # -----------------------------------------
    # 3. Overall route metrics
    # -----------------------------------------

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Available directions",
        len(summary),
    )

    col2.metric(
        "Total unique stops",
        int(
            read_sql(
                """
                SELECT COUNT(DISTINCT stop_id) AS total
                FROM analytics.v_route_stops
                WHERE route_id = :route_id
                """,
                {"route_id": selected_route_id},
            ).iloc[0]["total"]
        ),
    )

    col3.metric(
        "Shape geometries",
        int(summary["shape_geometries"].sum()),
    )

    st.divider()

    # -----------------------------------------
    # 4. Compare directions
    # -----------------------------------------

    st.subheader("Direction Comparison")

    comparison_columns = [
        "direction_id",
        "first_stop",
        "last_stop",
        "stops_count",
        "shape_geometries",
        "avg_shape_length_km",
    ]

    comparison = summary[comparison_columns].rename(
        columns={
            "direction_id": "Direction",
            "first_stop": "Starting Stop",
            "last_stop": "Ending Stop",
            "stops_count": "Stops",
            "shape_geometries": "Shape Geometries",
            "avg_shape_length_km": "Average Shape Length (km)",
        }
    )

    st.dataframe(
        comparison,
        width="stretch",
        hide_index=True,
    )

    # -----------------------------------------
    # 5. Direction selection
    # -----------------------------------------

    st.divider()
    st.subheader("Direction Details")

    direction_ids = summary["direction_id"].tolist()

    selected_direction = st.selectbox(
        "Select direction to inspect",
        options=direction_ids,
        format_func=lambda value: f"Direction {value}",
    )

    direction_data = summary[
        summary["direction_id"] == selected_direction
    ].iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Stops in direction",
        int(direction_data["stops_count"]),
    )

    col2.metric(
        "Average shape length",
        (
            f"{direction_data['avg_shape_length_km']:.2f} km"
            if direction_data["avg_shape_length_km"] is not None
            else "N/A"
        ),
    )

    col3.metric(
        "Shape geometries",
        int(direction_data["shape_geometries"]),
    )

    st.write("**Starting point:**", direction_data["first_stop"])
    st.write("**Ending point:**", direction_data["last_stop"])

    # -----------------------------------------
    # 6. Ordered stops
    # -----------------------------------------

    st.subheader("Stops Sequence")

    params = {
        "route_id": selected_route_id,
        "direction_id": selected_direction,
    }

    stops = read_sql(
        ROUTE_DIRECTION_STOPS_QUERY,
        params,
    )

    if stops.empty:
        st.info("No stops found for this direction.")
    else:
        st.dataframe(
            stops[
                ["stop_sequence", "stop_id", "stop_name"]
            ].rename(
                columns={
                    "stop_sequence": "Sequence",
                    "stop_id": "Stop ID",
                    "stop_name": "Stop Name",
                }
            ),
            width="stretch",
            hide_index=True,
        )

    # -----------------------------------------
    # 7. Shape geometry details
    # -----------------------------------------

    with st.expander("View Shape Geometry Details"):

        shapes = read_sql(
            ROUTE_DIRECTION_SHAPES_QUERY,
            params,
        )

        st.dataframe(
            shapes.rename(
                columns={
                    "shape_id": "Shape ID",
                    "trip_count": "Trips",
                    "length_km": "Length (km)",
                }
            ),
            width="stretch",
            hide_index=True,
        )

    # -----------------------------------------
    # 8. Interpretation
    # -----------------------------------------

    st.divider()
    st.subheader("Analysis Notes")

    if st.session_state.get("language") == "Arabic":
        st.info("""
        - معرّفات الاتجاهات مأخوذة من بيانات GTFS.
        - يتم تحديد موقعي البداية والنهاية من ترتيب المواقف.
        - متوسط طول المسار يمثل متوسط أطوال الأشكال الهندسية المتاحة، وليس بالضرورة المسافة التشغيلية التي تقطعها كل مركبة.
        - أعداد المواقف محسوبة من معرّفات المواقف الفريدة.
        - تمثل هذه البيانات خدمة تاريخية من ٢٠٢٣–٢٠٢٤ وليست معلومات تشغيلية مباشرة.
        """)
    else:
        st.info("""
        - Direction IDs are identifiers from the GTFS dataset.
        - Starting and ending stops are derived from stop_sequence.
        - Average shape length represents the average length of the available geometries, not necessarily the operational distance travelled by every vehicle.
        - Stop counts are based on distinct stop IDs.
        - This dataset represents historical service information from 2023–2024, not live transportation operations.
        """)

except Exception as error:
    st.error(f"Unable to load route analysis: {error}")
