# final-project-in-python
cs101 final project in python

## Smash Ultimate matchmaking prototype

This local prototype pairs players with the same ruleset, preferring small
rating differences and players in the same region. To reduce long waits, the
maximum rating gap expands by 100 points for every full minute both players
have waited. It is a standalone matching algorithm and does not connect to
Nintendo's online service.

Create a JSON file containing players, for example:

```json
[
  {"player_id": "player-1", "rating": 1500, "region": "west", "ruleset": "3-stock", "wait_seconds": 30},
  {"player_id": "player-2", "rating": 1580, "region": "west", "ruleset": "3-stock", "wait_seconds": 45}
]
```

Run the matcher with:

```sh
python matchmaking.py players.json
```

Use `-` instead of `players.json` to read JSON from standard input. The output
is JSON with the proposed pairs and any unmatched player IDs. Run the tests
with `python -m unittest discover -s tests`.
