"""Построение графиков аналитики библиотеки (pandas + seaborn)."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core.config import get_settings  # noqa: E402

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_frames(engine):
    popular = pd.read_sql(
        text(
            """
            SELECT b.title, b.author, COUNT(r.id) AS rentals_count
            FROM books b
            LEFT JOIN rentals r ON r.book_id = b.id
            GROUP BY b.id, b.title, b.author
            ORDER BY rentals_count DESC, b.title
            LIMIT 10
            """
        ),
        engine,
    )
    by_genre = pd.read_sql(
        text(
            """
            SELECT b.genre, COUNT(DISTINCT b.id) AS books_count, COUNT(r.id) AS rentals_count
            FROM books b
            LEFT JOIN rentals r ON r.book_id = b.id
            GROUP BY b.genre
            ORDER BY rentals_count DESC
            """
        ),
        engine,
    )
    by_status = pd.read_sql(
        text("SELECT status, COUNT(*) AS count FROM books GROUP BY status"),
        engine,
    )
    return popular, by_genre, by_status


def plot_popular(df: pd.DataFrame) -> None:
    plt.figure(figsize=(10, 5))
    sns.barplot(data=df, x="rentals_count", y="title", orient="h", color="#3b82f6")
    plt.title("Популярность книг (число аренд)")
    plt.xlabel("Аренды")
    plt.ylabel("Книга")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "popular_books.png", dpi=120)
    plt.close()


def plot_genre(df: pd.DataFrame) -> None:
    plt.figure(figsize=(8, 5))
    sns.barplot(data=df, x="genre", y="rentals_count", color="#10b981")
    plt.title("Аренды по жанрам")
    plt.xlabel("Жанр")
    plt.ylabel("Аренды")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "rentals_by_genre.png", dpi=120)
    plt.close()


def plot_status(df: pd.DataFrame) -> None:
    plt.figure(figsize=(6, 6))
    if df.empty:
        plt.text(0.5, 0.5, "Нет данных", ha="center")
    else:
        plt.pie(df["count"], labels=df["status"], autopct="%1.1f%%", startangle=90)
    plt.title("Статусы книг")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "books_by_status.png", dpi=120)
    plt.close()


def main() -> None:
    settings = get_settings()
    engine = create_engine(settings.database_url)
    popular, by_genre, by_status = load_frames(engine)
    plot_popular(popular)
    plot_genre(by_genre)
    plot_status(by_status)
    print(f"Saved charts to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
