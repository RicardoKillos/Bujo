from .exceptions import EmptyNameError
from .exceptions import InvalidTaskTransitionError
from enum import Enum
from datetime import datetime

class Entry:

    def __init__(self, id, name, description, log_date):
        self.id = id
        self.name = name
        self.description = description
        self.creation_date = datetime.now()
        self.log_date = log_date

class TaskStatus(Enum):
    TODO = "À faire"
    COMPLETED = "Terminée"

class Task(Entry):

    def __init__(self,id, name,description,creaDtae,logDate):

        if not name:
            raise EmptyNameError("Le nom est obligatoire !")
        super().__init__(id, name, description, log_date)
        self.status = "À faire"

    def display(self):

        print("Nom :", self.name)
        print("Statut :", self.status)

    @property
    def status(self):
        return self.__status

    def mark_as_completed(self):
        if self.__status == TaskStatus.ABANDONED:
        raise InvalidTaskTransitionError(
            "Impossible de terminer une tâche abandonnée."
        )
        self.__status = TaskStatus.COMPLETED

    def mark_as_todo(self):
        self.__status = TaskStatus.TODO
    def __str__(self):
    return (
        f"Nom : {self.name}\n"
        f"Description : {self.description}\n"
        f"Statut : {self.status.value}"
    )
