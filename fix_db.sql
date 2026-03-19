USE visionpark;
ALTER TABLE ParkingData CHANGE name custname VARCHAR(100);
ALTER TABLE ParkingData ADD COLUMN parkstatus VARCHAR(10) DEFAULT 'OUT';
CREATE TABLE IF NOT EXISTS Entries (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    regnumber   VARCHAR(20)  NOT NULL,
    entry_type  VARCHAR(5)   NOT NULL,
    timestamp   DATETIME     DEFAULT CURRENT_TIMESTAMP
);
