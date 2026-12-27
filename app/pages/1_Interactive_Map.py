
import json

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from utils.database import read_sql
from utils.queries import (
    ROUTE_LIST_QUERY,
    ROUTE_SHAPES_QUERY,
    ROUTE_STOPS_QUERY,
    TERMINALS_QUERY,
)
from utils.i18n import setup_language, install_translations, t


st.set_page_config(
    page_title="Interactive Transport Map",
    page_icon="🗺️",
    layout="wide",
)

install_translations()
setup_language()

st.title("🗺️ Alexandria Transport Network")
st.caption("Explore historical routes, stops, and bus terminals.")


try:
    # -------------------------------------------------
    # 1. Load available routes
    # -------------------------------------------------
    routes = read_sql(ROUTE_LIST_QUERY)

    if routes.empty:
        st.warning("No routes found in the database.")
        st.stop()

    route_ids = routes["route_id"].tolist()

    selected_route_id = st.selectbox(
        "Select a route",
        options=route_ids,
        format_func=lambda rid: (
            f"{routes.loc[routes['route_id'] == rid, 'route_short_name'].iloc[0]} "
            f"— "
            f"{routes.loc[routes['route_id'] == rid, 'route_long_name'].iloc[0]}"
        ),
    )

    # -------------------------------------------------
    # 2. Load directions for selected route
    # -------------------------------------------------
    directions = read_sql(
        """
        SELECT DISTINCT direction_id
        FROM analytics.v_route_shapes
        WHERE route_id = :route_id
        ORDER BY direction_id
        """,
        {"route_id": selected_route_id},
    )

    if directions.empty:
        st.warning("No route geometry is available for this route.")
        st.stop()

    direction_ids = directions["direction_id"].tolist()

    selected_direction = st.selectbox(
        "Select direction",
        options=direction_ids,
        format_func=lambda value: f"Direction {value}",
    )

    # -------------------------------------------------
    # 3. Load selected route shapes and stops
    # -------------------------------------------------
    params = {
        "route_id": selected_route_id,
        "direction_id": selected_direction,
    }

    shapes = read_sql(ROUTE_SHAPES_QUERY, params)
    stops = read_sql(ROUTE_STOPS_QUERY, params)
    terminals = read_sql(TERMINALS_QUERY)

    if shapes.empty:
        st.warning("No shape geometry found for this selection.")
        st.stop()

    # -------------------------------------------------
    # 4. Display route metrics
    # -------------------------------------------------
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Shape geometries",
        len(shapes),
    )

    col2.metric(
        "Stops in direction",
        stops["stop_id"].nunique(),
    )

    col3.metric(
        "Average shape length",
        f"{shapes['length_km'].mean():.2f} km",
    )

    # -------------------------------------------------
    # 5. Create interactive map
    # -------------------------------------------------
    if not stops.empty:
        center_lat = stops["latitude"].mean()
        center_lon = stops["longitude"].mean()
    else:
        center_lat = 31.1995
        center_lon = 29.9291

    transport_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=11,
        tiles="OpenStreetMap",
    )

    # Draw route geometries
    route_layer = folium.FeatureGroup(
        name=t("Route geometry"),
        show=True,
    )

    for _, shape in shapes.iterrows():
        geometry = json.loads(shape["geometry"])

        folium.GeoJson(
            geometry,
            tooltip=(
                f"Route: {shape['route_short_name']} | "
                f"Shape: {shape['shape_id']}"
            ),
            style_function=lambda feature: {
                "color": "#1565C0",
                "weight": 4,
                "opacity": 0.85,
            },
        ).add_to(route_layer)

    route_layer.add_to(transport_map)

    # Draw stops in sequence order
    stops_layer = folium.FeatureGroup(
        name=t("Route stops"),
        show=True,
    )

    for _, stop in stops.iterrows():
        folium.CircleMarker(
            location=[
                stop["latitude"],
                stop["longitude"],
            ],
            radius=5,
            color="#D32F2F",
            fill=True,
            fill_opacity=0.9,
            tooltip=(
                f"{stop['stop_sequence']}. "
                f"{stop['stop_name']} "
                f"(ID: {stop['stop_id']})"
            ),
        ).add_to(stops_layer)

    stops_layer.add_to(transport_map)

    # Draw terminal polygons
    terminals_layer = folium.FeatureGroup(
        name=t("Bus terminals"),
        show=False,
    )

    for _, terminal in terminals.iterrows():
        if pd.isna(terminal["geometry"]):
            continue

        geometry = json.loads(terminal["geometry"])

        folium.GeoJson(
            {
                "type": "Feature",
                "geometry": geometry,
                "properties": {
                    "name": terminal["name"],
                },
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

    folium.LayerControl().add_to(transport_map)

    # -------------------------------------------------
    # 6. Render map
    # -------------------------------------------------
    st.subheader("Route Map")

    st_folium(
        transport_map,
        width=None,
        height=650,
        returned_objects=[],
    )

    # -------------------------------------------------
    # 7. Display ordered stops
    # -------------------------------------------------
    with st.expander("View stops in route order"):
        st.dataframe(
            stops[
                [
                    "stop_sequence",
                    "stop_id",
                    "stop_name",
                ]
            ].sort_values("stop_sequence"),
            width="stretch",
            hide_index=True,
        )

    # -------------------------------------------------
    # 8. Display shape information
    # -------------------------------------------------
    with st.expander("View route geometry details"):
        st.dataframe(
            shapes[
                [
                    "shape_id",
                    "trip_count",
                    "length_km",
                ]
            ],
            width="stretch",
            hide_index=True,
        )

except Exception as error:
    st.error(f"Unable to load the map: {error}")
