"""Gestion du journal contenant les entrées du Bullet Journal."""

from typing import Dict, List, Optional

from typing import Dict, List, Optional

from .daily_log import DailyLog
from .monthly_log import MonthlyLog
from .entries import Entry, Task, TaskStatus
from .exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)


class Journal:
    """Conteneur principal gérant les entrées du Bullet Journal."""

    def __init__(self) -> None:
        """Initialise un journal vide."""
        self._monthly_logs: Dict[tuple, MonthlyLog] = {}

    def _validate_date(self, log_date: date) -> None:
        """Vérifie qu'une date est valide."""

        if (
            not isinstance(log_date, date)
            or isinstance(log_date, datetime)
        ):
            raise InvalidDateError("La date fournie est invalide.")
            
    def add_monthly_log(self, monthly_log: MonthlyLog) -> None:
        """Ajoute un journal mensuel."""

        if not isinstance(monthly_log, MonthlyLog):
            raise InvalidEntryTypeError(
                "Un objet MonthlyLog est nécessaire."
            )

        key = (monthly_log.year, monthly_log.month)

        if key in self._monthly_logs:
            raise EntryAlreadyExistsError(
                "Ce journal mensuel existe déjà."
            )

        self._monthly_logs[key] = monthly_log
        
    def get_monthly_log(
        self,
        year: int,
        month: int,
        create: bool = False,
    ) -> MonthlyLog:
        """Récupère un journal mensuel."""

        key = (year, month)

        if key not in self._monthly_logs:
            if not create:
                raise EntryNotFoundError("Aucun journal mensuel trouvé.")

            monthly_log = MonthlyLog(year, month)
            self._monthly_logs[key] = monthly_log

        return self._monthly_logs[key]

    def get_daily_log(
        self,
        log_date: date,
        create: bool = False,
    ) -> DailyLog:
        """Récupère un journal quotidien."""

        self._validate_date(log_date)

        monthly_log = self.get_monthly_log(
            log_date.year,
            log_date.month,
            create=create,
        )

        try:
            return monthly_log.get_daily_log(log_date)

        except EntryNotFoundError:
            if not create:
                raise

            daily_log = DailyLog(log_date)
            monthly_log.add_daily_log(daily_log)

            return daily_log
        
    def add_entry(self, entry: Entry) -> str:
        """Ajoute une entrée au journal."""

        if not isinstance(entry, Entry):
            raise InvalidEntryTypeError("L'objet doit être une entrée valide.")

        daily_log = self.get_daily_log(
            entry.log_date,
            create=True,
        )
        
        try:
            self.get_entry(entry.id)
        except EntryNotFoundError:
            pass
        else:
            raise EntryAlreadyExistsError("Cette entrée existe déjà dans le journal.")

        return daily_log.add_entry(entry)

    def get_entry(self, entry_id: str) -> Entry:
        """Récupère une entrée à partir de son identifiant."""
        if not isinstance(entry_id, str) or not entry_id:
            raise EntryNotFoundError("L'identifiant fourni est invalide.")

        for monthly_log in self._monthly_logs.values():
            for daily_log in monthly_log.list_daily_logs():
                try:
                    return daily_log.get_entry(entry_id)
                except EntryNotFoundError:
                    continue

        raise EntryNotFoundError(
            f"Aucune entrée trouvée avec l'identifiant : {entry_id}"
        )

    def remove_entry(self, entry_id: str) -> None:
        """Supprime une entrée du journal à partir de son identifiant."""
        entry = self.get_entry(entry_id)
        daily_log = self.get_daily_log(entry.log_date)

        daily_log.remove_entry(entry_id)

    def complete_task(self, entry_id: str) -> None:
        """Marque une tâche du journal comme terminée."""
        entry = self.get_entry(entry_id)
        if not isinstance(entry, Task):
            raise InvalidEntryTypeError(
                "Impossible de terminer cette entrée : "
                "ce n'est pas une tâche."
            )
        entry.mark_as_completed()
        
        def migrate_task(
        self,
        entry_id: str,
        new_date: date,
    ) -> None:
        """Migre une tâche vers un autre jour."""

        self._validate_date(new_date)

        entry = self.get_entry(entry_id)

        if not isinstance(entry, Task):
            raise InvalidEntryTypeError("Seule une tâche peut être migrée.")

        if entry.status not in (
            TaskStatus.TODO,
            TaskStatus.SCHEDULED,
            TaskStatus.MIGRATED,
        ):
            raise InvalidEntryTypeError("Cette tâche ne peut pas être migrée.")

        old_date = entry.log_date

        if old_date == new_date:
            raise InvalidDateError("La tâche est déjà dans ce journal quotidien.")

        old_daily_log = self.get_daily_log(old_date)
        new_daily_log = self.get_daily_log(
            new_date,
            create=True,
        )

        old_daily_log.remove_entry(entry_id)

        try:
            entry.move_to_log(new_date)
            entry.mark_as_migrated()

            new_daily_log.add_entry(entry)

        except Exception:
            entry.move_to_log(old_date)
            old_daily_log.add_entry(entry)
            raise

    def schedule_task(
        self,
        entry_id: str,
        new_date: Optional[date] = None,
    ) -> None:
        """Planifie une tâche."""

        entry = self.get_entry(entry_id)

        if not isinstance(entry, Task):
            raise InvalidEntryTypeError("Seule une tâche peut être planifiée.")

        if new_date is not None:
            self._validate_date(new_date)

            if entry.log_date != new_date:
                raise InvalidDateError(
                    "La planification vers une autre date "
                    "doit passer par migrate_task()."
                )

        entry.mark_as_scheduled()

    def cancel_task(self, entry_id: str) -> None:
        """Annule une tâche du journal."""
        entry = self.get_entry(entry_id)
        if not isinstance(entry, Task):
            raise InvalidEntryTypeError(
                "Seule une tâche peut être annulée."
            )
        entry.mark_as_cancelled()

    def list_entries(self) -> List[Entry]:
        """Retourne toutes les entrées du journal."""

        entries = []

        for monthly_log in self._monthly_logs.values():
            entries.extend(monthly_log.list_entries())

        return entries

    def list_tasks(self) -> List[Task]:
        """Renvoie toutes les tâches du journal."""
        return [
            entry
            for entry in self.list_entries()
            if isinstance(entry, Task)
        ]

    def list_pending_tasks(self) -> List[Task]:
        """Renvoie uniquement les tâches encore à faire."""
        return [
            task
            for task in self.list_tasks()
            if task.status == TaskStatus.TODO
        ]
        
    def list_monthly_logs(self) -> List[MonthlyLog]:
        """Retourne tous les journaux mensuels."""

        return [self._monthly_logs[key] for key in sorted(self._monthly_logs)]

    def __len__(self) -> int:
        """Renvoie le nombre total d'entrées du journal."""
        len(self.list_entries())

    def __str__(self) -> str:
        """Retourne une représentation du journal."""

        if not self._monthly_logs:
            return "=== Bullet Journal ===\n(Aucun journal)"

        lines = ["=== Bullet Journal ==="]

        for monthly_log in self.list_monthly_logs():
            lines.append("")
            lines.append(monthly_log.render())

        return "\n".join(lines)
