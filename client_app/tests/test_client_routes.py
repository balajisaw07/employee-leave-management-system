def test_login_page_is_public(client):
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Sign in' in response.data


def test_dashboard_redirects_when_unauthenticated(client):
    response = client.get('/dashboard')
    assert response.status_code == 302
    assert '/login' in response.headers['Location']


def test_leave_ajax_denied_when_unauthenticated(client):
    response = client.get('/api/leaves')
    assert response.status_code == 401


def test_authenticated_dashboard(client, employee_session):
    response = client.get('/dashboard')
    assert response.status_code == 200
    assert b'My leave' in response.data


def test_logout_clears_session(client, employee_session):
    response = client.post('/logout')
    assert response.status_code == 200
    with client.session_transaction() as session:
        assert 'api_token' not in session
        assert 'user' not in session


def test_employee_cannot_use_admin_decision(client, employee_session):
    response = client.patch('/api/leaves/10/decision', json={'status': 'Approved'})
    assert response.status_code == 403
