import os
import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas


STORAGE_DOCS_DIR = "backend/storage/generated_pdfs"
os.makedirs(STORAGE_DOCS_DIR, exist_ok=True)


def generate_sanction_letter_pdf(
    application,
    approval,
    society_name: str,
    crop_type: str,
    cultivated_area: float,
) -> str:
    """Generate a formal downloadable PDF Sanction Letter for an approved crop loan."""
    os.makedirs(STORAGE_DOCS_DIR, exist_ok=True)
    file_name = f"sanction_letter_{application.application_id}.pdf"
    file_path = os.path.join(STORAGE_DOCS_DIR, file_name)

    c = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4

    # Header bar
    c.setFillColor(colors.HexColor("#064e3b"))
    c.rect(0, height - 36 * mm, width, 36 * mm, fill=True, stroke=False)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(20 * mm, height - 16 * mm, society_name.upper())
    c.setFont("Helvetica", 10)
    c.drawString(20 * mm, height - 23 * mm, "Karnataka Co-operative Societies Act, 1959 & KCC Lending Framework")
    c.drawString(20 * mm, height - 29 * mm, "OFFICIAL CROP LOAN SANCTION LETTER")

    # Reference row
    y = height - 48 * mm
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(20 * mm, y, f"Application ID: {application.application_id}")
    c.drawRightString(width - 20 * mm, y, f"Approval Date: {approval.approved_at.strftime('%Y-%m-%d %H:%M UTC')}")

    y -= 8 * mm
    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    c.line(20 * mm, y, width - 20 * mm, y)

    # Applicant details
    y -= 10 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, "1. Borrower / Member Details")
    c.setFont("Helvetica", 10)
    details = [
        ("Applicant Name:", application.applicant_name),
        ("Member ID:", application.member_id or "Registered Farmer Member"),
        ("Aadhaar (Masked):", application.aadhaar_masked or "Verified"),
        ("Location:", f"{application.village}, {application.taluk} Taluk, {application.district} District"),
        ("Survey Number & Land:", f"Sy No. {application.survey_number} | Total: {application.land_area_acres} Acres"),
        ("Crop & Cultivated Area:", f"{crop_type} ({cultivated_area} Acres)"),
    ]
    for label, val in details:
        y -= 6.5 * mm
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(24 * mm, y, label)
        c.setFont("Helvetica", 9.5)
        c.drawString(72 * mm, y, str(val))

    # Sanction Financial Terms
    y -= 12 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, "2. Sanctioned Loan Terms")
    terms = [
        ("Requested Amount:", f"INR {application.requested_amount:,.2f}"),
        ("Recommended Assessment:", f"INR {approval.recommended_amount:,.2f}"),
        ("Sanctioned Amount:", f"INR {approval.sanctioned_amount:,.2f}"),
        ("Interest Rate:", f"{approval.interest_rate:.2f}% per annum"),
        ("Repayment Period:", f"{approval.repayment_period_months} Months"),
        ("Repayment Conditions:", approval.repayment_conditions or "Repayment post-harvest as per KCC norms."),
        ("Officer Remarks:", approval.approval_remarks or "Verified and sanctioned by Authorized Officer."),
    ]
    for label, val in terms:
        y -= 6.5 * mm
        c.setFont("Helvetica-Bold", 9.5)
        c.drawString(24 * mm, y, label)
        c.setFont("Helvetica", 9.5)
        c.drawString(72 * mm, y, str(val)[:85])

    # Statutory First Charge Notice (Section 32)
    y -= 14 * mm
    c.setFillColor(colors.HexColor("#f1f5f9"))
    c.rect(20 * mm, y - 22 * mm, width - 40 * mm, 24 * mm, fill=True, stroke=False)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(24 * mm, y - 5 * mm, "Statutory Notice (Section 32 - Karnataka Co-operative Societies Act, 1959):")
    c.setFont("Helvetica", 8.5)
    c.drawString(24 * mm, y - 12 * mm, "This crop loan carries a statutory first charge on the standing crop and produce declared above.")
    c.drawString(24 * mm, y - 17 * mm, "Disbursement occurs separately upon verification of bank account and release authorization.")

    # Officer Sign-off
    y -= 36 * mm
    c.setFont("Helvetica-Bold", 10)
    c.drawString(20 * mm, y, f"Authorized Officer: {approval.officer_name} (ID: {approval.officer_id}, Role: {approval.officer_role.upper()})")
    y -= 6 * mm
    c.setFont("Helvetica", 8.5)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawString(20 * mm, y, f"Generated electronically on {datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')} | Society ID: {application.society_id}")

    c.showPage()
    c.save()
    return file_path


def generate_demo_transaction_receipt_pdf(
    transaction,
    account,
    application,
) -> str:
    """
    Generate a downloadable PDF receipt for a SIMULATED demo bank disbursement.
    Clearly labels the transaction as DEMO / SIMULATION.
    """
    os.makedirs(STORAGE_DOCS_DIR, exist_ok=True)
    file_name = f"demo_receipt_{transaction.transaction_id}.pdf"
    file_path = os.path.join(STORAGE_DOCS_DIR, file_name)

    c = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4

    # Banner clearly marking DEMO / SIMULATION
    c.setFillColor(colors.HexColor("#b45309"))
    c.rect(0, height - 38 * mm, width, 38 * mm, fill=True, stroke=False)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(20 * mm, height - 15 * mm, "DEMO / SIMULATION BANKING RECEIPT")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(20 * mm, height - 22 * mm, "ACADEMIC PROJECT SIMULATION - NOT AN ACTUAL BANK TRANSFER")
    c.setFont("Helvetica", 9.5)
    c.drawString(20 * mm, height - 29 * mm, f"{account.bank_name} | IFSC: {account.ifsc_code}")

    y = height - 52 * mm
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, f"Simulated Transaction ID: {transaction.transaction_id}")
    y -= 7 * mm
    c.setFont("Helvetica", 9.5)
    c.drawString(20 * mm, y, f"Timestamp: {transaction.created_at.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    c.drawRightString(width - 20 * mm, y, "Mode: DEMO / SIMULATION")

    y -= 8 * mm
    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    c.line(20 * mm, y, width - 20 * mm, y)

    rows = [
        ("Loan Application ID:", application.application_id if application else "N/A"),
        ("Account Holder:", account.account_holder_name),
        ("Masked Account Number:", account.account_number_masked),
        ("Transaction Type:", transaction.transaction_type),
        ("Previous Demo Balance:", f"INR {transaction.previous_balance:,.2f}"),
        ("Simulated Loan Credit:", f"INR {transaction.amount:,.2f}"),
        ("New Demo Balance:", f"INR {transaction.new_balance:,.2f}"),
        ("Description:", transaction.description),
    ]
    for label, val in rows:
        y -= 8 * mm
        c.setFont("Helvetica-Bold", 10)
        c.drawString(24 * mm, y, label)
        c.setFont("Helvetica", 10)
        c.drawString(76 * mm, y, str(val)[:75])

    y -= 18 * mm
    c.setFillColor(colors.HexColor("#fef3c7"))
    c.rect(20 * mm, y - 16 * mm, width - 40 * mm, 18 * mm, fill=True, stroke=False)
    c.setFillColor(colors.HexColor("#78350f"))
    c.setFont("Helvetica-Bold", 9)
    c.drawString(24 * mm, y - 5 * mm, "IMPORTANT SIMULATION DISCLAIMER:")
    c.setFont("Helvetica", 8.5)
    c.drawString(24 * mm, y - 11 * mm, "This receipt records a fictional demo account credit for MCA demonstration purposes only.")

    c.showPage()
    c.save()
    return file_path
