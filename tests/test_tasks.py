def test_create_task_returns_201(client):
    response = client.post("/tasks", json={"title": "Write report"})
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["title"] == "Write report"
    assert body["status"] == "todo"


def test_invalid_status_is_rejected(client):
    response = client.post(
        "/tasks", json={"title": "Write report", "status": "invalid"}
    )
    assert response.status_code == 422


def test_blank_title_is_rejected(client):
    response = client.post("/tasks", json={"title": "   "})
    assert response.status_code == 422


def test_unknown_task_returns_404(client):
    assert client.get("/tasks/999").status_code == 404
    assert client.patch("/tasks/999", json={"status": "done"}).status_code == 404
    assert client.delete("/tasks/999").status_code == 404


def test_non_positive_id_is_rejected(client):
    assert client.get("/tasks/0").status_code == 422


def test_unknown_field_is_rejected(client):
    response = client.post("/tasks", json={"title": "Write report", "id": 999})
    assert response.status_code == 422


def test_patch_changes_only_status(client):
    client.post("/tasks", json={"title": "Write report"})
    response = client.patch("/tasks/1", json={"status": "done"})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "done"
    assert body["title"] == "Write report"


def test_patch_null_title_is_rejected(client):
    client.post("/tasks", json={"title": "Write report"})
    response = client.patch("/tasks/1", json={"title": None})
    assert response.status_code == 422



def test_title_at_max_length_is_accepted(client):
    response = client.post("/tasks", json={"title": "a" * 200})
    assert response.status_code == 201


def test_title_over_max_length_is_rejected(client):
    response = client.post("/tasks", json={"title": "a" * 201})
    assert response.status_code == 422


def test_description_at_max_length_is_accepted(client):
    response = client.post(
        "/tasks", json={"title": "Write report", "description": "a" * 2000}
    )
    assert response.status_code == 201


def test_description_over_max_length_is_rejected(client):
    response = client.post(
        "/tasks", json={"title": "Write report", "description": "a" * 2001}
    )
    assert response.status_code == 422


def test_delete_then_get_returns_404(client):
    client.post("/tasks", json={"title": "Write report"})
    assert client.delete("/tasks/1").status_code == 204
    assert client.get("/tasks/1").status_code == 404
