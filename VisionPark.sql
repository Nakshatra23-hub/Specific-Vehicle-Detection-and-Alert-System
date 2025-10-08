-- Create the database
CREATE DATABASE IF NOT EXISTS visionpark;
USE visionpark;

-- Table to store vehicle and customer info
CREATE TABLE IF NOT EXISTS ParkingData (
    custname VARCHAR(50) NOT NULL,
    vehicletype VARCHAR(50) NOT NULL,
    parkstatus VARCHAR(10) NOT NULL CHECK (parkstatus IN ('IN', 'OUT')),
    regnumber VARCHAR(10) PRIMARY KEY
);

-- Table to store entry/exit logs
CREATE TABLE IF NOT EXISTS Entries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    regnumber VARCHAR(10),
    entry_type ENUM('IN', 'OUT') NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

drop table entries;

select * from entries;
truncate table entries;
truncate table ParkingData;

select * from ParkingData;
