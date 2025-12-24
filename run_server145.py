# MIT License © 2025 Motohiro Suzuki
# Stage145: Server entrypoint

import asyncio
import logging

from diagnostics.logging_config import setup_logging
from api.qsp_server_async import QSPServerAsync


async def main() -> None:
    setup_logging()
    logging.getLogger().setLevel(logging.INFO)

    server = QSPServerAsync(host="127.0.0.1", port=9000)
    await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stage145] server stopped (KeyboardInterrupt)")
