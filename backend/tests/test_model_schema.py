from sqlalchemy import create_engine, inspect

from app import models
from app.db import Base


def test_models_create_expected_tables_in_memory() -> None:
    engine = create_engine("sqlite:///:memory:")
    try:
        Base.metadata.create_all(engine)

        assert set(inspect(engine).get_table_names()) == {
            models.Claim.__tablename__,
            models.Evidence.__tablename__,
            models.Source.__tablename__,
            models.Workspace.__tablename__,
        }
    finally:
        engine.dispose()
