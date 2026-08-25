from fastapi import status


def test_create_income(client, auth_headers):
    payload = {
        "amount": 750.0,
        "source": "porter",
        "description": "Daily Porter total earnings",
        "date": "2026-08-24",
    }
    response = client.post("/income", json=payload, headers=auth_headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["amount"] == 750.0
    assert data["source"] == "porter"
    assert data["date"] == "2026-08-24"
    assert "id" in data


def test_list_and_filter_income(client, auth_headers):
    # Add multiple income records
    client.post("/income", json={"amount": 500, "source": "porter", "description": "Morning shift", "date": "2026-08-20"}, headers=auth_headers)
    client.post("/income", json={"amount": 1200, "source": "porter", "description": "Evening long trips", "date": "2026-08-24"}, headers=auth_headers)
    client.post("/income", json={"amount": 300, "source": "other", "description": "Helper tip", "date": "2026-08-24"}, headers=auth_headers)

    # Filter by date range
    resp = client.get("/income?start_date=2026-08-24&end_date=2026-08-24", headers=auth_headers)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["total"] == 2

    # Filter by source
    resp_source = client.get("/income?source=other", headers=auth_headers)
    assert resp_source.json()["total"] == 1
    assert resp_source.json()["items"][0]["amount"] == 300


def test_income_crud_and_isolation(client, auth_headers, second_auth_headers):
    # Create income for user 1
    create_resp = client.post("/income", json={"amount": 900, "source": "porter", "description": "User 1 trip", "date": "2026-08-24"}, headers=auth_headers)
    income_id = create_resp.json()["id"]

    # User 2 cannot get user 1's income
    resp_user2 = client.get(f"/income/{income_id}", headers=second_auth_headers)
    assert resp_user2.status_code == status.HTTP_404_NOT_FOUND

    # User 1 update
    update_resp = client.put(f"/income/{income_id}", json={"amount": 1000}, headers=auth_headers)
    assert update_resp.status_code == status.HTTP_200_OK
    assert update_resp.json()["amount"] == 1000

    # User 1 delete
    del_resp = client.delete(f"/income/{income_id}", headers=auth_headers)
    assert del_resp.status_code == status.HTTP_204_NO_CONTENT
