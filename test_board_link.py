"""Transport regression checks that do not need a connected board."""
import unittest
from unittest.mock import patch

from board_link import Board


class SerialStub:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.writes = []

    @property
    def timeout(self):
        return 10

    @timeout.setter
    def timeout(self, value):
        raise AssertionError('SAVE must not reconfigure the Windows serial port')

    def write(self, payload):
        self.writes.append(payload)

    def readline(self):
        return next(self.replies, b'')


class SaveTests(unittest.TestCase):
    def board(self, replies):
        board = Board.__new__(Board)
        board.ser = SerialStub(replies)
        return board

    def test_slow_partial_reply_does_not_reconfigure_or_resend(self):
        board = self.board([b'', b'OK SAVE n=4608000 ', b'', b'us=123 crc=56ea531e\n'])
        self.assertEqual(board.save(), {'n': 4608000, 'us': 123, 'crc': 0x56ea531e})
        self.assertEqual(board.ser.writes, [b'SAVE\n'])

    def test_board_error_is_not_reported_as_success(self):
        board = self.board([b'ERR saved file CRC mismatch\n'])
        with self.assertRaisesRegex(RuntimeError, 'CRC mismatch'):
            board.save()

    def test_missing_reply_is_bounded_and_not_retried(self):
        board = self.board([b''])
        with patch('board_link.time.monotonic', side_effect=[0, 0, 121]):
            with self.assertRaisesRegex(TimeoutError, 'SAVE did not return'):
                board.save()
        self.assertEqual(board.ser.writes, [b'SAVE\n'])


if __name__ == '__main__':
    unittest.main()
