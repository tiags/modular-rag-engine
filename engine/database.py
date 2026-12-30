"""Connect to the Postgres database.
Use with python -m engine.load [library] to load a library into the database.
"""

import os

import psycopg
from dotenv import load_dotenv


def connect():
    """Open a connection, using the password in .env."""
    load_dotenv()
    return psycopg.connect(
        host=os.environ.get("DATABASE_HOST", "localhost"),
        dbname="rag",
        user="rag",
        password=os.environ["POSTGRES_PASSWORD"],
    )
