import secrets

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from core.models import Department, IdentityEvent, User, UserRole
from core.security import hash_password
from core.settings import get_settings

DEPARTMENTS = ["marketing", "finance", "engineering", "it"]

USERS = [
    ("amina@example.com", "Amina", "marketing", []),
    ("brian@example.com", "Brian", "finance", []),
    ("chloe@example.com", "Chloe", "engineering", []),
    ("carol@example.com", "Carol", "it", ["it_staff"]),
    ("dan@example.com", "Dan", "it", ["it_security"]),
    ("eve@example.com", "Eve", "it", ["platform_admin"]),
    ("frank@example.com", "Frank", "engineering", ["document_steward"]),
]


def seed(session: Session) -> dict[str, str]:
    """Create missing departments and users. Returns {email: password} for new users only."""
    departments = {}
    for name in DEPARTMENTS:
        department = session.scalar(select(Department).where(Department.name == name))
        if department is None:
            department = Department(name=name)
            session.add(department)
            session.flush()
        departments[name] = department

    new_passwords = {}
    for email, display_name, department_name, roles in USERS:
        if session.scalar(select(User).where(User.email == email)) is not None:
            continue
        password = secrets.token_urlsafe(12)
        user = User(
            email=email,
            display_name=display_name,
            department_id=departments[department_name].id,
            password_hash=hash_password(password),
        )
        session.add(user)
        session.flush()
        for role in roles:
            session.add(UserRole(user_id=user.id, role=role))
        session.add(
            IdentityEvent(
                user_id=user.id,
                event_type="joined",
                details={"department": department_name, "roles": roles},
            )
        )
        new_passwords[email] = password
    return new_passwords


def main() -> None:
    engine = create_engine(get_settings().database_url)
    with Session(engine) as session, session.begin():
        new_passwords = seed(session)
    if not new_passwords:
        print("Nothing to create, everyone already exists.")
        return
    print("Created users. These passwords are shown once, store them safely:")
    for email, password in new_passwords.items():
        print(f"  {email}  {password}")


if __name__ == "__main__":
    main()
