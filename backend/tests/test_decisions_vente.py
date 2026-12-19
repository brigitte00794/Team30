"""Tests TDD de la spec 08 — Décisions 5 et 6 : proposition de contrat et brouillon de devis."""
from datetime import date

from backend.app.decisions.vente import (
    PRIX_CONTRAT,
    HistoriqueClientVente,
    decider_contrat,
    prix_annuel_contrat_cents,
)
from backend.app.modeles import (
    Bon,
    ClientResolu,
    ContratResolu,
    MachineResolue,
    Resolution,
)


def _cas_vente(
    *,
    formule=None,
    resultat="resolu",
    texte="Encore une panne sur l'armoire froide.",
    date_mes=date(2017, 5, 10),
    date_bon=date(2026, 12, 1),
):
    bon = Bon(
        id="BON-VEN-01",
        technicien="E014",
        agence="Gennevilliers",
        date=date_bon.isoformat(),
        texte=texte,
        duree_sur_site_min=90,
        resultat=resultat,
    )
    res = Resolution(
        agence="Gennevilliers",
        type_intervention="depannage",
        date=date_bon,
        client=ClientResolu(ref="CLI-00450", nom="Bistrot des Arts", confiance=0.96),
        machine=MachineResolue(
            id="EQ-100200",
            libelle="Armoire réfrigérée positive",
            marque="Frigonord",
            modele="FN-600",
            date_mise_en_service=date_mes,
            confiance=0.95,
        ),
        contrat=ContratResolu(
            id="CT-2026-10" if formule else None,
            formule=formule,
            confiance=1.0,
        ),
    )
    return bon, res


# --- Tâche 1.1 : Proposition de contrat (seuil 3 dépannages, comparaison payé / Confort / Essentiel) -


def test_calcul_prix_annuel_contrats_2026_recalcules_main():
    assert PRIX_CONTRAT == {
        "Essentiel": (48000, 6000),
        "Confort": (89000, 11000),
        "Premium": (145000, 19000),
    }
    # Pour 4 machines : Essentiel = 480 + 4×60 = 720 € ; Confort = 890 + 4×110 = 1 330 € ; Premium = 1 450 + 4×190 = 2 210 €
    assert prix_annuel_contrat_cents("Essentiel", 4) == 72000
    assert prix_annuel_contrat_cents("Confort", 4) == 133000
    assert prix_annuel_contrat_cents("Premium", 4) == 221000


def test_p1_seuil_trois_depannages_hors_contrat_et_comparaison():
    jour = date(2026, 12, 1)
    bon, res = _cas_vente(formule=None)

    # P1 : 2 dépannages sur 12 mois → pas de proposition
    hist_2 = HistoriqueClientVente(
        nb_depannages_12m=2, paye_interventions_12m_cents=68000, nb_machines_parc=4
    )
    assert decider_contrat(bon, res, jour, lire_historique=lambda _c, _m: hist_2) is None

    # P1 : 3 dépannages sur 12 mois, 1 420,00 € payés, 4 machines → proposition Confort (1 330 €) vs Essentiel (720 €)
    hist_3 = HistoriqueClientVente(
        nb_depannages_12m=3, paye_interventions_12m_cents=142000, nb_machines_parc=4
    )
    dec = decider_contrat(bon, res, jour, lire_historique=lambda _c, _m: hist_3)
    assert dec is not None
    assert dec.type == "contrat"
    assert dec.issue == "a_valider"
    assert dec.statut == "en_attente"
    assert dec.montant_cents == 133000  # Formule Confort recommandée pour 4 machines
    assert sum(l.total_cents for l in dec.lignes) == 133000
    assert dec.brouillon is not None
    assert "1420,00 € HT" in dec.brouillon
    assert "1330,00 € HT" in dec.brouillon  # Confort
    assert "720,00 € HT" in dec.brouillon   # Essentiel
    assert "3 dépannages" in dec.brouillon
    assert any("sales reps may grant up to a 10% discount" in c.texte for c in dec.clauses)

    # Client déjà sous contrat → aucune proposition de nouveau contrat
    bon_ct, res_ct = _cas_vente(formule="Essentiel")
    assert decider_contrat(bon_ct, res_ct, jour, lire_historique=lambda _c, _m: hist_3) is None


# --- Tâche 2.1 : Brouillon de devis (machine, âge, pannes 24m, lignes à chiffrer, P2) ----------------

from backend.app.decisions.vente import decider_devis


def test_p2_brouillon_devis_date_au_jour_du_bon_et_aucun_prix_invente():
    jour = date(2026, 12, 1)

    # Bon avec resultat="devis_a_faire" sur machine de 2017 (9 ans) et 5 pannes sur 24 mois
    bon, res = _cas_vente(
        resultat="devis_a_faire",
        texte="Compresseur bloqué sur armoire de 2017, devis de remplacement à prévoir.",
        date_mes=date(2017, 5, 10),
        date_bon=date(2026, 11, 29),
    )
    hist = HistoriqueClientVente(nb_pannes_machine_24m=5)
    dec = decider_devis(bon, res, jour, lire_historique=hist)
    assert dec is not None
    assert dec.type == "devis"
    assert dec.issue == "a_valider"
    assert dec.statut == "en_attente"

    # P2 & VEN-2.3 : aucun montant ni prix de fourniture inventé
    assert dec.montant_cents is None
    assert dec.lignes == []

    # VEN-2.1 & VEN-2.2 : machine, âge, pannes sur 24 mois, date de demande = date du bon, 3 lignes à chiffrer
    assert dec.brouillon is not None
    assert "2026-11-29" in dec.brouillon
    assert "Frigonord" in dec.brouillon and "FN-600" in dec.brouillon
    assert "9 ans" in dec.brouillon
    assert "5" in dec.brouillon
    assert "fourniture équivalente actuelle" in dec.brouillon.lower()
    assert "pose" in dec.brouillon.lower()
    assert "dépose de l'ancien" in dec.brouillon.lower()
    assert any(p.cle == "date_demande" and p.valeur == "2026-11-29" for p in dec.preuves)
    assert any(c.document == "procedure_depannage_2019.md" for c in dec.clauses)

    # Déclenchement aussi quand le texte parle de remplacer la machine même si resultat="non_resolu"
    bon_txt, res_txt = _cas_vente(
        resultat="non_resolu",
        texte="Cuve percée, il faut remplacer la machine.",
    )
    assert decider_devis(bon_txt, res_txt, jour, lire_historique=hist) is not None

    # Réparation simple résolue sans mention de remplacement → pas de devis
    bon_non, res_non = _cas_vente(resultat="resolu", texte="Changement joint de porte OK.")
    assert decider_devis(bon_non, res_non, jour, lire_historique=hist) is None
