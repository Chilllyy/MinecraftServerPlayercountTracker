from json import loads
from .base import PacketBase
class StatusResponsePacket:
    packet_length: int
    packet_id: int
    string_length: int

    json_object = None

    def __init__(self, response):
        self.packet_length, offset = PacketBase.decode_varint(response, 0)
        self.packet_id, offset = PacketBase.decode_varint(response, offset)
        self.string_length, offset = PacketBase.decode_varint(response, offset)

        string, offset = PacketBase.decode_string(response, self.string_length, offset)

        self.json_object = loads(string)

    def getPlayerCount(self):
        return self.json_object['players']['online']

    def isServerEmpty(self):
        return self.getPlayerCount() == 0

    def getPlayers(self):
        return self.json_object['players']['sample']