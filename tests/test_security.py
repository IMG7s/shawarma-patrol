from app.security import hash_password, verify_password


def test_password_hashing():
    password = "test_password123"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)


def test_wrong_password():
    hashed = hash_password("test_password123")

    assert not verify_password("wrong_password", hashed)
