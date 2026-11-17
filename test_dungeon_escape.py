import itertools
import pytest
import dungeon_escape as game
def new_monsters(**changes):
    values = dict(name='Test', health=50, reward=10, hint='...', player_luck=0.5 )
    values.update(changes)
    return game.Monster(**values)
def feed_inputs(monkeypatch, answers):
    answers = iter(answers)
    monkeypatch.setattr('builtins.input', lambda prompt='': next(answers))
@pytest.fixture
def player():
    return game.Player()
def test_there_are_16_monsters_with_one_boss():
    names = [monster.name for monster in game.make_monsters()]
    assert len(names) == 16
    assert names.count('Boss') ==1
    assert names.count('Goblin') ==4
    assert names.count('Free Guy') ==4
def test_monsters_do_not_share_their_health():
    monsters = game.make_monsters()
    monsters[0].health = 0
    assert monsters[1].health ==50
def test_build_rooms_has_20_rooms_with_4_health_rooms():
    rooms = game.build_rooms(game.make_monsters())
    assert list(rooms) == list(game.ROOM_NAMES)
    health_rooms = [room for room in rooms.values() if room == game.HEALTH_ROOM]
    monster_rooms = [room for room in rooms.values() if isinstance(room, game.Monster)]
    assert len(health_rooms) == 4
    assert len(monster_rooms) == 16
@pytest.mark.parametrize('player_move', game.player_moves)
@pytest.mark.parametrize('monster_move', game.monster_moves)
def test_every_move_pair_has_an_outcome(player_move, monster_move):
    outcome = game.outcomes[(player_move, monster_move)]
    assert outcome.lower() in ('monster_hurt','player_hurt','tie')
@pytest.mark.parametrize('outcome',['player_hurt','monster_hurt','tie'])
def test_neutral_luck_changes_nothing(outcome):
    assert game.apply_luck(outcome, 0.5) == outcome
def test_maximum_luck_blocks_monster_hits():
    assert game.apply_luck('player_hurt', 1.0).lower() == 'tie'
    assert game.apply_luck('monster_hurt', 1.0) == 'monster_hurt'
def test_minimum_luck_blocks_player_hits():
    assert game.apply_luck('monster_hurt', 0.0).lower() == 'tie'
    assert game.apply_luck('player_hurt', 0.0) == 'player_hurt'
@pytest.mark.parametrize('start, amount, expected', [
    (100,25,125),
    (190,25,200),
    (200,40,200),
])
def test_heal_never_goes_above_the_cap(player,start,amount,expected):
    player.health = start
    game.heal(player, amount)
    assert player.health == expected
def test_remove_item_deletes_the_entery_at_zero(player):
    player.inventory = {'armor': 2}
    game.remove_item(player, 'armor')
    assert player.inventory == {'armor': 1}
    game.remove_item(player, 'armor')
    assert player.inventory == {}
def test_reset_keeps_health_and_coins(player):
    player.health = 77
    player.coins = 123
    player.inventory = {'armor': 1}
    player.loot_multiplier = 2
    player.loot_multiplier = 1.25
    game.reset_upgrades(player)
    assert player.inventory == {}
    assert player.loot_multiplier == 1
    assert player.golden_multiplier ==1.0
    assert player.health == 77
    assert player.coins == 123
def test_poison_never_kills(player, monkeypatch):
    monkeypatch.setattr(game.random, 'choice', lambda options: 'poison')
    player.health = 10
    game.open_chest(player)
    assert player.health == 1
def test_chest_can_give_an_item(player, monkeypatch):
    monkeypatch.setattr(game.random, 'choice', lambda options: 'armor')
    game.open_chest(player)
    assert player.inventory == {'armor': 1}
def test_chest_pool_has_bad_items_but_no_second_chest(player, monkeypatch):
    seen = {}
    def capture(options):
        seen['options'] = list(options)
        return 'armor'
    monkeypatch.setattr(game.random, 'choice', capture)
    game.open_chest(player)
    assert 'random chest' not in seen['options']
    assert {'poison', 'reset'} <= set(seen['options'])
def test_buy_takes_coins_and_adds_the_item(player, monkeypatch):
    player.coins = 100
    feed_inputs(monkeypatch, ['armor'])
    game.buy(player)
    assert player.coins == 0
    assert player.inventory == {'armor': 1}
def test_buy_fails_without_enough_coins(player, monkeypatch):
    player.coins = 99
    feed_inputs(monkeypatch, ['armor'])
    game.buy(player)
    assert player.coins == 99
    assert player.inventory == {}
def test_buy_unknown_item_changes_nothing(player, monkeypatch):
    player.coins = 500
    feed_inputs(monkeypatch, ['sword of doom'])
    game.buy(player)
    assert player.coins == 500
    assert player.inventory == {}
def test_buying_a_chest_opens_it(player, monkeypatch):
    player.coins = 200
    monkeypatch.setattr(game.random, 'choice', lambda options: 'armor')
    feed_inputs(monkeypatch, ['random chest'])
    game.buy(player)
    assert player.coins == 75
    assert player.inventory == {'armor': 1}
