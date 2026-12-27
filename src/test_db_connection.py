
import os
from sqlalchemy import create_engine, text

DB_USER = "postgres"
DB_PASSWORD = os.environ["DB_PASSWORD"]
DB_HOST = "172.24.224.1"
DB_PORT = "5432"
DB_NAME = "alexandria_transport"

DATABASE_URL = (
    f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(DATABASE_URL)

with engine.connect() as connection:
    result = connection.execute(
        text("""
            SELECT
                current_database(),
                current_user,
                PostGIS_Full_Version()
        """)
    )

    database, user, postgis = result.fetchone()

    print("Database:", database)
    print("User:", user)
    print("PostGIS:", postgis)

engine.dispose()
