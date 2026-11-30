"""
test_data.py - Test datasets for positive and negative testing.
"""
import random

def get_random_valid_user():
    rand_num = random.randint(1000, 9999)
    return {
        "name": f"QA Parent {rand_num}",
        "phone": f"98012{rand_num}",
        "email": f"qaparent{rand_num}@babycaretest.com",
        "address": "Kathmandu, Nepal",
        "password": "Password@123",
        "confirm_password": "Password@123"
    }

INVALID_EMPTY_DATA = {
    "name": "",
    "phone": "",
    "email": "",
    "address": "",
    "password": "",
    "confirm_password": ""
}

INVALID_MISMATCH_PASSWORDS = {
    "name": "Mismatch Tester",
    "phone": "9812345678",
    "email": "mismatch@babycaretest.com",
    "address": "Lalitpur",
    "password": "Password@123",
    "confirm_password": "WrongPassword@999"
}
