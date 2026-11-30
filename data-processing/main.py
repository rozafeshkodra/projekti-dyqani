import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

project_folder = Path(__file__).resolve().parent.parent
env_path=project_folder / "backend" / ".env"

load_dotenv(env_path)

database_url=os.getenv("DATABASE_URL")

if not database_url:
    raise ValueError("DATABASE_URL was not found!")

url=make_url(database_url)

url = url.set(
    drivername="postgresql+psycopg2",
    query={
        key: value for key, value in url.query.items() if key != "schema"
    }
)
print("Database driver:", url.drivername)
engine=create_engine(url)

try:
    with engine.connect() as connection:
        result=connection.execute(
            text("SELECT current_database()")
        )

        database_name=result.scalar()

        print("Database connection successful!")
        print("Connected database:", database_name)

except Exception as error:
    print("Database connection failed!")
    print(error)

finally:
    engine.dispose()