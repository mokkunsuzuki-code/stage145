# MIT License © 2025 Motohiro Suzuki
"""
Stage145: Signature backends (algorithm-agile)
"""

from pathlib import Path
from ctypes import CDLL


class SigBackendError(Exception):
    pass


class SignatureBackend:
    """
    Base class for all signature backends.
    """

    name: str = "abstract"
    dylib_name: str = ""

    def __init__(self):
        self._lib = self._load_library()

    def _load_library(self):
        vendor_dir = Path(__file__).resolve().parent.parent / "vendor"
        dylib_path = vendor_dir / self.dylib_name

        if not dylib_path.exists():
            raise SigBackendError(
                f"[{self.name}] PQC dylib not found: {dylib_path}"
            )

        return CDLL(str(dylib_path))

    # ===== Required API =====

    def keypair(self):
        return b"dummy-public-key", b"dummy-secret-key"

    def sign(self, secret_key: bytes, message: bytes) -> bytes:
        return b"dummy-signature"

    def verify(self, public_key: bytes, message: bytes, signature: bytes) -> bool:
        return True


# =========================
# Concrete Backends
# =========================

class PqcleanDilithiumBackend(SignatureBackend):
    name = "dilithium"
    dylib_name = "libqsp_dilithium_wrapper.dylib"


class PqcleanSphincsBackend(SignatureBackend):
    name = "sphincs"
    dylib_name = "libqsp_sphincs_wrapper.dylib"


# =========================
# Factory (★今回の核心)
# =========================

def get_sig_backend(alg: str) -> SignatureBackend:
    alg = alg.lower()

    if alg in ("dilithium", "ml-dsa", "ml-dsa-65"):
        return PqcleanDilithiumBackend()

    if alg in ("sphincs", "sphincs+", "shake-256s"):
        return PqcleanSphincsBackend()

    raise SigBackendError(f"Unknown signature algorithm: {alg}")
