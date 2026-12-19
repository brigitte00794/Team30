"""Décisions 5 et 6 — Proposer un contrat de maintenance et préparer un devis (spec 08).

Fonctions pures : l'historique sur 12/24 mois (nombre de dépannages, montant facturé,
nombre de machines du parc) est fourni par la fonction ou l'objet injecté `lire_historique`.
"""
from collections.abc import Callable
from datetime import date

from pydantic import BaseModel

from backend.app.decisions.facture import DOC_CONTRATS, formater_euros
from backend.app.modeles import (
    Bon,
    Clause,
    Decision,
    FormuleContrat,
    Ligne,
    Preuve,
    Resolution,
)

# (base annuelle HT en centimes, supplément par machine HT en centimes) — conditions_contrats_2026.md.
PRIX_CONTRAT: dict[FormuleContrat, tuple[int, int]] = {
    "Essentiel": (48000, 6000),
    "Confort": (89000, 11000),
    "Premium": (145000, 19000),
}

CLAUSE_PRIX_CONTRATS = Clause(
    document=DOC_CONTRATS,
    texte=(
        "| Annual price excl. VAT | €480 + €60 per piece of equipment | "
        "€890 + €110 per piece of equipment | €1,450 + €190 per piece of equipment |"
    ),
)
CLAUSE_REMISE_COMMERCIALE = Clause(
    document=DOC_CONTRATS,
    texte="The prices above are list prices; sales reps may grant up to a 10% discount.",
)
CLAUSE_COUVERTURE_CONFORT = Clause(
    document=DOC_CONTRATS,
    texte="Breakdown repair: travel — included; Breakdown repair: labor — included",
)


class HistoriqueClientVente(BaseModel):
    nb_depannages_12m: int = 0
    paye_interventions_12m_cents: int = 0
    nb_machines_parc: int = 1
    nb_pannes_machine_24m: int = 0


LireHistoriqueVente = Callable[
    [str | None, str | None], HistoriqueClientVente | dict[str, int] | None
]


def prix_annuel_contrat_cents(formule: FormuleContrat, nb_machines: int) -> int:
    """Calcule le tarif annuel catalogue HT d'un contrat pour `nb_machines` équipements."""
    base_cents, par_machine_cents = PRIX_CONTRAT[formule]
    return base_cents + max(1, nb_machines) * par_machine_cents


def _obtenir_historique(
    lire_historique: LireHistoriqueVente | HistoriqueClientVente | dict[str, int] | None,
    client_ref: str | None,
    machine_id: str | None,
) -> HistoriqueClientVente:
    if lire_historique is None:
        return HistoriqueClientVente()
    brut = (
        lire_historique(client_ref, machine_id)
        if callable(lire_historique)
        else lire_historique
    )
    if brut is None:
        return HistoriqueClientVente()
    if isinstance(brut, HistoriqueClientVente):
        return brut
    return HistoriqueClientVente.model_validate(brut)


def decider_contrat(
    bon: Bon,
    res: Resolution,
    jour: date,
    lire_historique: LireHistoriqueVente | HistoriqueClientVente | dict[str, int] | None = None,
) -> Decision | None:
    """Propose un contrat de maintenance dès 3 dépannages sur 12 mois hors contrat (VEN-1)."""
    del jour
    formule_actuelle = res.contrat.formule if res.contrat else bon.contrat.formule
    if formule_actuelle is not None:
        return None

    hist = _obtenir_historique(lire_historique, res.client.ref, res.machine.id)
    if hist.nb_depannages_12m < 3:
        return None

    nb_machines = max(1, hist.nb_machines_parc)
    prix_confort = prix_annuel_contrat_cents("Confort", nb_machines)
    prix_essentiel = prix_annuel_contrat_cents("Essentiel", nb_machines)
    base_confort, unit_confort = PRIX_CONTRAT["Confort"]

    lignes = [
        Ligne(
            libelle="Contrat Confort — forfait annuel de base",
            quantite=1,
            pu_cents=base_confort,
            total_cents=base_confort,
            offert=False,
            clause=CLAUSE_PRIX_CONTRATS,
        ),
        Ligne(
            libelle=f"Contrat Confort — parc couvert ({nb_machines} machine(s))",
            quantite=nb_machines,
            pu_cents=unit_confort,
            total_cents=nb_machines * unit_confort,
            offert=False,
            clause=CLAUSE_PRIX_CONTRATS,
        ),
    ]

    nom_client = res.client.nom or res.client.ref or "Ce client"
    paye_str = formater_euros(hist.paye_interventions_12m_cents)
    confort_str = formater_euros(prix_confort)
    essentiel_str = formater_euros(prix_essentiel)

    brouillon = (
        f"Sur 12 mois, {nom_client} a payé {paye_str} pour {hist.nb_depannages_12m} dépannages. "
        f"En Confort ({confort_str} par an pour {nb_machines} machine(s)), le déplacement et la "
        f"main-d'œuvre auraient été inclus (alternative Essentiel : {essentiel_str} par an, "
        f"déplacement inclus ; remise commerciale possible jusqu'à 10 %)."
    )
    motif = (
        f"{nom_client} est hors contrat avec {hist.nb_depannages_12m} dépannages sur 12 mois "
        f"({paye_str} facturés) : proposer Confort ({confort_str}/an) ou Essentiel ({essentiel_str}/an)."
    )

    preuves = [
        Preuve(
            source="interventions / factures",
            cle=res.client.ref or "client",
            valeur=(
                f"{hist.nb_depannages_12m} dépannages sur 12 mois, {paye_str} facturés, "
                f"{nb_machines} équipement(s) au parc"
            ),
        ),
        Preuve(
            source=DOC_CONTRATS,
            cle="comparaison_formules_cents",
            valeur=f"Confort={prix_confort}, Essentiel={prix_essentiel}",
        ),
    ]

    return Decision(
        id=f"DEC-CTR-{bon.id}",
        bon_id=bon.id,
        type="contrat",
        issue="a_valider",
        titre=f"Proposer contrat Confort ({confort_str}/an)",
        montant_cents=prix_confort,
        lignes=lignes,
        motif=motif,
        clauses=[CLAUSE_PRIX_CONTRATS, CLAUSE_COUVERTURE_CONFORT, CLAUSE_REMISE_COMMERCIALE],
        preuves=preuves,
        brouillon=brouillon,
        statut="en_attente",
    )
