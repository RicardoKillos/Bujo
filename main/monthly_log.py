"""Gestion des journaux mensuels du Bullet Journal."""

from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional, Union

from .daily_log import DailyLog
from .entries import Entry, Event, Note, Task, TaskStatus
from .exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)


class MonthlyLog:
    """Représente le journal d'un mois."""

    def __init__(self, year: int, month: int) -> None:
        """Initialise un journal mensuel."""
        if not isinstance(year, int) or isinstance(year, bool) or year < 1:
            raise InvalidDateError("L'année est invalide.")
        if (
            not isinstance(month, int)
            or isinstance(month, bool)
            or month < 1
            or month > 12
        ):
            raise InvalidDateError("Le mois est invalide.")
        self._year = year
        self._month = month
        self._daily_logs: Dict[date, DailyLog] = {}
        self._objectives: List[str] = []

    @property
    def year(self) -> int:
        """Année du journal mensuel."""
        return self._year

    @property
    def month(self) -> int:
        """Mois du journal mensuel."""
        return self._month

    @property
    def objectives(self) -> List[str]:
        """Retourne les objectifs mensuels."""
        return self._objectives.copy()

    @property
    def daily_logs(self) -> Dict[date, DailyLog]:
        """Retourne les journaux quotidiens."""
        return self._daily_logs.copy()

    def add_objective(self, objective: str) -> None:
        """Ajoute un objectif mensuel."""
        if not isinstance(objective, str) or not objective.strip():
            raise ValueError("L'objectif ne peut pas être vide.")
        objective = objective.strip()
        if objective in self._objectives:
            raise EntryAlreadyExistsError("Cet objectif existe déjà.")
        self._objectives.append(objective)

    def remove_objective(self, objective: str) -> None:
        """Supprime un objectif mensuel."""
        if objective not in self._objectives:
            raise EntryNotFoundError("Cet objectif n'existe pas.")
        self._objectives.remove(objective)

    def add_daily_log(self, daily_log: DailyLog) -> None:
        """Ajoute un journal quotidien au journal mensuel."""
        if not isinstance(daily_log, DailyLog):
            raise InvalidEntryTypeError("Un objet DailyLog est nécessaire.")
        log_date = daily_log.log_date
        if log_date.year != self._year or log_date.month != self._month:
            raise InvalidDateError("Ce DailyLog n'appartient pas à ce mois.")
        if log_date in self._daily_logs:
            raise EntryAlreadyExistsError(
                "Un DailyLog existe déjà pour cette date."
            )
        self._daily_logs[log_date] = daily_log

    def get_daily_log(self, log_date: date) -> DailyLog:
        """Récupère un journal quotidien à partir de sa date."""
        if not isinstance(log_date, date) or isinstance(log_date, datetime):
            raise InvalidDateError("La date est invalide.")
        if log_date.year != self._year or log_date.month != self._month:
            raise InvalidDateError("Cette date ne fait pas partie de ce mois.")
        try:
            return self._daily_logs[log_date]
        except KeyError:
            raise EntryNotFoundError(
                "Aucun DailyLog n'existe pour cette date."
            ) from None

    def remove_daily_log(self, log_date: date) -> None:
        """Supprime un journal quotidien."""
        daily_log = self.get_daily_log(log_date)
        del self._daily_logs[daily_log.log_date]

    def list_daily_logs(self) -> List[DailyLog]:
        """Retourne tous les journaux quotidiens dans l'ordre chronologique."""
        return [self._daily_logs[day] for day in sorted(self._daily_logs)]

    def list_entries(self) -> List[Entry]:
        """Retourne toutes les entrées du mois."""
        entries: List[Entry] = []
        for daily_log in self.list_daily_logs():
            entries.extend(daily_log.list_entries())
        return entries

    def list_tasks(self) -> List[Task]:
        """Retourne toutes les tâches du mois."""
        return [
            entry
            for entry in self.list_entries()
            if isinstance(entry, Task)
        ]

    def list_pending_tasks(self) -> List[Task]:
        """Retourne les tâches encore à faire du mois."""
        return [
            task
            for task in self.list_tasks()
            if task.status == TaskStatus.TODO
        ]

    def list_events(self) -> List[Event]:
        """Retourne tous les événements du mois."""
        return [
            entry
            for entry in self.list_entries()
            if isinstance(entry, Event)
        ]

    def list_notes(self) -> List[Note]:
        """Retourne toutes les notes du mois."""
        return [
            entry
            for entry in self.list_entries()
            if isinstance(entry, Note)
        ]

    def render(self) -> str:
        """Affiche le journal mensuel."""
        header = f"=== Monthly Log : {self._month:02d}/{self._year} ==="
        lines = [header]
        if self._objectives:
            lines.append("\nObjectifs mensuels :")
            for objective in self._objectives:
                lines.append(f"- {objective}")
        if self._daily_logs:
            lines.append("\nJournaux quotidiens :")
            for daily_log in self.list_daily_logs():
                lines.append("")
                lines.append(daily_log.render())
        else:
            lines.append("\n(Aucun DailyLog)")
        return "\n".join(lines)

    def export_markdown(
        self, filepath: Optional[Union[str, Path]] = None
    ) -> str:
        """Convertit le Monthly Log au format Markdown."""
        header = f"# Monthly Log : {self._month:02d}/{self._year}"
        lines = [header]
        if self._objectives:
            lines.append("\n## Objectifs mensuels\n")
            for objective in self._objectives:
                lines.append(f"- {objective}")
        if self._daily_logs:
            for daily_log in self.list_daily_logs():
                lines.append("")
                lines.append(daily_log.export_markdown())
        else:
            lines.append("\n*Aucun DailyLog.*")
        content = "\n".join(lines)
        if filepath is not None:
            Path(filepath).write_text(content, encoding="utf-8")
        return content

    def __len__(self) -> int:
        """Retourne le nombre de journaux quotidiens."""
        return len(self._daily_logs)

    def __str__(self) -> str:
        """Retourne la représentation textuelle du journal."""
        return self.render()
