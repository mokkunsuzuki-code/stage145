# MIT License © 2025 Motohiro Suzuki
# Stage145: Signature selection policy (algorithm-agile)

from typing import List
import os


def client_supported_sig_algs() -> List[str]:
    """
    Client-side declaration of supported signature algorithms.

    Order represents client preference.
    """
    return [
        "sphincs",
        "dilithium",
    ]


def server_choose_sig_alg(client_algs: List[str]) -> str:
    """
    Server-side signature algorithm selection policy.

    Priority:
    1. Forced algorithm via env (QSP_FORCE_SIG_ALG)
    2. SPHINCS+ (if offered)
    3. Dilithium
    """

    forced = os.getenv("QSP_FORCE_SIG_ALG")
    if forced:
        if forced in client_algs:
            return forced
        raise RuntimeError(
            f"Forced sig alg not offered by client: {forced}"
        )

    if "sphincs" in client_algs:
        return "sphincs"

    if "dilithium" in client_algs:
        return "dilithium"

    raise RuntimeError("No compatible signature algorithm")
