"""Exceptions personnalisées du Bullet Journal."""


class BujoError(Exception):
    """Exception de base pour toutes les erreurs du Bullet Journal."""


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
