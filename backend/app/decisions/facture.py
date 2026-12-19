"""Décision 1 — Facturer ou offrir (spec 04).

Fonction pure basée uniquement sur la grille tarifaire 2026, les conditions des contrats 2026
et le prix de vente du catalogue (sources : data/context-en/documents/).
"""
from fractions import Fraction

from backend.app.modeles import Agence, Clause, FormuleContrat

DOC_GRILLE = "grille_tarifaire_2026.md"
DOC_CONTRATS = "conditions_contrats_2026.md"

# Grille tarifaire 2026 hors contrat, en centimes HT (FAC-1.1, FAC-1.2, FAC-1.3, FAC-1.5).
TARIFS: dict[Agence, dict[str, int]] = {
    "Gennevilliers": {"deplacement": 7900, "heure": 9200, "etancheite": 14500},
    "Vénissieux": {"deplacement": 6900, "heure": 8600, "etancheite": 13500},
}

# Couverture par formule de contrat : True = inclus (offert au client).
COUVERTURE: dict[FormuleContrat | None, dict[str, bool]] = {
    None: {"deplacement": False, "main_oeuvre": False, "pieces": False, "etancheite": False},
    "Essentiel": {"deplacement": True, "main_oeuvre": False, "pieces": False, "etancheite": True},
    "Confort": {"deplacement": True, "main_oeuvre": True, "pieces": False, "etancheite": True},
    "Premium": {"deplacement": True, "main_oeuvre": True, "pieces": True, "etancheite": True},
}

# Clauses exactes issues de data/context-en/documents/.
CLAUSES: dict[str, Clause] = {
    "deplacement_grille": Clause(
        document=DOC_GRILLE,
        texte="| Travel (flat fee) | €79 excl. VAT | €69 excl. VAT |",
    ),
    "deplacement_inclus": Clause(
        document=DOC_CONTRATS,
        texte="Breakdown repair: travel — included",
    ),
    "mo_grille": Clause(
        document=DOC_GRILLE,
        texte="Labor billed per half-hour started, one-hour minimum.",
    ),
    "mo_contrat_facturee": Clause(
        document=DOC_CONTRATS,
        texte="Breakdown repair: labor — billed",
    ),
    "mo_contrat_incluse": Clause(
        document=DOC_CONTRATS,
        texte="Breakdown repair: labor — included",
    ),
    "piece_grille": Clause(
        document=DOC_GRILLE,
        texte="Parts: catalog selling price (`stock/catalogue_pieces.csv`).",
    ),
    "piece_contrat_facturee": Clause(
        document=DOC_CONTRATS,
        texte="Breakdown repair: parts — billed",
    ),
    "piece_contrat_incluse": Clause(
        document=DOC_CONTRATS,
        texte="Breakdown repair: parts — included",
    ),
    "retour_deplacement": Clause(
        document=DOC_CONTRATS,
        texte=(
            "When the technician has to come back (part to be ordered, unresolved fault), "
            "the return travel is never billed again."
        ),
    ),
    "retour_mo": Clause(
        document=DOC_CONTRATS,
        texte=(
            "When the technician has to come back (part to be ordered, unresolved fault), "
            "the return travel is never billed again. Return labor is only billed to out-of-contract customers."
        ),
    ),
    "retour_pieces": Clause(
        document=DOC_CONTRATS,
        texte="Parts installed on the return visit are billed according to the plan.",
    ),
    "etancheite_grille": Clause(
        document=DOC_GRILLE,
        texte="| Regulatory leak inspection (flat fee) | €145 excl. VAT | €135 excl. VAT |",
    ),
    "etancheite_incluse": Clause(
        document=DOC_CONTRATS,
        texte="Regulatory leak inspection — included",
    ),
    "visite_devis": Clause(
        document=DOC_GRILLE,
        texte="| Pre-quote visit | free of charge | free of charge |",
    ),
    "preventive": Clause(
        document=DOC_CONTRATS,
        texte="| Preventive visits | 1 per year | 2 per year | 2 per year |",
    ),
    "client_absent_hors_contrat": Clause(
        document=DOC_CONTRATS,
        texte="An out-of-contract customer who is absent at the appointment pays the travel fee. A contract customer pays nothing.",
    ),
    "client_absent_contrat": Clause(
        document=DOC_CONTRATS,
        texte="An out-of-contract customer who is absent at the appointment pays the travel fee. A contract customer pays nothing.",
    ),
    "six_semaines": Clause(
        document=DOC_CONTRATS,
        texte="Accounting cut-off rule: a report that has not been invoiced six weeks after the service call is never invoiced.",
    ),
    "majoration_non_appliquee": Clause(
        document=DOC_GRILLE,
        texte="Saturday and on-call surcharge: +50% on labor (rare, not tracked in the exports).",
    ),
}


def heures_facturees(minutes: int) -> Fraction:
    """Calcule la durée facturable en heures : par demi-heure entamée, 1 heure minimum."""
    if minutes < 0:
        raise ValueError("La durée sur site ne peut pas être négative.")
    demi_heures = (minutes + 29) // 30
    return max(Fraction(1), Fraction(demi_heures, 2))
