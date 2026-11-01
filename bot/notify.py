"""Email notifier."""
import os, smtplib
from email.message import EmailMessage

def send(subject, body):
    host = os.environ.get("SMTP_HOST"); port = int(os.environ.get("SMTP_PORT","587"))
    user = os.environ.get("SMTP_USER"); pwd = os.environ.get("SMTP_PASS")
    to = os.environ.get("NOTIFY_EMAIL")
    if not (host and user and pwd and to):
        print(f"[notify] {subject}\n{body}")
        return False
    try:
        msg = EmailMessage(); msg["Subject"]=subject; msg["From"]=user; msg["To"]=to; msg.set_content(body)
        with smtplib.SMTP(host, port) as s:
            s.starttls(); s.login(user, pwd); s.send_message(msg)
        return True
    except Exception as e:
        print("email failed:", e)
        return False
