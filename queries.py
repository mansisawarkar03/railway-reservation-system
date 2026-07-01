import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

import mysql.connector
from db_connection import get_connection

# ─── REGISTER ──────────────────────────────────────────
def register_passenger(name, email, phone, dob, gender, password):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Passenger (name, email, phone, dob, gender, password_hash)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (name, email, phone, dob, gender, hash_password(password)))
        conn.commit()
        return True, "Registered successfully!"
    except mysql.connector.IntegrityError:
        return False, "Email already registered!"
    finally:
        cursor.close()
        conn.close()

# ─── LOGIN ──────────────────────────────────────────────
def login_passenger(email, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT passenger_id, name FROM Passenger
        WHERE email = %s AND password_hash = %s
    """, (email, hash_password(password)))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result  # returns (passenger_id, name) or None

# ─── GET ALL STATIONS ────────────────────────────────────
def get_stations():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT station_id, station_name FROM Station")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

# ─── SEARCH TRAINS ──────────────────────────────────────
def search_trains(from_station_id, to_station_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT t.train_id, t.train_name, t.train_number,
            r1.departure_time AS departs,
            r2.arrival_time AS arrives
        FROM Train t
        JOIN Route r1 ON t.train_id = r1.train_id
        JOIN Route r2 ON t.train_id = r2.train_id
        WHERE r1.station_id = %s
          AND r2.station_id = %s
          AND r1.stop_number < r2.stop_number
    """, (from_station_id, to_station_id))
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

# ─── GET SEAT AVAILABILITY ───────────────────────────────
def get_available_seats(train_id, coach_type, journey_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM Seat s
        JOIN Coach c ON s.coach_id = c.coach_id
        WHERE c.train_id = %s
          AND c.coach_type = %s
          AND s.seat_id NOT IN (
            SELECT sa.seat_id FROM Seat_Allocation sa
            JOIN Booking b ON sa.booking_id = b.booking_id
            WHERE b.journey_date = %s
              AND b.status = 'Confirmed'
          )
    """, (train_id, coach_type, journey_date))
    result = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return result

# ─── CALCULATE FARE ─────────────────────────────────────
def calculate_fare(train_id, from_station, to_station, coach_type):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT ABS(r2.distance_from_origin - r1.distance_from_origin) 
            FROM Route r1, Route r2
            WHERE r1.train_id = %s AND r1.station_id = %s
              AND r2.train_id = %s AND r2.station_id = %s
        """, (train_id, from_station, train_id, to_station))
        
        row = cursor.fetchone()
        if not row:
            return 0
        
        distance = row[0]
        
        rates = {
            'Sleeper': 0.5,
            'AC_3Tier': 1.2,
            'AC_2Tier': 1.8,
            'AC_1Tier': 3.0,
            'General': 0.3
        }
        rate = rates.get(coach_type, 0.5)
        fare = round(distance * rate, 2)
        return fare
    except:
        return 0
    finally:
        cursor.close()
        conn.close()

