
import streamlit as st
from utils.i18n import setup_language, install_translations
import plotly.express as px

from utils.database import read_sql
from utils.queries import (
    DATASET_COUNTS_QUERY,
    REFERENTIAL_INTEGRITY_QUERY,
    DUPLICATE_CHECKS_QUERY,
    SPATIAL_QUALITY_QUERY,
    STOP_MAPPING_SUMMARY_QUERY,
    STOP_MAPPING_METHOD_QUERY,
    STOP_MAPPING_REUSED_GEO_QUERY,
    STOP_MAPPING_UNMAPPED_QUERY,
)

st.set_page_config(
    page_title="Data Quality",
    page_icon="🛡️",
    layout="wide",
)

install_translations()
setup_language()

st.title("🛡️ Data Quality & Validation")
st.caption("Database integrity and validation | Historical dataset 2023–2024")


@st.cache_data(ttl=600)
def load_quality_data():
    datasets = read_sql(DATASET_COUNTS_QUERY)
    integrity = read_sql(REFERENTIAL_INTEGRITY_QUERY)
    duplicates = read_sql(DUPLICATE_CHECKS_QUERY)
    spatial = read_sql(SPATIAL_QUALITY_QUERY)

    return datasets, integrity, duplicates, spatial


@st.cache_data(ttl=600)
def load_mapping_data():
    summary = read_sql(STOP_MAPPING_SUMMARY_QUERY)
    methods = read_sql(STOP_MAPPING_METHOD_QUERY)
    reused = read_sql(STOP_MAPPING_REUSED_GEO_QUERY)
    unmapped = read_sql(STOP_MAPPING_UNMAPPED_QUERY)

    return summary, methods, reused, unmapped


try:
    datasets, integrity, duplicates, spatial = load_quality_data()
    mapping_summary, mapping_methods, reused_geo, unmapped_stops = (
        load_mapping_data()
    )

except Exception as error:
    st.error(f"Unable to load quality checks: {error}")
    st.stop()


# --------------------------------------------------
# 1. Overall KPIs
# --------------------------------------------------

total_records = int(datasets["record_count"].sum())
total_unmatched = int(integrity["unmatched_records"].sum())
total_duplicates = int(duplicates["duplicate_groups"].sum())
total_invalid = int(spatial["invalid_geometries"].sum())
total_empty = int(spatial["empty_geometries"].sum())
total_wrong_srid = int(spatial["wrong_srid"].sum())
total_null = int(spatial["null_geometries"].sum())

st.subheader("Quality Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", f"{total_records:,}")
col2.metric("Unmatched References", f"{total_unmatched:,}")
col3.metric("Duplicate Groups", f"{total_duplicates:,}")
col4.metric("Invalid Geometries", f"{total_invalid:,}")


# --------------------------------------------------
# 2. Dataset statistics
# --------------------------------------------------

st.divider()
st.subheader("Dataset Statistics")

fig = px.bar(
    datasets.sort_values("record_count"),
    x="record_count",
    y="dataset",
    orientation="h",
    text="record_count",
    title="Records per Dataset",
)

fig.update_layout(
    xaxis_title="Number of Records",
    yaxis_title="",
)

st.plotly_chart(fig, width="stretch")

st.dataframe(
    datasets.rename(
        columns={
            "dataset": "Dataset",
            "record_count": "Records",
        }
    ),
    width="stretch",
    hide_index=True,
)


# --------------------------------------------------
# 3. Referential integrity
# --------------------------------------------------

st.divider()
st.subheader("Referential Integrity")

st.write(
    "Checks whether records reference existing records "
    "in their related GTFS tables."
)

for _, row in integrity.iterrows():
    if row["unmatched_records"] == 0:
        st.success(f'{row["check_name"]}: No unmatched records')
    else:
        st.warning(
            f'{row["check_name"]}: '
            f'{int(row["unmatched_records"])} unmatched records'
        )

st.dataframe(
    integrity.rename(
        columns={
            "check_name": "Integrity Check",
            "unmatched_records": "Unmatched Records",
        }
    ),
    width="stretch",
    hide_index=True,
)


# --------------------------------------------------
# 4. Duplicate detection
# --------------------------------------------------

st.divider()
st.subheader("Duplicate Detection")

for _, row in duplicates.iterrows():
    count = int(row["duplicate_groups"])

    if count == 0:
        st.success(f'{row["check_name"]}: No duplicate groups')
    else:
        st.warning(f'{row["check_name"]}: {count} duplicate groups')

