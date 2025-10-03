from dataclasses import dataclass
from enum import Enum


class ThreatLevel(Enum):
    """
    Threat levels

    Each level is a multiplier on the threat's effects
    """

    LOW = 1
    MEDIUM = 1.25
    HIGH = 1.5
    CRITICAL = 2


@dataclass
class StateEffects:
    """State effects of a response or threat"""

    economy: float
    society: float
    government: float


@dataclass
class Threat:
    """Threat information"""

    name: str
    description: str
    type: str
    level: ThreatLevel
    effects: StateEffects


@dataclass
class Response:
    """Response information"""

    name: str
    description: str
    type: str
    effects: StateEffects
