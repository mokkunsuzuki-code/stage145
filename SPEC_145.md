# Stage145 Specification
MIT License © 2025 Motohiro Suzuki

## Title
Stage145: Session Cipher Formalization – Signature Agility Boundary

## Purpose
Stage145 formally establishes the **cryptographic session boundary** of the QSP protocol by:

- Finalizing the HANDSHAKE phase
- Completing **signature algorithm agility**
- Preparing the protocol for Session Cipher (AES) elevation in Stage146

This stage intentionally **does not yet transmit encrypted application data**.
Its role is to prove that cryptographic negotiation, validation, and boundary control
operate correctly and deterministically.

---

## Scope

### In Scope
- Async client/server communication (asyncio)
- HANDSHAKE protocol
- Signature algorithm negotiation (PQC / classical)
- Native cryptographic backend loading (dylib)
- Explicit session boundary after HANDSHAKE
- Fail-fast termination on invalid negotiation

### Out of Scope
- Encrypted payload transmission
- Session Cipher (AES-GCM) activation
- Rekeying and key rotation
- QKD integration

---

## Protocol Flow

1. Client connects to server
2. Client sends HANDSHAKE frame with:
   - Supported signature algorithms
3. Server selects one algorithm:
   - Example: `sphincs`
4. Server verifies HANDSHAKE validity
5. Server replies with HANDSHAKE ACK:
   - `chosen_sig_alg`
6. Client validates ACK
7. Session boundary is reached
8. Connection is closed intentionally

This behavior is **correct by design**.

---

## Signature Algorithm Agility

Stage145 supports **pluggable signature backends**.

### Characteristics
- Algorithm choice is dynamic
- Implemented via `sig_engine` abstraction
- Backend resolved at runtime

### Example
chosen_sig_alg = "sphincs"

yaml
コードをコピーする

The same protocol flow works identically for future PQC or classical algorithms.

---

## Native Cryptography Integration

Stage145 uses **real native cryptographic implementations**.

- PQClean-based SPHINCS+ wrappers
- Loaded via `.dylib`
- No mock or placeholder crypto

This ensures:
- Realistic performance characteristics
- Correct memory and ABI handling
- Production-relevant behavior

---

## Security Properties

### Guaranteed
- Strong authentication boundary
- Algorithm downgrade resistance
- Deterministic failure behavior
- Explicit session lifecycle

### Fail-Fast Policy
Any of the following results in immediate termination:
- Unsupported algorithm
- Invalid HANDSHAKE
- Backend load failure
- Signature verification failure

---

## Design Rationale

Stage145 intentionally isolates:
- **Authentication**
- **Negotiation**
- **Session establishment**

from:
- **Encryption**
- **Key usage**
- **Data transport**

This separation enables:
- Formal reasoning
- Easier security audits
- Safe incremental evolution

---

## Next Stage

Stage146 will:
- Elevate AES-GCM to a formal Session Cipher
- Bind encryption strictly to post-HANDSHAKE sessions
- Preserve all guarantees proven in Stage145

---

## Status
**Stage145 is complete and verified.**