st.dataframe(
    duplicates.rename(
        columns={
            "check_name": "Duplicate Check",
            "duplicate_groups": "Duplicate Groups",
        }
    ),
    width="stretch",
    hide_index=True,
)


# --------------------------------------------------
# 5. Spatial validation
# --------------------------------------------------

st.divider()
st.subheader("Spatial Data Validation")

spatial_display = spatial.rename(
    columns={
        "dataset": "Dataset",
        "total_geometries": "Total Geometries",
        "null_geometries": "Null Geometries",
        "invalid_geometries": "Invalid Geometries",
        "empty_geometries": "Empty Geometries",
        "wrong_srid": "Wrong SRID",
    }
)

st.dataframe(
    spatial_display,
    width="stretch",
    hide_index=True,
)

col1, col2, col3 = st.columns(3)

col1.metric("Null Geometries", total_null)
col2.metric("Empty Geometries", total_empty)
col3.metric("Wrong SRID", total_wrong_srid)


# --------------------------------------------------
# 6. Stop Mapping Audit
# --------------------------------------------------

st.divider()
st.header("🧭 Stop Mapping Audit")

st.write(
    "This section evaluates how GTFS stops are linked "
    "to geographic stops from the GeoJSON dataset."
)

mapping = mapping_summary.iloc[0]

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Mapping Coverage",
    f"{mapping['mapping_coverage_pct']}%",
)

col2.metric(
    "Mapped GTFS Stops",
    f"{int(mapping['mapped_stops']):,}",
)

col3.metric(
    "Unmapped GTFS Stops",
    f"{int(mapping['unmapped_stops']):,}",
)

col4.metric(
    "Pending Review",
    f"{int(mapping['pending_review']):,}",
)

st.subheader("Mapping Distance Statistics")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Unique GeoJSON Stops",
    f"{int(mapping['unique_geo_stops']):,}",
)

col2.metric(
    "Average Mapping Distance",
    f"{mapping['avg_distance_m']} m"
    if mapping["avg_distance_m"] is not None
    else "N/A",
)

col3.metric(
    "Maximum Mapping Distance",
    f"{mapping['max_distance_m']} m"
    if mapping["max_distance_m"] is not None
    else "N/A",
)

st.subheader("Mapping Methods and Confidence")

st.dataframe(
    mapping_methods,
    width="stretch",
    hide_index=True,
)

st.subheader("GeoJSON Stops Linked to Multiple GTFS Stops")

if reused_geo.empty:
    st.success("No reused GeoJSON stop IDs found.")
else:
    st.warning(
        f"{len(reused_geo)} GeoJSON stop IDs are linked "
        "to multiple GTFS stops. These records need inspection."
    )

    st.dataframe(
        reused_geo,
        width="stretch",
        hide_index=True,
    )

st.subheader("Unmapped GTFS Stops")

if unmapped_stops.empty:
    st.success("All GTFS stops have a mapping record.")
else:
    st.warning(
        f"{len(unmapped_stops)} GTFS stops have no mapping record."
    )

    st.dataframe(
        unmapped_stops,
        width="stretch",
        hide_index=True,
    )

st.info(
    """
    **Mapping interpretation**

    - Mapping coverage means a GTFS stop has a mapping record.
    - It does not prove that the geographic match is correct.
    - Pending review records still need manual inspection.
    - Reused GeoJSON IDs may represent different directional stops.
    - Mapping distances should be reviewed before accepting a match.
    """
)


# --------------------------------------------------
# 7. Final assessment
# --------------------------------------------------

st.divider()
st.subheader("Validation Summary")

if (
    total_unmatched == 0
    and total_duplicates == 0
    and total_invalid == 0
    and total_empty == 0
    and total_wrong_srid == 0
    and total_null == 0
    and int(mapping["unmapped_stops"]) == 0
    and int(mapping["pending_review"]) == 0
):
    st.success("All implemented data quality checks passed.")
else:
    st.warning(
        "Some quality checks need further investigation. "
        "Review the sections above."
    )

st.info(
    """
    **Important notes**

    - Duplicate checks cover selected keys, not every column.
    - Referential integrity checks cover selected GTFS relationships.
    - Spatial checks validate geometry validity, emptiness, null values,
      and SRID.
    - Stop mapping coverage does not guarantee geographical accuracy.
    - Passing these checks does not prove operational correctness.
    """
)
