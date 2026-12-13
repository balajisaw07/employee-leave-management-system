def create_leave(client, headers, suffix=''):
    return client.post('/api/leaves', headers=headers, json={
        'leave_type': 'Annual', 'start_date': '2027-02-10',
        'end_date': '2027-02-12', 'reason': 'Travel' + suffix
    })


def test_create_leave(client, auth_headers):
    response = create_leave(client, auth_headers['employee'])
    assert response.status_code == 201
    assert response.get_json()['item']['status'] == 'Pending'


def test_employee_list_is_scoped(client, auth_headers, leave):
    response = client.get('/api/leaves', headers=auth_headers['employee'])
    assert response.status_code == 200
    assert len(response.get_json()['items']) == 1


def test_missing_fields_rejected(client, auth_headers):
    response = client.post('/api/leaves', headers=auth_headers['employee'], json={'leave_type': 'Casual'})
    assert response.status_code == 400


def test_invalid_date_range_rejected(client, auth_headers):
    response = client.post('/api/leaves', headers=auth_headers['employee'], json={
        'leave_type': 'Casual', 'start_date': '2027-12-20',
        'end_date': '2027-12-18', 'reason': 'Personal'
    })
    assert response.status_code == 400
