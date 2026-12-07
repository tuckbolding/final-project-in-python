import unittest

from matchmaking import Player, match_players


class MatchPlayersTests(unittest.TestCase):
    def test_prefers_same_region_when_rating_gaps_tie(self):
        players = [
            Player("a", 1000, "west", "stock"),
            Player("b", 1000, "west", "stock"),
            Player("c", 1000, "east", "stock"),
            Player("d", 1000, "east", "stock"),
        ]

        matches, unmatched = match_players(players)

        self.assertEqual(
            [(match.player_one.player_id, match.player_two.player_id) for match in matches],
            [("a", "b"), ("c", "d")],
        )
        self.assertEqual(unmatched, [])

    def test_ruleset_must_match_and_waiting_expands_rating_range(self):
        players = [
            Player("a", 1000, "west", "stock", wait_seconds=120),
            Player("b", 1200, "west", "stock", wait_seconds=120),
            Player("c", 1000, "west", "time"),
        ]

        matches, unmatched = match_players(players)

        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].rating_gap, 200)
        self.assertEqual(unmatched, ["c"])

    def test_unmatched_player_when_gap_exceeds_limit(self):
        players = [
            Player("a", 1000, "west", "stock"),
            Player("b", 2000, "west", "stock"),
        ]

        matches, unmatched = match_players(players)

        self.assertEqual(matches, [])
        self.assertEqual(unmatched, ["a", "b"])

    def test_rejects_duplicate_ids_and_negative_wait(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            match_players(
                [
                    Player("same", 1000, "west", "stock"),
                    Player("same", 1100, "east", "stock"),
                ]
            )
        with self.assertRaisesRegex(ValueError, "negative"):
            Player("a", 1000, "west", "stock", wait_seconds=-1)
        with self.assertRaisesRegex(ValueError, "region"):
            Player("a", 1000, None, "stock")


if __name__ == "__main__":
    unittest.main()
