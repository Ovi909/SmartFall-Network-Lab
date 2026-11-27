"""Newline-delimited JSON over a TCP byte stream."""
import json


def encode(message):
    return (json.dumps(message) + "\n").encode("utf-8")


class TCPMessages:
    def __init__(self, connection):
        self.connection = connection
        self.buffer = bytearray()

    def send(self, message):
        self.connection.sendall(encode(message))

    def receive(self, expected_type):
        while b"\n" not in self.buffer:
            chunk = self.connection.recv(4096)
            if not chunk:
                raise ConnectionError("TCP connection closed before a full message arrived")
            self.buffer.extend(chunk)
        line, _, self.buffer = self.buffer.partition(b"\n")
        message = json.loads(line)
        if message.get("type") != expected_type:
            raise ValueError(f"Expected {expected_type}, received {message}")
        return message