# ─── GET AVAILABLE SEAT ID ───────────────────────────────
def get_available_seat_id(train_id, coach_type, journey_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.seat_id FROM Seat s
        JOIN Coach c ON s.coach_id = c.coach_id
        WHERE c.train_id = %s
          AND c.coach_type = %s
          AND s.seat_id NOT IN (
            SELECT sa.seat_id FROM Seat_Allocation sa
            JOIN Booking b ON sa.booking_id = b.booking_id
            WHERE b.journey_date = %s
              AND b.status = 'Confirmed'
          )
        LIMIT 1
    """, (train_id, coach_type, journey_date))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result[0] if result else None

# ─── BOOK TICKET ────────────────────────────────────────
def book_ticket(passenger_id, train_id, from_station, to_station, journey_date, coach_type, payment_method):
    
    if from_station == to_station:
        return False, "From and To stations cannot be same!", None, None
    conn = get_connection()
    cursor = conn.cursor()
    try:
        conn.start_transaction()

        # Calculate fare
        fare = calculate_fare(train_id, from_station, to_station, coach_type)

        # Check seat availability
        seat_id = get_available_seat_id(train_id, coach_type, journey_date)

        if seat_id:
            status = 'Confirmed'
        else:
            status = 'Waitlisted'

        # Insert booking
        cursor.execute("""
            INSERT INTO Booking (passenger_id, train_id, from_station, to_station,
                                 journey_date, status, total_fare, coach_type)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (passenger_id, train_id, from_station, to_station, journey_date, status, fare, coach_type))
        booking_id = cursor.lastrowid

        if status == 'Confirmed':
            # Allocate seat
            cursor.execute("""
                INSERT INTO Seat_Allocation (booking_id, seat_id)
                VALUES (%s, %s)
            """, (booking_id, seat_id))
        else:
            # Add to waitlist
            cursor.execute("""
                SELECT COUNT(*) + 1 FROM Waitlist
                WHERE train_id = %s AND journey_date = %s
            """, (train_id, journey_date))
            waitlist_no = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO Waitlist (booking_id, waitlist_no, train_id, journey_date)
                VALUES (%s, %s, %s, %s)
            """, (booking_id, waitlist_no, train_id, journey_date))

        # Insert payment
        cursor.execute("""
            INSERT INTO Payment (booking_id, amount, method, status)
            VALUES (%s, %s, %s, 'Success')
        """, (booking_id, fare, payment_method))

        conn.commit()
        return True, status, booking_id, fare

    except Exception as e:
        conn.rollback()
        return False, str(e), None, None
    finally:
        cursor.close()
        conn.close()

# ─── GET MY BOOKINGS ────────────────────────────────────
def get_my_bookings(passenger_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT b.booking_id, p.name, t.train_name, t.train_number,
               s1.station_name, s2.station_name,
               b.journey_date, b.status, b.total_fare,
               COALESCE(w.waitlist_no, 0) AS waitlist_no,
               COALESCE(c.coach_name, 'N/A') AS coach_name,
               COALESCE(s.seat_number, 'N/A') AS seat_number
        FROM Booking b
        JOIN Passenger p ON b.passenger_id = p.passenger_id
        JOIN Train t ON b.train_id = t.train_id
        JOIN Station s1 ON b.from_station = s1.station_id
        JOIN Station s2 ON b.to_station = s2.station_id
        LEFT JOIN Waitlist w ON b.booking_id = w.booking_id
        LEFT JOIN Seat_Allocation sa ON b.booking_id = sa.booking_id
        LEFT JOIN Seat s ON sa.seat_id = s.seat_id
        LEFT JOIN Coach c ON s.coach_id = c.coach_id
        WHERE b.passenger_id = %s
        ORDER BY b.booking_id DESC
    """, (passenger_id,))
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result


# ─── CANCEL BOOKING ─────────────────────────────────────
def cancel_booking(booking_id, passenger_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        conn.start_transaction()

        # Get booking details
        cursor.execute("""
            SELECT b.train_id, b.journey_date, b.total_fare,
                   t.train_name, s1.station_name, s2.station_name,
                   b.coach_type
            FROM Booking b
            JOIN Train t ON b.train_id = t.train_id
            JOIN Station s1 ON b.from_station = s1.station_id
            JOIN Station s2 ON b.to_station = s2.station_id
            WHERE b.booking_id = %s
        """, (booking_id,))
        booking = cursor.fetchone()
        train_id, journey_date, fare, train_name, from_station, to_station, coach_type = booking
        refund = round(float(fare) * 0.8, 2)

        # Get seat that was allocated to cancelled booking
        cursor.execute("""
            SELECT seat_id FROM Seat_Allocation
            WHERE booking_id = %s
        """, (booking_id,))
        seat_row = cursor.fetchone()
        freed_seat_id = seat_row[0] if seat_row else None

        # Cancel the booking
        cursor.execute("""
            UPDATE Booking SET status = 'Cancelled'
            WHERE booking_id = %s
        """, (booking_id,))

        # Remove seat allocation
        cursor.execute("""
            DELETE FROM Seat_Allocation WHERE booking_id = %s
        """, (booking_id,))

        # Insert cancellation record
        cursor.execute("""
            INSERT INTO Cancellation (booking_id, refund_amount, reason)
            VALUES (%s, %s, 'Cancelled by passenger')
        """, (booking_id, refund))

        # Update payment to Refunded
        cursor.execute("""
            UPDATE Payment SET status = 'Refunded'
            WHERE booking_id = %s
        """, (booking_id,))

        # Promote waitlist person
        cursor.execute("""
            SELECT w.booking_id FROM Waitlist w
            WHERE w.train_id = %s AND w.journey_date = %s
            ORDER BY w.waitlist_no ASC LIMIT 1
        """, (train_id, journey_date))
        next_booking = cursor.fetchone()

        if next_booking:
            next_booking_id = next_booking[0]

            # Promote to Confirmed
            cursor.execute("""
                UPDATE Booking SET status = 'Confirmed'
                WHERE booking_id = %s
            """, (next_booking_id,))

            # Assign the freed seat to promoted passenger
            if freed_seat_id:
                cursor.execute("""
                    INSERT INTO Seat_Allocation (booking_id, seat_id)
                    VALUES (%s, %s)
                """, (next_booking_id, freed_seat_id))

            # Remove from waitlist
            cursor.execute("""
                DELETE FROM Waitlist WHERE booking_id = %s
            """, (next_booking_id,))

            # Get promoted passenger details for email
            cursor.execute("""
                SELECT p.name, p.email
                FROM Booking b
                JOIN Passenger p ON b.passenger_id = p.passenger_id
                WHERE b.booking_id = %s
            """, (next_booking_id,))
            promoted = cursor.fetchone()

            # Get coach and seat info
            if freed_seat_id:
                cursor.execute("""
                    SELECT c.coach_name, s.seat_number
                    FROM Seat s
                    JOIN Coach c ON s.coach_id = c.coach_id
                    WHERE s.seat_id = %s
                """, (freed_seat_id,))
                seat_info = cursor.fetchone()
                coach_name = seat_info[0] if seat_info else "N/A"
                seat_number = seat_info[1] if seat_info else "N/A"
            else:
                coach_name = "N/A"
                seat_number = "N/A"

            # Send promotion email
            if promoted:
                from email_service import send_waitlist_promoted_email
                send_waitlist_promoted_email(
                    promoted[1], promoted[0],
                    next_booking_id, train_name,
                    from_station, to_station,
                    journey_date, coach_name, seat_number
                )

        conn.commit()
        return True, refund

    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()


# ─── ADMIN QUERIES ──────────────────────────────────────

def admin_get_all_bookings():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT b.booking_id, p.name, t.train_name, t.train_number,
               s1.station_name, s2.station_name,
               b.journey_date, b.status, b.total_fare,
               b.coach_type
        FROM Booking b
        JOIN Passenger p ON b.passenger_id = p.passenger_id
        JOIN Train t ON b.train_id = t.train_id
        JOIN Station s1 ON b.from_station = s1.station_id
        JOIN Station s2 ON b.to_station = s2.station_id
        ORDER BY b.booking_id DESC
    """)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

def admin_get_all_passengers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT passenger_id, name, email, phone, gender
        FROM Passenger
        ORDER BY passenger_id
    """)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

