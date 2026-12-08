INSERT INTO Member (name, dateOfBirth, gender, email, targetWeight, height) VALUES
('Jake LaRavia', '2000-11-30', TRUE, 'dwa@gmail.com', 250, 180),
('George Pickens', '1950-03-25', TRUE, 'jifwao@hotmail.com', 200, 210),
('Sandra Bullock', '2009-09-19', False, 'jopjo@outlook.com', 180, 170);

INSERT INTO HealthHistory(memberID, weight, heartRate, timeOfSubmission) VALUES
(2, 150, 100, '2025-12-01 14:30:00+00'),
(2, 160, 104, '2026-02-01 13:15:00+00'),
(2, 155, 102, '2026-01-01 15:00:00+00');

INSERT INTO GroupClass (startDate, endDate, startTime, endTime, dayOfWeek, maxCapacity) VALUES
('2026-01-04', '2026-03-29', '18:00', '19:00', 1, 5),
('2026-01-04', '2026-03-29', '18:00', '19:00', 2, 2),
('2026-02-15', '2026-05-30', '18:30', '19:30', 1, 5),
('2005-10-10', '2006-11-11', '18:30', '19:30', 1, 5);;

INSERT INTO GroupClassRegistration (memberID, groupClassID) VALUES
(2, 2),
(2, 3),
(2, 3);

INSERT INTO Trainer DEFAULT VALUES;
INSERT INTO Trainer DEFAULT VALUES;
INSERT INTO Trainer DEFAULT VALUES;

INSERT INTO TrainerAvailability (trainerID, startDate, endDate, startTime, endTime, dayOfWeek) VALUES
(2, '2027-01-04', '2027-03-26', '09:00', '12:00', 1),
(2, '2027-01-04', '2027-03-26', '14:00', '17:00', 3),
(3, '2027-01-04', '2027-03-26', '18:00', '21:00', 5);

INSERT INTO Room VALUES (100);
INSERT INTO Room VALUES (200);
INSERT INTO Room VALUES (300);

INSERT INTO GroupClassAssignee (roomID, groupClassID, trainerID) VALUES
(100, 1, 2),
(200, 2, 3),
(300, 4, 3);
