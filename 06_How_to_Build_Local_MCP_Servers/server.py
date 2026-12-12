import json
import os
import sqlite3
from typing import Optional

from fastapi import FastAPI, Query
from fastmcp import FastMCP
from pydantic import BaseModel

DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")
CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

app = FastAPI(
    title="Expense Tracker API",
    description="REST API for tracking expenses, exposing Swagger UI (/docs) and FastMCP tools.",
    version="0.1.0",
)


class ExpenseCreate(BaseModel):
    """Request payload for creating an expense entry."""

    date: str
    amount: float
    category: str
    subcategory: str = ""
    note: str = ""


def init_db() -> None:
    """Initialize the SQLite expenses table if it does not exist."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
            """
        )


init_db()


@app.post("/expenses", operation_id="add_expense")
def add_expense(expense: ExpenseCreate) -> dict:
    """Add a new expense entry to the database."""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (expense.date, expense.amount, expense.category, expense.subcategory, expense.note),
        )
        return {"status": "ok", "id": cur.lastrowid}


@app.get("/expenses", operation_id="list_expenses")
def list_expenses(
    start_date: str = Query(..., description="Inclusive start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="Inclusive end date (YYYY-MM-DD)"),
) -> list[dict]:
    """List expense entries within an inclusive date range."""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            """
            SELECT id, date, amount, category, subcategory, note
            FROM expenses
            WHERE date BETWEEN ? AND ?
            ORDER BY id ASC
            """,
            (start_date, end_date),
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


@app.get("/expenses/summary", operation_id="summarize_expenses")
def summarize(
    start_date: str = Query(..., description="Inclusive start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="Inclusive end date (YYYY-MM-DD)"),
    category: Optional[str] = Query(None, description="Optional category filter"),
) -> list[dict]:
    """Summarize expenses by category within an inclusive date range."""
    with sqlite3.connect(DB_PATH) as conn:
        query = """
            SELECT category, SUM(amount) AS total_amount
            FROM expenses
            WHERE date BETWEEN ? AND ?
        """
        params: list = [start_date, end_date]

        if category:
            query += " AND category = ?"
            params.append(category)

        query += " GROUP BY category ORDER BY category ASC"

        cur = conn.execute(query, params)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


@app.get("/categories", operation_id="get_categories")
def categories() -> dict:
    """Return valid expense categories and subcategories."""
    with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


mcp = FastMCP.from_fastapi(
    app=app,
    name="ExpenseTrackerMCP",
)

if __name__ == "__main__":
    mcp.run()
