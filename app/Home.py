
import streamlit as st

from utils.database import test_connection, read_sql
from utils.queries import OVERVIEW_QUERY
from utils.i18n import setup_language, install_translations

st.set_page_config(
    page_title="Alexandria Transport Analytics",
    page_icon="🚌",
    layout="wide",
)

install_translations()
setup_language()

st.title("🚌 Alexandria Public Transport Analytics")

st.caption(
    "Historical transportation network analysis | 2023–2024"
)

try:
    connection_info = test_connection()

    st.success(
        f"Connected to database: {connection_info[0]}"
    )

    data = read_sql(OVERVIEW_QUERY)
    metrics = data.iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Routes", int(metrics["total_routes"]))
    col2.metric("Stops", int(metrics["total_stops"]))
    col3.metric("Trips", int(metrics["total_trips"]))
    col4.metric("Terminals", int(metrics["total_terminals"]))

    st.subheader("Project Overview")

    st.write(
        """
        This platform explores Alexandria's historical public
        transportation network using GTFS, PostGIS, spatial
        analytics, and network analysis.
        """
    )

except Exception as error:
    st.error(f"Database connection failed: {error}")
