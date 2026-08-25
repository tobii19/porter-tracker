from fastapi import status


def test_reports_and_exports(client, auth_headers):
    # Add income
    client.post("/income", json={"amount": 45000, "source": "porter", "date": "2026-08-20"}, headers=auth_headers)

    # Add expenses
    client.post("/expense", json={"category": "chai_nasto", "amount": 2500, "payment_method": "cash", "date": "2026-08-20"}, headers=auth_headers)
    client.post("/expense", json={"category": "petrol", "amount": 7000, "payment_method": "porter_online", "date": "2026-08-21"}, headers=auth_headers)
    client.post("/expense", json={"category": "other", "amount": 1000, "payment_method": "porter_cash", "date": "2026-08-22"}, headers=auth_headers)

    # Add EMI
    client.post("/emi", json={"platform": "gpay", "amount": 3000, "date": "2026-08-20"}, headers=auth_headers)
    client.post("/emi", json={"platform": "bharatpay", "amount": 2000, "date": "2026-08-20"}, headers=auth_headers)

    # 1. Category report
    cat_resp = client.get("/reports/categories", headers=auth_headers)
    assert cat_resp.status_code == status.HTTP_200_OK
    assert cat_resp.json()["chai_nasto"] == 2500.0
    assert cat_resp.json()["petrol"] == 7000.0
    assert cat_resp.json()["other"] == 1000.0

    # 2. Income vs Expense report
    ie_resp = client.get("/reports/income-expense", headers=auth_headers)
    assert ie_resp.status_code == status.HTTP_200_OK
    assert ie_resp.json()["income"] == 45000.0
    assert ie_resp.json()["expense"] == 10500.0
    assert ie_resp.json()["emi"] == 5000.0
    assert ie_resp.json()["net"] == 29500.0

    # 3. Payment Method report
    pm_resp = client.get("/reports/payment-method", headers=auth_headers)
    assert pm_resp.status_code == status.HTTP_200_OK
    assert pm_resp.json()["cash"] == 2500.0
    assert pm_resp.json()["porter_online"] == 7000.0
    assert pm_resp.json()["porter_cash"] == 1000.0

    # 4. Date Range report
    dr_resp = client.get("/reports/date-range?start_date=2026-08-01&end_date=2026-08-24", headers=auth_headers)
    assert dr_resp.status_code == status.HTTP_200_OK
    assert dr_resp.json()["total_income"] == 45000.0
    assert dr_resp.json()["total_expense"] == 10500.0
    assert dr_resp.json()["total_emi"] == 5000.0
    assert dr_resp.json()["net_earnings"] == 29500.0

    # 5. Excel Export
    excel_resp = client.get("/reports/export-excel", headers=auth_headers)
    assert excel_resp.status_code == status.HTTP_200_OK
    assert "spreadsheetml" in excel_resp.headers["content-type"]
    assert len(excel_resp.content) > 0

    # 6. PDF Export
    pdf_resp = client.get("/reports/export-pdf", headers=auth_headers)
    assert pdf_resp.status_code == status.HTTP_200_OK
    assert "pdf" in pdf_resp.headers["content-type"]
    assert len(pdf_resp.content) > 0
