import sqlite3
from pathlib import Path

DB_PATH = Path("synthetic_users.db")


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Opens a SQLite connection with foreign keys enabled."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    """Creates normalized users and user_feedback tables safely."""
    with get_connection(db_path) as conn:
        cursor = conn.cursor()

        # 1. Master Synthetic Users Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                system_code TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                age INTEGER,
                occupation TEXT,
                budget TEXT,
                interests TEXT,
                behavior TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # 2. Relational Interview & Feedback Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS user_feedback (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                rating INTEGER CHECK(rating BETWEEN 1 AND 5),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            );
            """
        )
        conn.commit()


def insert_user(
    system_code: str,
    full_name: str,
    age: int,
    occupation: str,
    budget: str,
    interests: str,
    behavior: str,
    db_path: Path = DB_PATH,
) -> int:
    """Inserts or fetches an existing synthetic user and returns user_id."""
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT OR IGNORE INTO users (system_code, full_name, age, occupation, budget, interests, behavior)
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            (system_code, full_name, age, occupation, budget, interests, behavior),
        )
        cursor.execute("SELECT user_id FROM users WHERE system_code = ?;", (system_code,))
        row = cursor.fetchone()
        return int(row["user_id"])


def insert_feedback(
    user_id: int,
    question: str,
    answer: str,
    rating: int | None = None,
    db_path: Path = DB_PATH,
) -> int:
    """Logs an interview turn or feature rating linked to user_id."""
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO user_feedback (user_id, question, answer, rating)
            VALUES (?, ?, ?, ?);
            """,
            (user_id, question, answer, rating),
        )
        return int(cursor.lastrowid)

if __name__ == "__main__":
    init_db()
    print("DATABASE AND TABLES CREATED SUCCESSFULLY!")