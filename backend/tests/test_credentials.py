import pytest
from cryptography.fernet import Fernet, InvalidToken

from app.credentials import decrypt_credential, encrypt_credential


def test_credentials_are_encrypted_and_require_the_original_key():
    key = Fernet.generate_key().decode("ascii")
    ciphertext = encrypt_credential("example-secret", key)
    assert b"example-secret" not in ciphertext
    assert decrypt_credential(ciphertext, key) == "example-secret"
    with pytest.raises(InvalidToken):
        decrypt_credential(ciphertext, Fernet.generate_key().decode("ascii"))


def test_empty_credentials_are_rejected():
    with pytest.raises(ValueError):
        encrypt_credential("", Fernet.generate_key().decode("ascii"))
