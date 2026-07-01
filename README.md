# 🚂 Railway Reservation System

A full-stack Railway Reservation System built with **Python** and **MySQL**, simulating real-world train booking operations similar to IRCTC.

---

## 📌 Features

- **User Authentication** — Register and login with SHA256 hashed passwords
- **Train Search** — Search trains between stations with date validation
- **Ticket Booking** — ACID-compliant booking with automatic seat allocation
- **Dynamic Fare Calculation** — Fare calculated using MySQL stored procedure based on distance and coach class
- **Waitlist Management** — Automatic waitlist promotion when a confirmed booking is cancelled
- **Email Notifications** — Booking confirmation, waitlist updates, and cancellation emails
- **Admin Panel** — View all bookings, passengers, revenue reports, cancel trains, add new trains
- **Cancel Booking** — 80% refund for passenger cancellations
- **Train Cancellation** — 100% refund for admin-initiated train cancellations

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.14 |
| Database | MySQL 8.0 |
| UI | Tkinter |
| Email | Python smtplib (Gmail SMTP) |
| Security | SHA256 password hashing, python-dotenv |

---

## 🗃️ Database Design

- **11 tables** normalized to **3NF**
- Stored Procedure for fare calculation
- View for ticket details (joins 5 tables)
- Improved Waitlist table design with train_id and journey_date for direct lookup

### Tables
| Table | Purpose |
|---|---|
| Station | All railway stations |
| Train | Train details |
| Route | Stops for each train in order |
| Coach | Coaches per train |
| Seat | Individual seats per coach |
| Passenger | Registered users |
| Booking | All ticket bookings |
| Seat_Allocation | Seat assigned to each booking |
| Waitlist | Queue for full trains |
| Payment | Payment records |
| Cancellation | Cancellation and refund records |

---

## ⚙️ Key Concepts Used

- **Transactions (ACID)** — Booking, cancellation, and waitlist promotion handled atomically
- **Stored Procedure** — CalculateFare calculates fare based on distance x rate per km
- **View** — Ticket_Details joins 5 tables for complete booking information
- **Normalization** — Schema normalized to 3NF to eliminate redundancy
- **Waitlist Promotion** — Handled in Python within the same transaction

---

## 📊 Admin Panel Features

- View all bookings with coach type and status
- View all registered passengers
- Revenue report per train with total revenue
- Cancel entire train with 100% refund to all passengers
- Add new trains to the system

---

## 🚀 Setup Instructions

### Prerequisites
- Python 3.11+
- MySQL 8.0
- MySQL Workbench

### Installation

**1. Clone the repository**
```
git clone https://github.com/mansisawarkar03/railway-reservation-system.git
cd railway-reservation-system
```

**2. Install dependencies**
```
pip install mysql-connector-python python-dotenv
```

**3. Create .env file in project root**
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=railway_db
EMAIL_SENDER=your_gmail@gmail.com
EMAIL_PASSWORD=your_gmail_app_password
```

**4. Set up database**
- Open MySQL Workbench
- Run schema.sql to create all tables
- Insert sample data

**5. Run the application**
```
python main.py
```

### Admin Login
```
Username: admin
Password: admin123
```

---

## 📁 Project Structure

```
railway_reservation_system/
├── main.py              # UI screens (Tkinter)
├── queries.py           # All database queries
├── db_connection.py     # MySQL connection handler
├── email_service.py     # Email notification templates
├── schema.sql           # Database schema
├── .env                 # Environment variables (not uploaded)
├── .gitignore           # Git ignore file
└── README.md            # Project documentation
```

---

## 🔄 System Flow

```
User Registers / Logs in
        ↓
Search Train (From → To → Date)
        ↓
Select Train and Coach Class
        ↓
Seats Available?
   YES → Seat Assigned → Payment → Confirmed ✅ → Email Sent 📧
   NO  → Waitlisted ⚠️ → Email Sent 📧
        ↓
Someone Cancels → WL/1 Auto-Promoted → Email Sent 📧
```

---

## 👩‍💻 Author

**Mansi Sawarkar**  
Second Year Computer Science Student
