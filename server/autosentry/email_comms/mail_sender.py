import smtplib
from dotenv import load_dotenv
import os
# Import the email modules we'll need
from email.message import EmailMessage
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