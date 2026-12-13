import pytest

from client_app.app import create_app
from client_app.app.config import TestConfig


@pytest.fixture
def app():
    return create_app(TestConfig)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def employee_session(client):
    with client.session_transaction() as session:
        session['api_token'] = 'test-token'
        session['user'] = {'id': 1, 'full_name': 'Employee One', 'role': 'Employee'}
