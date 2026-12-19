"""Décision 7 — Préparer le message au client (spec 09).

Règle stricte du hackathon : brouillon uniquement avec mention « non envoyé (données fictives) ».
Aucun connecteur ni appel réseau (ni SMS, ni courriel, ni WhatsApp) n'est codé ni déclenché.
"""
from datetime import date

from backend.app.modeles import Bon, Clause, Decision, Preuve, Resolution

DOC_PROCEDURE = "procedure_depannage_2019.md"
MENTION_NON_ENVOYE = "non envoyé (données fictives)"

GABARITS: dict[str, str] = {
    "resolu": (
        "Bonjour, votre {machine} est réparé(e) ce {jour}. "
        "Bonne journée, l'équipe Brévane."
    ),
    "piece_a_commander": (
        "Bonjour, nous avons diagnostiqué votre {machine}. "
        "La pièce est commandée ; nous vous rappelons pour fixer le retour."
    ),
    "devis_a_faire": (
        "Bonjour, suite à notre passage, nous préparons un devis pour votre {machine}. "
        "Vous le recevrez sous 48 h."
    ),
    "non_resolu": (
        "Bonjour, suite à notre intervention sur votre {machine}, un complément de diagnostic "
        "est en cours ; nous vous rappelons rapidement. L'équipe Brévane."
    ),
}

CLAUSES_MESSAGE: dict[str, Clause] = {
    "resolu": Clause(
        document=DOC_PROCEDURE,
        texte="4. The technician fills out the triplicate paper job sheet, has it signed, and leaves the pink copy with the customer.",
    ),
    "piece_a_commander": Clause(
        document=DOC_PROCEDURE,
        texte="6. If a part is missing: the technician calls the stockroom. If the part is not in stock, supplier order and return visit scheduled.",
    ),
    "devis_a_faire": Clause(
        document=DOC_PROCEDURE,
        texte='7. If the unit is not repairable: the technician checks "quote"; Sales Administration drafts the quote.',
    ),
    "non_resolu": Clause(
        document=DOC_PROCEDURE,
        texte="4. The technician fills out the triplicate paper job sheet, has it signed, and leaves the pink copy with the customer.",
    ),
}


def decider_message(bon: Bon, res: Resolution, jour: date) -> Decision | None:
    """Rédige par gabarit un brouillon de message client non envoyé (MSG-1.1 à MSG-1.4)."""
    cle = bon.resultat
    if not cle or cle not in GABARITS:
        return None

    date_interv = res.date or date.fromisoformat(bon.date) or jour
    machine_nom = (
        res.machine.libelle
        or bon.machine.libelle
        or res.machine.marque
        or "équipement"
    )
    corps = GABARITS[cle].format(machine=machine_nom, jour=date_interv.isoformat())
    brouillon = f"{corps}\n[{MENTION_NON_ENVOYE}]"
    nom_client = res.client.nom or bon.client.nom or res.client.ref or "le client"

    return Decision(
        id=f"DEC-MSG-{bon.id}",
        bon_id=bon.id,
        type="message_client",
        issue="a_valider",
        titre=f"Message client à valider ({MENTION_NON_ENVOYE})",
        montant_cents=None,
        lignes=[],
        motif=f"Brouillon de message pour {nom_client} ({cle}) — {MENTION_NON_ENVOYE}.",
        clauses=[CLAUSES_MESSAGE[cle]],
        preuves=[
            Preuve(
                source="gabarit_message",
                cle=cle,
                valeur=MENTION_NON_ENVOYE,
            )
        ],
        brouillon=brouillon,
        statut="en_attente",
    )
