"""Décision 1 — Facturer ou offrir (spec 04).

Fonction pure basée uniquement sur la grille tarifaire 2026, les conditions des contrats 2026
et le prix de vente du catalogue (sources : data/context-en/documents/).
"""
from datetime import date
from fractions import Fraction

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

DOC_GRILLE = "grille_tarifaire_2026.md"
DOC_CONTRATS = "conditions_contrats_2026.md"

SEUIL_CONFIANCE = 0.85
PLAFOND_AUTO_CENTS = 150_000  # 1 500,00 € HT
DELAI_COUPURE_JOURS = 42      # 6 semaines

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


def formater_euros(cents: int) -> str:
    """Formate des centimes entiers en euros français sans aucun float."""
    euros, reste = divmod(abs(cents), 100)
    signe = "-" if cents < 0 else ""
    return f"{signe}{euros},{reste:02d} € HT"


def _formater_heures(heures: Fraction) -> str:
    if heures.denominator == 1:
        return f"{heures.numerator} h"
    return f"{heures.numerator // 2},5 h"


def _normaliser_type(type_intervention: str) -> str:
    t = (type_intervention or "depannage").strip().lower()
    if t in ("retour", "revisite"):
        return "retour"
    return t


def _libelle_piece(libelle: str, ref: str | None) -> str:
    nom = (libelle or "").strip()
    if ref and nom and ref not in nom:
        return f"{nom} ({ref})"
    return nom or ref or "Pièce détachée"


def _dedoublonner_clauses(clauses: list[Clause]) -> list[Clause]:
    vues: set[tuple[str, str]] = set()
    resultat: list[Clause] = []
    for cl in clauses:
        cle = (cl.document, cl.texte)
        if cle not in vues:
            vues.add(cle)
            resultat.append(cl)
    return resultat


def _pieces_posees(res: Resolution) -> list:
    """Seules les pièces posées se facturent ; une pièce manquante (à commander) relève de la spec 06."""
    return [p for p in res.pieces if not p.manquante]


def _elements_manquants(bon: Bon, res: Resolution, type_norm: str, total_cents: int) -> list[str]:
    """Liste en français ce qui empêche le passage automatique en `valide` (FAC-2.1, FAC-2.2)."""
    manquants: list[str] = []
    if not res.client.ref or res.client.confiance < SEUIL_CONFIANCE:
        manquants.append("client à confirmer")
    if not res.machine.id or res.machine.confiance < SEUIL_CONFIANCE:
        manquants.append("machine à confirmer")
    if res.contrat.confiance < SEUIL_CONFIANCE:
        manquants.append("contrat à confirmer")
    if len(bon.pieces) > len(res.pieces) or any(
        not p.ref or p.confiance < SEUIL_CONFIANCE for p in _pieces_posees(res)
    ):
        manquants.append("pièce à confirmer")
    if type_norm != "client_absent" and bon.duree_sur_site_min is None:
        manquants.append("durée sur site manquante")
    if total_cents >= PLAFOND_AUTO_CENTS:
        manquants.append("montant ≥ 1 500,00 € HT à valider")
    if type_norm == "installation":
        manquants.append("installation couverte par devis dédié")
    return manquants


def _calculer_evite_contrat_cents(
    lignes: list[Ligne],
    type_norm: str,
    formule: FormuleContrat | None,
) -> int:
    """Montant HT couvert par Confort/Premium qui aurait été facturé hors contrat (FAC-2.4)."""
    if formule not in ("Confort", "Premium"):
        return 0
    evite = 0
    for ligne in lignes:
        if not ligne.offert or ligne.pu_cents <= 0:
            continue
        # Sur un retour, le déplacement n'est jamais facturé même hors contrat.
        if type_norm == "retour" and "Déplacement retour" in ligne.libelle:
            continue
        evite += int(Fraction(ligne.quantite) * ligne.pu_cents)
    return evite


