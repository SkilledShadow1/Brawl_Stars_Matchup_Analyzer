# Third-Party Imports
from brawlstars import Client, Battlelog

# Local Project Imports
from brawl_data_constants import API_KEY_FILENAME
from map_data_organizer import BattleInfo


class TopPlayerData:
    def __init__(self, client: Client):
        self._client: Client = client

    # This cannot be greater than 200
    TOTAL_PLAYERS: int = 200

    def get_top_player_ranked_games(self) -> list[BattleInfo]:
        return []

    def __get_player_tags(self) -> list[str]:
        player_tags: list[str] = []
        # ranking_data: list[Ranking] = []

        try:
            ranking_data = self._client.get_rankings(
                ranking="players", limit=TopPlayerData.TOTAL_PLAYERS
            )

        except ValueError as error:
            ValueError(f"Error gathering top player tags: \n\nGenerated Error {error}")

        print(len(ranking_data))

        for player in ranking_data:
            player_tags.append(player.tag)

        return player_tags

    def __get_player_ranked_games(self, player_tags: list[str]) -> list[BattleInfo]:
        for tag in player_tags:
            battle_log: Battlelog = self._client.get_player_battlelog(tag)
            print(battle_log)
            exit()

        return []
