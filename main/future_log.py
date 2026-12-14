from datetime import date
from typing import Dict, List

from .entries import Entry


class FutureLog:

    def __init__(self):
        self._entries: Dict[tuple, List[Entry]] = {}
