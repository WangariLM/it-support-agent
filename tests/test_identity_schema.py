import uuid

import pytest
from sqlalchemy.exc import IntegrityError

from core.models import User, UserRole


def make_user(session, department, email="amina@example.com"):
    user = User(
        email=email,
        display_name="Amina",
        department_id=department.id,
        password_hash="not-a-real-hash",
    )
    session.add(user)
    session.flush()
    return user


def test_duplicate_email_is_rejected(session, department):
    make_user(session, department)
    with pytest.raises(IntegrityError):
        make_user(session, department)


def test_uppercase_email_is_rejected(session, department):
    with pytest.raises(IntegrityError):
        make_user(session, department, email="Amina@Example.com")


def test_unknown_department_is_rejected(session):
    session.add(
        User(
            email="amina@example.com",
            display_name="Amina",
            department_id=uuid.uuid4(),
            password_hash="not-a-real-hash",
        )
    )
    with pytest.raises(IntegrityError):
        session.flush()


def test_department_with_users_cannot_be_deleted(session, department):
    make_user(session, department)
    session.delete(department)
    with pytest.raises(IntegrityError):
        session.flush()


def test_unknown_role_is_rejected(session, department):
    user = make_user(session, department)
    session.add(UserRole(user_id=user.id, role="superuser"))
    with pytest.raises(IntegrityError):
        session.flush()


def test_same_role_twice_is_rejected(session, department):
    user = make_user(session, department)
    session.add(UserRole(user_id=user.id, role="it_staff"))
    session.flush()
    session.add(UserRole(user_id=user.id, role="it_staff"))
    with pytest.raises(IntegrityError):
        session.flush()