def admin_get_revenue():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.train_name, t.train_number,
               COUNT(b.booking_id) AS total_bookings,
               COALESCE(SUM(b.total_fare), 0) AS total_revenue
        FROM Train t
        LEFT JOIN Booking b ON t.train_id = b.train_id
            AND b.status != 'Cancelled'
        GROUP BY t.train_id, t.train_name, t.train_number
        ORDER BY total_revenue DESC
    """)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

def admin_get_trains():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT train_id, train_name, train_number FROM Train")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

from email_service import send_train_cancelled_email

def admin_cancel_train(train_id, journey_date, reason):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        conn.start_transaction()

        cursor.execute("""
            SELECT b.booking_id, b.total_fare, p.name, p.email,
                   t.train_name
            FROM Booking b
            JOIN Passenger p ON b.passenger_id = p.passenger_id
            JOIN Train t ON b.train_id = t.train_id
            WHERE b.train_id = %s AND b.journey_date = %s
            AND b.status IN ('Confirmed', 'Waitlisted')
        """, (train_id, journey_date))
        bookings = cursor.fetchall()

        if not bookings:
            return False, "No active bookings found!"

        count = 0
        total_refund = 0

        for booking_id, fare, pname, pemail, train_name in bookings:
            cursor.execute("""
                UPDATE Booking SET status = 'Cancelled'
                WHERE booking_id = %s
            """, (booking_id,))

            refund = float(fare)
            total_refund += refund

            cursor.execute("""
                INSERT INTO Cancellation (booking_id, refund_amount, reason)
                VALUES (%s, %s, %s)
            """, (booking_id, refund, reason))

            cursor.execute("""
                UPDATE Payment SET status = 'Refunded'
                WHERE booking_id = %s
            """, (booking_id,))

            # Send email to each passenger
            send_train_cancelled_email(
                pemail, pname, booking_id,
                train_name, journey_date, reason, refund
            )

            count += 1

        cursor.execute("""
            DELETE FROM Waitlist
            WHERE train_id = %s AND journey_date = %s
        """, (train_id, journey_date))

        conn.commit()
        return True, f"{count} bookings cancelled!\nTotal refund: ₹{round(total_refund, 2)}"

    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()

def admin_add_train(train_name, train_number, total_coaches, train_type):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Train (train_name, train_number, total_coaches, train_type)
            VALUES (%s, %s, %s, %s)
        """, (train_name, train_number, total_coaches, train_type))
        conn.commit()
        return True, "Train added successfully!"
    except mysql.connector.IntegrityError:
        return False, "Train number already exists!"
    finally:
        cursor.close()
        conn.close()

def get_passenger_email(passenger_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, email FROM Passenger 
        WHERE passenger_id = %s
    """, (passenger_id,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result  # returns (name, email)