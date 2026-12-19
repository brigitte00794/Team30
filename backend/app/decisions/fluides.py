"""Décision 4 — Contrôle réglementaire d'étanchéité des fluides frigorigènes (spec 07).

Fonction pure basée sur data/context-en/documents/memo_fluides_frigorigenes_2026.md,
la grille tarifaire 2026 et les conditions des contrats 2026.
"""
from datetime import date
from decimal import Decimal

from backend.app.decisions.facture import (
    CLAUSES as CLAUSES_FACTURE,
    SEUIL_CONFIANCE,
    TARIFS,
    formater_euros,
)
from backend.app.decisions.garantie import ajouter_mois
from backend.app.modeles import (
    Agence,
    Bon,
    Clause,
    Decision,
    FormuleContrat,
    Issue,
    Ligne,
    Preuve,
    Resolution,
    StatutDecision,
)

DOC_FLUIDES = "memo_fluides_frigorigenes_2026.md"

PRG: dict[str, int] = {
    "R404A": 3922,
    "R134a": 1430,
    "R452A": 2140,
    "R449A": 1397,
    "R290": 3,
    "R744": 1,
}

# Fluides naturels non fluorés (propane R290, CO2 R744) : non soumis au contrôle F-Gas.
FLUIDES_NON_FLUORES: set[str] = {"R290", "R744"}

_INDEX_FLUIDES: dict[str, str] = {code.upper(): code for code in PRG}

CLAUSE_SEUILS = Clause(
    document=DOC_FLUIDES,
    texte=(
        "Any equipment containing a fluorinated refrigerant whose charge exceeds 5 tonnes CO2 equivalent "
        "must undergo a leak inspection at least every 12 months; above 50 t CO2 eq., every 6 months."
    ),
)
CLAUSE_FORMULE_PRG = Clause(
    document=DOC_FLUIDES,
    texte=(
        "Tonnes CO2 eq. = charge in kg × refrigerant GWP (PRG) ÷ 1,000. "
        "GWP (PRG) values used: R404A 3,922, R134a 1,430, R452A 2,140, R449A 1,397, R290 3, R744 (CO2) 1."
    ),
)
CLAUSE_OBLIGATION_VENTE = Clause(
    document=DOC_FLUIDES,
    texte=(
        "The obligation rests on the operator (the customer), but we commit to performing these inspections "
        "for all contract customers. For out-of-contract customers, it is a sale (flat fee from the rate card)."
    ),
)


def _normaliser_fluide(fluide: str) -> str | None:
    cle = fluide.strip().split()[0].upper()
    return _INDEX_FLUIDES.get(cle)


def _normaliser_charge(charge_kg: Decimal | int | str) -> Decimal:
    if isinstance(charge_kg, Decimal):
        return charge_kg
    if isinstance(charge_kg, int) and not isinstance(charge_kg, bool):
        return Decimal(charge_kg)
    if isinstance(charge_kg, str):
        propre = charge_kg.strip().replace(" ", "").replace("\u00a0", "").replace(",", ".")
        return Decimal(propre)
    raise ValueError(f"Charge fluide invalide : {charge_kg!r}")


def teq_co2(charge_kg: Decimal | int | str, fluide: str) -> Decimal:
    """Calcule les tonnes équivalent CO₂ : charge (kg) × PRG ÷ 1 000 (FLU-1.1)."""
    code = _normaliser_fluide(fluide)
    if code is None:
        raise KeyError(f"Fluide inconnu : {fluide!r}")
    charge = _normaliser_charge(charge_kg)
    return (charge * Decimal(PRG[code])) / Decimal(1000)


def periode_mois(teq: Decimal) -> int | None:
    """Périodicité réglementaire en mois : 6 mois dès 50 t, 12 mois dès 5 t, sinon None (FLU-1.2)."""
    if teq >= Decimal(50):
        return 6
    if teq >= Decimal(5):
        return 12
    return None


