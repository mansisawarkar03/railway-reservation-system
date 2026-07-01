from email_service import send_email

result = send_email(
    "mansisawarkar03@gmail.com",  
    "Test Email from Railway System",
    "This is a test email! If you receive this, email is working!"
)

if result:
    print("✅ Email sent successfully!")
else:
    print("❌ Email failed!")