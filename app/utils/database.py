
import os

import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


@st.cache_resource
def get_engine():

    password = os.getenv("DB_PASSWORD")

    if not password:
        raise RuntimeError(
            "DB_PASSWORD environment variable is not set."
        )

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username="postgres",
        password=password,
        host="172.24.224.1",
        port=5432,
        database="alexandria_transport",
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True,
    )


def test_connection():

    engine = get_engine()

    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), version();")
        )

        return result.fetchone()


def read_sql(query, params=None):

    engine = get_engine()

    return __import__("pandas").read_sql(
        text(query),
        engine,
        params=params or {},
    )
