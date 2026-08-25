import io
from datetime import date
from typing import Dict, Any, Optional
from sqlalchemy import func, extract
from sqlalchemy.orm import Session
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from app.models.income import Income
from app.models.expense import Expense
from app.models.emi import EMIPayment
from app.models.daily_record import DailyRecord
from app.services.dashboard import get_dashboard_summary


def get_category_report(db: Session, user_id: int) -> Dict[str, Any]:
    """Breakdown of expenses grouped by category."""
    rows = (
        db.query(Expense.category, func.sum(Expense.amount).label("total"))
        .filter(Expense.user_id == user_id)
        .group_by(Expense.category)
        .all()
    )
    categories = {category: float(total) for category, total in rows}
    
    return {
        "chai_nasto": categories.get("chai_nasto", 0.0),
        "petrol": categories.get("petrol", 0.0),
        "other": categories.get("other", 0.0),
        "gpay": categories.get("gpay", 0.0),
        "bharatpay": categories.get("bharatpay", categories.get("bharatpe", 0.0)),
        "categories": categories,
    }


def get_income_expense_report(db: Session, user_id: int) -> Dict[str, float]:
    """Summary of overall income, expenses, EMI, and net earnings."""
    total_income = (
        db.query(func.coalesce(func.sum(Income.amount), 0.0))
        .filter(Income.user_id == user_id)
        .scalar()
        or 0.0
    )
    total_expense = (
        db.query(func.coalesce(func.sum(Expense.amount), 0.0))
        .filter(Expense.user_id == user_id)
        .scalar()
        or 0.0
    )
    total_emi = (
        db.query(func.coalesce(func.sum(EMIPayment.amount), 0.0))
        .filter(EMIPayment.user_id == user_id)
        .scalar()
        or 0.0
    )
    net = float(total_income) - float(total_expense) - float(total_emi)

    return {
        "income": float(total_income),
        "expense": float(total_expense),
        "emi": float(total_emi),
        "net": float(net),
    }


def get_payment_method_report(db: Session, user_id: int) -> Dict[str, Any]:
    """Breakdown of expenses grouped by payment method."""
    rows = (
        db.query(Expense.payment_method, func.sum(Expense.amount).label("total"))
        .filter(Expense.user_id == user_id)
        .group_by(Expense.payment_method)
        .all()
    )
    methods = {method: float(total) for method, total in rows}

    return {
        "cash": methods.get("cash", 0.0),
        "gpay": methods.get("gpay", 0.0),
        "bharatpay": methods.get("bharatpay", methods.get("bharatpe", 0.0)),
        "porter_cash": methods.get("porter_cash", 0.0),
        "porter_online": methods.get("porter_online", 0.0),
        "payment_methods": methods,
    }


def get_date_range_report(
    db: Session,
    user_id: int,
    start_date: date,
    end_date: date,
) -> Dict[str, Any]:
    """Summary and breakdowns for a specific date range."""
    summary = get_dashboard_summary(db, user_id, start_date=start_date, end_date=end_date)
    
    cat_rows = (
        db.query(Expense.category, func.sum(Expense.amount).label("total"))
        .filter(
            Expense.user_id == user_id,
            Expense.date >= start_date,
            Expense.date <= end_date,
        )
        .group_by(Expense.category)
        .all()
    )
    category_dict = {cat: float(tot) for cat, tot in cat_rows}

    pm_rows = (
        db.query(Expense.payment_method, func.sum(Expense.amount).label("total"))
        .filter(
            Expense.user_id == user_id,
            Expense.date >= start_date,
            Expense.date <= end_date,
        )
        .group_by(Expense.payment_method)
        .all()
    )
    pm_dict = {pm: float(tot) for pm, tot in pm_rows}

    return {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "total_income": summary.total_income,
        "total_expense": summary.total_expenses,
        "total_emi": summary.total_emi,
        "net_earnings": summary.net_earnings,
        "expenses_by_category": category_dict,
        "expenses_by_payment_method": pm_dict,
    }


