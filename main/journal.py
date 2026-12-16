"""Gestion centrale du Bullet Journal."""

from datetime import date, datetime
from typing import Dict, List, Optional, Tuple
from .logger import get_logger
from .collections import Collection, CollectionManager
from .daily_log import DailyLog
from .entries import Entry, Event, Note, Task, TaskStatus
from .exceptions import (
    EntryAlreadyExistsError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
    InvalidTaskTransitionError,
)
from .future_log import FutureLog
from .index import Index
from .monthly_log import MonthlyLog


class Journal:
    """Gestionnaire central des journaux quotidiens et mensuels."""

    def __init__(self) -> None:
        """Initialise un journal vide."""
        self.logger = get_logger("journal")
        self._monthly_logs: Dict[Tuple[int, int], MonthlyLog] = {}
        self._index = Index()
        self._collection_manager = CollectionManager()
        self._future_log = FutureLog()

    @property
    def index(self) -> Index:
        """Retourne l'index du journal."""
        return self._index

    @property
    def collection_manager(self) -> CollectionManager:
        """Retourne le gestionnaire de collections."""
        return self._collection_manager

    @property
    def future_log(self) -> FutureLog:
        """Retourne le Future Log associé au journal."""
        return self._future_log

    def _validate_date(self, log_date: date) -> None:
        """Vérifie qu'une date est valide."""
        if not isinstance(log_date, date) or isinstance(log_date, datetime):
            raise InvalidDateError("La date fournie est invalide.")

    def add_monthly_log(self, monthly_log: MonthlyLog) -> None:
        """Ajoute un journal mensuel."""
        if not isinstance(monthly_log, MonthlyLog):
            raise InvalidEntryTypeError("Un objet MonthlyLog est nécessaire.")
        key = (monthly_log.year, monthly_log.month)
        if key in self._monthly_logs:
            raise EntryAlreadyExistsError("Ce journal mensuel existe déjà.")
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
            raise InvalidEntryTypeError(
                "L'objet doit être une entrée valide."
            )
        try:
            self.get_entry(entry.id)
        except EntryNotFoundError:
            pass
        else:
            raise EntryAlreadyExistsError(
                "Cette entrée existe déjà dans le journal."
            )

        daily_log = self.get_daily_log(entry.log_date, create=True)
        entry_id = daily_log.add_entry(entry)
        try:
            self._index.add_entry(entry)
        except Exception:
            daily_log.remove_entry(entry_id)
            raise
        self.logger.debug("Entrée ajoutée : %s", entry.id)
        return entry_id

    def get_entry(self, entry_id: str) -> Entry:
        """Recherche une entrée dans tous les journaux."""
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
        """Supprime une entrée du journal, de son index et du Future Log."""
        entry = self.get_entry(entry_id)
        daily_log = self.get_daily_log(entry.log_date)
        self._index.remove_entry(entry_id)
        try:
            daily_log.remove_entry(entry_id)
        except Exception:
            self._index.add_entry(entry)
            raise
        if self._future_log.contains(entry_id):
            self._future_log.remove_entry(entry_id)
        self.logger.debug("Entrée supprimée : %s", entry_id)

    def complete_task(self, entry_id: str) -> None:
        """Termine une tâche."""
        entry = self.get_entry(entry_id)
        if not isinstance(entry, Task):
            raise InvalidEntryTypeError("Seule une tâche peut être terminée.")
        entry.mark_as_completed()
        if self._future_log.contains(entry_id):
            self._future_log.remove_entry(entry_id)
        self.logger.debug("Tâche terminée : %s", entry_id)

    def migrate_task(
        self,
        entry_id: str,
        new_date: date,
    ) -> None:
        """Migre une tâche vers un autre jour et met à jour les index."""
        self._validate_date(new_date)
        entry = self.get_entry(entry_id)
        if not isinstance(entry, Task):
            raise InvalidEntryTypeError("Seule une tâche peut être migrée.")

        old_status = entry.status
        if old_status not in (
            TaskStatus.TODO,
            TaskStatus.SCHEDULED,
            TaskStatus.MIGRATED,
        ):
            raise InvalidTaskTransitionError(
                "Cette tâche ne peut pas être migrée."
            )

        old_date = entry.log_date
        if old_date == new_date:
            raise InvalidDateError(
                "La tâche est déjà dans ce journal quotidien."
            )

        old_daily_log = self.get_daily_log(old_date)
        new_daily_log = self.get_daily_log(new_date, create=True)
        was_in_future_log = self._future_log.contains(entry_id)

        index_removed = False
        future_removed = False
        new_entry_added = False
        future_added = False
        index_added = False

        old_daily_log.remove_entry(entry_id)
        try:
            self._index.remove_entry(entry_id)
            index_removed = True

            if was_in_future_log:
                self._future_log.remove_entry(entry_id)
                future_removed = True

            if entry.status != TaskStatus.TODO:
                entry.mark_as_todo()

            entry.move_to_log(new_date)
            entry.mark_as_migrated()

            new_daily_log.add_entry(entry)
            new_entry_added = True

            self._index.add_entry(entry)
            index_added = True

            if was_in_future_log:
                self._future_log.add_entry(entry)
                future_added = True
        except Exception:
            if future_added:
                self._future_log.remove_entry(entry_id)
            if new_entry_added:
                new_daily_log.remove_entry(entry_id)
            if index_added:
                self._index.remove_entry(entry_id)
            entry.move_to_log(old_date)
            entry.mark_as_todo()
            if old_status == TaskStatus.SCHEDULED:
                entry.mark_as_scheduled()
            elif old_status == TaskStatus.MIGRATED:
                entry.mark_as_migrated()
            old_daily_log.add_entry(entry)
            if index_removed:
                self._index.add_entry(entry)
            if future_removed:
                self._future_log.add_entry(entry)
            raise
            self.logger.debug(
                "Tâche migrée : %s vers le %s",
                entry_id,
                new_date
            )

    def schedule_task(
        self,
        entry_id: str,
        new_date: Optional[date] = None,
    ) -> None:
        """Planifie une tâche dans le Future Log."""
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
        self._future_log.add_entry(entry)
        self.logger.debug("Tâche programmée : %s", entry_id)

    def cancel_task(self, entry_id: str) -> None:
        """Annule une tâche."""
        entry = self.get_entry(entry_id)
        if not isinstance(entry, Task):
            raise InvalidEntryTypeError("Seule une tâche peut être annulée.")
        entry.mark_as_cancelled()
        if self._future_log.contains(entry_id):
            self._future_log.remove_entry(entry_id)
        self.logger.debug("Tâche annulée : %s", entry_id)

    def list_entries(self) -> List[Entry]:
        """Retourne toutes les entrées du journal."""
        entries: List[Entry] = []
        for monthly_log in self.list_monthly_logs():
            entries.extend(monthly_log.list_entries())
        return entries

    def list_tasks(self) -> List[Task]:
        """Retourne toutes les tâches du journal."""
        return [
            entry
            for entry in self.list_entries()
            if isinstance(entry, Task)
        ]

    def list_pending_tasks(self) -> List[Task]:
        """Retourne les tâches encore à faire."""
        return [
            task
            for task in self.list_tasks()
            if task.status == TaskStatus.TODO
        ]

    def list_events(self) -> List[Event]:
        """Retourne tous les événements du journal."""
        return [
            entry
            for entry in self.list_entries()
            if isinstance(entry, Event)
        ]

    def list_notes(self) -> List[Note]:
        """Retourne toutes les notes du journal."""
        return [
            entry
            for entry in self.list_entries()
            if isinstance(entry, Note)
        ]

    def list_monthly_logs(self) -> List[MonthlyLog]:
        """Retourne tous les journaux mensuels."""
        return [
            self._monthly_logs[key]
            for key in sorted(self._monthly_logs)
        ]

    def create_collection(self, name: str, description: str = "") -> str:
        """Ajoute une collection dans le journal."""
        return self._collection_manager.add_collection(name, description)

    def get_collection(self, collection_id: str) -> Collection:
        """Récupère une collection."""
        return self._collection_manager.get_collection(collection_id)

    def remove_collection(self, collection_id: str) -> Collection:
        """Supprime une collection."""
        return self._collection_manager.remove_collection(collection_id)

    def add_entry_to_collection(
        self, entry_id: str, collection_id: str
    ) -> None:
        """Ajoute une entrée du journal à une collection."""
        entry = self.get_entry(entry_id)
        collection = self.get_collection(collection_id)
        collection.add_entry(entry)

    def remove_entry_from_collection(
        self,
        entry_id: str,
        collection_id: str,
    ) -> Entry:
        """Retire une entrée d'une collection."""
        collection = self.get_collection(collection_id)
        return collection.remove_entry(entry_id)

    def __len__(self) -> int:
        """Retourne le nombre total d'entrées."""
        return len(self.list_entries())

    def __str__(self) -> str:
        """Retourne une représentation du journal."""
        if not self._monthly_logs:
            return "=== Bullet Journal ===\n(Aucun journal)"
        lines = ["=== Bullet Journal ==="]
        for monthly_log in self.list_monthly_logs():
            lines.append("")
            lines.append(monthly_log.render())
        return "\n".join(lines)
