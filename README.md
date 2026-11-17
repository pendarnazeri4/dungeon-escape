# Dungeon Escape
[![CI](https://github.com/pendarnazeri4/dungeon-escape/actions/workflows/ci.yml/badge.svg)](https://github.com/pendarnazeri4/dungeon-escape/actions/workflows/ci.yml)
A turn-based text adventure written in Python. You wake up in a dungeon with 20 named rooms.
Fight monsters, earn coins, shop at the black market, defeat the boss and use his key to escape.


## Features

- 20 named rooms (Armory, Crypt, Library, Vault, ...) holding 16 monsters (including a boss) and 4 healing rooms, shuffled every game
- Six monster types, each with its own behaviour (a goblin steals your coins, a Free Guy doubles all damage)
- Balanced combat: no move is always safe (checked by a unit test)
- A black market with 11 items: buy, sell (for 50% of the price), or gamble on a random chest
- A hint in every monster room that tells you what is waiting inside, without giving the weakness away
- A `map` command that lists all rooms and marks the ones you have finished
- Fully type-hinted code, documented with docstrings, checked with `mypy` and covered by `pytest` tests

## How to run

Requires Python 3.10 or newer. There are no dependencies to play.

```
python dungeon_escape.py
```

## How to play

You are shown the names of all rooms. Type the name of a room (upper or lower case, it does not matter)
or one of these commands:

| Command       | What it does                                              |
|---------------|-----------------------------------------------------------|
| a room name   | Enter that room                                           |
| `map`         | Show all rooms again; finished rooms are marked `(done)`  |
| `market`      | Open the black market (buy, sell, inventory)              |
| `use`         | Use an item outside a fight (armor, potions, scroll)      |
| `exit`        | Leave the dungeon (only works if you have the key)        |

**Goal:** find and kill the boss, take his key and type `exit`.

### Rooms

```
Armory     Barracks   Cellar     Chapel     Crypt
Forge      Garden     Gallery    Granary    Hall
Kennel     Kitchen    Library    Mine       Pantry
Prison     Shrine     Stable     Tower      Vault
```

Every game the 16 monsters and 4 healing rooms are shuffled between these names, so the
Crypt can be a healing spring in one game and the boss's lair in the next.
A healing room gives +25 health, once. Your health can never go above 200.

### Fighting

In a fight, type one of your three moves, or `ITEMS` to use a fight item.
The monster picks a random move every round.

| You \ Monster        | tail of death | punch of light | kick of youth |
|----------------------|---------------|----------------|---------------|
| sword of death       | you get hurt  | tie            | monster hurt  |
| axe of light         | monster hurt  | you get hurt   | tie           |
| shield of protection | tie           | monster hurt   | you get hurt  |

Every move beats one monster move, ties with another and loses to the third, so no move is always safe.
Because the monster's move is random, your health, your items and the monster's luck decide the fight.

Some monsters are luckier than others: a lucky monster turns some of your hits into ties,
and a weak one turns some of its own hits into ties.

### Monsters

| Monster  | Count | Health | Reward            | Special                                   |
|----------|-------|--------|-------------------|-------------------------------------------|
| Monster  | 2     | 50     | 50 coins          |                                           |
| Weakling | 2     | 75     | 10 coins          | easier to hit                             |
| Brute    | 3     | 50     | 25 coins          | harder to hit                             |
| Free Guy | 4     | 50     | 40 coins          | all damage dealt and taken is doubled     |
| Goblin   | 4     | 25     | stolen coins back | low damage, steals 5 or 10 coins per hit  |
| Boss     | 1     | 150    | the key           | the hardest monster                       |

### Black market

Type `market` at any time. Items you buy can be sold back for half of the price.

| Item           | Price | Effect                                                   |
|----------------|-------|----------------------------------------------------------|
| armor          | 100   | +100 health (max health is 200)                          |
| healing potion | 50    | +40 health                                               |
| 2x potion      | 200   | double damage for one fight                              |
| fire potion    | 75    | 5 damage per round for 10 rounds                         |
| lucky charm    | 80    | +0.15 luck for one fight                                 |
| smoke bomb     | 80    | escape from a fight; the monster keeps its health        |
| second chance  | 250   | revive once with 50 health (used automatically)          |
| 2x loot        | 175   | double the coins from kills                              |
| golden pass    | 50    | +25% coins from every monster                            |
| scout scroll   | 40    | reveals which monster is in a room you name              |
| random chest   | 125   | a random item... or poison (-20 health, never kills) or a reset that removes all your items |

## Development

```
pip install -r requirements-dev.txt
python -m pytest                   # run the tests
python -m mypy dungeon_escape.py   # check the type hints
```

## Project structure

```
dungeon_escape.py        the game
test_dungeon_escape.py   the tests
requirements-dev.txt     test and type-check tools
```

## What I learned

- Replacing copy-pasted blocks with data tables and small functions
- Separating game logic from the main loop so it can be tested (`main()`, `if __name__ == "__main__"`)
- Making random and interactive code testable with `monkeypatch`
- Type hints, `dataclass`, `TypedDict` and `mypy`

## Roadmap

- [ ] Graphical version with images and animations (`pygame-ce`), reusing the same room names as labels on the map
- [ ] Save and load game
- [x] Balance pass on the combat rules

## License

MIT. See [LICENSE](LICENSE) file.

## Author

Pendar P Nazeri - [GitHub](https://github.com/pendarnazeri4)