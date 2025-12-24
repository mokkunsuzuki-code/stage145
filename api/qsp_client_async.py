# MIT License © 2025 Motohiro Suzuki
# Stage145: Async client with algorithm-agile PQC signature handshake

from __future__ import annotations

import asyncio
import base64
import json
import logging
from typing import Optional, Dict, Any, List

from qsp_core.sig_engine import supported_sig_algs, backend_for
from transport.message_frame import QSPFrameType, read_frame, write_frame

logger = logging.getLogger(__name__)


class QSPClientAsync:
    def __init__(self, host: str = "127.0.0.1", port: int = 9000):
        self.host = host
        self.port = port
        self.reader: Optional[asyncio.StreamReader] = None
        self.writer: Optional[asyncio.StreamWriter] = None

    async def connect_and_handshake(self) -> Dict[str, Any]:
        self.reader, self.writer = await asyncio.open_connection(self.host, self.port)
        logger.info("Connected to %s:%s", self.host, self.port)

        # Client advertises supported algorithms (preference order)
        algs = supported_sig_algs()

        # For handshake signing, pick the first preference (sphincs) to demonstrate.
        chosen_for_client_sig = algs[0]
        backend = backend_for(chosen_for_client_sig)

        pk, sk = backend.keypair()

        # Transcript is a stable byte string over which the signature is computed
        transcript = self._build_handshake_transcript(algs)

        sig = backend.sign(transcript, sk)

        hs = {
            "sig_algs": algs,
            "client_pk_b64": base64.b64encode(pk).decode("ascii"),
            "client_sig_b64": base64.b64encode(sig).decode("ascii"),
            "transcript_b64": base64.b64encode(transcript).decode("ascii"),
        }

        await write_frame(self.writer, frame_type=QSPFrameType.HANDSHAKE, payload=json.dumps(hs).encode("utf-8"))

        hdr, payload = await read_frame(self.reader)
        if hdr.frame_type == QSPFrameType.ERROR:
            raise RuntimeError(f"Server ERROR: {payload.decode('utf-8', errors='replace')}")

        if hdr.frame_type != QSPFrameType.HANDSHAKE_ACK:
            raise RuntimeError(f"Unexpected frame: {hdr.frame_type}")

        ack = json.loads(payload.decode("utf-8"))
        logger.info("Handshake ACK: %s", ack)
        return ack

    def _build_handshake_transcript(self, algs: List[str]) -> bytes:
        # Deterministic transcript: version + ordered alg list
        obj = {"qsp_version": "stage145", "sig_algs": algs}
        return json.dumps(obj, separators=(",", ":"), sort_keys=True).encode("utf-8")

    async def close(self) -> None:
        if self.writer:
            self.writer.close()
            await self.writer.wait_closed()
            self.writer = None
            self.reader = None
