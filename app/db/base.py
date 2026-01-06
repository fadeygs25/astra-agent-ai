from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

from app.models import case, exception  # noqa
