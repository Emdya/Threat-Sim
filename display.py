from dataclasses import asdict, dataclass
from enum import Enum

from dtypes import Response, Threat, ThreatLevel

TERMINAL_WIDTH = 100  # divisible by 2, 3, and 4
TERMINAL_HEIGHT = 40

L1_HEADER_CHAR = "#"
L2_HEADER_CHAR = "="
L3_HEADER_CHAR = "-"

RESET_FORMATTING = "\x1b[0m"


class Color(Enum):
    RED = "\x1b[31m"
    GREEN = "\x1b[32m"
    YELLOW = "\x1b[33m"
    BLUE = "\x1b[34m"
    MAGENTA = "\x1b[35m"
    CYAN = "\x1b[36m"
    WHITE = "\x1b[37m"

    def __str__(self):
        return self.value


class Style(Enum):
    BOLD = "\x1b[1m"
    DIM = "\x1b[2m"
    ITALIC = "\x1b[3m"
    UNDERLINE = "\x1b[4m"

    def __str__(self):
        return self.value


@dataclass
class Formatting:
    color: Color
    format: Style


def _check_text_length(text: str) -> None:
    if len(text) > TERMINAL_WIDTH - 4:
        raise ValueError("Text is too long")


def _draw_header(length: int, level: int = 1, formatting: Formatting | None = None):
    line_char: str = L1_HEADER_CHAR
    if level == 2:
        line_char = L2_HEADER_CHAR
    elif level == 3:
        line_char = L3_HEADER_CHAR

    if formatting is None:
        color = Color.WHITE
        style = Style.BOLD
    else:
        color = formatting.color
        style = formatting.format

    print(color, end="")
    print(style, end="")
    print(line_char * length, end="")
    print(RESET_FORMATTING, end="")


def draw_header(
    text: str,
    level: int = 1,
    text_formatting: Formatting | None = None,
    line_formatting: Formatting | None = None,
) -> None:
    # Check if header text is too long
    _check_text_length(text)

    # Calculate the header length
    header_length: int = ((TERMINAL_WIDTH - len(text)) // 2) - 1

    # Fetch formatting
    if text_formatting is None:
        color = Color.WHITE
        style = Style.BOLD
    else:
        color = text_formatting.color
        style = text_formatting.format

    # Draw the header
    _draw_header(header_length, level, line_formatting)
    print(f" {color}{style}{text}{RESET_FORMATTING} ", end="")
    _draw_header(header_length, level, line_formatting)
    print()


def draw_block(text: list[str]) -> None:
    # Check if header text is too long
    max_text: str = text[0]
    for t in text[1:]:
        if len(t) > len(max_text):
            max_text = t
    _check_text_length(max_text)

    # Draw the block
    print("-" * TERMINAL_WIDTH)
    for t in text:
        print(t)
    print("-" * TERMINAL_WIDTH)


def display_game_state(game_state: dict[str, float], year: int, quarter: int) -> None:
    """
    Displays the game state to the user.

    Args:
        game_state (dict[str, float]): A dictionary containing the current game state.
        year (int): The current year.
        quarter (int): The current quarter.
    """
    draw_header("Game State", 1, Formatting(Color.GREEN, Style.BOLD))

    # Time Details
    t_year: str = f"Year:    {' ':>3}{year:02d}"  # 11 chars
    t_quarter: str = f"Quarter: {' ':>3}{quarter:02d}"  # 11 chars
    t_filler: str = " " * len(t_year)

    # Stat Highlighting
    eco_color: Color = Color.RED if game_state["economy"] < 50 else Color.GREEN
    soc_color: Color = Color.RED if game_state["society"] < 50 else Color.GREEN
    gov_color: Color = Color.RED if game_state["government"] < 50 else Color.GREEN

    # Game State Details
    t_econ: str = (
        f"Economy:   {' ':>6}{eco_color}{game_state['economy']:06.2f}{RESET_FORMATTING}"
    )
    t_soci: str = (
        f"Society:   {' ':>6}{soc_color}{game_state['society']:06.2f}{RESET_FORMATTING}"
    )
    t_govn: str = f"Government:{' ':>6}{gov_color}{game_state['government']:06.2f}{RESET_FORMATTING}"

    # Combine
    line_1: str = f"{t_year} | {t_econ}"
    line_2: str = f"{t_quarter} | {t_soci}"
    line_3: str = f"{t_filler} | {t_govn}"

    # Display
    draw_block([line_1, line_2, line_3])


def display_threat(threat: Threat) -> None:
    draw_header(f"AI Threat: {threat.name}", 1, Formatting(Color.RED, Style.BOLD))

    # Threat Description
    sentences: list[str] = threat.description.split(".")
    sentences = sentences[:-1] if sentences[-1] == "" else sentences
    sentences = [line.strip() for line in sentences]
    draw_block(sentences)

    # Threat Type and Level
    lvl_clr: Color = Color.WHITE
    if threat.level == ThreatLevel.MEDIUM:
        lvl_clr = Color.YELLOW
    elif threat.level == ThreatLevel.HIGH:
        lvl_clr = Color.RED
    elif threat.level == ThreatLevel.CRITICAL:
        lvl_clr = Color.MAGENTA

    t_type: str = f"Type: {' ':>3}{threat.type}"
    t_levl: str = f"Level:      {' ':>3}{lvl_clr}{threat.level.name}{RESET_FORMATTING}"
    t_mult: str = f"Multiplier: {' ':>3}x{threat.level.value}"

    # Threat Effects
    t_econ: str = f"Economy:    {' ':>3}{Color.RED}{threat.effects.economy:05.2f}{RESET_FORMATTING}"
    t_soci: str = f"Society:    {' ':>3}{Color.RED}{threat.effects.society:05.2f}{RESET_FORMATTING}"
    t_govn: str = f"Government: {' ':>3}{Color.RED}{threat.effects.government:05.2f}{RESET_FORMATTING}"

    # Combine
    line_1: str = f"{t_type} | {t_econ}"
    line_2: str = f"{t_levl} | {t_soci}"
    line_3: str = f"{t_mult} | {t_govn}"

    # Display
    draw_block([line_1, line_2, line_3])


def display_responses(responses: list[Response]) -> None:
    draw_header("Response Choices", 1, Formatting(Color.BLUE, Style.BOLD))

    for idx, resp in enumerate(responses):
        # index and response name
        print(f"{Color.BLUE}{idx}{RESET_FORMATTING}", end="")
        print(f" - {resp.name}")

        # effects
        for eff, val in asdict(resp.effects).items():
            val_clr: Color = Color.RED if val < 0 else Color.GREEN
            print(f"{eff}: {val_clr}{val}{RESET_FORMATTING}")

        draw_header("", 3, None, Formatting(Color.WHITE, Style.DIM))
