SAMPLE_PROBLEM = {
    "title": "Two Sum",
    "slug": "two-sum",
    "difficulty": "EASY",
    "statement": "Find two numbers that sum to target.",
    "input_format": "Array and target.",
    "output_format": "Indices.",
    "constraints": "2<=n<=1000",
    "sample_input": "nums=[2,7,11,15], target=9",
    "sample_output": "[0,1]",
}


def _auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def _create_problem(client, admin_token):
    resp = client.post("/admin/problems", json=SAMPLE_PROBLEM, headers=_auth_header(admin_token))
    return resp.json()["id"]


def _signup_and_login(client, email):
    client.post(
        "/auth/signup", json={"name": "Other", "email": email, "password": "otherpass123"}
    )
    resp = client.post("/auth/login", json={"email": email, "password": "otherpass123"})
    return resp.json()["access_token"]


def test_create_submission_as_authenticated_user(client, admin_token, user_token):
    problem_id = _create_problem(client, admin_token)
    response = client.post(
        "/submissions",
        json={"problem_id": problem_id, "language": "python", "source_code": "print('hi')"},
        headers=_auth_header(user_token),
    )
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "QUEUED"
    assert data["verdict"] == "PENDING"


def test_create_submission_unauthenticated(client, admin_token):
    problem_id = _create_problem(client, admin_token)
    response = client.post(
        "/submissions",
        json={"problem_id": problem_id, "language": "python", "source_code": "print('hi')"},
    )
    assert response.status_code == 401


def test_create_submission_invalid_problem_id(client, user_token):
    response = client.post(
        "/submissions",
        json={"problem_id": 999, "language": "python", "source_code": "print('hi')"},
        headers=_auth_header(user_token),
    )
    assert response.status_code == 404


def test_create_submission_invalid_language(client, admin_token, user_token):
    problem_id = _create_problem(client, admin_token)
    response = client.post(
        "/submissions",
        json={"problem_id": problem_id, "language": "java", "source_code": "print('hi')"},
        headers=_auth_header(user_token),
    )
    assert response.status_code == 422


def test_list_my_submissions(client, admin_token, user_token):
    problem_id = _create_problem(client, admin_token)
    client.post(
        "/submissions",
        json={"problem_id": problem_id, "language": "python", "source_code": "a"},
        headers=_auth_header(user_token),
    )
    client.post(
        "/submissions",
        json={"problem_id": problem_id, "language": "cpp", "source_code": "b"},
        headers=_auth_header(user_token),
    )

    response = client.get("/submissions/me", headers=_auth_header(user_token))
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["created_at"] >= data[1]["created_at"]


def test_owner_can_get_own_submission(client, admin_token, user_token):
    problem_id = _create_problem(client, admin_token)
    create_resp = client.post(
        "/submissions",
        json={"problem_id": problem_id, "language": "python", "source_code": "a"},
        headers=_auth_header(user_token),
    )
    submission_id = create_resp.json()["id"]

    response = client.get(f"/submissions/{submission_id}", headers=_auth_header(user_token))
    assert response.status_code == 200
    assert response.json()["id"] == submission_id


def test_other_user_cannot_get_someone_elses_submission(client, admin_token, user_token):
    problem_id = _create_problem(client, admin_token)
    create_resp = client.post(
        "/submissions",
        json={"problem_id": problem_id, "language": "python", "source_code": "a"},
        headers=_auth_header(user_token),
    )
    submission_id = create_resp.json()["id"]

    other_token = _signup_and_login(client, "other@example.com")
    response = client.get(f"/submissions/{submission_id}", headers=_auth_header(other_token))
    assert response.status_code == 403


def test_admin_can_get_any_submission(client, admin_token, user_token):
    problem_id = _create_problem(client, admin_token)
    create_resp = client.post(
        "/submissions",
        json={"problem_id": problem_id, "language": "python", "source_code": "a"},
        headers=_auth_header(user_token),
    )
    submission_id = create_resp.json()["id"]

    response = client.get(f"/submissions/{submission_id}", headers=_auth_header(admin_token))
    assert response.status_code == 200
    assert response.json()["id"] == submission_id
