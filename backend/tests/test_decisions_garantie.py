"""Tests TDD de la spec 05 — Décision 2 : réclamer la garantie fabricant."""
from datetime import date

from backend.app.decisions.garantie import (
    CANAL,
    CONSOMMABLES,
    DUREE_MOIS,
    FORFAIT_MO_CENTS,
    decider_garantie,
    est_piece_eligible,
)
from backend.app.modeles import (
    Bon,
    ClientResolu,
    MachineResolue,
    PieceResolue,
    Resolution,
)


def _cas_garantie(
    *,
    bon_id="BON-GAR-01",
    marque_machine="Glacéo",
    date_mes=date(2025, 1, 1),
    date_bon=date(2026, 12, 1),
    numero_serie="SN-GLA-9988",
    photo_plaque=True,
    pieces=None,
):
    if pieces is None:
        pieces = [
            PieceResolue(
                ref="POMPE-GLA-101",
                libelle="Pompe de vidange Glacéo",
                famille="POMPE",
                marque="Glacéo",
                prix_achat_cents=11200,
                prix_vente_cents=21430,
                quantite=1,
                confiance=0.95,
            )
        ]
    bon = Bon(
        id=bon_id,
        technicien="E012",
        agence="Gennevilliers",
        date=date_bon.isoformat(),
        texte="Remplacement pièce sur équipement sous garantie.",
        duree_sur_site_min=60,
        resultat="resolu",
    )
    res = Resolution(
        agence="Gennevilliers",
        type_intervention="depannage",
        date=date_bon,
        client=ClientResolu(ref="CLI-00100", nom="Brasserie Centrale", confiance=0.96),
        machine=MachineResolue(
            id="EQ-241156",
            libelle="Vitrine réfrigérée",
            marque=marque_machine,
            modele="GL-400",
            date_mise_en_service=date_mes,
            numero_serie=numero_serie,
            photo_plaque=photo_plaque,
            confiance=0.95,
        ),
        pieces=pieces,
    )
    return bon, res


# --- Tâche 1.1 : Tables, éligibilité, montant (achat + 65 €), doublons (P1, P2, P3) -----------------


def test_tables_garantie_conformes_au_document():
    assert DUREE_MOIS == {
        "Polarys": 24,
        "Glacéo": 24,
        "Vulcane": 24,
        "Frigonord": 12,
        "Thermaline": 12,
        "Inoxa": 12,
        "Kalda": 12,
    }
    assert CONSOMMABLES == {"FLUID", "FILTR", "JOINT", "SONDE", "THERM", "CONTA", "CONDO"}
    assert FORFAIT_MO_CENTS == 6500
    assert set(CANAL.keys()) == set(DUREE_MOIS.keys())


def test_p1_consommables_et_references_universelles_jamais_eligibles():
    jour = date(2026, 12, 1)
    # Référence universelle -UNI- même si la famille n'est pas dans CONSOMMABLES
    piece_uni = PieceResolue(
        ref="CHARN-UNI-100",
        libelle="Charnière universelle",
        famille="CHARN",
        marque="Glacéo",
        prix_achat_cents=2500,
        prix_vente_cents=5500,
        confiance=0.95,
    )
    bon, res = _cas_garantie(pieces=[piece_uni])
    assert not est_piece_eligible(piece_uni, res.machine, res.date)
    assert decider_garantie(bon, res, jour) == []

    # Chacune des 7 familles consommables est exclue, même avec marque identique
    for fam in CONSOMMABLES:
        p_conso = PieceResolue(
            ref=f"{fam}-GLA-100",
            libelle=f"Consommable {fam}",
            famille=fam,
            marque="Glacéo",
            prix_achat_cents=1800,
            prix_vente_cents=4200,
            confiance=0.95,
        )
        _, res_c = _cas_garantie(pieces=[p_conso])
        assert not est_piece_eligible(p_conso, res_c.machine, res_c.date)

    # Marque de pièce différente de la marque machine → non éligible
    p_autre_marque = PieceResolue(
        ref="COMP-POL-200",
        libelle="Compresseur Polarys",
        famille="COMP",
        marque="Polarys",
        prix_achat_cents=32000,
        prix_vente_cents=64000,
        confiance=0.95,
    )
    _, res_m = _cas_garantie(marque_machine="Glacéo", pieces=[p_autre_marque])
    assert not est_piece_eligible(p_autre_marque, res_m.machine, res_m.date)


def test_p2_age_machine_24_mois_et_12_mois():
    jour = date(2026, 12, 1)

    # Glacéo (24 mois) mise en service il y a 23 mois (2025-01-01) → éligible
    bon_23, res_23 = _cas_garantie(marque_machine="Glacéo", date_mes=date(2025, 1, 1), date_bon=jour)
    assert len(decider_garantie(bon_23, res_23, jour)) == 1

    # Glacéo (24 mois) mise en service il y a 25 mois (2024-11-01) → non éligible
    bon_25, res_25 = _cas_garantie(marque_machine="Glacéo", date_mes=date(2024, 11, 1), date_bon=jour)
    assert decider_garantie(bon_25, res_25, jour) == []

    # Frigonord (12 mois) : 11 mois → éligible ; 13 mois → non éligible
    p_fri = PieceResolue(
        ref="VEVAP-FRI-100",
        libelle="Ventilateur évaporateur Frigonord",
        famille="VEVAP",
        marque="Frigonord",
        prix_achat_cents=8900,
        prix_vente_cents=17800,
        confiance=0.95,
    )
    bon_11, res_11 = _cas_garantie(
        marque_machine="Frigonord", date_mes=date(2026, 1, 1), date_bon=jour, pieces=[p_fri]
    )
    assert len(decider_garantie(bon_11, res_11, jour)) == 1

    bon_13, res_13 = _cas_garantie(
        marque_machine="Frigonord", date_mes=date(2025, 11, 1), date_bon=jour, pieces=[p_fri]
    )
    assert decider_garantie(bon_13, res_13, jour) == []


def test_p3_montant_achat_plus_65_euros_et_exclusion_doublon():
    jour = date(2026, 12, 1)
    bon, res = _cas_garantie()  # prix_achat_cents = 11 200 (112,00 €)
    decisions = decider_garantie(bon, res, jour)
    assert len(decisions) == 1
    dec = decisions[0]
    assert dec.type == "garantie"
    assert dec.montant_cents == 11200 + 6500  # 17 700 centimes = 177,00 € HT exactement
    assert isinstance(dec.montant_cents, int)
    assert sum(l.total_cents for l in dec.lignes) == 17700

    # GAR-1.4 : si une réclamation existe déjà pour (bon_id, ref_piece), aucune décision doublon
    doublons = {("BON-GAR-01", "POMPE-GLA-101")}
    assert decider_garantie(bon, res, jour, reclamations_existantes=doublons) == []
    assert decider_garantie(
        bon, res, jour, reclamations_existantes=lambda b_id, ref: (b_id, ref) in doublons
    ) == []
