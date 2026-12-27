
import os
from typing import Any
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


@st.cache_resource
def get_engine():

    password = os.getenv("DB_PASSWORD")

    if not password:
        raise RuntimeError(
            "DB_PASSWORD environment variable is not set."
        )

    host = os.environ.get("DB_HOST", "172.24.224.1")
    port = int(os.environ.get("DB_PORT", "5432"))
    database = os.environ.get("DB_NAME", "alexandria_transport")

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.environ.get("DB_USER", "postgres"),
        password=password,
        host=host,
        port=port,
        database=database,
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True,
        pool_recycle=1800,
        pool_timeout=10,
        connect_args={
            "connect_timeout": int(os.environ.get("DB_CONNECT_TIMEOUT", "8")),
            "application_name": "alexandria_transport_streamlit",
        },
    )


def test_connection():

    engine = get_engine()

    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), version();")
        )

        return result.fetchone()


def read_sql(query: str, params: dict[str, Any] | None = None):

    engine = get_engine()

    return pd.read_sql(
        text(query),
        engine,
        params=params or {},
    )
