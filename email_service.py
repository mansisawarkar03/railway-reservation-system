import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os

load_dotenv()

SENDER = os.getenv('EMAIL_SENDER')
PASSWORD = os.getenv('EMAIL_PASSWORD')

def send_email(to_email, subject, body):
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER, PASSWORD)
        server.sendmail(SENDER, to_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False

# ─── EMAIL TEMPLATES ────────────────────────

def send_welcome_email(to_email, name):
    subject = "Welcome to Railway Reservation System! 🚂"
    body = f"""Dear {name},

Welcome to Railway Reservation System!

Your account has been successfully created.
You can now search trains, book tickets and manage your bookings.

Happy Travelling!
Railway Reservation System
"""
    send_email(to_email, subject, body)

def send_booking_confirmed_email(to_email, name, booking_id, train_name,
                                  from_station, to_station, journey_date,
                                  coach_type, coach_name, seat_number, fare):
    subject = f"Booking Confirmed! 🎉 Booking ID #{booking_id}"
    body = f"""Dear {name},

Your ticket has been CONFIRMED! ✅

Booking Details:
━━━━━━━━━━━━━━━━━━━━━━━━━
Booking ID   : #{booking_id}
Train        : {train_name}
From         : {from_station}
To           : {to_station}
Date         : {journey_date}
Class        : {coach_type}
Coach        : {coach_name}
Seat Number  : {seat_number}
Fare Paid    : ₹{fare}
Status       : CONFIRMED ✅
━━━━━━━━━━━━━━━━━━━━━━━━━

Please arrive at the station at least 30 minutes before departure.

Happy Travelling!
Railway Reservation System
"""
    send_email(to_email, subject, body)

def send_booking_waitlisted_email(to_email, name, booking_id, train_name,
                                   from_station, to_station, journey_date,
                                   coach_type, wl_no, fare):
    subject = f"Booking Waitlisted ⚠️ Booking ID #{booking_id}"
    body = f"""Dear {name},

Your booking has been placed on the WAITLIST.

Booking Details:
━━━━━━━━━━━━━━━━━━━━━━━━━
Booking ID   : #{booking_id}
Train        : {train_name}
From         : {from_station}
To           : {to_station}
Date         : {journey_date}
Class        : {coach_type}
Waitlist No  : WL/{wl_no}
Fare Paid    : ₹{fare}
Status       : WAITLISTED ⚠️
━━━━━━━━━━━━━━━━━━━━━━━━━

You will be automatically confirmed if a seat becomes available.
You will receive an email notification when your status changes.

Railway Reservation System
"""
    send_email(to_email, subject, body)

def send_cancellation_email(to_email, name, booking_id, train_name,
                             journey_date, refund):
    subject = f"Booking Cancelled — Refund ₹{refund} | Booking #{booking_id}"
    body = f"""Dear {name},

Your booking has been CANCELLED.

Cancellation Details:
━━━━━━━━━━━━━━━━━━━━━━━━━
Booking ID   : #{booking_id}
Train        : {train_name}
Date         : {journey_date}
Refund Amount: ₹{refund}
━━━━━━━━━━━━━━━━━━━━━━━━━

Your refund of ₹{refund} will be processed within 5-7 business days.

Railway Reservation System
"""
    send_email(to_email, subject, body)

def send_waitlist_promoted_email(to_email, name, booking_id, train_name,
                                  from_station, to_station, journey_date,
                                  coach_name, seat_number):
    subject = f"Congratulations! Ticket Confirmed 🎉 Booking #{booking_id}"
    body = f"""Dear {name},

Great news! Your waitlisted ticket has been CONFIRMED! ✅

Updated Booking Details:
━━━━━━━━━━━━━━━━━━━━━━━━━
Booking ID   : #{booking_id}
Train        : {train_name}
From         : {from_station}
To           : {to_station}
Date         : {journey_date}
Coach        : {coach_name}
Seat Number  : {seat_number}
Status       : CONFIRMED ✅
━━━━━━━━━━━━━━━━━━━━━━━━━

Please arrive at the station at least 30 minutes before departure.

Happy Travelling!
Railway Reservation System
"""
    send_email(to_email, subject, body)

def send_train_cancelled_email(to_email, name, booking_id, train_name,
                                journey_date, reason, refund):
    subject = f"Train Cancelled — Full Refund ₹{refund} | Booking #{booking_id}"
    body = f"""Dear {name},

We regret to inform you that your train has been CANCELLED.

Details:
━━━━━━━━━━━━━━━━━━━━━━━━━
Booking ID   : #{booking_id}
Train        : {train_name}
Date         : {journey_date}
Reason       : {reason}
Refund Amount: ₹{refund} (100% refund)
━━━━━━━━━━━━━━━━━━━━━━━━━

We sincerely apologize for the inconvenience.
Your full refund of ₹{refund} will be processed within 3-5 business days.

Railway Reservation System
"""
    send_email(to_email, subject, body)