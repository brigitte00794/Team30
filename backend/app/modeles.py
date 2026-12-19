"""Modèles Pydantic partagés (specs/CONTRAT-API.md + Resolution de 03-retrouver).

Tous les montants sont en centimes entiers (aucun float accepté pour l'argent).
Les quantités de lignes acceptent des entiers ou fractions.Fraction (ex. 1,5 h = Fraction(3, 2))
et sont sérialisées en nombre JSON pour respecter CONTRAT-API.md côté front.
"""
from datetime import date as Date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from typing import Annotated, Any, Literal

from pydantic import BaseModel, BeforeValidator, Field, PlainSerializer


def _valider_centimes(valeur: Any) -> int:
    """Refuse les booléens et les flottants pour garantir des centimes entiers."""
    if isinstance(valeur, bool) or isinstance(valeur, float):
        raise ValueError("Les montants doivent être des centimes entiers (int), jamais float.")
    if isinstance(valeur, int):
        return valeur
    if isinstance(valeur, str) and valeur.strip().lstrip("-").isdigit():
        return int(valeur.strip())
    raise ValueError(f"Montant en centimes invalide : {valeur!r}")


def _valider_quantite(valeur: Any) -> int | Fraction:
    """Garde int ou Fraction en Python (zéro float) tout en acceptant la désérialisation JSON."""
    if isinstance(valeur, bool):
        raise ValueError("Quantité booléenne invalide.")
    if isinstance(valeur, int):
        return valeur
    if isinstance(valeur, Fraction):
        return valeur.numerator if valeur.denominator == 1 else valeur
    if isinstance(valeur, (Decimal, float, str)):
        frac = Fraction(str(valeur))
        return frac.numerator if frac.denominator == 1 else frac
    raise ValueError(f"Quantité invalide : {valeur!r}")


def _serialiser_quantite(valeur: int | Fraction) -> int | float:
    if isinstance(valeur, int):
        return valeur
    return valeur.numerator if valeur.denominator == 1 else float(valeur)


def _date_optionnelle(valeur: Any) -> Any:
    if valeur is None:
        return None
    if isinstance(valeur, str) and not valeur.strip():
        return None
    return valeur


def _charge_kg_optionnelle(valeur: Any) -> Decimal | None:
    """Accepte Decimal, int, ou chaîne française à virgule (« 12,34 ») ; vide → None."""
    if valeur is None:
        return None
    if isinstance(valeur, bool) or isinstance(valeur, float):
        raise ValueError("charge_kg doit être Decimal, int ou str (pas float).")
    if isinstance(valeur, Decimal):
        return valeur
    if isinstance(valeur, int):
        return Decimal(valeur)
    if isinstance(valeur, str):
        texte = valeur.strip().replace(" ", "").replace("\u00a0", "").replace(",", ".")
        if not texte:
            return None
        try:
            return Decimal(texte)
        except InvalidOperation as exc:
            raise ValueError(f"charge_kg invalide : {valeur!r}") from exc
    raise ValueError(f"charge_kg invalide : {valeur!r}")


def _date_iso_texte(valeur: Any) -> str:
    if isinstance(valeur, Date):
        return valeur.isoformat()
    return str(valeur)


Centimes = Annotated[int, BeforeValidator(_valider_centimes)]
QuantiteLigne = Annotated[
    int | Fraction,
    BeforeValidator(_valider_quantite),
    PlainSerializer(_serialiser_quantite, return_type=int | float, when_used="json"),
]
DateOptionnelle = Annotated[Date | None, BeforeValidator(_date_optionnelle)]
ChargeKgOptionnelle = Annotated[Decimal | None, BeforeValidator(_charge_kg_optionnelle)]

Issue = Literal["valide", "a_valider", "bloque"]
TypeDecision = Literal[
    "facture",
    "garantie",
    "piece_retour",
    "fluides",
    "contrat",
    "devis",
    "message_client",
]
StatutDecision = Literal["en_attente", "approuvee", "refusee", "corrigee", "auto"]
Agence = Literal["Gennevilliers", "Vénissieux"]
ResultatBon = Literal["resolu", "piece_a_commander", "non_resolu", "devis_a_faire"]
FormuleContrat = Literal["Essentiel", "Confort", "Premium"]


