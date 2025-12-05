from __init__ import CURSOR, CONN

class Department:
    all = {}

    def __init__(self, name, location, id=None):
        self.id = id
        self.name = name
        self.location = location
        if id:
            Department.all[id] = self

    @classmethod
    def create_table(cls):
        CURSOR.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY,
                name TEXT,
                location TEXT
            );
        """)
        CONN.commit()

    @classmethod
    def drop_table(cls):
        CURSOR.execute("DROP TABLE IF EXISTS departments;")
        CONN.commit()

    def save(self):
        CURSOR.execute(
            "INSERT INTO departments (name, location) VALUES (?, ?)",
            (self.name, self.location)
        )
        CONN.commit()
        self.id = CURSOR.lastrowid
        Department.all[self.id] = self

    @classmethod
    def create(cls, name, location):
        dept = cls(name, location)
        dept.save()
        return dept

    def update(self):
        CURSOR.execute(
            "UPDATE departments SET name = ?, location = ? WHERE id = ?",
            (self.name, self.location, self.id)
        )
        CONN.commit()

    def delete(self):
        CURSOR.execute(
            "DELETE FROM departments WHERE id = ?",
            (self.id,)
        )
        CONN.commit()
        if self.id in Department.all:
            del Department.all[self.id]
        self.id = None

    @classmethod
    def instance_from_db(cls, row):
        return cls(row[1], row[2], id=row[0])

    @classmethod
    def get_all(cls):
        CURSOR.execute("SELECT * FROM departments")
        rows = CURSOR.fetchall()
        return [cls.instance_from_db(row) for row in rows]

    @classmethod
    def find_by_id(cls, id):
        if id in cls.all:
            return cls.all[id]
        CURSOR.execute("SELECT * FROM departments WHERE id = ?", (id,))
        row = CURSOR.fetchone()
        return cls.instance_from_db(row) if row else None

    @classmethod
    def find_by_name(cls, name):
        CURSOR.execute("SELECT * FROM departments WHERE name = ?", (name,))
        row = CURSOR.fetchone()
        return cls.instance_from_db(row) if row else None

    def employees(self):
        """Returns a list of Employee instances for this Department."""
        from employee import Employee  # avoid circular import
        return [emp for emp in Employee.get_all() if emp.department_id == self.id]
