class PacketBase:
    data: bytes
    packet_id: int
    def __init__(self):
        self.data = b''

    # Encodes int to minecraft-formatted VarInt, returns bytes of varint
    # :param num: The number to convert
    # :return bytes: the encoded number
    @staticmethod
    def encode_varint(num: int) -> bytes:
        result = b''

        while True:
            byte = num & 0x7F

            num >>= 7
            if num != 0:
                byte |= 0x80
            result += byte.to_bytes()

            if num == 0:
                break

        return result

    # Decodes minecraft VarInt to normal int
    # :param data: the full data
    # :param offset: the offset to work off of
    # :return tuple[int, int]: a tuple with two values, the first one being the number, the second one being the offset
    @staticmethod
    def decode_varint(data, offset = 0) -> tuple[int,int]:
        result = 0
        shift = 0

        while True:
            if offset >= len(data):
                raise EOFError("Unexpected End of Packet")
            byte = data[offset]
            offset += 1

            result |= (byte & 0x7F) << shift

            if not byte & 0x80:
                break

            shift += 7

        #Convert to 32-bit signed int
        if shift >= 2**31:
            result -= 2**32

        return result, offset

    # Encodes string to minecraft format for packets, prefixed with length
    # :param string: The String to encode
    # :return bytes: Final Data prefixed with length, can be encoded to packet data directly
    @staticmethod
    def encode_string(string: str) -> bytes:
        string_data = string.encode('utf-8')
        string_length = len(string_data)

        return PacketBase.encode_varint(string_length) + string_data

    # Decodes string from packet data
    # :param data: The full packet
    # :length: The string length
    # :offset: The offset at which to start at
    # :return tuple[str,int]: Tuple of string and which offset it is now at after the string
    @staticmethod
    def decode_string(data: bytes, length: int, offset: int) -> tuple[str, int]:
        string_data = data[offset:offset + length]

        string = string_data.decode('utf-8')

        offset += length

        return string, offset

    # Builds packet, encodes Length of Packet ID & Data, Packet ID and Byte Array of Data
    # :return bytes: Final packet, prefixed by packet length, then ID, then the actual packet data, ready to be sent over the socket!
    def build(self) -> bytes:
        final_packet = b''
        packet_id = self.encode_varint(self.packet_id)
        final_packet += packet_id + self.data
        packet_length = self.encode_varint(len(final_packet))

        return packet_length + final_packet