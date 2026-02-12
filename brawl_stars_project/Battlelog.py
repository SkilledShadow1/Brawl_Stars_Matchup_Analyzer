from brawlstars import Client
from brawl_stats_main import GetBrawlData
from typing import Any, Final, ClassVar, Tuple, Optional

from pydantic import BaseModel, model_validator


class Player(BaseModel):
    # Keys for player information
    _BRAWLER_KEY: ClassVar[str] = "brawler"
    _NAME_KEY: ClassVar[str] = "name"

    name: str
    brawler_name: str

    @model_validator(mode="before")
    @classmethod
    def get_brawler_name(cls, battle_data: dict[str, Any]) -> dict[str, Any]:
        brawler_data: dict[str, Any] = battle_data.get(cls._BRAWLER_KEY, {})
        battle_data["brawler_name"] = brawler_data.get(cls._NAME_KEY)
        return battle_data


class Teams(BaseModel):
    _MATCH_KEY: ClassVar[str] = "battle"
    _TEAMS_KEY: ClassVar[str] = "teams"

    team_1: Tuple[Player, Player, Player]
    team_2: Tuple[Player, Player, Player]

    @model_validator(mode="before")
    @classmethod
    def get_brawler_name(cls, battle_data: dict[str, Any]) -> dict[str, Any]:
        match_data: dict[str, Any] = battle_data.get(cls._MATCH_KEY, {})
        team_data: list[list[dict[str, Any]]] = match_data.get(cls._TEAMS_KEY, {})
        team_1_data: list[dict[str, Any]] = team_data[0]
        team_2_data: list[dict[str, Any]] = team_data[1]

        battle_data["team_1"] = (
            Player(**team_1_data[0]),
            Player(**team_1_data[1]),
            Player(**team_1_data[2]),
        )

        battle_data["team_2"] = (
            Player(**team_2_data[0]),
            Player(**team_2_data[1]),
            Player(**team_2_data[2]),
        )

        return battle_data


class Event(BaseModel):
    _EVENT_KEY: ClassVar[str] = "event"

    mode: str
    map: str

    @model_validator(mode="before")
    @classmethod
    def get_event_data(cls, battle_data: dict[str, Any]) -> dict[str, Any]:
        event_data: dict[str, Any] = battle_data.get(cls._EVENT_KEY, {})
        return event_data


class MatchStats(BaseModel):
    _BATTLE_KEY: ClassVar[str] = "battle"
    _GAME_TYPE_KEY: ClassVar[str] = "type"
    _RANKED_KEY: ClassVar[str] = "soloRanked"
    _RESULT_KEY: ClassVar[str] = "result"
    _VICTORY_KEY: ClassVar[str] = "victory"
    _DURATION_KEY: ClassVar[str] = "duration"
    _STAR_PLAYER_KEY: ClassVar[str] = "starPlayer"

    is_ranked: bool
    game_won: bool
    duration: int
    star_player: Optional[Player]

    @model_validator(mode="before")
    @classmethod
    def set_match_stats(cls, data: dict[str, Any]) -> dict[str, Any] | None:
        match_data: dict[str, Any] = data[cls._BATTLE_KEY]

        data["is_ranked"] = match_data.get(cls._GAME_TYPE_KEY) == cls._RANKED_KEY
        data["game_won"] = match_data.get(cls._RESULT_KEY) == cls._VICTORY_KEY
        data["duration"] = match_data.get(cls._DURATION_KEY)
        star_player_data = match_data.get(cls._STAR_PLAYER_KEY, {})

        # Checks if star player data exists
        if star_player_data:
            data["star_player"] = Player(**star_player_data)
        else:
            data["star_player"] = None
        return data


class Battle:
    _VALID_GAMEMODES: Final[list[str]] = [
        "hotZone",
        "heist",
        "gemGrab",
        "brawlBall",
        "knockout",
        "bounty",
    ]

    def __init__(self, battle_data: dict[str, Any]) -> None:
        event: Event = Event.model_validate(battle_data)
        match: MatchStats = MatchStats.model_validate(battle_data)
        teams: Teams = Teams.model_validate(battle_data)

        self.mode: Final[str] = event.mode
        self.map: Final[str] = event.map

        self.is_ranked: Final[bool] = match.is_ranked
        self.game_won: Final[bool] = match.game_won
        self.duration: Final[int] = match.duration
        self.star_player: Final[Optional[Player]] = match.star_player

        self.team_1: Final[Tuple[Player, Player, Player]] = teams.team_1
        self.team_2: Final[Tuple[Player, Player, Player]] = teams.team_2


class BattleLog:
    # Since I am not going to get data from specific gamemodes, and because they separate variables,
    # I'm going to specify the gamemodes here

    def __init__(self, client: Client, tag: str):
        battle_log_data: list[dict[str, Any]] = client.get_player_battlelog(tag)._data["items"]
        self._all_battles: list[Battle] = self.__get_team_battles(battle_log_data)
        self._ranked_battles: list[list[Battle]] = self.__isolate_ranked(self._all_battles)

    def __get_team_battles(self, battle_log_data: list[dict[str, Any]]) -> list[Battle]:
        battles: list[Battle] = []
        for battle in battle_log_data:
            try:
                # Throws a ValueError if the battle isn't 3v3
                current_battle: Battle = Battle(battle)
            except ValueError:
                # If the battle is soloShowdown for example, it is discarded
                continue

            battles.append(current_battle)

        return battles

    def __isolate_ranked(self, battles: list[Battle]) -> list[list[Battle]]:
        ranked_battles: list[list[Battle]] = []

        fully_ranked_game: list[Battle] = []

        for battle in battles:
            final_match: bool = battle.is_ranked and battle.star_player is not None

            if not battle.is_ranked or final_match:
                if len(fully_ranked_game) > 0:
                    ranked_battles.append(fully_ranked_game)

                fully_ranked_game = []
            else:
                fully_ranked_game.append(battle)

            if final_match:
                fully_ranked_game = [battle]

        return ranked_battles

    def get_all_battles(self) -> list[Battle]:
        return self._all_battles

    def get_ranked_battles(self) -> list[list[Battle]]:
        return self._ranked_battles


data: GetBrawlData = GetBrawlData()
battle_log: BattleLog = BattleLog(data._client, "#2YG0YRPUG")
for ranked_battle in battle_log.get_ranked_battles():
    for battle in ranked_battle:
        for player in battle.team_1:
            print(player.name)


# Next, make some form of spreadsheet that keeps track of players and their brawler stats

# Dataset should include Name, Maps, Brawlers.
# Should Go From Player
#               /   |   \
#             Map  Map  Map
#           /    \
#        Brawlers Teams
#
# Brawlers: Highest Winrate Brawlers For Map
# Teams: Highest Winrate Teams For Map. Also, have usage rate
# Per Match Winrate: Highest Winrate Teams Per Match
#
# Do this also for pro players, will have to select certain people though
