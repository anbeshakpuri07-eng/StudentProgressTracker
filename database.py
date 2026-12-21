import sqlite3

class Database:
    def __init__(self, db_name="tracker.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                course_interested TEXT,
                country TEXT,
                university TEXT,
                stage TEXT,
                notes TEXT
            )
        ''')
        self.conn.commit()

    def add_student(self, student):
        self.cursor.execute('''
            INSERT INTO students (name, phone, email, course_interested, country, university, stage, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (student.name, student.phone, student.email, student.course_interested,
              student.country, student.university, student.stage, student.notes))
        self.conn.commit()

    def get_all_students(self):
        self.cursor.execute("SELECT * FROM students")
        return self.cursor.fetchall()

    def update_stage(self, student_id, new_stage):
        self.cursor.execute('''
            UPDATE students SET stage = ? WHERE id = ?
        ''', (new_stage, student_id))
        self.conn.commit()

    def delete_student(self, student_id):
        self.cursor.execute('''
            DELETE FROM students WHERE id = ?
        ''', (student_id,))
        self.conn.commit()

    def search_student(self, name):
        self.cursor.execute('''
            SELECT * FROM students WHERE name LIKE ?
        ''', ('%' + name + '%',))
        return self.cursor.fetchall()


# Temporary test code
if __name__ == "__main__":
    from student import Student

    db = Database()

    s1 = Student("Anbeshak", "9812345678", "anbeshak@example.com", "MBA", "Canada", "University of Toronto", "Inquiry")
    db.add_student(s1)
    print("Student added!")

    all_students = db.get_all_students()
    print("All students:", all_students)