CREATE DATABASE IF NOT EXISTS shuttleflow;
USE shuttleflow;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    password VARCHAR(100) NOT NULL,
    role ENUM('student', 'admin') DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS buses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bus_number VARCHAR(20) UNIQUE NOT NULL,
    capacity INT DEFAULT 50,
    status ENUM('active', 'maintenance', 'inactive') DEFAULT 'active',
    driver_name VARCHAR(100),
    driver_phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS routes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    route_name VARCHAR(100) NOT NULL,
    start_point VARCHAR(100) NOT NULL,
    end_point VARCHAR(100) NOT NULL,
    distance_km DECIMAL(5,2),
    estimated_time_mins INT,
    status ENUM('active', 'inactive') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS schedules (
    id INT AUTO_INCREMENT PRIMARY KEY,
    route_id INT NOT NULL,
    bus_id INT,
    departure_time TIME NOT NULL,
    arrival_time TIME NOT NULL,
    days VARCHAR(50) DEFAULT 'Sun-Thu',
    status ENUM('active', 'cancelled') DEFAULT 'active',
    FOREIGN KEY (route_id) REFERENCES routes(id) ON DELETE CASCADE,
    FOREIGN KEY (bus_id) REFERENCES buses(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS complaints (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL,
    route_id INT,
    complaint_type VARCHAR(50) NOT NULL,
    description TEXT,
    status ENUM('Pending', 'In Progress', 'Resolved') DEFAULT 'Pending',
    admin_response TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP NULL,
    FOREIGN KEY (route_id) REFERENCES routes(id) ON DELETE SET NULL
);

INSERT INTO users (student_id, name, email, password, role) VALUES
('011231001', 'Ahmed Rahman', 'ahmed@uiu.ac.bd', 'student123', 'student'),
('011231002', 'Fatima Khan', 'fatima@uiu.ac.bd', 'student123', 'student'),
('011231003', 'Mohammad Ali', 'ali@uiu.ac.bd', 'student123', 'student'),
('011231004', 'Nusrat Jahan', 'nusrat@uiu.ac.bd', 'student123', 'student'),
('011231005', 'Karim Hossain', 'karim@uiu.ac.bd', 'student123', 'student');

INSERT INTO buses (bus_number, capacity, status, driver_name, driver_phone) VALUES
('UIU-001', 52, 'active', 'Rafiq Ahmed', '01712345678'),
('UIU-002', 48, 'active', 'Jamal Uddin', '01812345678'),
('UIU-003', 52, 'active', 'Kamal Hossain', '01912345678'),
('UIU-004', 45, 'maintenance', 'Shafiq Rahman', '01612345678'),
('UIU-005', 52, 'active', 'Belal Khan', '01512345678');

INSERT INTO routes (route_name, start_point, end_point, distance_km, estimated_time_mins) VALUES
('Notun Bazar Route', 'Notun Bazar', 'UIU Campus', 8.5, 70),
('Kuril Route', 'Kuril Flyover', 'UIU Campus', 7.2, 70),
('Aftab Nagar Route', 'Aftab Nagar', 'UIU Campus', 6.8, 70),
('UIU Return Route', 'UIU Campus', 'Multiple Stops', 8.0, 60),
('Mirpur Route', 'Mirpur 10', 'UIU Campus', 12.0, 90),
('Uttara Route', 'Uttara Sector 10', 'UIU Campus', 15.0, 100),
('Badda Route', 'Badda Link Road', 'UIU Campus', 5.5, 50);

INSERT INTO schedules (route_id, bus_id, departure_time, arrival_time, days) VALUES
(1, 1, '07:30:00', '08:40:00', 'Sun-Thu'),
(1, 2, '10:00:00', '11:10:00', 'Sun-Thu'),
(1, 3, '12:30:00', '13:40:00', 'Sun-Thu'),
(2, 4, '07:30:00', '08:40:00', 'Sun-Thu'),
(2, 5, '10:00:00', '11:10:00', 'Sun-Thu'),
(2, 1, '12:30:00', '13:40:00', 'Sun-Thu'),
(3, 2, '07:10:00', '08:20:00', 'Sun-Thu'),
(3, 3, '09:40:00', '10:50:00', 'Sun-Thu'),
(3, 4, '12:10:00', '13:20:00', 'Sun-Thu'),
(4, 5, '11:10:00', '12:10:00', 'Sun-Thu'),
(4, 1, '13:40:00', '14:40:00', 'Sun-Thu'),
(4, 2, '16:10:00', '17:10:00', 'Sun-Thu');

INSERT INTO complaints (student_id, route_id, complaint_type, description, status) VALUES
('011231001', 1, 'Late Bus', 'Bus arrived 15 minutes late today causing me to miss my class.', 'Pending'),
('011231002', 2, 'Overcrowded', 'Too many students, no seats available. Very uncomfortable journey.', 'Resolved'),
('011231003', 3, 'Driver Misbehavior', 'Driver was very rude to students and drove recklessly.', 'In Progress');

CREATE OR REPLACE VIEW schedule_overview AS
SELECT 
    s.id,
    r.route_name,
    r.start_point,
    r.end_point,
    b.bus_number,
    b.driver_name,
    s.departure_time,
    s.arrival_time,
    s.days
FROM schedules s
LEFT JOIN routes r ON s.route_id = r.id
LEFT JOIN buses b ON s.bus_id = b.id
WHERE s.status = 'active'
ORDER BY s.departure_time;

CREATE OR REPLACE VIEW complaint_summary AS
SELECT 
    c.id,
    c.student_id,
    u.name AS student_name,
    r.route_name,
    c.complaint_type,
    c.description,
    c.status,
    c.created_at
FROM complaints c
LEFT JOIN users u ON c.student_id = u.student_id
LEFT JOIN routes r ON c.route_id = r.id
ORDER BY c.created_at DESC;
