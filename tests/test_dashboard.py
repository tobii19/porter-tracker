from fastapi import status


def test_dashboard_business_example(client, auth_headers):
    """
    Test exact business example from specifications:
    Porter Earnings = ₹2,500
    Chai Nasto = ₹100
    Petrol = ₹500
    GPay = ₹250
    BharatPe = ₹150
    GPay EMI = ₹300
    BharatPe EMI = ₹200

    Expected:
    Total Income = ₹2,500
    Total Expenses = ₹1,000
    Total EMI = ₹500
    Total Spent = ₹1,500
    Net Earnings / Remaining Balance = ₹1,000
    """
    # 1. Add Income
    client.post("/income", json={
        "amount": 2500.0,
        "source": "porter",
        "description": "Full day Porter trips",
        "date": "2026-08-24",
    }, headers=auth_headers)

    # 2. Add Expenses
    client.post("/expense", json={"category": "chai_nasto", "amount": 100, "payment_method": "cash", "date": "2026-08-24"}, headers=auth_headers)
    client.post("/expense", json={"category": "petrol", "amount": 500, "payment_method": "cash", "date": "2026-08-24"}, headers=auth_headers)
    client.post("/expense", json={"category": "gpay", "amount": 250, "payment_method": "gpay", "date": "2026-08-24"}, headers=auth_headers)
    client.post("/expense", json={"category": "bharatpay", "amount": 150, "payment_method": "bharatpay", "date": "2026-08-24"}, headers=auth_headers)

    # 3. Add EMI Payments
    client.post("/emi", json={"platform": "gpay", "amount": 300, "date": "2026-08-24"}, headers=auth_headers)
    client.post("/emi", json={"platform": "bharatpay", "amount": 200, "date": "2026-08-24"}, headers=auth_headers)

    # 4. Check Overall Dashboard
    dash_resp = client.get("/dashboard", headers=auth_headers)
    assert dash_resp.status_code == status.HTTP_200_OK
    d = dash_resp.json()

    assert d["total_porter"] == 2500.0
    assert d["chai_nasto"] == 100.0
    assert d["petrol"] == 500.0
    assert d["gpay"] == 250.0
    assert d["bharatpay"] == 150.0
    assert d["gpay_emi"] == 300.0
    assert d["bharatpay_emi"] == 200.0
    assert d["total_income"] == 2500.0
    assert d["total_expenses"] == 1000.0
    assert d["total_emi"] == 500.0
    assert d["total_spent"] == 1500.0
    assert d["net_earnings"] == 1000.0

    # 5. Check Daily Dashboard for 2026-08-24
    daily_resp = client.get("/dashboard/daily?date=2026-08-24", headers=auth_headers)
    assert daily_resp.status_code == status.HTTP_200_OK
    daily = daily_resp.json()
    assert daily["date"] == "2026-08-24"
    assert daily["porter_income"] == 2500.0
    assert daily["chai_nasto"] == 100.0
    assert daily["petrol"] == 500.0
    assert daily["total_expense"] == 1000.0
    assert daily["total_emi"] == 500.0
    assert daily["net_income"] == 1000.0

    # 6. Check Monthly Dashboard for August 2026
    monthly_resp = client.get("/dashboard/monthly?month=8&year=2026", headers=auth_headers)
    assert monthly_resp.status_code == status.HTTP_200_OK
    m = monthly_resp.json()
    assert m["month"] == 8
    assert m["year"] == 2026
    assert m["total_porter"] == 2500.0
    assert m["total_expense"] == 1000.0
    assert m["total_emi"] == 500.0
    assert m["net_earnings"] == 1000.0
