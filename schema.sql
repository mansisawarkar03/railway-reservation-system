-- ─────────────────────────────────────────────
-- Railway Reservation System — Database Schema
-- Author: Mansi Sawarkar
-- ─────────────────────────────────────────────

CREATE DATABASE IF NOT EXISTS railway_db;
USE railway_db;

CREATE TABLE Station (
  station_id    INT PRIMARY KEY AUTO_INCREMENT,
  station_name  VARCHAR(100) NOT NULL,
  city          VARCHAR(100),
  state         VARCHAR(100),
  platform_count INT
);

CREATE TABLE Train (
  train_id      INT PRIMARY KEY AUTO_INCREMENT,
  train_name    VARCHAR(100) NOT NULL,
  train_number  VARCHAR(10) UNIQUE NOT NULL,
  total_coaches INT,
  train_type    ENUM('Express','Superfast','Passenger','Rajdhani','Shatabdi')
);

CREATE TABLE Route (
  route_id              INT PRIMARY KEY AUTO_INCREMENT,
  train_id              INT,
  station_id            INT,
  stop_number           INT,
  arrival_time          TIME,
  departure_time        TIME,
  distance_from_origin  INT,
  FOREIGN KEY (train_id)   REFERENCES Train(train_id),
  FOREIGN KEY (station_id) REFERENCES Station(station_id)
);

CREATE TABLE Coach (
  coach_id    INT PRIMARY KEY AUTO_INCREMENT,
  train_id    INT,
  coach_name  VARCHAR(10),
  coach_type  ENUM('Sleeper','AC_3Tier','AC_2Tier','AC_1Tier','General'),
  total_seats INT,
  FOREIGN KEY (train_id) REFERENCES Train(train_id)
);

CREATE TABLE Seat (
  seat_id     INT PRIMARY KEY AUTO_INCREMENT,
  coach_id    INT,
  seat_number VARCHAR(5),
  seat_type   ENUM('Upper','Middle','Lower','Side_Upper','Side_Lower'),
  FOREIGN KEY (coach_id) REFERENCES Coach(coach_id)
);

CREATE TABLE Passenger (
  passenger_id  INT PRIMARY KEY AUTO_INCREMENT,
  name          VARCHAR(100) NOT NULL,
  email         VARCHAR(100) UNIQUE,
  phone         VARCHAR(15),
  dob           DATE,
  gender        ENUM('Male','Female','Other'),
  password_hash VARCHAR(255)
);

CREATE TABLE Booking (
  booking_id   INT PRIMARY KEY AUTO_INCREMENT,
  passenger_id INT,
  train_id     INT,
  from_station INT,
  to_station   INT,
  journey_date DATE,
  booking_date DATETIME DEFAULT NOW(),
  status       ENUM('Confirmed','Waitlisted','Cancelled','RAC'),
  total_fare   DECIMAL(8,2),
  coach_type   VARCHAR(20) DEFAULT 'Sleeper',
  FOREIGN KEY (passenger_id) REFERENCES Passenger(passenger_id),
  FOREIGN KEY (train_id)     REFERENCES Train(train_id),
  FOREIGN KEY (from_station) REFERENCES Station(station_id),
  FOREIGN KEY (to_station)   REFERENCES Station(station_id)
);

CREATE TABLE Seat_Allocation (
  allocation_id INT PRIMARY KEY AUTO_INCREMENT,
  booking_id    INT,
  seat_id       INT,
  FOREIGN KEY (booking_id) REFERENCES Booking(booking_id),
  FOREIGN KEY (seat_id)    REFERENCES Seat(seat_id)
);

CREATE TABLE Waitlist (
  waitlist_id  INT PRIMARY KEY AUTO_INCREMENT,
  booking_id   INT,
  waitlist_no  INT,
  train_id     INT,
  journey_date DATE,
  FOREIGN KEY (booking_id) REFERENCES Booking(booking_id),
  FOREIGN KEY (train_id)   REFERENCES Train(train_id)
);

CREATE TABLE Payment (
  payment_id   INT PRIMARY KEY AUTO_INCREMENT,
  booking_id   INT,
  amount       DECIMAL(8,2),
  payment_date DATETIME DEFAULT NOW(),
  method       ENUM('UPI','Card','NetBanking','Wallet'),
  status       ENUM('Success','Failed','Refunded'),
  FOREIGN KEY (booking_id) REFERENCES Booking(booking_id)
);

CREATE TABLE Cancellation (
  cancel_id     INT PRIMARY KEY AUTO_INCREMENT,
  booking_id    INT,
  cancel_date   DATETIME DEFAULT NOW(),
  refund_amount DECIMAL(8,2),
  reason        VARCHAR(255),
  FOREIGN KEY (booking_id) REFERENCES Booking(booking_id)
);

-- ─── STORED PROCEDURE ───────────────────────
DELIMITER //
CREATE PROCEDURE CalculateFare(
  IN p_train_id    INT,
  IN p_from_station INT,
  IN p_to_station   INT,
  IN p_coach_type   VARCHAR(20),
  OUT fare          DECIMAL(8,2)
)
BEGIN
  DECLARE distance INT;
  DECLARE rate     DECIMAL(5,2);
  SELECT ABS(r2.distance_from_origin - r1.distance_from_origin) INTO distance
  FROM Route r1, Route r2
  WHERE r1.train_id = p_train_id AND r1.station_id = p_from_station
    AND r2.train_id = p_train_id AND r2.station_id = p_to_station;
  SET rate = CASE p_coach_type
    WHEN 'Sleeper'   THEN 0.5
    WHEN 'AC_3Tier'  THEN 1.2
    WHEN 'AC_2Tier'  THEN 1.8
    WHEN 'AC_1Tier'  THEN 3.0
    ELSE 0.3
  END;
  SET fare = distance * rate;
END //
DELIMITER ;

-- ─── VIEW ───────────────────────────────────
CREATE VIEW Ticket_Details AS
SELECT
  b.booking_id,
  p.name          AS passenger_name,
  t.train_name,
  t.train_number,
  s1.station_name AS from_station,
  s2.station_name AS to_station,
  b.journey_date,
  b.status,
  b.total_fare
FROM Booking b
JOIN Passenger p  ON b.passenger_id = p.passenger_id
JOIN Train t      ON b.train_id     = t.train_id
JOIN Station s1   ON b.from_station = s1.station_id
JOIN Station s2   ON b.to_station   = s2.station_id;