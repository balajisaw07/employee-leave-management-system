import pytest

from api_app.app import create_app, db, cache
from api_app.app.config import TestConfig
from api_app.app.models import Employee, LeaveRequest


@pytest.fixture
def app():
    application = create_app(TestConfig)
    with application.app_context():
        db.create_all()
        admin = Employee(full_name="Admin User", email="admin@example.com", role="Admin", is_active=True)
        admin.set_password("AdminPass123!")
        employee = Employee(full_name="Employee One", email="employee1@example.com", role="Employee", is_active=True)
        employee.set_password("EmployeePass123!")
        other = Employee(full_name="Employee Two", email="employee2@example.com", role="Employee", is_active=True)
        other.set_password("EmployeePass123!")
        db.session.add_all([admin, employee, other])
        db.session.commit()
        yield application
        db.session.remove()
        db.drop_all()
        cache.clear()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def users(app):
    with app.app_context():
        return {
            "admin": Employee.query.filter_by(email="admin@example.com").first().id,
            "employee": Employee.query.filter_by(email="employee1@example.com").first().id,
            "other": Employee.query.filter_by(email="employee2@example.com").first().id,
        }


@pytest.fixture
def tokens(client):
    def login(email, password):
        response = client.post("/api/auth/login", json={"email": email, "password": password})
        return response.get_json()["access_token"]
    return login


@pytest.fixture
def auth_headers(tokens):
    return {
        "employee": {"Authorization": f"Bearer {tokens('employee1@example.com', 'EmployeePass123!')}"},
        "admin": {"Authorization": f"Bearer {tokens('admin@example.com', 'AdminPass123!')}"},
        "other": {"Authorization": f"Bearer {tokens('employee2@example.com', 'EmployeePass123!')}"},
    }


@pytest.fixture
def leave(app, users):
    with app.app_context():
        row = LeaveRequest(employee_id=users["employee"], leave_type="Casual", start_date=__import__('datetime').date(2027, 1, 10), end_date=__import__('datetime').date(2027, 1, 12), reason="Personal", status="Pending")
        db.session.add(row)
        db.session.commit()
        return row.id
