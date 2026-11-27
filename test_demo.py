import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

from protocol import TCPMessages, encode


class SmartFallTests(unittest.TestCase):
    def test_split_and_combined_tcp_messages(self):
        first = {"type": "check_in"}
        second = {"type": "response"}
        frame = encode(first)
        transport = Mock()
        transport.recv.side_effect = [frame[:7], frame[7:] + encode(second)]
        channel = TCPMessages(transport)
        self.assertEqual(channel.receive("check_in"), first)
        self.assertEqual(channel.receive("response"), second)
        self.assertEqual(transport.recv.call_count, 2)

    def test_truncated_tcp_message(self):
        transport = Mock()
        transport.recv.side_effect = [b'{"type":', b""]
        with self.assertRaises(ConnectionError):
            TCPMessages(transport).receive("check_in")

    def demo_output(self, response):
        return subprocess.check_output(
            [sys.executable, "demo.py", "--response", response],
            cwd=Path(__file__).resolve().parent,
            text=True,
            timeout=15,
        )

    def test_help_flow(self):
        output = self.demo_output("need_help")
        gap = output.index("Missing reading(s): 3")
        later_reading = output.index("Reading 5:")
        self.assertLess(gap, later_reading)
        self.assertIn("Received alert_ack for SF-001", output)
        self.assertIn("Final status: caregiver_acknowledged", output)

    def test_safe_flow(self):
        output = self.demo_output("okay")
        self.assertIn("Final status: resolved_safe", output)
        self.assertNotIn("[TCP caregiver]", output)


if __name__ == "__main__":
    unittest.main()
