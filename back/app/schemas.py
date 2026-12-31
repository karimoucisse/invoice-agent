# status = ["Entretien", "Refus", "A relancer", "Accepté", "En cours", "À vérifier"]
# A relancer = date_actuelle - date_dernier_message >= 10 jours
# entreprise: {
#     entreprise,
#     email,
#     poste,
#     contact,
#     statut,
#     date du dernier message
#     resume
#     date_prochaine_relance
#     date_derniere_notif
# }


# fonction qui lis mes mails non lus et les enregistre dans un fichier json
# trier les mails par entreprise et poste
# fonction qui gere les doublons et les mails déjà traités
# fonction qui gere les status des mails (entretien, refus, a relancer, accepté)
# fonction pour notifier une relance par mail ou par notification sur le téléphone


# 1/    Récupérer les mails et les sauvegarder proprement (avec gestion des déjà-traités).
# 2/    Trier / classer par entreprise, poste et statut avec mise à jour de l'existant.
# 3/    Ajouter le calcul du délai (En cours → À relancer).
# 4/    Brancher les notifications (commence par un simple récapitulatif par mail ou une notif push simple).

from datetime import date
from typing import Literal, Optional
from pydantic import BaseModel, Field

StoredStatus = Literal["Entretien", "Refus", "A relancer", "Accepté", "En cours", "À vérifier"]
MailStatus = Literal["Entretien", "Refus", "Accepté", "En cours", "À vérifier"]

class Entreprise(BaseModel):
    """État consolidé d'une candidature dans le JSON/BDD."""
    entreprise: str = Field(min_length=1)
    thread_id: Optional[str] = Field(default=None, description="ID du thread de discussion")
    from_addr: Optional[str] = Field(default=None, description="Email de l'entreprise")
    poste: Optional[str] = Field(default=None, description="Poste recherché")
    contact: Optional[str] = Field(default=None, description="Contact dans l'entreprise")
    statut: StoredStatus
    date_dernier_message: Optional[date] = Field(default=None, description="Date du dernier message")
    resume: Optional[str] = Field(default=None, description="Résumé de la candidature")
    date_prochaine_relance: Optional[date] = Field(default=None, description="Date de la prochaine relance")
    date_derniere_notif: Optional[date] = Field(default=None, description="Date de la dernière notification")
    confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Niveau de confiance de la candidature")
    message_ids_traites: list[str] = Field(default_factory=list, description="Liste des IDs des messages déjà traités")
