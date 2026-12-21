class Student:
    def __init__(self, name, phone, email, course_interested, country, university, stage, notes=""):
        self.name = name
        self.phone = phone
        self.email = email
        self.course_interested = course_interested
        self.country = country
        self.university = university
        self.stage = stage
        self.notes = notes

    def display(self):
        print(f"Name: {self.name}")
        print(f"Phone: {self.phone}")
        print(f"Email: {self.email}")
        print(f"Course Interested: {self.course_interested}")
        print(f"Country: {self.country}")
        print(f"University: {self.university}")
        print(f"Stage: {self.stage}")
        print(f"Notes: {self.notes}")


# Temporary test code
if __name__ == "__main__":
    s1 = Student("Anbeshak", "9812345678", "anbeshak@example.com", "MBA", "Canada", "University of Toronto", "Inquiry")
    s1.display()