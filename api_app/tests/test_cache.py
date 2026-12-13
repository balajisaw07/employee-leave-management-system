def test_cached_read_is_invalidated_after_create(client, auth_headers):
    first = client.get('/api/leaves', headers=auth_headers['employee'])
    assert first.status_code == 200
    assert len(first.get_json()['items']) == 0

    created = client.post('/api/leaves', headers=auth_headers['employee'], json={
        'leave_type': 'Sick', 'start_date': '2027-04-01',
        'end_date': '2027-04-02', 'reason': 'Medical appointment'
    })
    assert created.status_code == 201

    second = client.get('/api/leaves', headers=auth_headers['employee'])
    assert second.status_code == 200
    assert len(second.get_json()['items']) == 1
