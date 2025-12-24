# MIT License © 2025 Motohiro Suzuki
# Stage145: Minimal frame format (stable API for client/server)

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Tuple
import struct


class QSPFrameType(IntEnum):
    HANDSHAKE = 1
    HANDSHAKE_ACK = 2
    DATA = 3
    ERROR = 4


@dataclass(frozen=True)
class QSPFrameHeader:
    frame_type: QSPFrameType
    payload_len: int


# Wire format:
#   1 byte  : frame_type (uint8)
#   4 bytes : payload_len (uint32 big-endian)
#   N bytes : payload
_HDR = struct.Struct(">BI")


def encode_frame(*, frame_type: QSPFrameType, payload: bytes) -> bytes:
    if payload is None:
        payload = b""
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload must be bytes")
    if not isinstance(frame_type, (QSPFrameType, int)):
        raise TypeError("frame_type must be QSPFrameType/int")

    ft = int(frame_type)
    plen = len(payload)
    return _HDR.pack(ft, plen) + bytes(payload)


def decode_frame(buf: bytes) -> Tuple[QSPFrameHeader, bytes]:
    if len(buf) < _HDR.size:
        raise ValueError("buffer too short for header")
    ft, plen = _HDR.unpack(buf[: _HDR.size])
    if len(buf) != _HDR.size + plen:
        raise ValueError("buffer length mismatch")
    hdr = QSPFrameHeader(frame_type=QSPFrameType(ft), payload_len=plen)
    payload = buf[_HDR.size :]
    return hdr, payload


async def read_frame(reader) -> Tuple[QSPFrameHeader, bytes]:
    head = await reader.readexactly(_HDR.size)
    ft, plen = _HDR.unpack(head)
    payload = await reader.readexactly(plen)
    hdr = QSPFrameHeader(frame_type=QSPFrameType(ft), payload_len=plen)
    return hdr, payload


async def write_frame(writer, *, frame_type: QSPFrameType, payload: bytes) -> None:
    writer.write(encode_frame(frame_type=frame_type, payload=payload))
    await writer.drain()
