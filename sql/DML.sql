INSERT INTO GroupClass (startDate, endDate, startTime, endTime, dayOfWeek, maxCapacity) VALUES
('2026-01-04', '2026-03-29', '18:00', '19:00', 1, 5),
('2026-01-04', '2026-03-29', '18:00', '19:00', 2, 0),
('2026-02-15', '2026-05-30', '18:30', '19:30', 1, 5);

INSERT INTO Member (name, dateOfBirth, gender, email, targetWeight, height) VALUES
('Jake LaRavia', '2000-11-30', TRUE, 'dwa@gmail.com', 250, 180);

INSERT INTO HealthHistory(memberID, weight, heartRate, timeOfSubmission) VALUES
(1, 150, 100, '2025-12-01 14:30:00+00'),
(1, 160, 104, '2026-02-01 13:15:00+00'),
(1, 155, 102, '2026-01-01 15:00:00+00');

INSERT INTO Trainer DEFAULT VALUES;

INSERT INTO Room VALUES (100);

INSERT INTO Room VALUES (200);

