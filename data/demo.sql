-- Fictional catalog. Keep the prototype's section IDs, times, and sample occupancy.
INSERT OR IGNORE INTO course VALUES
    ('CS201', 'Data Structures'), ('CS101', 'Programming I'),
    ('MATH101', 'Calculus I'), ('STAT201', 'Statistics'),
    ('AI301', 'Machine Learning'), ('CS220', 'Databases');
INSERT OR IGNORE INTO section VALUES
    (1, 'CS201', '01', 30, 22), (2, 'CS201', '02', 30, 30),
    (3, 'CS101', '01', 25, 15), (4, 'MATH101', '01', 25, 0),
    (5, 'STAT201', '01', 1, 0), (6, 'AI301', '01', 2, 0),
    (7, 'CS220', '01', 20, 0);
INSERT OR IGNORE INTO meeting_time VALUES
    (1, 1, 'Sunday', '10:00', '11:15'),
    (2, 1, 'Tuesday', '10:00', '11:15'),
    (3, 2, 'Monday', '12:00', '13:15'),
    (4, 3, 'Wednesday', '09:00', '10:15'),
    (5, 4, 'Sunday', '08:00', '09:15'),
    (6, 5, 'Thursday', '10:00', '11:15'),
    (7, 6, 'Sunday', '10:30', '11:45'),
    (8, 6, 'Tuesday', '10:30', '11:45'),
    (9, 7, 'Sunday', '11:15', '12:30'),
    (10, 7, 'Tuesday', '11:15', '12:30');
INSERT OR IGNORE INTO prerequisite VALUES
    ('CS201', 'CS101'), ('AI301', 'CS201'), ('AI301', 'MATH101');
INSERT OR IGNORE INTO passed_course VALUES
    ('leen', 'CS101'), ('leen', 'CS201'), ('leen', 'MATH101'), ('S1002', 'CS101');
