from brawlstars import Battlelog
from typing import Any, Tuple
from dataclasses import fields

from game_data import GameData
from player import Player


class BattleInfo:
    def __init__(self, battle_info: Battlelog):
        self._battle_info: list[dict[str, Any]] = battle_info

    def __get_team(self, team_info: list[dict[str, Any]]) -> list[Player]:
        team: list[Player] = []
        for player in team_info:
            team.append(Player(player["name"], player["brawler"]["name"]))

        return team

    def __make_game_data(self, game_info: dict[str, Any]) -> GameData:
        battle_info: dict[str, Any] = game_info["battle"]

        map_name: str = game_info["event"]["map"]

        # Gets the battle details
        game_type: str = battle_info["type"]
        mode: str = battle_info["mode"]
        is_win: bool = True if battle_info["result"] == "victory" else False

        # Gets the star player
        star_player_info = battle_info["star_player"]
        star_player: Player = Player(star_player_info["name"], star_player_info["brawler"]["name"])

        # Gets the team compositions
        teams_info: list[list[dict[str, Any]]] = battle_info["teams"]
        player_team: list[Player] = self.__get_team(teams_info[0])
        enemy_team: list[Player] = self.__get_team(teams_info[1])

        return GameData(game_type, mode, map_name, is_win, player_team, enemy_team, star_player)

    def parse_battle_info(self) -> None:
        for game_idx, game in enumerate(self._battle_info):
            game_data: GameData = self.__make_game_data(game)
            print(f"Game {game_idx}:")
            for field in fields(game_data):
                if field.name == "player_brawlers":
                    print(f"  - Player Team")
                    for brawler in getattr(game_data, field.name):
                        print(f"    - {brawler.brawler_name}")
                elif field.name == "enemy_brawlers":
                    print(f"  - Enemy Team")
                    for brawler in getattr(game_data, field.name):
                        print(f"    - {brawler.brawler_name}")
                else:
                    print(f"  - {field.name} = {getattr(game_data, field.name)}")

            # def print_player_data(self, player_tag: str = "2YG0YRPUG") -> None:

            #     player = self._client.get_player(player_tag)
            #     for battle in player.get_battle_logs():
            #         battle_data = battle['battle']
            #         battle_data = battle_list.filter(battle.battle.mode in [
            #                                          'brawlBall', 'gemGrab', 'hotZone', 'knockout', 'bounty', 'basketBrawl', 'heist'])
