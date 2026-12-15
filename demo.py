"""Script de démonstration de la bibliothèque Bullet Journal."""

from datetime import date

from main.entries import Event, Note, Task
from main.journal import Journal

journal = Journal()

aujourd_hui = date(2026, 12, 14)
demain = date(2026, 12, 15)

print("\n========== MON BULLET JOURNAL ==========\n")

tache1 = Task("Faire les courses", "Acheter du pain et du lait", aujourd_hui)
tache2 = Task("Ranger le bureau", "Trier les documents", aujourd_hui)
evenement = Event(
    "Rendez-vous",
    "Rendez-vous chez le dentiste",
    aujourd_hui,
    date(2026, 12, 16),
)
note = Note(
    "Idée de projet", "Créer une collection de recettes", aujourd_hui
)

journal.add_entry(tache1)
journal.add_entry(tache2)
journal.add_entry(evenement)
journal.add_entry(note)

print("JOUR 1 : 14 décembre 2026")
print(journal)

print("\n========== MIGRATION ==========")
journal.migrate_task(tache1.id, demain)
print("La tâche 'Faire les courses' est déplacée au lendemain.")
print(journal)

print("\n========== ANNULATION ==========")
journal.cancel_task(tache2.id)
print("La tâche 'Ranger le bureau' est annulée.")
print(journal)

print("\n========== TÂCHE TERMINÉE ==========")
journal.complete_task(tache1.id)
print("La tâche 'Faire les courses' est terminée.")
print(journal)

print("\n========== FIN DE LA DÉMONSTRATION ==========")
