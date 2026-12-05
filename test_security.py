
from backend.authentication.security import (
    hash_password,
    verify_password,
    validate_password
)

password = "AgriSathi@123"

hashed = hash_password(password)

print("Original password:", password)
print("Hashed password:", hashed)

print(
    "Correct password:",
    verify_password(password, hashed)
)

print(
    "Wrong password:",
    verify_password("WrongPassword123", hashed)
)

print(
    "Password validation:",
    validate_password(password)
)
