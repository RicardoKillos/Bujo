from datetime import date
from typing import Dict, List

from .entries import Entry
from .exeptions import EntryNotFoundError, InvalidEntryTypeError


class FutureLog:

    def __init__(self):
        self._entries: Dict[tuple, List[Entry]] = {}
    def add_entry(self, entry: Entry) -> str:
        if not isinstance(entry, Entry):
            raise InvalidEntryTypeError("L'entrée doit être une instance de Entry.")

        year = entry.log_date.year
        month = entry.log_date.month

        month_key = (year, month)

        self._entries.setdefault(month_key, [])
        self._entries[month_key].append(entry)

        return entry.id

    def get_entry(self, entry_id: str) -> Entry:
        for entries in self._entries.values():
            for entry in entries:
                if entry.id == entry_id:
                    return entry

        raise EntryNotFoundError(
            f"Aucune entrée trouvée avec l'identifiant {entry_id}."
        )
