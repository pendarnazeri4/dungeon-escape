import random 
from dataclasses import dataclass
from typing import TypedDict
MAX_HEALTH: int = 200
HEALTH_ROOM: str = 'Health'
monster_moves = ['tail of death' , 'punch of light' , 'kick of youth']

player_moves = ['sword of death' , 'axe of light' , 'shield of protection']

monster_tag = 'a message from monster:'

monster_greeting = ["IT SHOULD BE SO FUN",'WELCOME TO HELL','YOU SEEM TASTY','THIS SHOULD BE A JOKE RIGHT?','THIS SHOULD BE AN EASY DINNER','I WILL KILL YOU']
monster_speech_win = ['IS THAT ALL YOUR POWER?','YOU ARE SO WEAK','HAHAHA','YOU LITTLE HUMAN']

monster_speech_defeat= ['OUCH!','THAT HURTS!','AUGH!','YOU ARE STRONGER THAN WHAT I THINK']
monster_speech_tie =['LUCKY THIS TIME','NEXT TIME I WILL SHOW MY POWER TO YOU','YOU ARE SAFE FOR NOW', "NEXT TIME IT WOULDN'T BE THIS EAZY"]

monster_speech_die='NOooOOooOO'
monster_revenge='I WILL AVENGE YOUR BLOOD,BROTHER'
ROOM_NAMES: list[str] = [
    'armory', 'barracks','cellar', 'chapel','crypt', 'forge',
    'garden', 'gallery', 'granary', 'hall', 'kennel', 'kitchen',
    'library', 'mine', 'pantry', 'prison', 'shrine', 'stable',
    'tower', 'vault',
]


outcomes = {('shield of protection' , 'punch of light'): 'monster_hurt',
            ('axe of light' , 'punch of light'): 'player_hurt',
            ('sword of death' , 'punch of light'): 'Tie',
            ('shield of protection' , 'kick of youth'): 'player_hurt',
            ('axe of light' , 'kick of youth'): 'Tie',
            ('sword of death' , 'kick of youth'): 'monster_hurt',
            ('shield of protection' , 'tail of death'): 'Tie',
            ('axe of light' , 'tail of death'): 'monster_hurt',
            ('sword of death' , 'tail of death'): 'player_hurt'
            }

class ShopItem(TypedDict):
    Price: int
    desc: str
shop: dict[str, ShopItem]  = {
    'armor':    {'Price': 100, 'desc': '+100 health(max 200)'},
    '2x potion': {'Price': 200, 'desc': 'double damage'},
    'fire potion': {'Price': 75, 'desc': '5 damage per round of 10 rounds (Fight only)'},
    '2x loot': {'Price': 175, 'desc': 'double coins for kills'},
    'random chest': {'Price': 125, 'desc': 'A lucky draw'},
    'healing potion': {'Price': 50, 'desc': '+40 health(max 200)'},
    'scout scroll': {'Price': 40, 'desc': 'reveals the exact monster in the room'},
    'lucky charm': {'Price': 80, 'desc': '+0.15 luck for one fight'},
    'smoke bomb': {'Price': 80, 'desc': 'escape from a fight'},
    'second chance': {'Price': 250, 'desc': 'revive once with 50 health'},
    'golden pass': {'Price': 50, 'desc': '+25% coins from every monster'}
}
chest_only = {
    'poison': {'desc': '-20 health'},
    'reset': {'desc': 'removes all your potions and upgrades'},
}
fight_only = ['lucky charm', '2x potion', 'fire potion', 'smoke bomb']
out_of_fight_only = ['armor', 'healing potion', 'golden pass', '2x loot', 'scout scroll']

@dataclass

class Monster:
    """A monster that lives in one of the rooms.
    Attributes:
    player_luck: Value between 0 and 1. Above 0.5 the monster is easier to kill,
        below the 0.5 is harder to kill.
    damage_multiplier: Multiplies all damage dealt and taken in the fight.
    max_damage: The highest damage a monster can deal in one hit.
    steal_options: Amounts of coins a monster can steal when it hits the player.
    stolen_coins: Coins stolen so far; the player gets them back by killing it.
    """
    name: str
    health: int
    reward: int
    hint: str
    player_luck: float =  0.5
    damage_multiplier: int = 1
    max_damage: int =  25 
    steal_options: tuple[int, ...] =  ()
    stolen_coins: int =  0
