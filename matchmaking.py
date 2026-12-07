"""A small, local matchmaking prototype for Super Smash Bros. Ultimate queues."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


@dataclass(frozen=True)
class Player:
    """A player's matchmaking preferences and current queue status."""

    player_id: str
    rating: int
    region: str
    ruleset: str
    wait_seconds: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.player_id, str) or not self.player_id.strip():
            raise ValueError("player_id must not be empty")
        if not isinstance(self.region, str) or not self.region.strip():
            raise ValueError("region must not be empty")
        if not isinstance(self.ruleset, str) or not self.ruleset.strip():
            raise ValueError("ruleset must not be empty")
        if isinstance(self.rating, bool) or not isinstance(self.rating, int):
            raise ValueError("rating must be an integer")
        if isinstance(self.wait_seconds, bool) or not isinstance(self.wait_seconds, int):
            raise ValueError("wait_seconds must be an integer")
        if self.wait_seconds < 0:
            raise ValueError("wait_seconds must not be negative")


@dataclass(frozen=True)
class Match:
    player_one: Player
    player_two: Player
    rating_gap: int
    same_region: bool


def match_players(
    players: Sequence[Player],
    *,
    max_skill_gap: int = 500,
    gap_expansion_per_minute: int = 100,
) -> tuple[list[Match], list[str]]:
    """Greedily form compatible pairs and return the IDs left in the queue.

    Rulesets must match. The allowed rating gap starts at ``max_skill_gap``
    and expands once per full minute that both players have waited. Candidate
    pairs are prioritized by rating gap, same-region preference, then wait
    time; ties are broken by player ID for reproducible results.
    """
    if max_skill_gap < 0 or gap_expansion_per_minute < 0:
        raise ValueError("skill gap settings must not be negative")

    player_ids = [player.player_id for player in players]
    if len(player_ids) != len(set(player_ids)):
        raise ValueError("player_id values must be unique")

    candidates: list[tuple[tuple[int, int, int, str, str], Match]] = []
    for index, first in enumerate(players):
        for second in players[index + 1 :]:
            if first.ruleset != second.ruleset:
                continue
            rating_gap = abs(first.rating - second.rating)
            shared_wait_minutes = min(first.wait_seconds, second.wait_seconds) // 60
            allowed_gap = max_skill_gap + shared_wait_minutes * gap_expansion_per_minute
            if rating_gap > allowed_gap:
                continue

            first_id, second_id = sorted((first.player_id, second.player_id))
            same_region = first.region == second.region
            priority = (
                rating_gap,
                0 if same_region else 1,
                -min(first.wait_seconds, second.wait_seconds),
                first_id,
                second_id,
            )
            candidates.append(
                (priority, Match(first, second, rating_gap, same_region))
            )

    candidates.sort(key=lambda candidate: candidate[0])
    matched_ids: set[str] = set()
    matches: list[Match] = []
    for _, candidate in candidates:
        ids = {candidate.player_one.player_id, candidate.player_two.player_id}
        if not ids & matched_ids:
            matches.append(candidate)
            matched_ids.update(ids)

    unmatched = sorted(set(player_ids) - matched_ids)
    return matches, unmatched


def _read_players(path: str) -> list[Player]:
    content = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    data = json.loads(content)
    if not isinstance(data, list):
        raise ValueError("input JSON must be a list of player objects")
    return [Player(**item) for item in data]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Pair Smash Ultimate players by ruleset, rating, region, and wait time."
    )
    parser.add_argument(
        "input",
        help="JSON file containing player objects, or '-' to read JSON from stdin",
    )
    parser.add_argument("--max-skill-gap", type=int, default=500)
    parser.add_argument("--gap-expansion-per-minute", type=int, default=100)
    args = parser.parse_args()

    try:
        players = _read_players(args.input)
        matches, unmatched = match_players(
            players,
            max_skill_gap=args.max_skill_gap,
            gap_expansion_per_minute=args.gap_expansion_per_minute,
        )
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as error:
        parser.error(str(error))

    result = {
        "matches": [
            {
                "players": [match.player_one.player_id, match.player_two.player_id],
                "rating_gap": match.rating_gap,
                "same_region": match.same_region,
                "ruleset": match.player_one.ruleset,
            }
            for match in matches
        ],
        "unmatched": unmatched,
    }
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
