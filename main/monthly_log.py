"""Gestion d'un journal mensuel (Monthly Log) du Bullet Journal."""

from datetime import date, datetime
from typing import Dict, List

from .daily_log import DailyLog
from .entries import Entry, Event, Note, Task, TaskStatus
from .exceptions import (
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)


class MonthlyLog:
    """Journal mensuel regroupant les Daily Logs et tâches d'un mois."""

    def __init__(self, year: int, month: int) -> None:
        """Initialise un Monthly Log pour une année et un mois donnés."""
        if (
            isinstance(year, bool)
            or not isinstance(year, int)
            or year < 1
        ):
            raise InvalidDateError("L'année du Monthly Log est invalide.")
        if (
            isinstance(month, bool)
            or not isinstance(month, int)
            or not 1 <= month <= 12
        ):
            raise InvalidDateError("Le mois du Monthly Log est invalide.")
        self._year: int = year
        self._month: int = month
        self._daily_logs: Dict[date, DailyLog] = {}

    @property
    def year(self) -> int:
        """Année du Monthly Log."""
        return self._year

    @property
    def month(self) -> int:
        """Mois du Monthly Log (1 à 12)."""
        return self._month

    def add_entry(self, entry: Entry) -> str:
        """Ajoute une entrée dans le Daily Log correspondant du mois."""
        if not isinstance(entry, Entry):
            raise InvalidEntryTypeError(
                "L'objet ajouté doit être une entrée du Bullet Journal."
            )
        if (
            entry.log_date.year != self._year
            or entry.log_date.month != self._month
        ):
            raise InvalidDateError(
                "La date de l'entrée ne correspond pas à ce Monthly Log."
            )
        daily_log = self._daily_logs.get(entry.log_date)
        if daily_log is None:
            daily_log = DailyLog(entry.log_date)
            self._daily_logs[entry.log_date] = daily_log
        return daily_log.add_entry(entry)

    def get_daily_log(self, log_date: date) -> DailyLog:
        """Renvoie le Daily Log d'une journée appartenant à ce mois."""
        if isinstance(log_date, datetime) or not isinstance(
            log_date, date
        ):
            raise InvalidDateError("La date demandée est invalide.")
        if log_date.year != self._year or log_date.month != self._month:
            raise InvalidDateError(
                "La date demandée n'appartient pas à ce Monthly Log."
            )
        return self._daily_logs.get(log_date, DailyLog(log_date))

    def list_daily_logs(self) -> List[DailyLog]:
        """Renvoie les Daily Logs du mois par ordre chronologique."""
        return [
            self._daily_logs[day]
            for day in sorted(self._daily_logs.keys())
        ]

    def get_entry(self, entry_id: str) -> Entry:
        """Recherche une entrée dans le mois à partir de son identifiant."""
        if not isinstance(entry_id, str) or not entry_id:
            raise entrynotfounderror("L'identifiant fourni est invalide.")
        for daily_log in self._daily_logs.values():
            try:
                return daily_log.get_entry(entry_id)
            except entrynotfounderror:
                continue
        raise entrynotfounderror(
            f"Aucune entrée trouvée avec l'identifiant : {entry_id}"
        )

    def remove_entry(self, entry_id: str) -> None:
        """Supprime une entrée du mois à partir de son identifiant."""
        if not isinstance(entry_id, str) or not entry_id:
            raise EntryNotFoundError("L'identifiant fourni est invalide.")
        for day, daily_log in list(self._daily_logs.items()):
            try:
                daily_log.remove_entry(entry_id)
                if len(daily_log) == 0:
                    del self._daily_logs[day]
                return
            except EntryNotFoundError:
                continue
        raise EntryNotFoundError(
            f"Aucune entrée trouvée avec l'identifiant : {entry_id}"
        )

    def list_entries(self) -> List[Entry]:
        """Renvoie toutes les entrées du mois par ordre chronologique."""
        entries: List[Entry] = []
        for daily_log in self.list_daily_logs():
            entries.extend(daily_log.list_entries())
        return entries

    def list_tasks(self) -> List[Task]:
        """Renvoie toutes les tâches du mois."""
        return [
            entry
            for entry in self.list_entries()
            if isinstance(entry, Task)
        ]

    def list_pending_tasks(self) -> List[Task]:
        """Renvoie les tâches encore à faire du mois."""
        return [
            task
            for task in self.list_tasks()
            if task.status == TaskStatus.TODO
        ]

    def list_events(self) -> List[Event]:
        """Renvoie tous les événements du mois."""
        return [
            entry
            for entry in self.list_entries()
            if isinstance(entry, Event)
        ]

    def list_notes(self) -> List[Note]:
        """Renvoie toutes les notes du mois."""
        return [
            entry
            for entry in self.list_entries()
            if isinstance(entry, Note)
        ]

    def calendar_entries(self) -> Dict[date, List[Entry]]:
        """Renvoie la vue calendrier du mois associant chaque jour actif."""
        return {
            daily_log.log_date: daily_log.list_entries()
            for daily_log in self.list_daily_logs()
        }

    def render(self) -> str:
        """Affiche la vue mensuelle (calendrier et tâches du mois)."""
        header = f"=== Monthly Log : {self._year:04d}-{self._month:02d} ==="
        if not self._daily_logs:
            return f"{header}\n(Aucune entrée)"

        lines = [header, "Calendrier :"]
        for daily_log in self.list_daily_logs():
            day_str = daily_log.log_date.isoformat()
            for entry in daily_log.list_entries():
                lines.append(f"  {day_str} | {entry.format_line()}")

        tasks = self.list_tasks()
        if tasks:
            lines.append("Tâches du mois :")
            for task in tasks:
                lines.append(f"  {task.format_line()}")

        return "\n".join(lines)

    def __len__(self) -> int:
        """Renvoie le nombre total d'entrées dans le Monthly Log."""
        return sum(len(daily_log) for daily_log in self._daily_logs.values())

    def __str__(self) -> str:
        """Retourne la représentation textuelle du Monthly Log."""
        return self.render()
