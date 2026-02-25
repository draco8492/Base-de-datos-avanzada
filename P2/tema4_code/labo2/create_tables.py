from __future__ import annotations

import psycopg

from config import load_config


DDL = (
    """
    CREATE TABLE IF NOT EXISTS profesores(
        profesor_id SERIAL PRIMARY KEY,
        nombre VARCHAR(255) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS alumnos(
        alumno_id SERIAL PRIMARY KEY,
        nombre VARCHAR(255) NOT NULL,
        email VARCHAR(255) NOT NULL
    );
    """,
        """
    CREATE TABLE IF NOT EXISTS clases(
        clase_id SERIAL PRIMARY KEY,
        nombre VARCHAR(255) NOT NULL,
        profesor_id INTEGER NOT NULL,
        FOREIGN KEY (profesor_id) REFERENCES profesores(profesor_id) ON DELETE CASCADE

    );
    """,
        """
    CREATE TABLE IF NOT EXISTS matriculas(
        clase_id INTEGER NOT NULL,
        alumno_id INTEGER NOT NULL,
        PRIMARY KEY (clase_id, alumno_id),
        FOREIGN KEY (clase_id) REFERENCES clases(clase_id) ON DELETE CASCADE,
        FOREIGN KEY (alumno_id) REFERENCES alumnos(alumno_id) ON DELETE CASCADE
    );
    """)


def create_tables() -> None:
    """Create demo tables for the lab (idempotent)."""
    cfg = load_config()
    with psycopg.connect(**cfg) as conn:
        with conn.cursor() as cur:
            for stmt in DDL:
                cur.execute(stmt)
    print("Tables created (or already existed).")


if __name__ == "__main__":
    create_tables()
