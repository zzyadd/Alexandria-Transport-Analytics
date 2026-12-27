import pandas as pd
import streamlit as st
from utils.i18n import setup_language, install_translations

from utils.database import read_sql
from utils.queries import (
    REDUNDANCY_BAND_COUNTS_QUERY,
    ROUTE_OVERLAP_PAIRS_QUERY,
    ROUTE_REDUNDANCY_QUERY,
)

st.set_page_config(
    page_title="Service Redundancy",
    page_icon="🔁",
    layout="wide",
)

install_translations()
setup_language()

st.title("🔁 Service Redundancy Analysis")
st.caption(
    "Corridor overlap between routes — where multiple routes serve the "
    "same stops | Historical GTFS data: 2023–2024"
)

try:
    redundancy = read_sql(ROUTE_REDUNDANCY_QUERY)

    if redundancy.empty:
        st.warning("No redundancy data available.")
        st.stop()

    # -----------------------------------------
    # 1. KPI row
    # -----------------------------------------

    band_counts = read_sql(REDUNDANCY_BAND_COUNTS_QUERY)
    band_map = dict(
        zip(band_counts["redundancy_band"], band_counts["routes"])
    )

    top_pair = read_sql(ROUTE_OVERLAP_PAIRS_QUERY).iloc[0]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Routes analyzed", len(redundancy))
    col2.metric(
        "Highly redundant (≥80% shared stops)",
        int(band_map.get("Highly Redundant", 0)),
    )
    col3.metric(
        "Routes with 100% shared stops",
        int((redundancy["pct_shared_stops"] >= 100).sum()),
    )
    col4.metric(
        "Top overlapping pair",
        f"{top_pair['r1_name']} ↔ {top_pair['r2_name']}",
        help=f"{int(top_pair['shared_stops'])} shared stops",
    )

    st.info(
        "**How to read this:** a route is *redundant* when most of its "
        "stops are also served by other routes. High overlap means "
        "corridor duplication — common where formal and informal "
        "(microbus/minibus) services coexist. It does **not** prove "
        "wasted service: schedules, directions, and fares may differ."
    )

    st.divider()

    # -----------------------------------------
    # 2. Redundancy bands
    # -----------------------------------------

    st.subheader("Redundancy Distribution")

    band_order = [
        "Highly Redundant",
        "Moderately Redundant",
        "Partially Shared",
        "Mostly Unique",
    ]
    band_df = (
        band_counts.set_index("redundancy_band")
        .reindex(band_order)
        .fillna(0)
        .reset_index()
    )
    st.bar_chart(band_df.set_index("redundancy_band"))

    # -----------------------------------------
    # 3. Most redundant routes
    # -----------------------------------------

    st.subheader("Most Redundant Routes")
    st.caption("Routes whose stops are almost entirely served by others")

    top_routes = redundancy.head(15)[
        [
            "route_short_name",
            "agency_name",
            "total_stops",
            "shared_stops",
            "pct_shared_stops",
            "redundancy_band",
        ]
    ].rename(
        columns={
            "route_short_name": "Route",
            "agency_name": "Agency",
            "total_stops": "Stops",
            "shared_stops": "Shared Stops",
            "pct_shared_stops": "% Shared",
            "redundancy_band": "Band",
        }
    )
    st.dataframe(top_routes, use_container_width=True, hide_index=True)

    # -----------------------------------------
    # 4. Top overlapping route pairs
    # -----------------------------------------

    st.subheader("Top Overlapping Route Pairs")
    st.caption(
        "Route pairs ranked by number of shared stops — "
        "containment = shared ÷ smaller route's stops"
    )

    pairs = read_sql(ROUTE_OVERLAP_PAIRS_QUERY)
    pairs_display = pairs[
        [
            "r1_name",
            "r2_name",
            "r1_agency",
            "r2_agency",
            "shared_stops",
            "r1_stops",
            "r2_stops",
            "containment",
            "jaccard",
        ]
    ].rename(
        columns={
            "r1_name": "Route A",
            "r2_name": "Route B",
            "r1_agency": "Agency A",
            "r2_agency": "Agency B",
            "shared_stops": "Shared Stops",
            "r1_stops": "A Stops",
            "r2_stops": "B Stops",
            "containment": "Containment",
            "jaccard": "Jaccard",
        }
    )
    st.dataframe(pairs_display, use_container_width=True, hide_index=True)

    # -----------------------------------------
    # 5. Full redundancy table
    # -----------------------------------------

    with st.expander("Full redundancy table (all routes)"):
        full = redundancy[
            [
                "route_short_name",
                "agency_name",
                "total_stops",
                "shared_stops",
                "pct_shared_stops",
                "redundancy_band",
            ]
        ].rename(
            columns={
                "route_short_name": "Route",
                "agency_name": "Agency",
                "total_stops": "Stops",
                "shared_stops": "Shared Stops",
                "pct_shared_stops": "% Shared",
                "redundancy_band": "Band",
            }
        )
        st.dataframe(full, use_container_width=True, hide_index=True)

except Exception as exc:
    st.error(f"Failed to load redundancy analysis: {exc}")