def decider_fluides(bon: Bon, res: Resolution, jour: date) -> Decision | None:
    """Vérifie si un contrôle d'étanchéité réglementaire est dû sur la machine (FLU-1.3)."""
    if (res.type_intervention or "").strip().lower() == "controle_etancheite":
        return None
    if not res.machine.fluide or res.machine.charge_kg is None:
        return None

    code_fluide = _normaliser_fluide(res.machine.fluide)
    if code_fluide is None or code_fluide in FLUIDES_NON_FLUORES:
        return None

    teq = teq_co2(res.machine.charge_kg, code_fluide)
    periode = periode_mois(teq)
    if periode is None:
        return None

    dernier = res.machine.dernier_controle
    if dernier is not None and ajouter_mois(dernier, periode) > jour:
        return None

    agence: Agence = res.agence or bon.agence
    forfait_cents = TARIFS[agence]["etancheite"]
    formule: FormuleContrat | None = res.contrat.formule if res.contrat else bon.contrat.formule
    teq_affiche = str(round(teq, 1)).replace(".", ",")
    charge_affiche = str(res.machine.charge_kg).replace(".", ",")
    info_dernier = f"dernier contrôle le {dernier.isoformat()}" if dernier else "aucun contrôle enregistré"

    preuves = [
        Preuve(
            source="parc_equipements.csv",
            cle=res.machine.id or "machine",
            valeur=f"{charge_affiche} kg de {code_fluide} = {teq_affiche} t éq. CO₂ ({info_dernier})",
        )
    ]

    if formule is not None:
        ligne = Ligne(
            libelle=f"Contrôle réglementaire d'étanchéité ({agence}, périodicité {periode} mois)",
            quantite=1,
            pu_cents=forfait_cents,
            total_cents=0,
            offert=True,
            clause=CLAUSES_FACTURE["etancheite_incluse"],
        )
        conf_ok = (
            res.client.confiance >= SEUIL_CONFIANCE
            and res.machine.confiance >= SEUIL_CONFIANCE
            and res.contrat.confiance >= SEUIL_CONFIANCE
        )
        issue: Issue = "valide" if conf_ok else "a_valider"
        statut: StatutDecision = "auto" if issue == "valide" else "en_attente"
        titre = f"Planifier contrôle d'étanchéité ({periode} mois — inclus {formule})"
        motif = (
            f"Équipement à {teq_affiche} t éq. CO₂ ({charge_affiche} kg {code_fluide}, seuil {periode} mois, "
            f"{info_dernier}) : contrôle obligatoire à planifier, inclus au contrat {formule}."
        )
        clauses = [
            CLAUSE_SEUILS,
            CLAUSE_FORMULE_PRG,
            CLAUSE_OBLIGATION_VENTE,
            CLAUSES_FACTURE["etancheite_incluse"],
        ]
        brouillon = (
            f"Contrôle d'étanchéité réglementaire à planifier chez {res.client.nom or res.client.ref or 'le client'} "
            f"sur {res.machine.libelle or res.machine.id or 'la machine'} ({teq_affiche} t éq. CO₂, inclus {formule})."
        )
        montant_cents = 0
    else:
        ligne = Ligne(
            libelle=f"Contrôle réglementaire d'étanchéité ({agence}, périodicité {periode} mois)",
            quantite=1,
            pu_cents=forfait_cents,
            total_cents=forfait_cents,
            offert=False,
            clause=CLAUSES_FACTURE["etancheite_grille"],
        )
        issue = "a_valider"
        statut = "en_attente"
        titre = f"Proposer contrôle d'étanchéité ({formater_euros(forfait_cents)})"
        motif = (
            f"Équipement à {teq_affiche} t éq. CO₂ ({charge_affiche} kg {code_fluide}, seuil {periode} mois, "
            f"{info_dernier}) : contrôle obligatoire dû, à proposer hors contrat à {formater_euros(forfait_cents)}."
        )
        clauses = [
            CLAUSE_SEUILS,
            CLAUSE_FORMULE_PRG,
            CLAUSE_OBLIGATION_VENTE,
            CLAUSES_FACTURE["etancheite_grille"],
        ]
        brouillon = (
            f"Proposition commerciale : contrôle réglementaire d'étanchéité ({teq_affiche} t éq. CO₂, "
            f"obligation tous les {periode} mois) au forfait de {formater_euros(forfait_cents)}."
        )
        montant_cents = forfait_cents

    return Decision(
        id=f"DEC-FLU-{bon.id}",
        bon_id=bon.id,
        type="fluides",
        issue=issue,
        titre=titre,
        montant_cents=montant_cents,
        lignes=[ligne],
        motif=motif,
        clauses=clauses,
        preuves=preuves,
        brouillon=brouillon,
        statut=statut,
    )
