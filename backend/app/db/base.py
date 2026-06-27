from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Shared declarative base for all ORM models.
    Importing app.db.base_all_models ensures every model is registered
    on this metadata before Alembic autogenerate runs.
    """
    pass
