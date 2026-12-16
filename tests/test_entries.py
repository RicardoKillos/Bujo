"""Modèle des entrées du Bullet Journal : tâches, événements et notes."""

from abc import ABC, abstractmethod
from datetime import date, datetime, time
from enum import Enum
from typing import Optional
from uuid import uuid4

from .exeptions import EmptyNameError
from .exeptions import InvalidTaskTransitionError
from .exeptions import InvalidDateError
from .exeptions import InvalidSignifierError


class TaskStatus(Enum):
    """Statut possible d'une tâche."""

    TODO = "À faire"
    DONE = "Terminée"
    MIGRATED = "Migrée"
    SCHEDULED = "Planifiée"
    CANCELLED = "Abandonnée"


class Signifier(Enum):
    """Signifiant optionnel enrichissant une entrée du Bullet Journal."""

    PRIORITY = "*"
    IDEA = "!"


class Entry(ABC):
    """Classe abstraite de base pour toutes les entrées du journal."""

    def __init__(
        self,
        name: str,
        description: str,
        log_date: date,
        signifier: Optional[Signifier] = None,
    ) -> None:
        """Initialise une entrée du journal."""
        if not name or not name.strip():
            raise EmptyNameError("Le nom est obligatoire !")
        if not isinstance(log_date, date) or isinstance(log_date, datetime):
            raise InvalidDateError("La date du journal est invalide.")
        if signifier is not None and not isinstance(signifier, Signifier):
            raise InvalidSignifierError(
                "Le signifiant doit être un membre de l'énumération Signifier."
            )
        self._id: str = str(uuid4())
        self._name: str = name.strip()
        self._description: str = description
        self._creation_date: datetime = datetime.now()
        self._log_date: date = log_date
        self._signifier: Optional[Signifier] = signifier

    @property
    def id(self) -> str:
        """Identifiant unique, en lecture seule."""
        return self._id

    @property
    def name(self) -> str:
        """Nom de l'entrée."""
        return self._name

    @property
    def description(self) -> str:
        """Description de l'entrée."""
        return self._description

    @property
    def creation_date(self) -> datetime:
        """Date et heure de création, en lecture seule."""
        return self._creation_date

    @property
    def log_date(self) -> date:
        """Jour du log auquel appartient l'entrée."""
        return self._log_date

    def move_to_log(self, new_date: date) -> None:
        """Déplace une entrée vers une autre date de journal."""
        if not isinstance(new_date, date) or isinstance(new_date, datetime):
            raise InvalidDateError("La nouvelle date est invalide.")

        self._log_date = new_date

    @property
    def signifier(self) -> Optional[Signifier]:
        """Signifiant optionnel de l'entrée."""
        return self._signifier

    @signifier.setter
    def signifier(self, value: Optional[Signifier]) -> None:
        """Définit le signifiant de l'entrée."""
        if value is not None and not isinstance(value, Signifier):
            raise InvalidSignifierError(
                "Le signifiant doit être un membre de l'énumération Signifier."
            )
        self._signifier = value

    @abstractmethod
    def symbol(self) -> str:
        """Symbole de rapid logging de l'entrée."""

    def prefix(self) -> str:
        """Retourne le préfixe de rapid logging (signifiant et symbole)."""
        if self._signifier is not None:
            return f"{self._signifier.value} {self.symbol()}"
        return self.symbol()

    def format_line(self) -> str:
        """Retourne une ligne formatée pour l'affichage dans un log."""
        return f"{self.prefix()} {self._name}"

    def __str__(self) -> str:
        """Retourne la représentation textuelle de l'entrée."""
        return f"{self.symbol()} {self._name}"


