def test_valid_login(client):
    response = client.post('/api/auth/login', json={'email': 'employee1@example.com', 'password': 'EmployeePass123!'})
    assert response.status_code == 200
    assert response.get_json()['access_token']
    assert response.get_json()['user']['role'] == 'Employee'


def test_invalid_login(client):
    response = client.post('/api/auth/login', json={'email': 'employee1@example.com', 'password': 'wrong'})
    assert response.status_code == 401
    assert 'password' not in response.get_json()


def test_me_requires_token(client):
    assert client.get('/api/auth/me').status_code == 401
