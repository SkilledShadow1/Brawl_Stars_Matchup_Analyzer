# Third-Party Imports
from brawlstars import Client

# Local Imports
from brawl_data_constants import API_KEY_FILENAME
from map_data_organizer import BattleInfo

from top_player_data import TopPlayerData

# BEFORE YOU BEGIN ------------------------------------------------------------------------------>
# Since API keys shouldn't be published, you need make a file to store the API key
# I made a .txt file under the API_KEY_FILENAME constant. You can make a file with the same name,
# but be sure to create it and paste your API key IN ONE LINE, WITH NO SPACES


# PROJECT NAME: Brawl Buddy


class GetBrawlData:
    def __init__(self) -> None:
        # This configures the API key and establishes a connection to the Brawl API
        with open(API_KEY_FILENAME, mode="r") as api_file:
            # Reads the first line of the .txt file
            api_key = api_file.readline()
            self._client: Client = Client(api_key)

    def print_player_data(self, player_tag: str = "2YG0YRPUG") -> None:
        player = self._client.get_player(player_tag)
        map_data = BattleInfo(player.get_battle_logs())
        map_data.parse_battle_info()


data: GetBrawlData = GetBrawlData()
# print(TopPlayerData(data._client).get_player_tags())