class Task(Entry):
    """Tâche avec un état qui évolue selon des règles précises."""

    _SYMBOLS = {
        TaskStatus.TODO: "•",
        TaskStatus.DONE: "×",
        TaskStatus.MIGRATED: ">",
        TaskStatus.SCHEDULED: "<",
        TaskStatus.CANCELLED: "~",
    }

    def __init__(
        self,
        name: str,
        description: str,
        log_date: date,
        signifier: Optional[Signifier] = None,
    ) -> None:
        """Initialise une tâche à l'état à faire."""
        super().__init__(name, description, log_date, signifier)
        self._status: TaskStatus = TaskStatus.TODO

    @property
    def status(self) -> TaskStatus:
        """État actuel de la tâche."""
        return self._status

    def symbol(self) -> str:
        """Retourne le symbole associé au statut actuel de la tâche."""
        return self._SYMBOLS[self._status]

    def mark_as_completed(self) -> None:
        """Termine la tâche (interdit si elle est abandonnée)."""
        if self._status == TaskStatus.CANCELLED:
            raise InvalidTaskTransitionError(
                "Impossible de terminer une tâche abandonnée."
            )
        self._status = TaskStatus.DONE

    def mark_as_migrated(self) -> None:
        """Migre la tâche."""
        if self._status != TaskStatus.TODO:
            raise InvalidTaskTransitionError(
                "Seule une tâche à faire peut être migrée."
            )
        self._status = TaskStatus.MIGRATED

    def mark_as_scheduled(self) -> None:
        """Planifie la tâche."""
        if self._status != TaskStatus.TODO:
            raise InvalidTaskTransitionError(
                "Seule une tâche à faire peut être planifiée."
            )
        self._status = TaskStatus.SCHEDULED

    def mark_as_cancelled(self) -> None:
        """Annule la tâche."""
        if self._status == TaskStatus.DONE or self._status == TaskStatus.CANCELLED:
            raise InvalidTaskTransitionError(
                "Seule une tâche à faire peut être annulée."
            )
        self._status = TaskStatus.CANCELLED

    def mark_as_todo(self) -> None:
        """Remet la tâche à faire."""
        self._status = TaskStatus.TODO

    def __str__(self) -> str:
        """Retourne la représentation détaillée de la tâche."""
        return (
            f"{self.symbol()} {self.name}\n"
            f"  Description : {self.description}\n"
            f"  Statut : {self.status.value}"
        )


class Event(Entry):
    """Événement avec une date et, éventuellement, une heure."""

    def __init__(
        self,
        name: str,
        description: str,
        log_date: date,
        event_date: date,
        event_time: Optional[time] = None,
        signifier: Optional[Signifier] = None,
    ) -> None:
        """Initialise un événement avec sa date et son heure optionnelle."""
        super().__init__(name, description, log_date, signifier)
        if isinstance(event_date, datetime) or not isinstance(event_date, date):
            raise InvalidDateError("La date de l'événement est invalide.")

        if event_time is not None and not isinstance(event_time, time):
            raise InvalidDateError("L'heure de l'événement est invalide.")
        self._event_date = event_date
        self._event_time = event_time

    @property
    def event_date(self) -> date:
        """Date de l'événement."""
        return self._event_date

    @property
    def event_time(self) -> Optional[time]:
        """Heure optionnelle de l'événement."""
        return self._event_time

    def symbol(self) -> str:
        """Retourne le symbole de rapid logging d'un événement."""
        return "○"

    def format_line(self) -> str:
        """Retourne une ligne formatée incluant la date de l'événement."""
        when = str(self._event_date)
        if self._event_time is not None:
            when = f"{when} à {self._event_time.strftime('%H:%M')}"
        return f"{self.prefix()} {self.name} ({when})"

    def __str__(self) -> str:
        """Retourne la représentation détaillée de l'événement."""
        when = str(self._event_date)
        if self._event_time is not None:
            when = f"{when} à {self._event_time.strftime('%H:%M')}"
        return (
            f"{self.prefix()} {self.name}\n"
            f"  Description : {self.description}\n"
            f"  Date : {when}"
        )


class Note(Entry):
    """Note simple, sans état."""

    def symbol(self) -> str:
        """Retourne le symbole de rapid logging d'une note."""
        return "–"

    def __str__(self) -> str:
        """Retourne la représentation détaillée de la note."""
        return f"{self.prefix()} {self.name}\n" f"  Description : {self.description}"
