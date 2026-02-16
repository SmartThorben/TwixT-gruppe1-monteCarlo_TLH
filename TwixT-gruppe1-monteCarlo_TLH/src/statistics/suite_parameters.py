from dataclasses import field, dataclass


@dataclass
class SuiteParameters:
    name: str
    board_size: int
    board_type: str
    #PlayerType.XXX.name
    player_red_type_name:str
    player_black_type_name:str
    # aiplayer.parameters
    player_red_params: dict = field(default_factory=dict)
    player_black_params: dict  = field(default_factory=dict)