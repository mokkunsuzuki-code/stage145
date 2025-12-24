# MIT License © 2025 Motohiro Suzuki
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol, Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class SessionCipher(Protocol):
    """
    Session cipher interface (Stage145).
    """

    name: str

    def encrypt(self, plaintext: bytes, aad: bytes) -> Tuple[bytes, bytes]:
        """
        Returns (nonce, ciphertext_with_tag).
        nonce MUST be unique per key.
        """
        ...

    def decrypt(self, nonce: bytes, ciphertext_with_tag: bytes, aad: bytes) -> bytes:
        """
        Raises exception on authentication failure.
        """
        ...


@dataclass
class AesGcm256Cipher:
    """
    Stage145: AES-256-GCM session cipher.

    Nonce policy:
      - 12-byte nonce generated randomly for each encryption.
      - nonce is carried alongside ciphertext in the protocol payload.
    """
    key: bytes
    name: str = "AES_256_GCM"

    def __post_init__(self) -> None:
        if not isinstance(self.key, (bytes, bytearray)):
            raise TypeError("key must be bytes")
        if len(self.key) != 32:
            raise ValueError("AES-256-GCM requires 32-byte key")

    def encrypt(self, plaintext: bytes, aad: bytes) -> tuple[bytes, bytes]:
        if plaintext is None:
            plaintext = b""
        if aad is None:
            aad = b""
        nonce = os.urandom(12)
        aesgcm = AESGCM(self.key)
        ct = aesgcm.encrypt(nonce, plaintext, aad)  # returns ciphertext||tag
        return nonce, ct

    def decrypt(self, nonce: bytes, ciphertext_with_tag: bytes, aad: bytes) -> bytes:
        if aad is None:
            aad = b""
        if not isinstance(nonce, (bytes, bytearray)) or len(nonce) != 12:
            raise ValueError("nonce must be 12 bytes")
        if not isinstance(ciphertext_with_tag, (bytes, bytearray)):
            raise TypeError("ciphertext must be bytes")
        aesgcm = AESGCM(self.key)
        return aesgcm.decrypt(bytes(nonce), bytes(ciphertext_with_tag), aad)
