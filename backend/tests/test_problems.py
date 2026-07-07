SAMPLE_PROBLEM = {
    "title": "Two Sum",
    "slug": "two-sum",
    "difficulty": "EASY",
    "statement": "Given an array, find two numbers that add up to target.",
    "input_format": "First line: array. Second line: target.",
    "output_format": "Indices of the two numbers.",
    "constraints": "2 <= n <= 1000",
    "sample_input": "[2,7,11,15]\n9",
    "sample_output": "[0,1]",
}


def _auth_header(token):
    return {"Authorization": f"Bearer {token}"}


def test_admin_can_create_problem(client, admin_token):
    response = client.post(
        "/admin/problems", json=SAMPLE_PROBLEM, headers=_auth_header(admin_token)
    )
    assert response.status_code == 201
    data = response.json()
    assert data["slug"] == "two-sum"
    assert data["difficulty"] == "EASY"


def test_normal_user_cannot_create_problem(client, user_token):
    response = client.post(
        "/admin/problems", json=SAMPLE_PROBLEM, headers=_auth_header(user_token)
    )
    assert response.status_code == 403


def test_public_can_list_problems(client, admin_token):
    client.post("/admin/problems", json=SAMPLE_PROBLEM, headers=_auth_header(admin_token))
    response = client.get("/problems")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["slug"] == "two-sum"


def test_public_can_get_problem_by_slug(client, admin_token):
    client.post("/admin/problems", json=SAMPLE_PROBLEM, headers=_auth_header(admin_token))
    response = client.get("/problems/two-sum")
    assert response.status_code == 200
    assert response.json()["title"] == "Two Sum"


def test_admin_can_add_testcase(client, admin_token):
    create_resp = client.post(
        "/admin/problems", json=SAMPLE_PROBLEM, headers=_auth_header(admin_token)
    )
    problem_id = create_resp.json()["id"]

    response = client.post(
        f"/admin/problems/{problem_id}/testcases",
        json={"input_data": "[2,7,11,15]\n9", "expected_output": "[0,1]", "is_sample": True},
        headers=_auth_header(admin_token),
    )
    assert response.status_code == 201
    assert response.json()["is_sample"] is True


def test_admin_can_list_testcases(client, admin_token):
    create_resp = client.post(
        "/admin/problems", json=SAMPLE_PROBLEM, headers=_auth_header(admin_token)
    )
    problem_id = create_resp.json()["id"]
    client.post(
        f"/admin/problems/{problem_id}/testcases",
        json={"input_data": "a", "expected_output": "b"},
        headers=_auth_header(admin_token),
    )

    response = client.get(
        f"/admin/problems/{problem_id}/testcases", headers=_auth_header(admin_token)
    )
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_duplicate_slug_is_rejected(client, admin_token):
    client.post("/admin/problems", json=SAMPLE_PROBLEM, headers=_auth_header(admin_token))
    response = client.post("/admin/problems", json=SAMPLE_PROBLEM, headers=_auth_header(admin_token))
    assert response.status_code == 400
