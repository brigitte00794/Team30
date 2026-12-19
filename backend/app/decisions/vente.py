"""Décisions 5 et 6 — Proposer un contrat de maintenance et préparer un devis (spec 08).

Fonctions pures : l'historique sur 12/24 mois (nombre de dépannages, montant facturé,
nombre de machines du parc, pannes machine) est fourni par `lire_historique`.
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

DOC_PROCEDURE = "procedure_depannage_2019.md"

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
CLAUSE_DEVIS_ADV = Clause(
    document=DOC_PROCEDURE,
    texte='7. If the unit is not repairable: the technician checks "quote"; Sales Administration drafts the quote.',
)

MOTS_REMPLACEMENT_DEVIS = (
    "remplacer",
    "remplacement",
    "devis",
    "irréparable",
    "irreparable",
    "changer la machine",
    "changer l'armoire",
    "changer la vitrine",
    "changer le four",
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


def _besoin_devis(bon: Bon, res: Resolution) -> bool:
    if bon.resultat == "devis_a_faire":
        return True
    if (res.type_intervention or "").strip().lower() == "visite_devis":
        return True
    texte = (bon.texte or "").lower()
    return any(mot in texte for mot in MOTS_REMPLACEMENT_DEVIS)


def _decrire_age(date_mes: date | None, date_ref: date) -> str:
    if date_mes is None or date_mes > date_ref:
        return "âge non renseigné"
    mois_total = (date_ref.year - date_mes.year) * 12 + (date_ref.month - date_mes.month)
    if date_ref.day < date_mes.day:
        mois_total = max(0, mois_total - 1)
    ans, mois = divmod(mois_total, 12)
    if ans == 0:
        return f"{mois} mois"
    if mois == 0:
        return f"{ans} ans" if ans > 1 else "1 an"
    label_an = f"{ans} ans" if ans > 1 else "1 an"
    return f"{label_an} ({mois} mois)"


def decider_devis(
    bon: Bon,
    res: Resolution,
    jour: date,
    lire_historique: LireHistoriqueVente | HistoriqueClientVente | dict[str, int] | None = None,
) -> Decision | None:
    """Prépare un brouillon de devis pour l'ADV sans inventer aucun prix de fourniture (VEN-2)."""
    del jour
    if not _besoin_devis(bon, res):
        return None

    date_demande = res.date or date.fromisoformat(bon.date)
    hist = _obtenir_historique(lire_historique, res.client.ref, res.machine.id)
    age_texte = _decrire_age(res.machine.date_mise_en_service, date_demande)

    pieces_nom = [p for p in (res.machine.libelle, res.machine.marque, res.machine.modele) if p]
    machine_desc = " ".join(pieces_nom) if pieces_nom else (res.machine.id or "Équipement à préciser")
    nom_client = res.client.nom or res.client.ref or "Client à préciser"

    brouillon = (
        f"Demande de devis — Administration des ventes\n"
        f"Date de demande : {date_demande.isoformat()}\n"
        f"Client : {nom_client} ({res.client.ref or 'réf. à confirmer'})\n"
        f"Machine actuelle : {machine_desc} ({res.machine.id or 'sans ID'}) — {age_texte}\n"
        f"Historique : {hist.nb_pannes_machine_24m} panne(s) sur les 24 derniers mois\n"
        f"Lignes à chiffrer par l'ADV (prix laissés vides) :\n"
        f"  1. Fourniture équivalente actuelle : [prix HT à chiffrer]\n"
        f"  2. Pose : [prix HT à chiffrer]\n"
        f"  3. Dépose de l'ancien : [prix HT à chiffrer]"
    )

    preuves = [
        Preuve(
            source="devis.csv",
            cle="date_demande",
            valeur=date_demande.isoformat(),
        ),
        Preuve(
            source="parc_equipements.csv",
            cle=res.machine.id or "machine",
            valeur=f"{machine_desc}, {age_texte}, {hist.nb_pannes_machine_24m} panne(s) / 24 mois",
        ),
    ]

    return Decision(
        id=f"DEC-DEV-{bon.id}",
        bon_id=bon.id,
        type="devis",
        issue="a_valider",
        titre=f"Préparer devis de remplacement ({nom_client})",
        montant_cents=None,
        lignes=[],
        motif=(
            f"Demande de devis datée du {date_demande.isoformat()} pour remplacer {machine_desc} "
            f"({age_texte}, {hist.nb_pannes_machine_24m} panne(s) sur 24 mois) — à chiffrer par l'ADV."
        ),
        clauses=[CLAUSE_DEVIS_ADV],
        preuves=preuves,
        brouillon=brouillon,
        statut="en_attente",
    )
