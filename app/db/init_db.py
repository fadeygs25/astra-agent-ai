import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.db.base import Base  # noqa: E402
from app.db.session import build_database_url, engine  # noqa: E402


def init_db():
    database_url = build_database_url()
    print(f"Initializing database: {database_url}")
    print("Creating tables...")

    from app.models import case, exception  # noqa

    Base.metadata.create_all(bind=engine)

    print("✅ Database tables created successfully!")
    print(f"Tables created: {list(Base.metadata.tables.keys())}")


if __name__ == "__main__":
    try:
        init_db()
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        sys.exit(1)
