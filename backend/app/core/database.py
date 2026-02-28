"""
Connexion et session base de données.

Supporte SQLite (défaut local) et PostgreSQL (production).
- SQLite : fichier local, pas de pool, foreign_keys activés via PRAGMA.
- PostgreSQL : pool_pre_ping, pool_size, max_overflow.
Une seule session par requête HTTP, créée via get_db() et fermée en fin de requête.
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.event import listen
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.core.config import get_settings

settings = get_settings()

# Options du moteur selon le type de base (SQLite vs PostgreSQL).
_is_sqlite = settings.database_url.strip().lower().startswith("sqlite")

if _is_sqlite:
    # SQLite : check_same_thread=False pour usage multi-thread (FastAPI).
    # Pas de pool_pre_ping / pool_size (non applicables).
    engine = create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False},
        echo=settings.debug,
    )

    # Active les clés étrangères (désactivées par défaut en SQLite).
    @listen(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
else:
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        echo=settings.debug,
    )

session_factory = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Générateur fournissant une session DB pour une requête.
    La session est toujours fermée en fin de requête (finally), avec rollback
    en cas d'exception pour ne pas laisser de transaction ouverte.
    """
    db = session_factory()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