def test_sell_pays_half_the_price(player, monkeypatch):
    player.inventory = {'fire potion': 1}
    feed_inputs(monkeypatch, ['fire potion'])
    game.sell(player)
    assert player.coins == 37
    assert player.inventory == {}
def test_cannot_sell_an_item_you_do_not_own(player, monkeypatch):
    feed_inputs(monkeypatch, ['armor'])
    game.sell(player)
    assert player.coins == 0
def test_armor_heals_up_to_the_cap(player, monkeypatch):
    player.health = 150
    player.inventory = {'armor': 1}
    feed_inputs(monkeypatch, ['armor'])
    game.use_item(player, {})
    assert player.health == game.MAX_HEALTH
    assert player.inventory == {}
def test_armor_is_kept_when_health_is_full(player, monkeypatch):
    player.health = game.MAX_HEALTH
    player.inventory = {'armor': 1}
    feed_inputs(monkeypatch, ['armor'])
    game.use_item(player, {})
    assert player.inventory == {'armor': 1}
def test_2x_loot_does_not_stack(player, monkeypatch):
    player.inventory = {'2x loot': 2}
    feed_inputs(monkeypatch, ['2x loot', '2x loot'])
    game.use_item(player, {})
    game.use_item(player, {})
    assert player.loot_multiplier == 2
    assert player.inventory == {'2x loot': 1}
def test_golden_pass_adds_25_percent(player, monkeypatch):
    player.inventory = {'golden pass': 1}
    feed_inputs(monkeypatch, ['golden pass'])
    game.use_item(player, {})
    assert player.golden_multiplier == 1.25
def test_scout_scroll_with_a_wrong_room_is_not_used_up(player, monkeypatch):
    player.inventory = {'scout scroll': 1}
    feed_inputs(monkeypatch, ['scout scroll', 'zz'])
    game.use_item(player, {'a': game.HEALTH_ROOM})
    assert player.inventory == {'scout scroll': 1}
def test_scout_scroll_names_the_monster(player, monkeypatch, capsys):
    boss = new_monsters(name='Boss', health=150)
    player.inventory = {'scout scroll': 1}
    feed_inputs(monkeypatch, ['scout scroll', 'a'])
    game.use_item(player, {'a': boss})
    assert 'Boss' in capsys.readouterr().out
    assert player.inventory == {}
def test_winning_pays_the_reward(player, monkeypatch):
    monkeypatch.setattr(game, 'monster_moves', ['kick of youth'])
    monster = new_monsters(health=1, reward=50)
    feed_inputs(monkeypatch, ['sword of death'])
    game.fight(player, monster)
    assert monster.health <= 0
    assert player.coins == 50


def test_reward_uses_loot_and_golden_multipliers(player, monkeypatch):
    monkeypatch.setattr(game, 'monster_moves', ['kick of youth'])
    player.loot_multiplier = 2
    player.golden_multiplier = 1.25
    monster = new_monsters(health=1, reward=50)
    feed_inputs(monkeypatch, ['sword of death'])
    game.fight(player, monster)
    assert player.coins == 125


def test_dying_gives_no_reward(player, monkeypatch, capsys):
    monkeypatch.setattr(game, 'monster_moves', ['tail of death'])
    player.health = 1
    monster = new_monsters(health=1000, reward=50)
    feed_inputs(monkeypatch, ['sword of death'])
    game.fight(player, monster)
    assert player.health <= 0
    assert player.coins == 0
    assert 'YOU KILLED THE MONSTER' not in capsys.readouterr().out


def test_second_chance_revives_only_once(player, monkeypatch, capsys):
    monkeypatch.setattr(game, 'monster_moves', ['tail of death'])
    player.health = 1
    player.inventory = {'second chance': 1}
    monster = new_monsters(health=1000)
    feed_inputs(monkeypatch, itertools.repeat('sword of death'))
    game.fight(player, monster)
    assert capsys.readouterr().out.count('SECOND CHANCE') == 1
    assert player.inventory == {}
    assert player.health <= 0


def test_smoke_bomb_ends_the_fight_and_keeps_the_monster_alive(player, monkeypatch):
    player.inventory = {'smoke bomb': 1}
    monster = new_monsters(health=40)
    feed_inputs(monkeypatch, ['ITEMS', 'smoke bomb'])
    game.fight(player, monster)
    assert monster.health == 40
    assert player.coins == 0
    assert player.inventory == {}


def test_fire_potion_burns_for_10_rounds(player, monkeypatch):
    monkeypatch.setattr(game, 'monster_moves', ['kick of youth'])
    player.inventory = {'fire potion': 1}
    monster = new_monsters(health=50)
    feed_inputs(monkeypatch, ['ITEMS', 'fire potion'] + ['axe of light'] * 10)
    game.fight(player, monster)
    assert monster.health <= 0
    assert player.health == 100