def make_monsters() -> list[Monster]:
    """Create a fresh list of the 16 monsters, including the boss."""
    monsters = []
    monsters += [Monster('Monster', 50, 50, 'You hear heavy breathing.', 0.5)
                for _ in range(2)]
    monsters += [Monster('Weakling', 75,10, 'You hear a faint, tired wheeze.', 0.65)
                for _ in range(2)]
    monsters += [Monster('Brute', 50,25,'The floor is scorched and cracked.', 0.35)
                for _ in range(3)]
    monsters += [Monster('Free Guy', 50,40, 'The air hums with reckless energy.', 0.5, damage_multiplier = 2, max_damage =15)
                for _ in range(4)]
    monsters += [Monster('Goblin', 25,0, 'You hear coins jingling nearby.', 0.35, max_damage=15, steal_options=(5, 10))
                for _ in range(4)]
    monsters += [Monster('Boss', 150,0,'The walls tremble under a massive presence.', 0.25)]
    return monsters
class Player:
    """The player's state: health, coins, inventory and active upgrades."""
    def __init__(self) -> None:
        self.health: int =  100
        self.coins: int =  0
        self.inventory: dict[str, int] = {}
        self.has_key: bool = False
        self.golden_multiplier: float = 1.0
        self.loot_multiplier: int = 1
Room = Monster | str
Rooms = dict[str, Room]
def apply_luck(outcome: str, luck: float) -> str:
    """Turn some rounds into ties depending on the monster's luck.
    
    A luck of 0.5 changes nothing. Above 0.5 some monster hits become ties,
    below 0.5 some player hits become ties.
    
    Args:
        outcome: The result of the round (for example 'monster_hurt').
        luck: The monster's luck value, between 0 and 1.
        
    Returns:
        The outcome, possibly changed to a tie.
    """
    strength = abs(luck - 0.5) * 2
    if luck > 0.5 and outcome == 'player_hurt' and random.random() < strength:
        return 'Tie'
    if luck < 0.5 and outcome == 'monster_hurt' and random.random() < strength:
        return 'Tie'
    return outcome


def fight(player: Player, monster: Monster) -> None:
    """Run a fight until the player or the monster dies, or the player flees.
    
    Changes player and monster in place and pays the reward when the monster dies.
    """
    damage_boost = 1
    fled = False
    fire_rounds = 0
    luck_bonus = 0.0
    while player.health > 0 and monster.health > 0:
        player_damage = random.randint(1,50) * monster.damage_multiplier * damage_boost
        monster_damage = random.randint(1, monster.max_damage) * monster.damage_multiplier
        monster_move = random.choice(monster_moves)
        print(player_moves, '| ITEMS')
        move = input('CHOOSE YOUR DESTINY: ')
        if move == 'ITEMS':
            item = choose_item(player, fight_only)
            if item is not None:
                remove_item(player, item)
                if item == '2x potion':
                    damage_boost = 2
                    print('YOUR DAMAGE IS DOUBLED FOR THIS FIGHT')
                elif item == 'fire potion':
                    fire_rounds = 10
                    print('THE MONSTER IS ON FIRE!')
                elif item == 'lucky charm':
                    luck_bonus = 0.15
                    print('THE LUCK IS ON YOUR SIDE')
                elif item == 'smoke bomb':
                    fled = True
                    print('YOU THROW THE SMOKE BOMB ANF VANISH!')
            if fled:
                break
            continue
        outcome = outcomes.get((move , monster_move))
        if outcome is None:
            print('INVALID MOVE , TRY AGAIN')
            continue
        outcome = apply_luck(outcome, monster.player_luck + luck_bonus)
        print('monster chose: ', monster_move)

        if outcome == 'monster_hurt':
            monster.health -= player_damage

            if monster.health > 0:
                print(monster_tag , random.choice(monster_speech_defeat))
                print('''monster's health :''' , monster.health)
        elif outcome == 'player_hurt':
            player.health -= monster_damage
            if player.health <=0 and player.inventory.get('second chance', 0) > 0:
                remove_item(player, 'second chance')
                player.health = 50
                print('SECOND CHANCE! YOU RISE AGAIN WITH 50 HEALTH')
            if monster.steal_options and player.coins > 0:
                stolen = min(random.choice(monster.steal_options), player.coins)
                player.coins -= stolen
                monster.stolen_coins += stolen
                print('THE MONSTER STOLE', stolen, 'COINS')
            if player.health > 0:
                print(monster_tag , random.choice(monster_speech_win))
                print('YOU WERE HURT BY THE MONSTER, YOUR HEALTH IS :' , player.health)
        else:
            print('TIE')
            print(monster_tag, random.choice(monster_speech_tie))
            print('YOUR HEALTH IS: ' , player.health)
        if fire_rounds > 0 and monster.health > 0:
            monster.health -= 5
            fire_rounds -= 1
            print('THE FIRE BURNS THE MONSTER FOR 5 DAMAGE. MONSTER HEALTH:', monster.health)
    if fled:
        print('YOU ESCAPED. THE MONSTER KEEPS ITS CURRENT HEALTH')
        return
    if player.health <= 0:
        print('YOU DIED HAHAHAHHA!')
    else:
        print(monster_tag , monster_speech_die)
        print('YOU KILLED THE MONSTER')
        earned = int(monster.reward * player.loot_multiplier * player.golden_multiplier) + monster.stolen_coins
        if earned:
            player.coins += earned
            print('YOU EARNED', earned, 'COINS! TOTAL:', player.coins)
        print('NOW YOU CAN LEAVE THE ROOM')
