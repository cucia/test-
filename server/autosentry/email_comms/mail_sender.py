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

    def send_csv_scan_report(self, username, user_email, scan_url, filename):
        print("inside send_csv_scan_report")
        # Create a multipart message
        msg = MIMEMultipart()
        body_part = MIMEText(f"Dear {username}, your scan report for {scan_url} is ready", 'plain')
        msg['Subject'] = 'Scan report'
        msg['From'] = self.sender
        msg['To'] = user_email
        # msg.set_content(f"Dear {username}, your scan report for {scan_url} is ready")
        # Add body to email
        msg.attach(body_part)
        # open and read the CSV file in binary
        with open(filename, 'rb') as file:
            # Attach the file with filename to the email
            msg.attach(MIMEApplication(file.read(), Name=filename))
        # Create SMTP object    smtp_obj = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        # Login to the server    smtp_obj.login(SMTP_USERNAME, SMTP_PASSWORD)
        # Convert the message to a string and send it
        # smtp_obj.sendmail(msg['From'], msg['To'], msg.as_string())
        # smtp_obj.quit()\
        try:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:  # Use SSL
                s.login(self.sender, self.password)
                s.send_message(msg)
            print(f"Registration email sent to {username} at {user_email}")
            return {"status": "Registration email sent successfully"}
        except Exception as e:
            print(f"Failed to send registration email: {str(e)}")
            return {"status": f"Failed to send registration email: {str(e)}"}