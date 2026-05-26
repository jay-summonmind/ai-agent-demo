from __future__ import annotations

import smtplib
from email.message import EmailMessage

from app.core.config import settings
from app.schemas.ticket import TicketResponse


class MailService:
    def send_ticket_created(self, ticket: TicketResponse) -> None:
        if not ticket.email:
            return
        html = f"""
        <h2>EV Charger Support Ticket Created</h2>
        <p>Your ticket <strong>{ticket.ticket_id}</strong> has been created.</p>
        <p>Service: {ticket.service_type}</p>
        <p>Issue: {ticket.issue_type}</p>
        <p>Our support team will contact you shortly.</p>
        """
        self._send(ticket.email, f"Ticket {ticket.ticket_id} created", html)

    def send_invoice(self, email: str, amount: str = "INR 2,999") -> None:
        html = f"<h2>Extended Warranty Invoice</h2><p>Amount payable: <strong>{amount}</strong></p><p>Payment link placeholder: https://payments.example/checkout</p>"
        self._send(email, "Extended warranty invoice", html)

    def _send(self, to_email: str, subject: str, html: str) -> None:
        message = EmailMessage()
        message["From"] = settings.smtp_from_email
        message["To"] = to_email
        message["Subject"] = subject
        message.set_content("Please view this email in an HTML-compatible client.")
        message.add_alternative(html, subtype="html")

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as smtp:
            if settings.smtp_user and settings.smtp_password:
                smtp.starttls()
                smtp.login(settings.smtp_user, settings.smtp_password)
            smtp.send_message(message)