def test_2x_potion_doubles_the_damage(player, monkeypatch):
    monkeypatch.setattr(game, 'monster_moves', ['kick of youth'])
    monkeypatch.setattr(game.random, 'randint', lambda low, high: 10)
    player.inventory = {'2x potion': 1, 'smoke bomb': 1}
    monster = new_monsters(health=100)
    feed_inputs(monkeypatch, ['ITEMS', '2x potion', 'sword of death', 'ITEMS', 'smoke bomb'])
    game.fight(player, monster)
    assert monster.health == 80


def test_free_guy_doubles_the_damage_you_take(player, monkeypatch):
    monkeypatch.setattr(game, 'monster_moves', ['tail of death'])
    monkeypatch.setattr(game.random, 'randint', lambda low, high: 10)
    player.inventory = {'smoke bomb': 1}
    monster = new_monsters(health=100, damage_multiplier=2)
    feed_inputs(monkeypatch, ['sword of death', 'ITEMS', 'smoke bomb'])
    game.fight(player, monster)
    assert player.health == 80


def test_goblin_steals_coins_and_gives_them_back_when_killed(player, monkeypatch):
    monkeypatch.setattr(game, 'monster_moves', ['tail of death'])
    player.health = 1000
    player.coins = 20
    player.inventory = {'smoke bomb': 1}
    goblin = new_monsters(health=25, reward=0, steal_options=(5,), max_damage=15)
    feed_inputs(monkeypatch, ['sword of death', 'ITEMS', 'smoke bomb'])
    game.fight(player, goblin)
    assert goblin.stolen_coins == 5
    assert player.coins == 15

    monkeypatch.setattr(game, 'monster_moves', ['kick of youth'])
    goblin.health = 1
    feed_inputs(monkeypatch, ['sword of death'])
    game.fight(player, goblin)
    assert player.coins == 20
def test_health_rooms_only_heals_once(player):
    visited = set()
    game.enter_heal_room(player, 'a', visited)
    game.enter_heal_room(player, 'a', visited)
    assert player.health == 125
    assert visited == {'a'}
def test_a_dead_monster_room_stars_no_fight(player, monkeypatch):
    fights = []
    monkeypatch.setattr(game, 'fight', lambda player, monster,: fights.append(monster))
    monster = new_monsters(health=0)
    game.enter_monster_room(player, monster,[monster])
    assert fights == []
def kill_instantly(player, monster):
    monster.health = 0
def test_killing_the_boss_gives_the_key(player, monkeypatch):
    monkeypatch.setattr(game, 'fight', kill_instantly)
    boss = new_monsters(name='Boss', health=150)
    game.enter_monster_room(player, boss,[boss])
    assert player.has_key
def test_killing_another_monster_gives_no_key(player, monkeypatch):
    monkeypatch.setattr(game, 'fight', kill_instantly)
    monster = new_monsters(name='Brute')
    game.enter_monster_room(player, monster,[monster])
    assert not player.has_key
def test_a_full_game_ends_with_an_escape(monkeypatch, capsys):
    boss = new_monsters(name='Boss', health=150)
    monkeypatch.setattr(game, 'make_monsters', lambda: [boss])
    monkeypatch.setattr(game, 'build_rooms', lambda monsters: {'a': boss})
    monkeypatch.setattr(game, 'fight', kill_instantly)
    feed_inputs(monkeypatch, ['exit', 'a', 'exit'])
    game.main()
    out = capsys.readouterr().out
    assert 'LOCKED' in out
    assert 'ESCAPE' in out
def test_room_names_are_unique_and_do_not_clash_with_commands():
    assert len(game.ROOM_NAMES) == 20
    assert len(set(game.ROOM_NAMES)) == 20
    assert not set(game.ROOM_NAMES) & {'map', 'market', 'use', 'exit'}


def test_room_names_ignore_case_and_spaces(monkeypatch, capsys):
    boss = new_monsters(name='Boss', health=150)
    monkeypatch.setattr(game, 'make_monsters', lambda: [boss])
    monkeypatch.setattr(game, 'build_rooms', lambda monsters: {'armory': boss})
    monkeypatch.setattr(game, 'fight', kill_instantly)
    feed_inputs(monkeypatch, ['  ArMoRy ', 'EXIT'])
    game.main()
    assert 'ESCAPE' in capsys.readouterr().out


def test_map_lists_every_room_and_marks_finished_ones(capsys):
    dead = new_monsters(health=0)
    alive = new_monsters()
    rooms = {'armory': dead, 'crypt': alive, 'garden': game.HEALTH_ROOM, 'hall': game.HEALTH_ROOM}
    game.show_map(rooms, {'garden'})
    out = capsys.readouterr().out
    assert 'Armory (done)' in out
    assert 'Crypt (done)' not in out and 'Crypt' in out
    assert 'Garden (done)' in out
    assert 'Hall (done)' not in out and 'Hall' in out
def test_move_table_is_balanced():
    for player_move in game.player_moves:
        results = sorted(game.outcomes[(player_move, move)].lower() for move in game.monster_moves)
        assert results == ['monster_hurt', 'player_hurt', 'tie']
    for monster_move in game.monster_moves:
        results = sorted(game.outcomes[(move, monster_move)].lower() for move in game.player_moves)
        assert results == ['monster_hurt', 'player_hurt', 'tie']