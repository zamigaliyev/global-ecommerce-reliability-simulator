import os
import time
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import OperationalError

from models import Base  # absolute import, no leading dot

DB_USER = os.getenv("DB_USER", "booking_user")
DB_PASS = os.getenv("DB_PASS", "booking_pass")
DB_HOST = os.getenv("DB_HOST", "postgres")
DB_NAME = os.getenv("DB_NAME", "booking_db")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db(retries: int = 10, delay: int = 3):
    """
    Try to connect to Postgres a few times before giving up.
    This prevents the container from crashing if DB is not ready yet.
    """
    for attempt in range(1, retries + 1):
        try:
            Base.metadata.create_all(bind=engine)
            print("DB init successful")
            return
        except OperationalError as e:
            print(f"DB not ready (attempt {attempt}/{retries}): {e}")
            if attempt == retries:
                print("Giving up on DB init, raising exception")
                raise
            time.sleep(delay)
