# MIT License © 2025 Motohiro Suzuki
# Stage145: Signature engine (algorithm-agile, backend registry)

from __future__ import annotations

from typing import List
import os

from qsp_core.sig_backends import get_sig_backend, SignatureBackend


def normalize_alg(alg: str) -> str:
    return (alg or "").strip().lower()


def supported_sig_algs() -> List[str]:
    """
    Client advertised algorithms.
    Order matters: first = most preferred.
    """
    # Prefer SPHINCS+ first (stateless, conservative), then Dilithium
    return ["sphincs", "dilithium"]


def choose_server_sig_alg(client_algs: List[str]) -> str:
    """
    Server selection policy.
    - If QSP_FORCE_SIG_ALG is set and offered by client: choose it
    - Else prefer sphincs if offered
    - Else dilithium if offered
    """
    offered = [normalize_alg(a) for a in (client_algs or []) if normalize_alg(a)]
    forced = normalize_alg(os.getenv("QSP_FORCE_SIG_ALG", ""))

    if forced:
        if forced in offered:
            return forced
        raise RuntimeError(f"Forced sig alg {forced!r} not offered by client: {offered}")

    if "sphincs" in offered:
        return "sphincs"
    if "dilithium" in offered:
        return "dilithium"

    raise RuntimeError(f"No compatible signature algorithm. client offered: {offered}")


def backend_for(alg: str) -> SignatureBackend:
    return get_sig_backend(normalize_alg(alg))
