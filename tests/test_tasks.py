import pytest


@pytest.fixture
def account(account_factory):
    return account_factory()


def create_task(
    client,
    headers,
    title="Test task"
):
    response = client.post(
        "/tasks",
        headers=headers,
        json={
            "title": title,
            "description": "Test description"
        }
    )

    assert response.status_code == 201

    return response.json()


def test_create_task(client, account):
    user, headers = account

    task = create_task(client, headers)

    assert task["title"] == "Test task"
    assert task["owner_id"] == user["id"]
    assert task["completed"] is False


def test_list_tasks(client, account):
    _, headers = account

    create_task(client, headers, "Task 1")
    create_task(client, headers, "Task 2")

    response = client.get(
        "/tasks",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_task(client, account):
    _, headers = account

    task = create_task(client, headers)

    response = client.get(
        f"/tasks/{task['id']}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == task["id"]


def test_update_task(client, account):
    _, headers = account

    task = create_task(client, headers)

    response = client.put(
        f"/tasks/{task['id']}",
        headers=headers,
        json={
            "title": "Updated task",
            "completed": True
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated task"
    assert response.json()["completed"] is True


def test_delete_task(client, account):
    _, headers = account

    task = create_task(client, headers)

    response = client.delete(
        f"/tasks/{task['id']}",
        headers=headers
    )

    assert response.status_code == 204

    response = client.get(
        f"/tasks/{task['id']}",
        headers=headers
    )

    assert response.status_code == 404


def test_pagination(client, account):
    _, headers = account

    for i in range(3):
        create_task(client, headers, f"Task {i}")

    response = client.get(
        "/tasks?offset=1&limit=1",
        headers=headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Task 1"


def test_invalid_task(client, account):
    _, headers = account

    response = client.post(
        "/tasks",
        headers=headers,
        json={"title": ""}
    )

    assert response.status_code == 422


def test_nonexistent_task(client, account):
    _, headers = account

    response = client.get(
        "/tasks/99999",
        headers=headers
    )

    assert response.status_code == 404


def test_task_list_isolation(
    client,
    account_factory
):
    _, headers_a = account_factory("usera")
    _, headers_b = account_factory("userb")

    create_task(client, headers_a, "User A task")
    create_task(client, headers_b, "User B task")

    response = client.get(
        "/tasks",
        headers=headers_b
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "User B task"


@pytest.mark.parametrize(
    "method",
    ["GET", "PUT", "DELETE"]
)
def test_cross_user_access_denied(
    client,
    account_factory,
    method
):
    _, headers_a = account_factory("usera")
    _, headers_b = account_factory("userb")

    task = create_task(client, headers_a)

    kwargs = {"headers": headers_b}

    if method == "PUT":
        kwargs["json"] = {
            "title": "Unauthorized update"
        }

    response = client.request(
        method,
        f"/tasks/{task['id']}",
        **kwargs
    )

    assert response.status_code == 404

    # Verify the original task remains unchanged.
    original = client.get(
        f"/tasks/{task['id']}",
        headers=headers_a
    )

    assert original.status_code == 200
    assert original.json()["title"] == "Test task"


@pytest.mark.parametrize(
    "method,endpoint",
    [
        ("GET", "/tasks"),
        ("POST", "/tasks"),
        ("GET", "/tasks/1"),
        ("PUT", "/tasks/1"),
        ("DELETE", "/tasks/1")
    ]
)
def test_unauthenticated_access(
    client,
    method,
    endpoint
):
    kwargs = {}

    if method in ("POST", "PUT"):
        kwargs["json"] = {"title": "Test task"}

    response = client.request(
        method,
        endpoint,
        **kwargs
    )

    assert response.status_code == 401


def test_owner_cannot_be_overridden(
    client,
    account_factory
):
    user_a, headers_a = account_factory("usera")
    user_b, _ = account_factory("userb")

    response = client.post(
        "/tasks",
        headers=headers_a,
        json={
            "title": "Test task",
            "owner_id": user_b["id"]
        }
    )

    assert response.status_code == 201
    assert response.json()["owner_id"] == user_a["id"]