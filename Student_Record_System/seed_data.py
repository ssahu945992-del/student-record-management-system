"""Seed script to populate sample B.Tech student records for testing and demos."""

import sqlite3
from database import create_student, init_db

SAMPLE_STUDENTS = [
    {
        "roll_number": "BT24CS001",
        "full_name": "Aarav Sharma",
        "email": "aarav.sharma@college.edu",
        "phone": "9876543210",
        "dob": "2005-04-12",
        "gender": "Male",
        "department": "CSE",
        "semester": 5,
        "cgpa": 8.95,
        "address": "14 MG Road, Bengaluru, Karnataka",
        "status": "Active",
    },
    {
        "roll_number": "BT24CS014",
        "full_name": "Priya Nair",
        "email": "priya.nair@college.edu",
        "phone": "9876501234",
        "dob": "2005-08-23",
        "gender": "Female",
        "department": "CSE",
        "semester": 5,
        "cgpa": 9.32,
        "address": "22 Marine Drive, Kochi, Kerala",
        "status": "Active",
    },
    {
        "roll_number": "BT24IT007",
        "full_name": "Rohan Verma",
        "email": "rohan.verma@college.edu",
        "phone": "9811223344",
        "dob": "2004-11-05",
        "gender": "Male",
        "department": "IT",
        "semester": 6,
        "cgpa": 8.15,
        "address": "45 Civil Lines, Jaipur, Rajasthan",
        "status": "Active",
    },
    {
        "roll_number": "BT24EC019",
        "full_name": "Ananya Gupta",
        "email": "ananya.gupta@college.edu",
        "phone": "9922334455",
        "dob": "2005-02-17",
        "gender": "Female",
        "department": "ECE",
        "semester": 5,
        "cgpa": 8.70,
        "address": "78 Park Street, Kolkata, West Bengal",
        "status": "Active",
    },
    {
        "roll_number": "BT24AD003",
        "full_name": "Kabir Patel",
        "email": "kabir.patel@college.edu",
        "phone": "9898123456",
        "dob": "2005-06-30",
        "gender": "Male",
        "department": "AI & DS",
        "semester": 5,
        "cgpa": 9.10,
        "address": "11 CG Road, Ahmedabad, Gujarat",
        "status": "Active",
    },
    {
        "roll_number": "BT23ME028",
        "full_name": "Sneha Kulkarni",
        "email": "sneha.kulkarni@college.edu",
        "phone": "9765432109",
        "dob": "2004-01-19",
        "gender": "Female",
        "department": "ME",
        "semester": 7,
        "cgpa": 7.85,
        "address": "9 FC Road, Pune, Maharashtra",
        "status": "Active",
    },
    {
        "roll_number": "BT22EE011",
        "full_name": "Vikram Reddy",
        "email": "vikram.reddy@college.edu",
        "phone": "9848012345",
        "dob": "2003-09-08",
        "gender": "Male",
        "department": "EE",
        "semester": 8,
        "cgpa": 8.40,
        "address": "56 Banjara Hills, Hyderabad, Telangana",
        "status": "Graduated",
    },
]


def seed_sample_students(db_path=None):
    """Insert sample student records, skipping any that already exist."""
    init_db(db_path)
    inserted = 0
    for student in SAMPLE_STUDENTS:
        try:
            create_student(student, db_path=db_path)
            inserted += 1
        except sqlite3.IntegrityError:
            # Skip if roll_number or email already exists
            continue
    return inserted


if __name__ == "__main__":
    count = seed_sample_students()
    print(f"Database initialized. Inserted {count} sample student record(s).")
