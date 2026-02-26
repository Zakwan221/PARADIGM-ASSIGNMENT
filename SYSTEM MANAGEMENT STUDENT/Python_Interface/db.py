"""
MySQL connection using same database and table names as schema.
"""
import pymysql
from pymysql.cursors import DictCursor
import config

def get_connection():
    return pymysql.connect(
        host=config.DB_HOST,
        user=config.DB_USER,
        password=config.DB_PASS,
        database=config.DB_NAME,
        charset="utf8mb4",
        cursorclass=DictCursor,
    )

def fetch_all(cursor, sql, args=None):
    cursor.execute(sql, args or ())
    return cursor.fetchall()

def fetch_one(cursor, sql, args=None):
    cursor.execute(sql, args or ())
    return cursor.fetchone()
