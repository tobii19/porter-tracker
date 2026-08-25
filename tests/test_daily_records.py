from fastapi import status


def test_daily_records_crud(client, auth_headers, second_auth_headers):
    # 1. Create All-In-One daily record
    payload = {
        "date": "2026-08-24",
        "total_porter": 2500.0,
        "chai_nasto": 100.0,
        "petrol": 500.0,
        "porter_cash": 1200.0,
        "porter_online": 1300.0,
        "paytm": 0.0,
        "bharatpay": 0.0,
        "paytm_emi": 300.0,
        "bharatpay_emi": 200.0,
        "daily_saving": 50.0,
        "notes": "Full day Porter trips with all daily expenses and EMI",
    }
    create_resp = client.post("/records", json=payload, headers=auth_headers)
    assert create_resp.status_code == status.HTTP_201_CREATED
    data = create_resp.json()
    assert data["total_porter"] == 2500.0
    assert data["total_income"] == 2500.0
    assert data["total_expenses"] == 600.0   # 100 + 500
    assert data["total_emi"] == 500.0        # 300 + 200
    assert data["net_total"] == 1350.0        # (2500-600) + (0-300) + (0-200-50) = 1900 - 300 - 250 = 1350
    record_id = data["id"]

    # 2. List records
    list_resp = client.get("/records", headers=auth_headers)
    assert list_resp.status_code == status.HTTP_200_OK
    assert list_resp.json()["total"] == 1

    # 3. Isolation: Second user cannot see user 1's record
    sec_resp = client.get(f"/records/{record_id}", headers=second_auth_headers)
    assert sec_resp.status_code == status.HTTP_404_NOT_FOUND

    # 4. Update record
    upd_resp = client.put(f"/records/{record_id}", json={"chai_nasto": 150.0}, headers=auth_headers)
    assert upd_resp.status_code == status.HTTP_200_OK
    assert upd_resp.json()["chai_nasto"] == 150.0
    assert upd_resp.json()["total_expenses"] == 650.0
    assert upd_resp.json()["net_total"] == 1300.0

    # 5. Delete record
    del_resp = client.delete(f"/records/{record_id}", headers=auth_headers)
    assert del_resp.status_code == status.HTTP_204_NO_CONTENT
