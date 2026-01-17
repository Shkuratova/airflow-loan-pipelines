from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd
import logging
from airflow.models import Variable
from datetime import datetime
from pathlib import Path


def get_path(filename):
    timestamp = datetime.now().strftime("%Y-%m-%d")
    return Path(__file__).parents[2] / 'data' / f'{filename}_{timestamp}'


def pandas_to_sql(df: pd.DataFrame, tablename: str):
    engine = create_engine(Variable.get("DB_URL"))
    try:
        df.to_sql(tablename, engine, if_exists="append", index=False)
    except SQLAlchemyError as e:
        logging.error(f"Can't add rows to table, {e}")
        raise


def get_data_from_db(query: str) -> pd.DataFrame:
    stmt = text(query)
    engine = create_engine(Variable.get("DB_URL"))
    with engine.connect() as conn:
        res = conn.execute(stmt)
    return pd.DataFrame(res.all())


def insert_row_db(stmt):
    engine = create_engine(Variable.get("DB_URL"))
    with engine.connect() as conn:
        try:
            conn.execute(stmt)
            conn.commit()
        except SQLAlchemyError as e:
            logging.error('Can''t insert row to table')
            raise

def get_one_or_none(query):
    stmt = text(query)
    engine = create_engine(Variable.get("DB_URL"))
    with engine.connect() as conn:
        try:
            res = conn.execute(stmt).scalar_one_or_none()
            return res 
        except SQLAlchemyError as e:
            logging.error(e)
            raise
