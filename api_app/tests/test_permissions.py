def test_employee_cannot_read_other_leave(client, auth_headers, leave, users, app):
    with app.app_context():
        from api_app.app import db
        from api_app.app.models import LeaveRequest
        row = LeaveRequest(employee_id=users['employee'], leave_type='Casual', start_date=__import__('datetime').date(2027, 3, 1), end_date=__import__('datetime').date(2027, 3, 2), reason='Private', status='Pending')
        db.session.add(row)
        db.session.commit()
        other_id = row.id
    response = client.get(f'/api/leaves/{other_id}', headers=auth_headers['other'])
    assert response.status_code == 404


def test_employee_cannot_approve(client, auth_headers, leave):
    response = client.patch(f'/api/leaves/{leave}/decision', headers=auth_headers['employee'], json={'status': 'Approved'})
    assert response.status_code == 403


def test_employee_cannot_change_status(client, auth_headers, leave):
    response = client.patch(f'/api/leaves/{leave}', headers=auth_headers['employee'], json={'status': 'Approved'})
    assert response.status_code == 400


def test_admin_can_view_all(client, auth_headers, leave):
    response = client.get('/api/leaves', headers=auth_headers['admin'])
    assert response.status_code == 200
    assert len(response.get_json()['items']) >= 1


def test_admin_can_decide_pending(client, auth_headers, leave, app):
    response = client.patch(f'/api/leaves/{leave}/decision', headers=auth_headers['admin'], json={'status': 'Approved', 'admin_comment': 'Approved for travel'})
    assert response.status_code == 200
    assert response.get_json()['item']['status'] == 'Approved'


def test_decided_request_cannot_change(client, auth_headers, leave):
    client.patch(f'/api/leaves/{leave}/decision', headers=auth_headers['admin'], json={'status': 'Rejected'})
    response = client.patch(f'/api/leaves/{leave}/decision', headers=auth_headers['admin'], json={'status': 'Approved'})
    assert response.status_code == 400
