import os
import random

from display import display_game_state, display_responses, display_threat
from dtypes import Response, StateEffects, Threat, ThreatLevel

TEXT_SPACING: int = 60
PLAYER_STAT_BASE: float = 100.0


# To maintain game balance,
# effects should sum to -10 for threats and 10 for responses
THREAT_EFFECT_MAP: dict[str, dict[str, int]] = {
    "cyber attack": {
        "economy": -4,
        "society": -3,
        "government": -3,
    },
    "deepfake video": {
        "economy": -1,
        "society": -6,
        "government": -3,
    },
    "social media takeover": {
        "economy": -2,
        "society": -5,
        "government": -3,
    },
    "algorithmic market manipulation": {
        "economy": -8,
        "society": -2,
        "government": 0,
    },
    "algorithmic bias": {
        "economy": -2,
        "society": -8,
        "government": 0,
    },
    "drone attack": {
        "economy": -1,
        "society": -5,
        "government": -4,
    },
}
RESPONSE_EFFECT_MAP: dict[str, dict[str, int]] = {
    "diplomacy": {
        "economy": 0,
        "society": 3,
        "government": 7,
    },
    "public service announcement": {
        "economy": 0,
        "society": 7,
        "government": 3,
    },
    "regulation": {
        "economy": -2,
        "society": 5,
        "government": 7,
    },
    "de-regulation": {
        "economy": 12,
        "society": -2,
        "government": 0,
    },
    "offensive cyber attack": {
        "economy": 0,
        "society": -2,
        "government": 12,
    },
    "military action": {
        "economy": -2,
        "society": -5,
        "government": 17,
    },
}
THREAT_TYPES: tuple[str, ...] = tuple(list(THREAT_EFFECT_MAP.keys()))
RESPONSE_TYPES: tuple[str, ...] = tuple(list(RESPONSE_EFFECT_MAP.keys()))


# Verify that threats sum to -10
for threat in THREAT_EFFECT_MAP:
    if sum(THREAT_EFFECT_MAP[threat].values()) != -10:
        raise ValueError(f"Threat {threat} does not sum to -10")
# Verify that responses sum to 10
for response in RESPONSE_EFFECT_MAP:
    if sum(RESPONSE_EFFECT_MAP[response].values()) != 10:
        raise ValueError(f"Response {response} does not sum to 10")


TL_PROB_MAP: tuple = (0.6, 0.2, 0.15, 0.05)


class GameState:
    def __init__(self) -> None:
        self._economy: float = PLAYER_STAT_BASE
        self._society: float = PLAYER_STAT_BASE
        self._government: float = PLAYER_STAT_BASE

        self._card_count: int = 0
        self._cards: list[Response] = []

    def get_state(self) -> dict[str, float]:
        return {
            "economy": self._economy,
            "society": self._society,
            "government": self._government,
        }

    def get_new_cards(self) -> None:
        cards_to_draw: int = 4 - self._card_count

        for i in range(cards_to_draw):
            self._cards.append(create_response())
            self._card_count += 1

    def get_current_cards(self) -> list[Response]:
        return self._cards

    def remove_card(self, card_index: int) -> Response:
        response: Response = self._cards.pop(card_index)
        self._card_count -= 1
        return response

    def apply_effects(self, threat: Threat, response: Response) -> None:
        self._economy += threat.effects.economy + response.effects.economy
        self._society += threat.effects.society + response.effects.society
        self._government += threat.effects.government + response.effects.government

    def is_game_over(self) -> bool:
        return self._economy <= 0 or self._society <= 0 or self._government <= 0


def create_threat() -> Threat:
    threat_name: str = random.choice(THREAT_TYPES)
    threat_effects: dict[str, int] = THREAT_EFFECT_MAP[threat_name]
    level: ThreatLevel = random.choice(list(ThreatLevel))
    random.choices(population=list(ThreatLevel), weights=TL_PROB_MAP, k=1)

    return Threat(  # TODO: Add detailed names and descriptions
        name=threat_name,
        description="Response Description",
        type=threat_name,
        level=level,
        effects=StateEffects(
            economy=threat_effects["economy"] * level.value,
            society=threat_effects["society"] * level.value,
            government=threat_effects["government"] * level.value,
        ),
    )


def create_response() -> Response:
    response_name: str = random.choice(RESPONSE_TYPES)
    response_effects: dict[str, int] = RESPONSE_EFFECT_MAP[response_name]
    return Response(  # TODO: Add detailed names and descriptions
        name=response_name,
        description="Response Description",
        type=response_name,
        effects=StateEffects(**response_effects),
    )


def select_response() -> int:
    print(f"{'=' * TEXT_SPACING}")
    print("Type a number to select a card or 's' to skip this turn:")
    user_in: str = str(input("Select a response >> "))

    if user_in == "s":
        return -1
    idx: int = int(user_in)
    return idx


def main():
    # Prepare game state
    game_state = GameState()

    # Game Loop
    for year in [1, 2, 3, 4]:
        # Select response cards for the year
        game_state.get_new_cards()

        # Start the year
        for quarter in [1, 2, 3, 4]:
            # Clear the screen
            os.system("clear")

            # Display game state
            display_game_state(game_state.get_state(), year, quarter)

            # Display threat details
            threat = create_threat()
            display_threat(threat)

            # Show possible responses
            display_responses(game_state.get_current_cards())

            # Select a response
            response_idx = select_response()
            if response_idx != -1:
                response = game_state.remove_card(response_idx)
            else:
                response = Response(
                    name="No Response",
                    description="No Response",
                    type="No Response",
                    effects=StateEffects(economy=0, society=0, government=0),
                )

            # Calculate Effectiveness
            game_state.apply_effects(threat, response)

        # Check if the player lost
        if game_state.is_game_over():
            break

    # Display game over statistics
    msg: str = "WON" if all(v > 0 for v in game_state.get_state().values()) else "LOST"
    print("|| Game Over, You " + msg + " ||")
    print(f"{'-' * TEXT_SPACING}")
    print("| ", end="")
    for stat, val in game_state.get_state().items():
        print(f"{stat}: {val} | ", end="")
    print()


if __name__ == "__main__":
    main()
