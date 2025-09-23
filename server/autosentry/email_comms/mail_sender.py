import smtplib
from email.mime.text import MIMEText

from dotenv import load_dotenv
import os
# Import the email modules we'll need
from email.message import EmailMessage
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
# from email.mime.text import MIMETextimport smtplib

load_dotenv()
sender = os.getenv("SENDER")
# recipient = os.getenv("RECEIPIENT")
app_password = os.getenv("APP_PASSWORD")

class EmailSender:
    def __init__(self, recipient: str):
        load_dotenv()
        self.sender = os.getenv("SENDER")  # Your Gmail
        self.password = os.getenv("APP_PASSWORD")  # App password
        self.recipient = recipient

    # send registration email
    def send_registration_email(self, username, user_email: str):
        print(f"Preparing to send registration email to {user_email}")
        msg = EmailMessage()
        msg['Subject'] = "Welcome to AutoSentry"
        msg['From'] = self.sender
        msg['To'] = user_email
        msg.set_content(f"Dear {username}, welcome to AutoSentry! We are excited to have you on board.")
        print(f"Sending registration email to {username} at {user_email}")
        try:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:  # Use SSL
                s.login(self.sender, self.password)
                s.send_message(msg)
            print(f"Registration email sent to {username} at {user_email}")
            return {"status": "Registration email sent successfully"}
        except Exception as e:
            print(f"Failed to send registration email: {str(e)}")
            return {"status": f"Failed to send registration email: {str(e)}"}

    def send_csv_scan_report(self, username, user_email, scan_url, csv_file, pdf_file):
        print("inside send_csv_scan_report")
        msg = MIMEMultipart()
        body_part = MIMEText(f"Dear {username}, your scan report for {scan_url} is ready", 'plain')
        msg['Subject'] = 'Scan report'
        msg['From'] = self.sender
        msg['To'] = user_email
        msg.attach(body_part)
        with open(csv_file, 'rb') as file_csv, open(pdf_file, 'rb') as file_pdf:
            msg.attach(MIMEApplication(file_csv.read(), Name=csv_file))
            msg.attach(MIMEApplication(file_pdf.read(), Name=pdf_file))
        try:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:  # Use SSL
                s.login(self.sender, self.password)
                s.send_message(msg)
            print(f"Registration email sent to {username} at {user_email}")
            return {"status": "Registration email sent successfully"}
        except Exception as e:
            print(f"Failed to send registration email: {str(e)}")
            return {"status": f"Failed to send registration email: {str(e)}"}