def show_inventory(player: Player) -> None:
    """Print every item the player owns with its count."""
    if not player.inventory:
        print('YOUR INVENTORY IS EMPTY')
        return
    for item, count in player.inventory.items():
        print(f'{item} x {count}')
def remove_item(player:Player, name: str) -> None:
    """Take one copy of an item out of the inventory (the player must own it)."""
    player.inventory[name] -= 1
    if player.inventory[name] == 0:
        del player.inventory[name]
def reset_upgrades(player:Player) -> None:
    """Remove all items and upgrades; health and coins stay as they are."""
    player.inventory = {}
    player.loot_multiplier = 1
    player.golden_multiplier = 1.0
def heal(player:Player, amount: int) -> None:
    """Add health to the player without going above MAX_HEALTH. """
    player.health = min(player.health + amount, MAX_HEALTH)
def open_chest(player:Player) -> None:
    """Open a random chest and apply tis prize (an item, poison or a reset)."""
    loot = [name for name in shop if name != 'random chest'] + list(chest_only)
    prize = random.choice(loot)
    print('YOU OPEN THE CHEST...')
    if prize == 'poison':
        player.health = max(1, player.health - 20)
        print('IT WAS POISON! YOUR HEALTH IS NOW', player.health)
    elif prize == 'reset':
        reset_upgrades(player)
        print('A MAGIC FLASH! ALL YOUR ITEMS AND UPGRADES ARE GONE!')
    else:
        player.inventory[prize] = player.inventory.get(prize, 0) +1
        print('YOU FOUND' , prize)
def buy(player: Player) -> None:
    """Show the shop, ask for an item and buy it if the player can afford it."""
    print('-----SHOP-----')
    for name, info in shop.items():
        print(f"{name}: {info['Price']} coins ({info['desc']})")
    name = input('What do you want to buy ? ')
    if name not in shop:
        print('No such item is in the shop')
        return
    price = shop[name]['Price']
    if player.coins < price:
        print('Not enough coins')
        return
    player.coins -= price
    print('You bought', name)
    if name == 'random chest':
        open_chest(player)
    else:
        player.inventory[name] = player.inventory.get(name, 0) + 1

def sell(player:Player) -> None:
    """Sell oe item from the inventory for half of its buy price."""
    show_inventory(player)
    name = input('what do you want to sell? ')
    if player.inventory.get(name, 0) ==0:
        print("You don't have that item")
        return
    price = shop[name]['Price'] // 2
    remove_item(player, name)
    player.coins += price
    print('YOU SOLD', name, 'FOR', price, 'COINS')
def market(player:Player)-> None:
    """Run the black market menu until the player leaves."""
    print('------BLACK MARKET------')
    print('Coins:', player.coins)
    while True:
        action = input('BUY / SELL / INVENTORY / LEAVE :')
        if action == 'BUY':
            buy(player)
        elif action == 'SELL':
            sell(player)
        elif action == 'INVENTORY':
            show_inventory(player)
        elif action == 'LEAVE':
            break
        else:
            print('INVALID ACTION')
def choose_item(player:Player, allowed: list[str]) -> str | None:
    """Ask the player to pick one of the allowed items they own.
    
    Returns:
        The chosen item name, or None if there is nothing to use or the choice is invalid.
        The item is not removed from the inventory
    """
    available = [name for name in allowed if player.inventory.get(name, 0) > 0 ]
    if not available:
        print('YOU HAVE NO USABLE ITEMS HERE')
        return None
    print('USABLE ITEMS: ', available)
    name = input('Which item? ')
    if name not in available:
        print('INVALID ITEM')
        return None
    return name
