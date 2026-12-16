"""Exceptions personnalisées du Bullet Journal."""


from .logger import get_logger

logger = get_logger(__name__)

class BujoError(Exception):
    """Exception de base pour toutes les erreurs du Bullet Journal."""

    def __init__(self, message=""):
        """Initialise et enregistre l'exception."""
        super().__init__(message)
        logger.error("%s: %s", self.__class__.__name__, message)


class EmptyNameError(BujoError):
    """Levée lorsqu'une entrée est créée avec un nom vide."""


class EntryNotFoundError(BujoError):
    """Levée lorsqu'une entrée demandée est introuvable."""


class InvalidTaskTransitionError(BujoError):
    """Levée lors d'un changement d'état de tâche interdit."""


class InvalidDateError(BujoError):
    """Levée lorsqu'une date fournie est invalide."""


class InvalidEntryTypeError(BujoError):
    """Levée lorsqu'un objet n'est pas du type d'entrée attendu."""


class EntryAlreadyExistsError(BujoError):
    """Levée lorsqu'une entrée avec le même identifiant existe déjà."""


class InvalidSignifierError(BujoError):
    """Levée lorsqu'un signifiant fourni est invalide."""
