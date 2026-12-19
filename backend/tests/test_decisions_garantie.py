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


# --- Tâche 2.1 : Brouillon par fabricant, date limite +60 j, Inoxa, issue bloquée --------------------


def test_gar_2_1_et_2_2_brouillon_date_limite_et_pieces_manquantes():
    jour = date(2026, 12, 1)

    # Glacéo complet (numéro de série + photo de la plaque) → valide + brouillon complet + limite +60 j
    bon_ok, res_ok = _cas_garantie(
        marque_machine="Glacéo",
        date_mes=date(2025, 6, 15),
        date_bon=date(2026, 11, 20),
        numero_serie="SN-GLA-2025",
        photo_plaque=True,
    )
    dec_ok = decider_garantie(bon_ok, res_ok, jour)[0]
    assert dec_ok.issue == "valide"
    assert dec_ok.brouillon is not None
    # Date limite = 2026-11-20 + 60 jours = 2027-01-19
    assert "2027-01-19" in dec_ok.brouillon
    assert "SN-GLA-2025" in dec_ok.brouillon
    assert "GL-400" in dec_ok.brouillon
    assert "POMPE-GLA-101" in dec_ok.brouillon
    assert "177,00 € HT" in dec_ok.brouillon
    assert "photo de la plaque" in dec_ok.brouillon.lower()

    # Glacéo sans photo de plaque → a_valider
    bon_sp, res_sp = _cas_garantie(marque_machine="Glacéo", photo_plaque=False)
    dec_sp = decider_garantie(bon_sp, res_sp, jour)[0]
    assert dec_sp.issue == "a_valider"
    assert "plaque" in dec_sp.motif.lower()

    # Frigonord sans numéro de série → a_valider + canal courriel distributeur
    p_fri = PieceResolue(
        ref="RESIS-FRI-100",
        libelle="Résistance dégivrage Frigonord",
        famille="RESIS",
        marque="Frigonord",
        prix_achat_cents=7400,
        prix_vente_cents=14800,
        confiance=0.95,
    )
    bon_sn, res_sn = _cas_garantie(
        marque_machine="Frigonord",
        date_mes=date(2026, 4, 1),
        numero_serie="",
        pieces=[p_fri],
    )
    dec_sn = decider_garantie(bon_sn, res_sn, jour)[0]
    assert dec_sn.issue == "a_valider"
    assert "numéro de série" in dec_sn.motif.lower()
    assert dec_sn.brouillon is not None and "distributeur" in dec_sn.brouillon.lower()

    # Vulcane → mentionne le retour de la pièce défectueuse dans le brouillon
    p_vul = PieceResolue(
        ref="ELECV-VUL-100",
        libelle="Électrovanne Vulcane",
        famille="ELECV",
        marque="Vulcane",
        prix_achat_cents=9500,
        prix_vente_cents=19000,
        confiance=0.95,
    )
    bon_vul, res_vul = _cas_garantie(
        marque_machine="Vulcane",
        date_mes=date(2025, 5, 1),
        pieces=[p_vul],
    )
    dec_vul = decider_garantie(bon_vul, res_vul, jour)[0]
    assert dec_vul.brouillon is not None and "retour de la pièce" in dec_vul.brouillon.lower()


def test_gar_2_3_alerte_identifiants_portail_inoxa_perdus():
    jour = date(2026, 12, 1)
    p_ino = PieceResolue(
        ref="VEVAP-INO-100",
        libelle="Ventilateur Inoxa",
        famille="VEVAP",
        marque="Inoxa",
        prix_achat_cents=8200,
        prix_vente_cents=16400,
        confiance=0.95,
    )
    bon_ino, res_ino = _cas_garantie(
        marque_machine="Inoxa",
        date_mes=date(2026, 3, 10),
        numero_serie="SN-INO-777",
        pieces=[p_ino],
    )
    dec_ino = decider_garantie(bon_ino, res_ino, jour)[0]
    assert dec_ino.issue == "a_valider"
    assert "inoxa" in dec_ino.motif.lower()
    assert "identifiants" in dec_ino.motif.lower() and "2024" in dec_ino.motif
    assert dec_ino.brouillon is not None and "2024" in dec_ino.brouillon


def test_gar_2_4_bloque_apres_60_jours_avec_clause():
    jour = date(2026, 12, 1)

    # Exactement 60 jours (2026-10-02 → 2026-12-01) : encore dans les délais
    bon_60, res_60 = _cas_garantie(date_mes=date(2025, 6, 1), date_bon=date(2026, 10, 2))
    dec_60 = decider_garantie(bon_60, res_60, jour)[0]
    assert dec_60.issue == "valide"

    # 61 jours (2026-10-01 → 2026-12-01) : dépassé → bloque avec clause des 60 jours
    bon_61, res_61 = _cas_garantie(date_mes=date(2025, 6, 1), date_bon=date(2026, 10, 1))
    dec_61 = decider_garantie(bon_61, res_61, jour)[0]
    assert dec_61.issue == "bloque"
    assert dec_61.statut == "en_attente"
    assert any("within 60 days" in c.texte for c in dec_61.clauses)
