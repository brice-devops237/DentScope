"""
Modèles SQLAlchemy : une seule source de vérité pour le schéma BDD.

Ordre d'import volontaire pour enregistrer toutes les tables dans Base.metadata
sans dépendances circulaires. Les relations utilisent des noms de classe en chaîne
(relationship("Patient", ...)) pour éviter les imports croisés.
"""

from app.models.acte import Acte, CategorieActeEnum
from app.models.audit_log import AuditLog
from app.models.base import TimestampsMixin, repr_attrs
from app.models.cabinet import Cabinet, Fauteuil
from app.models.devis import Devis, LigneDevis, StatutDevisEnum
from app.models.document import Document
from app.models.paiement import Paiement
from app.models.patient import Patient
from app.models.plan_traitement import PlanTraitement, StatutPlanEnum
from app.models.protocole import Protocole
from app.models.rappel import Rappel
from app.models.rendez_vous import RendezVous, StatutRdvEnum, TypeCreneauEnum
from app.models.traitement_realise import TraitementRealise
from app.models.utilisateur import Praticien, RoleEnum, Utilisateur

__all__ = [
    "Acte",
    "AuditLog",
    "Cabinet",
    "CategorieActeEnum",
    "Devis",
    "Document",
    "Fauteuil",
    "LigneDevis",
    "Paiement",
    "Patient",
    "PlanTraitement",
    "Praticien",
    "Protocole",
    "Rappel",
    "RendezVous",
    "RoleEnum",
    "StatutDevisEnum",
    "StatutPlanEnum",
    "StatutRdvEnum",
    "TimestampsMixin",
    "TraitementRealise",
    "TypeCreneauEnum",
    "Utilisateur",
    "repr_attrs",
]
