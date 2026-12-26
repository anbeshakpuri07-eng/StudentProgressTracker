import sqlite3


class Database:
    """
    Two tables linked together:
      students      -> one row per PERSON       (student_id, name, phone, email)
      applications  -> one row per APPLICATION  (application_id, student_id, course, country, university, stage, notes)
    One student can have many applications, but always keeps the SAME student_id.
    """

    def __init__(self, db_name="tracker.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()

    # ---------- Setup ----------
    def create_tables(self):
        old_rows = self.take_old_data()   # data from the older single-table version (if any)

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS applications (
                application_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                course_interested TEXT,
                country TEXT,
                university TEXT,
                stage TEXT,
                notes TEXT,
                FOREIGN KEY (student_id) REFERENCES students (student_id)
            )
        ''')
        self.conn.commit()

        # Move the old data into the new tables (same person -> same student_id)
        for row in old_rows:
            clean = ["" if value is None else value for value in row]
            self.save_application(*clean)

    def take_old_data(self):
        """If the old one-table database is found, keep a backup copy and return its rows."""
        self.cursor.execute("PRAGMA table_info(students)")
        column_names = [column[1] for column in self.cursor.fetchall()]

        if "stage" not in column_names:
            return []

        self.cursor.execute('''
            SELECT name, phone, email, course_interested, country, university, stage, notes
            FROM students ORDER BY id
        ''')
        rows = self.cursor.fetchall()
        self.cursor.execute("ALTER TABLE students RENAME TO students_old")   # backup
        self.conn.commit()
        return rows

    # ---------- Finding ----------
    def find_student(self, name, phone, email, exclude_id=0):
        """Returns the student_id of an existing person with the same phone or email
        (or the same name, if no phone/email is given). Returns None if not found."""
        if phone != "" or email != "":
            self.cursor.execute('''
                SELECT student_id FROM students
                WHERE student_id != ?
                  AND ((? != '' AND phone = ?) OR (? != '' AND LOWER(email) = LOWER(?)))
            ''', (exclude_id, phone, phone, email, email))
        else:
            self.cursor.execute('''
                SELECT student_id FROM students
                WHERE student_id != ? AND LOWER(name) = LOWER(?)
                  AND IFNULL(phone, '') = '' AND IFNULL(email, '') = ''
            ''', (exclude_id, name))
        row = self.cursor.fetchone()
        return row[0] if row else None

    def application_exists(self, student_id, university, ignore_application_id=0):
        """True if this student already has an application to this university."""
        self.cursor.execute('''
            SELECT 1 FROM applications
            WHERE student_id = ? AND application_id != ?
              AND LOWER(TRIM(university)) = LOWER(TRIM(?))
        ''', (student_id, ignore_application_id, university))
        return self.cursor.fetchone() is not None

    # ---------- Create ----------
    def save_application(self, name, phone, email, course, country, university, stage, notes):
        """Adds an application. Re-uses the student_id if the person already exists.
        Returns (student_id, is_new_student)."""
        student_id = self.find_student(name, phone, email)
        is_new = student_id is None

        if is_new:
            self.cursor.execute('''
                INSERT INTO students (name, phone, email) VALUES (?, ?, ?)
            ''', (name, phone, email))
            student_id = self.cursor.lastrowid

        self.cursor.execute('''
            INSERT INTO applications (student_id, course_interested, country, university, stage, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (student_id, course, country, university, stage, notes))
        self.conn.commit()
        return student_id, is_new

    def add_student(self, student):
        return self.save_application(student.name, student.phone, student.email,
                                     student.course_interested, student.country,
                                     student.university, student.stage, student.notes)

    # ---------- Read ----------
    BASE_QUERY = '''
        SELECT a.application_id, s.student_id, s.name, s.phone, s.email,
               a.course_interested, a.country, a.university, a.stage, a.notes
        FROM applications a
        JOIN students s ON a.student_id = s.student_id
    '''
    ORDER = " ORDER BY LOWER(s.name), s.student_id, a.application_id"

    def get_all_applications(self):
        self.cursor.execute(self.BASE_QUERY + self.ORDER)
        return self.cursor.fetchall()

    def search_student(self, name):
        self.cursor.execute(self.BASE_QUERY + " WHERE s.name LIKE ?" + self.ORDER,
                            ('%' + name + '%',))
        return self.cursor.fetchall()

    # ---------- Update ----------
    def update_application(self, application_id, student):
        """Changes the application's details, and the person's name/phone/email
        (the person's details are shared by all of his/her applications)."""
        self.cursor.execute("SELECT student_id FROM applications WHERE application_id = ?",
                            (application_id,))
        student_id = self.cursor.fetchone()[0]

        self.cursor.execute('''
            UPDATE students SET name = ?, phone = ?, email = ? WHERE student_id = ?
        ''', (student.name, student.phone, student.email, student_id))
        self.cursor.execute('''
            UPDATE applications
            SET course_interested = ?, country = ?, university = ?, stage = ?, notes = ?
            WHERE application_id = ?
        ''', (student.course_interested, student.country, student.university,
              student.stage, student.notes, application_id))
        self.conn.commit()

    def rename_stage(self, old_name, new_name):
        """Changes an old stage name to a new one for every application (used when the stage list changes)."""
        self.cursor.execute("UPDATE applications SET stage = ? WHERE stage = ?", (new_name, old_name))
        self.conn.commit()

    # ---------- Delete ----------
    def delete_application(self, application_id):
        """Deletes one application. If it was the student's last one, the student is removed too."""
        self.cursor.execute("SELECT student_id FROM applications WHERE application_id = ?",
                            (application_id,))
        student_id = self.cursor.fetchone()[0]

        self.cursor.execute("DELETE FROM applications WHERE application_id = ?", (application_id,))
        self.cursor.execute("SELECT COUNT(*) FROM applications WHERE student_id = ?", (student_id,))
        if self.cursor.fetchone()[0] == 0:
            self.cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
        self.conn.commit()