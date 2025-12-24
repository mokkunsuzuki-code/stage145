# QSP – Stage145
MIT License © 2025 Motohiro Suzuki

## Overview

Stage145 is a **cryptographic protocol milestone** in the QSP (Quantum-Safe Protocol) project.

This stage proves that:
- Post-quantum signature algorithms can be negotiated dynamically
- Native cryptographic implementations can be safely integrated
- Protocol boundaries can be clearly enforced before encryption begins

Stage145 deliberately stops **just before encrypted data transfer**.

---

## What Is QSP?

QSP is an experimental protocol framework designed to explore:

- Post-Quantum Cryptography (PQC)
- Algorithm agility
- Clean cryptographic boundaries
- Future integration of QKD and classical encryption

It is built step-by-step with explicit specifications at each stage.

---

## What Stage145 Achieves

### ✔ Signature Algorithm Agility
- Client and server negotiate signature algorithms at runtime
- Example: SPHINCS+ (PQC)

### ✔ Real Cryptography
- Native `.dylib` cryptographic backends
- PQClean-based implementations
- No mock or simulated crypto

### ✔ Explicit Session Boundary
- HANDSHAKE completes authentication
- No encrypted payloads yet
- Connection closed intentionally after verification

### ✔ Fail-Fast Security Model
- Any invalid state results in immediate termination
- No undefined or ambiguous behavior

---

## Why This Stage Matters

Stage145 separates **authentication correctness** from **encryption complexity**.

This allows:
- Precise verification of protocol safety
- Easier auditing and review
- Safer extension to AES and QKD in later stages

Many real-world protocol vulnerabilities arise from mixing these concerns.
Stage145 avoids that class of errors by design.

---

## Execution

### Server
```bash
python3 run_server145.py
Client
bash
コードをコピーする
python3 run_client145.py
Expected Result
Client and server connect

Signature algorithm is negotiated

HANDSHAKE succeeds

Session closes cleanly

This behavior indicates correct operation.

Project Philosophy
This project demonstrates that:

Advanced cryptographic protocols can be built incrementally

Clear specifications reduce implementation risk

AI-assisted development can accelerate learning and execution
without sacrificing correctness

Stage145 was implemented by an individual developer
without prior professional cryptography experience,
using structured AI assistance and disciplined iteration.

Next Steps
Stage146: AES-GCM Session Cipher formalization

Stage147+: QKD-based key supply integration

License
MIT License © 2025 Motohiro Suzuki