def generate_excel_report(
    db: Session,
    user_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> io.BytesIO:
    """Generate a multi-sheet formatted Excel workbook with date-wise daily records, summary KPIs, and raw transactions."""
    wb = Workbook()

    header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    total_fill = PatternFill(start_color="059669", end_color="059669", fill_type="solid")
    total_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    kpi_title_font = Font(name="Calibri", size=14, bold=True, color="1E3A8A")
    bold_font = Font(name="Calibri", size=11, bold=True)
    border_thin = Border(
        left=Side(style='thin', color='D1D5DB'),
        right=Side(style='thin', color='D1D5DB'),
        top=Side(style='thin', color='D1D5DB'),
        bottom=Side(style='thin', color='D1D5DB'),
    )

    # 1. Sheet 1: Daily Date-Wise Entries (Main Report Sheet)
    ws_daily = wb.active
    ws_daily.title = "Daily Date-Wise Entries"

    headers_daily = [
        "Date", "Total Porter (₹)", "Porter Cash (₹)", "Porter Online (₹)",
        "Chai Nasto (₹)", "Petrol (₹)", "Porter Net (₹)",
        "Paytm/GPay (₹)", "Paytm EMI (₹)", "BharatPe (₹)", "BharatPe EMI (₹)", "Daily Saving (₹)",
        "Total Income (₹)", "Total Expenses (₹)", "Total EMI (₹)", "Net Total (₹)", "Notes"
    ]
    ws_daily.append(headers_daily)
    for col_idx in range(1, len(headers_daily) + 1):
        cell = ws_daily.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    q_records = db.query(DailyRecord).filter(DailyRecord.user_id == user_id)
    if start_date:
        q_records = q_records.filter(DailyRecord.date >= start_date)
    if end_date:
        q_records = q_records.filter(DailyRecord.date <= end_date)
    
    records = q_records.order_by(DailyRecord.date.desc()).all()

    totals = [0.0] * 15

    for rec in records:
        row_vals = [
            rec.date.isoformat() if hasattr(rec.date, 'isoformat') else str(rec.date),
            float(rec.total_porter or 0.0),
            float(rec.porter_cash or 0.0),
            float(rec.porter_online or 0.0),
            float(rec.chai_nasto or 0.0),
            float(rec.petrol or 0.0),
            float(rec.porter_net or 0.0),
            float(rec.paytm or 0.0),
            float(rec.paytm_emi or 0.0),
            float(rec.bharatpay or 0.0),
            float(rec.bharatpay_emi or 0.0),
            float(rec.daily_saving or 0.0),
            float(rec.total_income or 0.0),
            float(rec.total_expenses or 0.0),
            float(rec.total_emi or 0.0),
            float(rec.net_total or 0.0),
            rec.notes or "",
        ]
        ws_daily.append(row_vals)
        for i in range(1, 16):
            totals[i - 1] += row_vals[i]

        for col_idx in range(1, len(row_vals) + 1):
            cell = ws_daily.cell(row=ws_daily.max_row, column=col_idx)
            cell.border = border_thin

    # GRAND TOTAL ROW
    grand_row = ["GRAND TOTAL"] + totals + [""]
    ws_daily.append(grand_row)
    for col_idx in range(1, len(grand_row) + 1):
        cell = ws_daily.cell(row=ws_daily.max_row, column=col_idx)
        cell.fill = total_fill
        cell.font = total_font
        cell.border = border_thin
        if 1 < col_idx < 17:
            cell.number_format = "₹#,##0.00"

    for col in ws_daily.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = col[0].column_letter
        ws_daily.column_dimensions[col_letter].width = max(max_len + 3, 14)

    # 2. Sheet 2: Financial KPI Summary
    ws_summary = wb.create_sheet(title="Financial Summary")
    ws_summary.merge_cells("A1:D1")
    ws_summary["A1"] = "PORTER FINANCE - EXECUTIVE SUMMARY"
    ws_summary["A1"].font = kpi_title_font
    ws_summary["A1"].alignment = Alignment(horizontal="center", vertical="center")
    
    summary_data = get_dashboard_summary(db, user_id, start_date=start_date, end_date=end_date)
    
    kpis = [
        ("Metric", "Amount (₹)"),
        ("Total Porter Income", summary_data.total_porter),
        ("Total Expenses", summary_data.total_expenses),
        ("Total EMI Payments", summary_data.total_emi),
        ("Total Spent (Expenses + EMI)", summary_data.total_spent),
        ("Net Earnings", summary_data.net_earnings),
        ("Chai Nasto", summary_data.chai_nasto),
        ("Petrol", summary_data.petrol),
        ("Porter Cash", summary_data.porter_cash),
        ("Porter Online", summary_data.porter_online),
        ("GPay / Paytm Earnings", summary_data.gpay),
        ("BharatPe Earnings", summary_data.bharatpay),
        ("GPay / Paytm EMI", summary_data.gpay_emi),
        ("BharatPe EMI", summary_data.bharatpay_emi),
    ]

    for row_idx, (kpi_name, kpi_val) in enumerate(kpis, start=3):
        cell_a = ws_summary.cell(row=row_idx, column=1, value=kpi_name)
        cell_b = ws_summary.cell(row=row_idx, column=2, value=kpi_val)
        if row_idx == 3:
            cell_a.fill = header_fill
            cell_a.font = header_font
            cell_b.fill = header_fill
            cell_b.font = header_font
        else:
            cell_a.border = border_thin
            cell_b.border = border_thin
            if kpi_name in ["Total Porter Income", "Total Expenses", "Total EMI Payments", "Net Earnings"]:
                cell_a.font = bold_font
                cell_b.font = bold_font

    ws_summary.column_dimensions["A"].width = 32
    ws_summary.column_dimensions["B"].width = 20

    # 3. Sheet 3: Individual Transactions
    ws_tx = wb.create_sheet(title="All Transactions")
    headers_tx = ["Date", "Type", "Category / Platform", "Amount (₹)", "Payment Method", "Description"]
    ws_tx.append(headers_tx)
    for col_idx, _ in enumerate(headers_tx, start=1):
        cell = ws_tx.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    incomes_q = db.query(Income).filter(Income.user_id == user_id)
    expenses_q = db.query(Expense).filter(Expense.user_id == user_id)
    emis_q = db.query(EMIPayment).filter(EMIPayment.user_id == user_id)
    
    if start_date:
        incomes_q = incomes_q.filter(Income.date >= start_date)
        expenses_q = expenses_q.filter(Expense.date >= start_date)
        emis_q = emis_q.filter(EMIPayment.date >= start_date)
    if end_date:
        incomes_q = incomes_q.filter(Income.date <= end_date)
        expenses_q = expenses_q.filter(Expense.date <= end_date)
        emis_q = emis_q.filter(EMIPayment.date <= end_date)

    transactions = []
    for inc in incomes_q.all():
        transactions.append((inc.date, "Income", inc.source, inc.amount, "-", inc.description or ""))
    for exp in expenses_q.all():
        transactions.append((exp.date, "Expense", exp.category, exp.amount, exp.payment_method, exp.description or ""))
    for emi in emis_q.all():
        transactions.append((emi.date, "EMI", emi.platform, emi.amount, "Online/Bank", emi.description or ""))

    transactions.sort(key=lambda x: x[0], reverse=True)

    for tx in transactions:
        row_vals = [tx[0].isoformat() if hasattr(tx[0], 'isoformat') else str(tx[0]), tx[1], tx[2], tx[3], tx[4], tx[5]]
        ws_tx.append(row_vals)
        for col_idx in range(1, len(row_vals) + 1):
            ws_tx.cell(row=ws_tx.max_row, column=col_idx).border = border_thin

    ws_tx.column_dimensions["A"].width = 15
    ws_tx.column_dimensions["B"].width = 15
    ws_tx.column_dimensions["C"].width = 25
    ws_tx.column_dimensions["D"].width = 15
    ws_tx.column_dimensions["E"].width = 20
    ws_tx.column_dimensions["F"].width = 35

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def generate_pdf_report(
    db: Session,
    user_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> io.BytesIO:
    """Generate a clean PDF report summarizing financial metrics and date-wise daily breakdown with grand total."""
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        name="ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1e3a8a"),
        alignment=1, # Center
    )
    
    subtitle_style = ParagraphStyle(
        name="ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#4b5563"),
        alignment=1,
    )

    section_style = ParagraphStyle(
        name="SectionHeader",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=10,
        spaceAfter=6,
    )

    story = []
    story.append(Paragraph("PORTER INCOME & EXPENSE REPORT", title_style))
    
    date_str = f"Date Range: {start_date or 'All Time'} to {end_date or 'Present'}"
    story.append(Paragraph(date_str, subtitle_style))
    story.append(Spacer(1, 10))

    summary = get_dashboard_summary(db, user_id, start_date=start_date, end_date=end_date)
    
    kpi_data = [
        ["Financial Metric", "Amount (₹)", "Financial Metric", "Amount (₹)"],
        ["Total Porter Earnings", f"₹ {summary.total_porter:,.2f}", "Chai / Nasto", f"₹ {summary.chai_nasto:,.2f}"],
        ["Total Daily Expenses", f"₹ {summary.total_expenses:,.2f}", "Petrol", f"₹ {summary.petrol:,.2f}"],
        ["Total EMI Payments", f"₹ {summary.total_emi:,.2f}", "Porter Cash Balance", f"₹ {summary.porter_cash:,.2f}"],
        ["Total Spent (Expense+EMI)", f"₹ {summary.total_spent:,.2f}", "Porter Online Balance", f"₹ {summary.porter_online:,.2f}"],
        ["NET EARNINGS", f"₹ {summary.net_earnings:,.2f}", "Shop Paytm / BharatPe", f"₹ {(summary.gpay + summary.bharatpay):,.2f}"],
    ]

    t_kpi = Table(kpi_data, colWidths=[150, 110, 160, 120])
    t_kpi.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9fafb")]),
        ('FONTNAME', (0, 5), (1, 5), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0, 5), (1, 5), colors.HexColor("#15803d")),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
    ]))
    story.append(t_kpi)
    story.append(Spacer(1, 15))

    story.append(Paragraph("📅 Daily Date-Wise Entries Breakdown", section_style))

    q_records = db.query(DailyRecord).filter(DailyRecord.user_id == user_id)
    if start_date:
        q_records = q_records.filter(DailyRecord.date >= start_date)
    if end_date:
        q_records = q_records.filter(DailyRecord.date <= end_date)
    records = q_records.order_by(DailyRecord.date.desc()).all()

    daily_table_data = [
        ["Date", "Porter (₹)", "Expenses (₹)", "Porter Net (₹)", "Paytm (₹)", "BharatPe (₹)", "EMIs (₹)", "Net Total (₹)"]
    ]

    tot_porter = 0.0
    tot_exp = 0.0
    tot_pnet = 0.0
    tot_paytm = 0.0
    tot_bp = 0.0
    tot_emi = 0.0
    tot_net = 0.0

    for rec in records:
        p = float(rec.total_porter or 0.0)
        e = float(rec.total_expenses or 0.0)
        pn = float(rec.porter_net or 0.0)
        ptm = float(rec.paytm or 0.0)
        bp = float(rec.bharatpay or 0.0)
        emi = float(rec.total_emi or 0.0)
        net = float(rec.net_total or 0.0)

        tot_porter += p
        tot_exp += e
        tot_pnet += pn
        tot_paytm += ptm
        tot_bp += bp
        tot_emi += emi
        tot_net += net

        daily_table_data.append([
            rec.date.isoformat() if hasattr(rec.date, 'isoformat') else str(rec.date),
            f"{p:,.2f}",
            f"{e:,.2f}",
            f"{pn:,.2f}",
            f"{ptm:,.2f}",
            f"{bp:,.2f}",
            f"{emi:,.2f}",
            f"{net:,.2f}",
        ])

    daily_table_data.append([
        "GRAND TOTAL",
        f"{tot_porter:,.2f}",
        f"{tot_exp:,.2f}",
        f"{tot_pnet:,.2f}",
        f"{tot_paytm:,.2f}",
        f"{tot_bp:,.2f}",
        f"{tot_emi:,.2f}",
        f"{tot_net:,.2f}",
    ])

    t_daily = Table(daily_table_data, colWidths=[70, 65, 65, 65, 65, 65, 65, 80])
    t_daily.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor("#f9fafb")]),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#059669")),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
    ]))
    story.append(t_daily)

    doc.build(story)
    output.seek(0)
    return output
