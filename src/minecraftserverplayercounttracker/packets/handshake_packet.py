from enum import Enum
from .base import PacketBase

class Intent(Enum):
    STATUS = 1
    LOGIN = 2
    TRANSFER = 3

class HandshakePacket(PacketBase):
    protocol_version: int
    server_address: str
    server_port: str
    server_port: int
    intent: Intent

    def __init__(self, protocol_version = 777, server_address = '127.0.0.1', server_port = 25565, intent = Intent.STATUS):
        super().__init__()
        self.packet_id = 0x0
        self.protocol_version = protocol_version
        self.server_address = server_address
        self.server_port = server_port
        self.intent = intent

    # Adds packet data, then returns super method from base to append packet length and protocol version
    def build(self) -> bytes:
        self.data = b''

        # Build Packet
        # Protocol Version
        self.data += self.encode_varint(self.protocol_version)
        # Server Address
        self.data += self.encode_string(self.server_address)
        # Server Port
        self.data += self.server_port.to_bytes(2)
        # Intent
        self.data += self.encode_varint(self.intent.value)

        return super().build()