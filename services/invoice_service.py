from datetime import datetime
from db.database import get_connection
from services.pdf_generator import generate_invoice_pdf


def save_invoice(customer, service, phone, paid_amount, payment_mode):
    conn = get_connection()
    cur = conn.cursor()

    invoice_no = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    cur.execute("""
        INSERT INTO invoices (
            invoice_no,
            customer_name,
            service_type,
            phone,
            paid_amount,
            payment_mode,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        invoice_no,
        customer,
        service,
        phone,
        paid_amount,
        payment_mode,
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()

    generate_invoice_pdf(invoice_no, customer, service, phone, paid_amount)
