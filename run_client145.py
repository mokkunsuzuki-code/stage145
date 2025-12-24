# MIT License © 2025 Motohiro Suzuki
# Stage145: Client entrypoint

import asyncio
import logging

from diagnostics.logging_config import setup_logging
from api.qsp_client_async import QSPClientAsync


async def main() -> None:
    setup_logging()
    logging.getLogger().setLevel(logging.INFO)

    c = QSPClientAsync(host="127.0.0.1", port=9000)
    try:
        ack = await c.connect_and_handshake()
        print("[Stage145] handshake OK:", ack)
    finally:
        await c.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stage145] client stopped (KeyboardInterrupt)")
