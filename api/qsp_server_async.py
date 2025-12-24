# MIT License © 2025 Motohiro Suzuki
# Stage145: Async server with algorithm-agile PQC signature handshake

from __future__ import annotations

import asyncio
import json
import logging
from typing import Optional, Dict, Any

from qsp_core.sig_engine import choose_server_sig_alg, backend_for
from transport.message_frame import QSPFrameType, read_frame, write_frame

logger = logging.getLogger(__name__)


class QSPServerAsync:
    def __init__(self, host: str = "127.0.0.1", port: int = 9000):
        self.host = host
        self.port = port
        self._server: Optional[asyncio.base_events.Server] = None

    async def serve_forever(self) -> None:
        self._server = await asyncio.start_server(self._handle_client, self.host, self.port)
        sock = self._server.sockets[0].getsockname() if self._server.sockets else (self.host, self.port)
        logger.info("QSPServerAsync listening on %s", sock)
        async with self._server:
            await self._server.serve_forever()

    async def _handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        peer = writer.get_extra_info("peername")
        logger.info("client connected: %s", peer)
        try:
            # Expect HANDSHAKE
            hdr, payload = await read_frame(reader)
            if hdr.frame_type != QSPFrameType.HANDSHAKE:
                await write_frame(writer, frame_type=QSPFrameType.ERROR, payload=b"expected HANDSHAKE")
                writer.close()
                await writer.wait_closed()
                return

            hs = json.loads(payload.decode("utf-8"))
            client_algs = hs.get("sig_algs", [])
            client_pk_b64 = hs.get("client_pk_b64", "")
            client_sig_b64 = hs.get("client_sig_b64", "")
            transcript_b64 = hs.get("transcript_b64", "")

            # Select algorithm
            chosen = choose_server_sig_alg(client_algs)
            backend = backend_for(chosen)

            # Decode b64
            import base64

            client_pk = base64.b64decode(client_pk_b64.encode("ascii")) if client_pk_b64 else b""
            client_sig = base64.b64decode(client_sig_b64.encode("ascii")) if client_sig_b64 else b""
            transcript = base64.b64decode(transcript_b64.encode("ascii")) if transcript_b64 else b""

            ok = backend.verify(transcript, client_sig, client_pk)
            if not ok:
                logger.warning("HANDSHAKE verify failed (%s) from %s", chosen, peer)
                await write_frame(writer, frame_type=QSPFrameType.ERROR, payload=b"handshake verify failed")
                writer.close()
                await writer.wait_closed()
                return

            # Server sends ACK with chosen algorithm
            ack = {"chosen_sig_alg": chosen}
            await write_frame(writer, frame_type=QSPFrameType.HANDSHAKE_ACK, payload=json.dumps(ack).encode("utf-8"))
            logger.info("HANDSHAKE OK (%s) peer=%s", chosen, peer)

            # Stage145 scope: stop here (handshake boundary)
            writer.close()
            await writer.wait_closed()
            logger.info("client closed: %s", peer)

        except asyncio.IncompleteReadError:
            logger.info("client disconnected early: %s", peer)
        except Exception as e:
            logger.exception("server error peer=%s err=%s", peer, e)
            try:
                await write_frame(writer, frame_type=QSPFrameType.ERROR, payload=b"server exception")
            except Exception:
                pass
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass
