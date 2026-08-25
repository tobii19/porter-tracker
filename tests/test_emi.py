from fastapi import status


def test_create_and_list_emi(client, auth_headers):
    # Add GPay EMI
    resp1 = client.post("/emi", json={
        "platform": "gpay",
        "amount": 300.0,
        "description": "Bike finance monthly EMI",
        "date": "2026-08-24",
    }, headers=auth_headers)
    assert resp1.status_code == status.HTTP_201_CREATED
    assert resp1.json()["platform"] == "gpay"
    assert resp1.json()["amount"] == 300.0

    # Add BharatPe EMI
    resp2 = client.post("/emi", json={
        "platform": "bharatpay",
        "amount": 200.0,
        "description": "Phone EMI",
        "date": "2026-08-24",
    }, headers=auth_headers)
    assert resp2.status_code == status.HTTP_201_CREATED

    # List EMIs
    list_resp = client.get("/emi", headers=auth_headers)
    assert list_resp.status_code == status.HTTP_200_OK
    assert list_resp.json()["total"] == 2

    # Filter by platform
    gpay_resp = client.get("/emi?platform=gpay", headers=auth_headers)
    assert gpay_resp.json()["total"] == 1
    assert gpay_resp.json()["items"][0]["amount"] == 300.0
