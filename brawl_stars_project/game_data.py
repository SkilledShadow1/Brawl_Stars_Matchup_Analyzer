from dataclasses import dataclass
from player import Player


@dataclass(frozen=True)
class GameData:
    game_type: str
    game_mode: str
    map_name: str
    is_victory: bool
    player_brawlers: list[Player]
    enemy_brawlers: list[Player]
    star_player: Player
