"""
ShopMate - Email Service
Sends emails via SMTP. If SMTP is not configured, it simulates the send.
Reminder emails are built in the user's language (en / fa / fi).
"""
import html
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from flask import current_app
from config.database import execute
from app.utils.translations import get_text as t, normalize_language


def _log_email(user_id, recipient, subject, status, error_message=None):
    """Insert a row into email_delivery_log (never raises)."""
    try:
        execute(
            "INSERT INTO email_delivery_log (user_id, recipient, subject, status, error_message) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, recipient, subject, status, error_message)
        )
    except Exception:
        current_app.logger.exception("Could not write email_delivery_log row")


def send_email(user_id, recipient, subject, html_body):
    """Send an email via SMTP, or simulate if SMTP is not configured."""
    cfg = current_app.config
    smtp_host = (cfg.get("SMTP_HOST") or "").strip()
    smtp_port = cfg.get("SMTP_PORT", 587)
    smtp_user = (cfg.get("SMTP_USER") or "").strip()
    smtp_pass = (cfg.get("SMTP_PASSWORD") or "").strip()
    smtp_from = (cfg.get("SMTP_FROM") or "").strip() or smtp_user

    # --- Simulation mode ---
    if not smtp_host or not smtp_user:
        current_app.logger.info("[SIMULATED EMAIL] to=%s subject=%s", recipient, subject)
        _log_email(user_id, recipient, subject, "sent", "SIMULATED (no SMTP configured)")
        return True

    # --- Real SMTP ---
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = smtp_from
        msg["To"] = recipient
        msg.attach(MIMEText(html_body, "html", "utf-8"))

        if smtp_port == 465:
            server_ctx = smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15)
        else:
            server_ctx = smtplib.SMTP(smtp_host, smtp_port, timeout=15)
        with server_ctx as server:
            if smtp_port != 465:
                server.starttls()
            server.login(smtp_user, smtp_pass)
            server.sendmail(smtp_from, [recipient], msg.as_string())

        _log_email(user_id, recipient, subject, "sent")
        current_app.logger.info("Email sent to %s", recipient)
        return True

    except Exception as e:
        _log_email(user_id, recipient, subject, "failed", str(e)[:500])
        current_app.logger.error("Email failed to %s: %s", recipient, e)
        return False


def build_reminder_email(user_name, items, lang="en"):
    """Build the HTML body of the weekly reminder email in `lang`."""
    lang = normalize_language(lang)
    direction = "rtl" if lang == "fa" else "ltr"
    align = "right" if lang == "fa" else "left"

    rows = ""
    for item in items:
        quantity = item["quantity"]
        try:
            quantity = ("%f" % float(quantity)).rstrip("0").rstrip(".")
        except (TypeError, ValueError):
            quantity = str(quantity)
        unit = t("unit_" + str(item["unit"]), lang) if item.get("unit") else ""
        rows += (
            "<tr>"
            f'<td style="padding: 8px 12px; border-bottom: 1px solid #e2e8f0;">'
            f'{html.escape(str(item["name"]))}</td>'
            f'<td style="padding: 8px 12px; border-bottom: 1px solid #e2e8f0;">'
            f"{html.escape(quantity)} {html.escape(unit)}</td>"
            "</tr>"
        )

    if not rows:
        rows = (
            '<tr><td colspan="2" style="padding: 12px; text-align:center; '
            f'color:#64748b;">{html.escape(t("email_no_items", lang))}</td></tr>'
        )

    return f"""
    <html lang="{lang}" dir="{direction}">
      <body style="font-family: Arial, sans-serif; background: #f8fafc; padding: 24px;">
        <div style="max-width: 600px; margin: 0 auto; background: #ffffff; border-radius: 12px; padding: 32px; box-shadow: 0 4px 12px rgba(0,0,0,0.06);">
          <h1 style="color: #6366f1; font-size: 22px; margin-bottom: 8px;">🛒 {html.escape(t("email_heading", lang))}</h1>
          <p style="color: #334155;">{html.escape(t("email_hello", lang).format(name=user_name or ""))}</p>
          <p style="color: #334155;">{html.escape(t("email_intro", lang))}</p>
          <table style="width: 100%; border-collapse: collapse; margin: 16px 0;">
            <thead>
              <tr style="background: #f1f5f9;">
                <th style="padding: 8px 12px; text-align: {align}; font-size: 13px; color: #475569;">{html.escape(t("item_name", lang))}</th>
                <th style="padding: 8px 12px; text-align: {align}; font-size: 13px; color: #475569;">{html.escape(t("quantity", lang))}</th>
              </tr>
            </thead>
            <tbody>{rows}</tbody>
          </table>
          <p style="color: #64748b; font-size: 13px;">{html.escape(t("email_signoff", lang))}</p>
        </div>
      </body>
    </html>
    """
