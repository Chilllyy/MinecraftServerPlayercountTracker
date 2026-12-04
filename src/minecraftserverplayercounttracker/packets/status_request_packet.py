from .base import PacketBase

class StatusRequestPacket(PacketBase):
    def __init__(self):
        super().__init__()
        self.packet_id = 0x0

    def build(self) -> bytes:
        self.data = bytearray()
        return super().build()