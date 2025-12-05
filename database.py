import sqlite3
from sqlite3 import Connection
from typing import Optional, Dict, List

DB_PATH = r"D:\Agent\local_candidates.db"


def get_connection() -> Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_connection()
    try:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS candidates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    skills TEXT NOT NULL,
                    experience TEXT NOT NULL,
                    additional_info TEXT
                )
                """
            )
    finally:
        conn.close()

def get_all_candidates_as_dicts():
    """
    Return all candidates as a list of dicts.
    """
    conn = get_connection()
    try:
        cur = conn.execute("SELECT id, name, skills, experience, additional_info FROM candidates")
        rows = cur.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def delete_all_candidates():
    """
    Delete ALL rows from the candidates table.
    """
    conn = get_connection()
    try:
        with conn:
            conn.execute("DELETE FROM candidates")
    finally:
        conn.close()


def get_all_candidates() -> List[Dict]:
    conn = get_connection()
    try:
        cur = conn.execute("SELECT id, name, skills, experience, additional_info FROM candidates")
        rows = cur.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_candidate_by_id(candidate_id: int) -> Optional[Dict]:
    conn = get_connection()
    try:
        cur = conn.execute(
            "SELECT id, name, skills, experience, additional_info FROM candidates WHERE id = ?",
            (candidate_id,),
        )
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def insert_candidate(name: str, skills: str, experience: str, additional_info: Optional[str] = None) -> int:
    conn = get_connection()
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO candidates (name, skills, experience, additional_info) VALUES (?, ?, ?, ?)",
                (name, skills, experience, additional_info),
            )
            return cur.lastrowid
    finally:
        conn.close()


# initialize on import to ensure DB/table exists
initialize_database()