def decider_facture(bon: Bon, res: Resolution, jour: date) -> Decision:
    """Calcule la décision de facturation d'un bon d'intervention (fonction pure)."""
    agence: Agence = res.agence or bon.agence
    tarifs = TARIFS[agence]
    formule: FormuleContrat | None = res.contrat.formule if res.contrat else bon.contrat.formule
    couverture = COUVERTURE[formule]
    type_norm = _normaliser_type(res.type_intervention)
    date_bon = res.date or date.fromisoformat(bon.date)

    lignes: list[Ligne] = []
    clauses_extra: list[Clause] = []
    minutes = bon.duree_sur_site_min if bon.duree_sur_site_min is not None else 0

    if type_norm == "depannage":
        offert_dep = couverture["deplacement"]
        lignes.append(
            Ligne(
                libelle=f"Déplacement forfaitaire ({agence})",
                quantite=1,
                pu_cents=tarifs["deplacement"],
                total_cents=0 if offert_dep else tarifs["deplacement"],
                offert=offert_dep,
                clause=CLAUSES["deplacement_inclus"] if offert_dep else CLAUSES["deplacement_grille"],
            )
        )

        heures = heures_facturees(minutes)
        offert_mo = couverture["main_oeuvre"]
        montant_mo = int(heures * tarifs["heure"])
        clause_mo = (
            CLAUSES["mo_contrat_incluse"]
            if offert_mo
            else (CLAUSES["mo_contrat_facturee"] if formule else CLAUSES["mo_grille"])
        )
        if not offert_mo and formule:
            clauses_extra.append(CLAUSES["mo_grille"])
        lignes.append(
            Ligne(
                libelle=f"Main-d'œuvre ({_formater_heures(heures)})",
                quantite=heures,
                pu_cents=tarifs["heure"],
                total_cents=0 if offert_mo else montant_mo,
                offert=offert_mo,
                clause=clause_mo,
            )
        )

        offert_pieces = couverture["pieces"]
        for piece in _pieces_posees(res):
            clause_p = (
                CLAUSES["piece_contrat_incluse"]
                if offert_pieces
                else (CLAUSES["piece_contrat_facturee"] if formule else CLAUSES["piece_grille"])
            )
            if not offert_pieces and formule:
                clauses_extra.append(CLAUSES["piece_grille"])
            lignes.append(
                Ligne(
                    libelle=_libelle_piece(piece.libelle, piece.ref),
                    quantite=piece.quantite,
                    pu_cents=piece.prix_vente_cents,
                    total_cents=0 if offert_pieces else piece.prix_vente_cents * piece.quantite,
                    offert=offert_pieces,
                    clause=clause_p,
                )
            )

    elif type_norm == "retour":
        lignes.append(
            Ligne(
                libelle=f"Déplacement retour ({agence})",
                quantite=1,
                pu_cents=tarifs["deplacement"],
                total_cents=0,
                offert=True,
                clause=CLAUSES["retour_deplacement"],
            )
        )

        heures = heures_facturees(minutes)
        offert_mo = formule is not None
        montant_mo = int(heures * tarifs["heure"])
        if not offert_mo:
            clauses_extra.append(CLAUSES["mo_grille"])
        lignes.append(
            Ligne(
                libelle=f"Main-d'œuvre retour ({_formater_heures(heures)})",
                quantite=heures,
                pu_cents=tarifs["heure"],
                total_cents=0 if offert_mo else montant_mo,
                offert=offert_mo,
                clause=CLAUSES["retour_mo"],
            )
        )

        offert_pieces = couverture["pieces"]
        for piece in _pieces_posees(res):
            lignes.append(
                Ligne(
                    libelle=_libelle_piece(piece.libelle, piece.ref),
                    quantite=piece.quantite,
                    pu_cents=piece.prix_vente_cents,
                    total_cents=0 if offert_pieces else piece.prix_vente_cents * piece.quantite,
                    offert=offert_pieces,
                    clause=CLAUSES["piece_contrat_incluse"] if offert_pieces else CLAUSES["retour_pieces"],
                )
            )

    elif type_norm == "controle_etancheite":
        offert_et = couverture["etancheite"]
        lignes.append(
            Ligne(
                libelle=f"Contrôle réglementaire d'étanchéité ({agence})",
                quantite=1,
                pu_cents=tarifs["etancheite"],
                total_cents=0 if offert_et else tarifs["etancheite"],
                offert=offert_et,
                clause=CLAUSES["etancheite_incluse"] if offert_et else CLAUSES["etancheite_grille"],
            )
        )

    elif type_norm == "preventive":
        lignes.append(
            Ligne(
                libelle="Visite de maintenance préventive",
                quantite=1,
                pu_cents=0,
                total_cents=0,
                offert=True,
                clause=CLAUSES["preventive"],
            )
        )

    elif type_norm == "visite_devis":
        lignes.append(
            Ligne(
                libelle="Visite avant devis",
                quantite=1,
                pu_cents=0,
                total_cents=0,
                offert=True,
                clause=CLAUSES["visite_devis"],
            )
        )

    elif type_norm == "client_absent":
        offert_abs = formule is not None
        lignes.append(
            Ligne(
                libelle=f"Déplacement client absent ({agence})",
                quantite=1,
                pu_cents=tarifs["deplacement"],
                total_cents=0 if offert_abs else tarifs["deplacement"],
                offert=offert_abs,
                clause=CLAUSES["client_absent_contrat"] if offert_abs else CLAUSES["client_absent_hors_contrat"],
            )
        )

    total_cents = sum(l.total_cents for l in lignes)
    preuves: list[Preuve] = list(res.preuves)
    if res.contrat.id and formule:
        preuves.append(
            Preuve(source="contrats_maintenance.csv", cle=res.contrat.id, valeur=f"Formule {formule}")
        )

    evite_cents = _calculer_evite_contrat_cents(lignes, type_norm, formule)
    suffixe_evite = ""
    if evite_cents > 0 and formule:
        preuves.append(
            Preuve(
                source=DOC_CONTRATS,
                cle="litige_evite_cents",
                valeur=str(evite_cents),
            )
        )
        suffixe_evite = f" Litige évité : {formater_euros(evite_cents)} couverts par le contrat {formule}."

    label_contrat = f"contrat {formule}" if formule else "hors contrat"
    ecart_jours = (jour - date_bon).days

    if ecart_jours > DELAI_COUPURE_JOURS:
        issue: Issue = "bloque"
        statut: StatutDecision = "en_attente"
        clauses_extra.append(CLAUSES["six_semaines"])
        titre = "Facturation bloquée (délai de 6 semaines dépassé)"
        motif = (
            f"Rapport du {date_bon.isoformat()} vieux de {ecart_jours} jours (> 6 semaines) : "
            f"ne jamais facturer selon la règle de coupure comptable."
        )
    else:
        manquants = _elements_manquants(bon, res, type_norm, total_cents)
        titre = (
            f"Facturer {formater_euros(total_cents)}"
            if total_cents > 0
            else f"Ne rien facturer (0,00 € HT — {label_contrat})"
        )
        if manquants:
            issue = "a_valider"
            statut = "en_attente"
            motif = (
                f"Intervention ({type_norm}) à {agence} ({label_contrat}) estimée à "
                f"{formater_euros(total_cents)} — à valider ({', '.join(manquants)}).{suffixe_evite}"
            )
        else:
            issue = "valide"
            statut = "auto"
            motif = (
                f"Intervention ({type_norm}) à {agence} ({label_contrat}) : "
                f"{formater_euros(total_cents)}.{suffixe_evite}"
            )

    clauses = _dedoublonner_clauses([l.clause for l in lignes] + clauses_extra)

    return Decision(
        id=f"DEC-FAC-{bon.id}",
        bon_id=bon.id,
        type="facture",
        issue=issue,
        titre=titre,
        montant_cents=total_cents,
        lignes=lignes,
        motif=motif,
        clauses=clauses,
        preuves=preuves,
        statut=statut,
    )
