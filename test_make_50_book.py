"""Regression tests for forced passes. No solver outputs are needed."""

import unittest
from unittest.mock import patch

import make_50_book as book
import reversi_misc as r


class ForcedPassTest(unittest.TestCase):
    def setUp(self):
        # Keep each test independent of any previous book generation.
        state = patch.multiple(book, results={}, memo={}, memolist=[])
        state.start()
        self.addCleanup(state.stop)

    def pass_position(self, record, empties):
        obf = r.gamerecord_to_obf(record)
        self.assertTrue(obf.endswith(" X;"))
        self.assertEqual(obf.count("-"), empties)
        black, white = r.obf_to_bitboards(obf)
        self.assertEqual(r.get_moves(black, white), 0)
        self.assertNotEqual(r.get_moves(white, black), 0)
        return black, white

    def test_unknown_interval_at_52(self):
        black, white = self.pass_position("d3c3b3b2f5a3a1c1", 52)
        self.assertEqual(book.dfs(*r.board_unique(black, white)), (-64, 64))

    def test_interval_at_50(self):
        black, white = self.pass_position("d3c3b3b2b1a1f5d6d7c1", 50)
        # A synthetic interval tests both endpoint order and sign.
        book.results[r.board_unique(white, black)] = (2, 6)
        self.assertEqual(book.dfs(*r.board_unique(black, white)), (-6, -2))

    def test_last_move_after_pass(self):
        # Start dfs here, below the normal 50-empty cutoff. No mock scores.
        black, white = self.pass_position(
            "d3c3b3b2f5a3a1c1e3f2f3f4d6c7e6c6g4f6g1f1"
            "d7b4b8h4g2h2h1g5b5b6b7c4e2h3c5d2h6a4f7g8"
            "f8c8d1g7h7c2d8h5a2e8e7g3h8a8a7b1a6e1a5",
            1,
        )
        sq = r.str2index("g6")
        self.assertEqual(r.get_moves(white, black), 1 << sq)
        flipped = r.flip(sq, white, black)
        self.assertEqual((black ^ flipped).bit_count(), 23)
        self.assertEqual((white ^ flipped ^ (1 << sq)).bit_count(), 41)
        self.assertEqual(book.dfs(*r.board_unique(white, black)), (18, 18))
        self.assertEqual(book.dfs(*r.board_unique(black, white)), (-18, -18))


if __name__ == "__main__":
    unittest.main()
