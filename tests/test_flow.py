def test_full_flow(client, seed):
    r = client.post(f"/assignments/{seed.assignment_id}/submissions",
                    json={"content": "answer"},
                    headers=seed.student_headers)
    assert r.status_code == 201
    sid = r.json()["submission_id"]

    r = client.post(f"/submissions/{sid}/grade",
                    json={"score": 95, "comment": "ok"},
                    headers=seed.teacher_headers)
    assert r.status_code == 200

    r = client.post(f"/submissions/{sid}/grade",
                    json={"score": 100},
                    headers=seed.student_headers)
    assert r.status_code == 403

    r = client.post(f"/submissions/{sid}/grade",
                    json={"score": 200},
                    headers=seed.teacher_headers)
    assert r.status_code == 400

    r = client.get("/debts/my", headers=seed.student_headers)
    assert r.status_code == 200
    assert r.json() == []