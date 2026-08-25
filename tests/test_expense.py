from fastapi import status


def test_create_expense(client, auth_headers):
    payload = {
        "category": "petrol",
        "amount": 500.0,
        "payment_method": "cash",
        "description": "Bike petrol",
        "date": "2026-08-24",
    }
    response = client.post("/expense", json=payload, headers=auth_headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["category"] == "petrol"
    assert data["amount"] == 500.0
    assert data["payment_method"] == "cash"


def test_list_and_filter_expenses(client, auth_headers):
    # Add various expenses
    client.post("/expense", json={"category": "chai_nasto", "amount": 100, "payment_method": "cash", "date": "2026-08-24"}, headers=auth_headers)
    client.post("/expense", json={"category": "petrol", "amount": 500, "payment_method": "cash", "date": "2026-08-24"}, headers=auth_headers)
    client.post("/expense", json={"category": "gpay", "amount": 250, "payment_method": "gpay", "date": "2026-08-24"}, headers=auth_headers)

    # Filter by category
    resp_cat = client.get("/expense?category=chai_nasto", headers=auth_headers)
    assert resp_cat.status_code == status.HTTP_200_OK
    assert resp_cat.json()["total"] == 1
    assert resp_cat.json()["items"][0]["amount"] == 100

    # Filter by payment method
    resp_pm = client.get("/expense?payment_method=cash", headers=auth_headers)
    assert resp_pm.json()["total"] == 2


def test_expense_crud_and_isolation(client, auth_headers, second_auth_headers):
    create_resp = client.post("/expense", json={
        "category": "other",
        "amount": 350,
        "payment_method": "porter_cash",
        "description": "Tyre puncture repair",
        "date": "2026-08-24",
    }, headers=auth_headers)
    exp_id = create_resp.json()["id"]

    # User 2 cannot access
    assert client.get(f"/expense/{exp_id}", headers=second_auth_headers).status_code == status.HTTP_404_NOT_FOUND

    # User 1 update
    upd = client.put(f"/expense/{exp_id}", json={"amount": 400}, headers=auth_headers)
    assert upd.status_code == status.HTTP_200_OK
    assert upd.json()["amount"] == 400

    # User 1 delete
    assert client.delete(f"/expense/{exp_id}", headers=auth_headers).status_code == status.HTTP_204_NO_CONTENT