# --- Modèles CONTRAT-API.md ------------------------------------------------------------------------


class Citation(BaseModel):
    champ: str
    extrait: str


class Clause(BaseModel):
    document: str
    texte: str


class Preuve(BaseModel):
    source: str
    cle: str
    valeur: str


class ClientBon(BaseModel):
    ref: str | None = None
    nom: str | None = None
    confiance: float = 0.0


class MachineBon(BaseModel):
    id: str | None = None
    libelle: str | None = None
    marque: str | None = None
    confiance: float = 0.0


class PieceBon(BaseModel):
    ref: str | None = None
    libelle: str
    quantite: int = 1
    confiance: float = 0.0


class ContratBon(BaseModel):
    id: str | None = None
    formule: FormuleContrat | None = None


class Bon(BaseModel):
    id: str
    technicien: str
    agence: Agence
    date: Annotated[str, BeforeValidator(_date_iso_texte)]
    texte: str
    client: ClientBon = Field(default_factory=ClientBon)
    machine: MachineBon = Field(default_factory=MachineBon)
    pieces: list[PieceBon] = Field(default_factory=list)
    duree_sur_site_min: int | None = None
    resultat: ResultatBon | None = None
    contrat: ContratBon = Field(default_factory=ContratBon)
    citations: list[Citation] = Field(default_factory=list)


class Ligne(BaseModel):
    libelle: str
    quantite: QuantiteLigne
    pu_cents: Centimes
    total_cents: Centimes
    offert: bool = False
    clause: Clause


class Decision(BaseModel):
    id: str
    bon_id: str
    type: TypeDecision
    issue: Issue
    titre: str
    montant_cents: Centimes | None = None
    lignes: list[Ligne] = Field(default_factory=list)
    motif: str
    clauses: list[Clause] = Field(default_factory=list)
    preuves: list[Preuve] = Field(default_factory=list)
    brouillon: str | None = None
    statut: StatutDecision = "en_attente"


class ChoixQuestion(BaseModel):
    valeur: str
    libelle: str


class Question(BaseModel):
    id: str
    texte: str
    choix: list[ChoixQuestion] = Field(default_factory=list)


# --- Modèle interne de résolution (spec 03 → specs 04–09) ------------------------------------------


class ClientResolu(BaseModel):
    ref: str | None = None
    nom: str | None = None
    enseigne: str | None = None
    ville: str | None = None
    confiance: float = 0.0


class MachineResolue(BaseModel):
    id: str | None = None
    libelle: str | None = None
    type: str | None = None
    marque: str | None = None
    modele: str | None = None
    localisation: str | None = None
    date_mise_en_service: DateOptionnelle = None
    numero_serie: str | None = None
    fluide: str | None = None
    charge_kg: ChargeKgOptionnelle = None
    dernier_controle: DateOptionnelle = None
    photo_plaque: bool = False
    confiance: float = 0.0


class PieceResolue(BaseModel):
    ref: str | None = None
    libelle: str = ""
    famille: str | None = None
    marque: str | None = None
    prix_achat_cents: Centimes = 0
    prix_vente_cents: Centimes = 0
    quantite: int = 1
    manquante: bool = False   # « il me manquait le joint » : à commander, pas posée → ni facturée ni réclamée
    confiance: float = 0.0


class ContratResolu(BaseModel):
    id: str | None = None
    formule: FormuleContrat | None = None
    source: str | None = None
    confiance: float = 1.0


class Resolution(BaseModel):
    agence: Agence
    type_intervention: str = "depannage"
    date: Date
    priorite: str = "P2"
    client: ClientResolu = Field(default_factory=ClientResolu)
    machine: MachineResolue = Field(default_factory=MachineResolue)
    pieces: list[PieceResolue] = Field(default_factory=list)
    contrat: ContratResolu = Field(default_factory=ContratResolu)
    candidats: dict[str, list[Any]] = Field(default_factory=dict)
    preuves: list[Preuve] = Field(default_factory=list)
