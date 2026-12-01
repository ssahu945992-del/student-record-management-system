"""Configuration settings for the Student Record Management System."""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
DATABASE_PATH = os.path.join(INSTANCE_DIR, "students.db")


class Config:
    """Base Flask configuration."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    DATABASE_PATH = DATABASE_PATH
    DEPARTMENTS = ["CSE", "IT", "ECE", "EE", "ME", "CE", "AI & DS"]
    GENDERS = ["Male", "Female", "Other"]
    STATUSES = ["Active", "Inactive", "Graduated"]
    SEMESTERS = list(range(1, 9))