def use_item(player:Player, rooms:Rooms) -> None:
    """Use an item outside of a fight (armor, potions, upgrades or a scout scroll)."""
    item = choose_item(player, out_of_fight_only)
    if item is None:
        return
    if item == '2x loot' and player.loot_multiplier == 2:
        print('2X LOOT IS ALREADY ACTIVE')
        return
    if item == 'golden pass' and player.golden_multiplier > 1:
        print('GOLDEN PASS IS ALREADY ACTIVE')
        return
    if item == 'scout scroll':
        room_name = input('WHICH ROOM DO YOU WANT TO SCOUT? ').strip().lower()
        if room_name not in rooms:
            print('INVALID ROOM')
            return
        remove_item(player, item)
        room = rooms[room_name]
        if not isinstance(room, Monster):
            print('ROOM', room_name.upper(), 'IS A HEALING SPRING')
        elif room.health <= 0:
            print('ROOM', room_name.upper(), 'IS A DEAD', room.name)
        else:
            print('ROOM', room_name.upper(), 'HOLDS A', room.name, 'WITH', room.health, 'HEALTH')
        return
    if item in ('armor', 'healing potion') and player.health >= MAX_HEALTH:
        print('YOUR HEALTH IS ALREADY FULL')
        return
    remove_item(player, item)
    if item == 'armor':
        heal(player, 100)
        print('YOUR HEALTH IS NOW', player.health)
    elif item == 'healing potion':
        heal(player, 40)
        print('YOUR HEALTH IS NOW', player.health)
    elif item == '2x loot':
        player.loot_multiplier = 2
        print('ALL COINS YOU FIND ARE DOUBLED FROM NOW ON')
    elif item == 'golden pass':
        player.golden_multiplier = 1.25
        print('MONSTERS NOW GIVE 25% MORE COINS')
def build_rooms(monsters: list[Monster]) -> Rooms:
    """Shuffle the monsters and four health rooms and assign them to the room letters."""
    contents = monsters + [HEALTH_ROOM] * 4
    random.shuffle(contents)
    return dict(zip(ROOM_NAMES, contents))
def enter_heal_room(player: Player,room_name: str,used_health_rooms: set[str]) -> None:
    """Heal the player once per health room; later visits do nothing."""
    print('A calm room with a healing spring')
    if room_name in used_health_rooms:
        print('YOU HAVE ALREADY BEEN IN THIS ROOM')
        return
    heal(player, 25)
    used_health_rooms.add(room_name)
    print('YOUR HEALTH INCREASED')
    print('your health is', player.health)
def enter_monster_room(player: Player,monster: Monster,all_monsters: list[Monster]) -> None:
    """Start the fight with the rooms's monster; killing the boss gives the key"""
    if monster.health <= 0:
        print('THE MONSTER IS ALREADY DEAD, THE ROOM IS EMPTY')
        return
    print(monster.hint)
    print('YOU SHOULD KILL THE MONSTER, THE BATTLE BEGINS')
    if any(m.health <= 0 for m in all_monsters):
        print(monster_revenge)
    else:
        print(monster_tag, random.choice(monster_greeting))
    fight(player, monster)
    if monster.name == 'Boss' and monster.health <=0:
        player.has_key = True
        print('THE BOSS DROPPED A KEY, NOW FIND THE EXIT!')
def show_map(rooms:Rooms, used_health_rooms: set[str]) -> None:
    labels = []
    for name, room in rooms.items():
        done = (isinstance(room, Monster) and room.health <= 0 or name in used_health_rooms)
        labels.append(f'{name.title()} (done)' if done else name.title())
    print('ROOMS', ', '.join(labels))
def main() -> None:
    """Create a new game and runthe main loop until the player escapes or dies."""
    all_monsters = make_monsters()
    rooms = build_rooms(all_monsters)
    used_health_rooms: set[str] = set()
    player = Player()
    print('''---------Dungeon Escape---------
    V 1.1
    created by P
    © 2026 All rights reserved''')
    show_map(rooms, used_health_rooms)
    while True:
        choice = input('Choose a by name, or type map, market, use or exit: ').strip().lower()
        if choice == 'map':
            show_map(rooms, used_health_rooms)
            continue
        if choice == 'market':
            market(player)
            continue
        if choice == 'use':
            use_item(player, rooms)
            continue
        if choice == 'exit':
            if player.has_key:
                print('WOW YOU MANEGED TO ESCAPE THE DUNGEON')
                print('CONGRATULATIONS, ENJOY YOUR FREEDOM')
                break
            print('THE EXIT IS LOCKED, YOU NEED A KEY')
            continue
        if choice not in rooms:
            print('There is no such room, Type map to see the room names')
            continue
        room = rooms[choice]
        if isinstance(room, Monster):
            enter_monster_room(player, room, all_monsters)
        else:
            enter_heal_room(player, choice, used_health_rooms)
        if player.health <=0:
            break
if __name__ == '__main__':
    main()
