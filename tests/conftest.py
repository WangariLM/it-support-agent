import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from core.models import Department
from core.settings import get_settings

os.environ["POSTGRES_DB"] = "support_test"


@pytest.fixture(scope="session")
def engine():
    engine = create_engine(get_settings().database_url)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine):
    with Session(engine) as session:
        yield session
        session.rollback()


@pytest.fixture
def department(session):
    department = Department(name="marketing")
    session.add(department)
    session.flush()
    return department
