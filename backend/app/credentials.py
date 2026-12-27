"""Authenticated encryption for provider credentials."""

from cryptography.fernet import Fernet


def encrypt_credential(value: str, key: str) -> bytes:
    if not value:
        raise ValueError("Credential cannot be empty")
    return Fernet(key.encode("ascii")).encrypt(value.encode("utf-8"))


def decrypt_credential(value: bytes, key: str) -> str:
    return Fernet(key.encode("ascii")).decrypt(value).decode("utf-8")
