import pytest
from fastapi.testclient import TestClient


def test_create_expense(client: TestClient) -> None:
    payload = {
        "amount": 24.5,
        "category": "food",
        "description": "Lunch",
        "date": "2026-12-16",
    }
    response = client.post("/expenses", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert isinstance(data["id"], int)
    assert data["amount"] == 24.5
    assert data["category"] == "food"
    assert data["description"] == "Lunch"
    assert data["date"] == "2026-12-16"

    get_response = client.get(f"/expenses/{data['id']}")
    assert get_response.status_code == 200
    assert get_response.json() == data


def test_list_expenses(client: TestClient) -> None:
    client.post(
        "/expenses",
        json={"amount": 12.0, "category": "food", "date": "2026-12-15"},
    )
    client.post(
        "/expenses",
        json={
            "amount": 45.0,
            "category": "transport",
            "description": "Train ticket",
            "date": "2026-12-16",
        },
    )

    response = client.get("/expenses")

    assert response.status_code == 200
    items = response.json()
    assert len(items) == 2
    assert items[0]["description"] is None
    assert items[1]["category"] == "transport"


def test_filter_expenses_by_category(client: TestClient) -> None:
    client.post(
        "/expenses",
        json={"amount": 8.5, "category": "food", "date": "2026-12-14"},
    )
    client.post(
        "/expenses",
        json={"amount": 19.0, "category": "food", "date": "2026-12-15"},
    )
    client.post(
        "/expenses",
        json={"amount": 60.0, "category": "utilities", "date": "2026-12-16"},
    )

    food_response = client.get("/expenses", params={"category": "food"})
    assert food_response.status_code == 200
    food_items = food_response.json()
    assert len(food_items) == 2
    assert all(item["category"] == "food" for item in food_items)

    empty_response = client.get("/expenses", params={"category": "travel"})
    assert empty_response.status_code == 200
    assert empty_response.json() == []


def test_get_expense_not_found(client: TestClient) -> None:
    response = client.get("/expenses/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Expense not found"}


@pytest.mark.parametrize("invalid_amount", [0, -10.5])
def test_create_expense_invalid_amount(
    client: TestClient,
    invalid_amount: float,
) -> None:
    response = client.post(
        "/expenses",
        json={
            "amount": invalid_amount,
            "category": "food",
            "date": "2026-12-16",
        },
    )

    assert response.status_code == 422
