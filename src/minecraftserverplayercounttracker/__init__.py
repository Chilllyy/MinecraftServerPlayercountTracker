import socket
import time
from .packets.base import PacketBase
from .packets.handshake_packet import HandshakePacket
from .packets.status_request_packet import StatusRequestPacket
from .packets.status_response_packet import StatusResponsePacket

URL = '127.0.0.1'
#URL = 'play.ranchmc.farm'
PORT = 25565
def main() -> None:
    handshake_packet = HandshakePacket(server_address=URL, server_port=PORT)
    status_request_packet = StatusRequestPacket()
    # TODO basic error handling for malformed packets and dropped network
    # TODO Socket retry and reconnecting (increasing time, maximum of 1 minute between retries and infinitely retrying until stopped)
    # TODO logging to print
    # TODO config file that is generated on first run and used to read server URL and port

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(5)
        sock.connect((URL, PORT))

        print("Sending Handshake Packet!")
        sock.sendall(handshake_packet.build())

        print("Sending Status Request Packet")

        sock.sendall(status_request_packet.build())

        data = receive_packet(sock)

        server_data: StatusResponsePacket = StatusResponsePacket(data)

        print(f"\nServer has {server_data.getPlayerCount()} Player(s) Online")
        if (not server_data.isServerEmpty()):
            for player in server_data.getPlayers():
                player_name = player['name']
                player_uuid = player['id']

                print("\nPlayer Found:\n")
                print(f"Name: {player_name}\n")
                print(f"UUID: {player_uuid}\n")

        sock.close()

# Receives a Minecraft Packet, reads first Varint for packet length, then catches the rest and returns raw data
def receive_packet(sock):
    packet_length_data = bytearray()

    while True:
        byte = sock.recv(1)
        if not byte:
            raise ConnectionError("Connection closed/lost while reading Packet Length")

        packet_length_data.extend(byte)

        # if first bit of byte is 0 (VarInt is finished)
        if (byte[0] & 0x80) == 0:
            break

        # if VarInt is more than 5 bytes, per minecraft protocol this is not allowed
        if len(packet_length_data) >= 5:
            raise ValueError("varInt too big, 5 bytes maximum")

    packet_length, _ = PacketBase.decode_varint(packet_length_data)

    data = bytearray()

    # Begin receiving rest of packet after fully receiving packet size VarInt
    while len(data) < packet_length:
        # Receive a chunk of 16384 bytes or remaining data, whichever is smallest
        chunk = sock.recv(min(16384, packet_length - len(data)))
        if not chunk:
            raise ConnectionError("Incomplete Packet")

        data.extend(chunk)

    return packet_length_data + data