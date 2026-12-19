"""Retrouver client, machine, pièce et contrat à partir de ce que le technicien a dit (spec 03).

« Le Comptoir » peut être 218 clients et « la plonge » une machine sans identifiant à Lyon : on rapproche
par similarité de texte (rapidfuzz), on donne un score de 0 à 1, et on pose une question quand on n'est pas sûr.
"""
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation

# --- 1.1 Index de recherche, construit une fois au démarrage -------------------------------------

# Mots qui n'aident pas à distinguer deux clients (formes juridiques, articles).
MOTS_VIDES = {"sarl", "sas", "sasu", "eurl", "sa", "le", "la", "les", "l", "de", "du", "des", "d", "et"}


def normaliser_nom(texte: str | None) -> str:
    """« SARL Le Comptoir de Jeanne » → « comptoir jeanne » : minuscules, sans accents ni mots vides."""
    if not texte:
        return ""
    sans_accents = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    mots = re.split(r"[^a-z0-9]+", sans_accents.lower())
    return " ".join(m for m in mots if m and m not in MOTS_VIDES)


@dataclass(frozen=True)
class Client:
    ref: str
    nom: str
    enseigne: str | None
    ville: str | None
    agence: str


@dataclass(frozen=True)
class Machine:
    equipement_id: str
    client_ref: str
    agence: str
    type: str
    marque: str
    modele: str
    localisation: str
    fluide: str | None
    charge_kg: Decimal | None        # None : pas renseignée (à lire sur la plaque)
    date_mise_en_service: date | None
    contrat_id: str | None
    texte: str                       # type + marque + modèle + localisation, normalisés


@dataclass
class Index:
    clients: dict[str, Client] = field(default_factory=dict)
    textes: dict[str, str] = field(default_factory=dict)                       # ref → texte de recherche
    textes_par_agence: dict[str, dict[str, str]] = field(default_factory=dict)
    machines: dict[str, list[Machine]] = field(default_factory=dict)           # client_ref → son parc
    _par_id: dict[str, Machine] = field(default_factory=dict)

    def machine(self, equipement_id: str | None) -> Machine | None:
        return self._par_id.get(equipement_id or "")


def _decimal(texte: str | None) -> Decimal | None:
    """« 12.34 » (Paris) ou « 0,74 » (Lyon) → Decimal exact ; vide → None."""
    if not texte or not texte.strip():
        return None
    try:
        return Decimal(texte.strip().replace(",", "."))
    except InvalidOperation:
        return None


def construire_index(con) -> Index:
    index = Index()
    for ref, nom, enseigne, ville, agence in con.execute(
        "SELECT ref, nom, enseigne, ville, agence FROM clients"
    ).fetchall():
        index.clients[ref] = Client(ref, nom, enseigne, ville, agence)
        texte = " ".join(filter(None, (normaliser_nom(nom), normaliser_nom(enseigne), normaliser_nom(ville))))
        index.textes[ref] = texte
        index.textes_par_agence.setdefault(agence, {})[ref] = texte

    for ligne in con.execute(
        """SELECT equipement_id, client_ref, agence, type, marque, modele, localisation,
                  nullif(trim(fluide), ''), charge_kg, TRY_CAST(date_mise_en_service AS DATE),
                  nullif(trim(contrat_id), '')
           FROM parc"""
    ).fetchall():
        eq, client_ref, agence, type_, marque, modele, localisation, fluide, charge, mise_en_service, contrat = ligne
        texte = normaliser_nom(f"{type_} {marque} {modele} {localisation}")
        machine = Machine(eq, client_ref, agence, type_, marque, modele, localisation, fluide, _decimal(charge),
                          mise_en_service, contrat, texte)
        index.machines.setdefault(client_ref, []).append(machine)
        index._par_id[eq] = machine
    return index
