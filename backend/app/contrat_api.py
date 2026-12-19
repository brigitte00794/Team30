"""Types de décision de specs/CONTRAT-API.md (Decision, Ligne, Clause, Preuve).

PROVISOIRE : ces types seront définis par backend/app/modeles.py (autre agent, branche « regles »).
À la fusion, remplacer `from .contrat_api import …` par `from .modeles import …` et supprimer ce fichier.
"""
from typing import Literal

from pydantic import BaseModel

Issue = Literal["valide", "a_valider", "bloque"]
TypeDecision = Literal["facture", "garantie", "piece_retour", "fluides", "contrat", "devis", "message_client"]
Statut = Literal["en_attente", "approuvee", "refusee", "corrigee", "auto"]


class Clause(BaseModel):
    document: str          # ex. « conditions_contrats_2026.md »
    texte: str             # phrase exacte du document


class Preuve(BaseModel):
    source: str            # ex. « parc_equipements.csv »
    cle: str               # ex. « EQ-241156 »
    valeur: str            # ex. « mise en service 2025-02-10 »


class Ligne(BaseModel):
    libelle: str
    quantite: float        # une quantité (1, 1.5 h…), jamais un montant
    pu_cents: int
    total_cents: int
    offert: bool
    clause: Clause


class Decision(BaseModel):
    id: str
    bon_id: str
    type: TypeDecision
    issue: Issue
    titre: str
    montant_cents: int | None
    lignes: list[Ligne] = []
    motif: str
    clauses: list[Clause] = []
    preuves: list[Preuve] = []
    brouillon: str | None = None
    statut: Statut = "en_attente"
