"""Spec 11 — Mesure : la fuite chiffrée par la spec 04, les factures à tort, le détail de chaque chiffre."""
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from backend.app import donnees, main, mesure
from backend.app.decisions.facture import decider_facture
from backend.app.retrouver import construire_index

JOUR = date(2026, 12, 1)
SEUIL = JOUR - timedelta(days=42)          # six semaines (conditions_contrats_2026.md)


@pytest.fixture(scope="module")
def base():
    con = donnees.charger()
    return con, construire_index(con)


@pytest.fixture(scope="module")
def fuite(base):
    con, index = base
    return mesure.fuite(con, index, JOUR)


@pytest.fixture(scope="module")
def a_tort(base):
    con, index = base
    return mesure.factures_a_tort(con, index, JOUR)


# --- 1.1 La fuite : terminé, sans facture, plus de six semaines, valorisé par la spec 04 ---------

def test_fuite_cite_la_regle_des_six_semaines(fuite):
    indicateur, _ = fuite
    assert indicateur["seuil"] == SEUIL.isoformat()
    assert indicateur["clause"]["document"] == "conditions_contrats_2026.md"
    assert "six weeks" in indicateur["clause"]["texte"]


def test_fuite_par_agence_type_et_formule(fuite):
    indicateur, details = fuite
    groupes = indicateur["par_groupe"]
    assert {g["agence"] for g in groupes} == {"Gennevilliers", "Vénissieux"}
    assert {"depannage", "revisite"} <= {g["type"] for g in groupes}
    assert "hors contrat" in {g["formule"] for g in groupes}
    for g in groupes:
        assert g["n"] >= g["sans_facture"] >= g["a_facturer"] + g["non_valorisables"]
        assert isinstance(g["montant_cents"], int)
    # Durées négatives dans l'export de Paris : comptées à part, jamais chiffrées au hasard.
    assert indicateur["par_agence"]["Gennevilliers"]["non_valorisables"] > 0
    assert "durée négative" in indicateur["methode"]
    # Le total est la somme des groupes, et la somme des lignes de détail.
    assert indicateur["montant_cents"] == sum(g["montant_cents"] for g in groupes)
    assert indicateur["montant_cents"] == sum(d["montant_cents"] for d in details)
    assert indicateur["nb_lignes"] == len(details) == sum(g["a_facturer"] for g in groupes)


def test_fuite_lignes_sans_facture_avant_le_seuil(fuite):
    _, details = fuite
    assert details
    assert all(d["facture"] is None for d in details)
    assert all(date.fromisoformat(d["date"]) < SEUIL for d in details)
    assert all(isinstance(d["montant_cents"], int) and d["montant_cents"] > 0 for d in details)   # le couvert vaut 0
    assert len({d["id"] for d in details}) == len(details)                                       # pas de doublon


def test_fuite_valorisee_par_la_spec_04_et_non_par_une_moyenne(base, fuite):
    con, index = base
    _, details = fuite
    passages = {p.id: p for p in mesure.passages(con)}
    pieces = mesure.pieces_posees(con)
    for d in details[:: max(1, len(details) // 25)]:          # 25 lignes réparties dans la liste
        p = passages[d["id"]]
        bon, res = mesure.bon_historique(p, pieces.get(p.id, []), index)
        assert decider_facture(bon, res, p.date).montant_cents == d["montant_cents"]
    lyon_depannages = {d["montant_cents"] for d in details if d["agence"] == "Vénissieux" and d["type"] == "depannage"}
    assert len(lyon_depannages) > 10                          # une moyenne donnerait un seul montant


def test_fuite_lyon_bien_plus_que_paris(fuite):
    indicateur, _ = fuite
    lyon, paris = indicateur["par_agence"]["Vénissieux"], indicateur["par_agence"]["Gennevilliers"]
    assert lyon["taux_a_facturer"] > 3 * paris["taux_a_facturer"]
    assert lyon["montant_cents"] > 0


def test_fuite_reproductible(base, fuite):
    con, index = base
    assert mesure.fuite(con, index, JOUR) == fuite            # propriété P1


# --- 1.1 Factures à tort : client sous contrat facturé alors que la spec 04 ne facture rien -------

def test_factures_a_tort(a_tort):
    indicateur, details = a_tort
    assert details
    for d in details:
        assert d["formule"] in {"Essentiel", "Confort", "Premium"}
        assert d["facture"] and d["montant_facture_cents"] > 0
        assert d["montant_cents"] == 0                        # tout est couvert par le contrat
    assert indicateur["nb_lignes"] == len(details)
    assert indicateur["montant_cents"] == sum(d["montant_facture_cents"] for d in details)


# --- 1.4 Détail cliquable de chaque chiffre --------------------------------------------------------

@pytest.fixture(scope="module")
def api(base):
    con, index = base
    main.etat.update(con=con, index=index, donnees_chargees=True)
    mesure.vider_cache()
    yield TestClient(main.app)
    mesure.vider_cache()
    main.etat.update(con=None, index=None, donnees_chargees=False)


def test_details_pagines(api, fuite):
    _, details = fuite
    p1 = api.get("/api/direction/fuite/details", params={"page": 1, "taille": 10}).json()
    p2 = api.get("/api/direction/fuite/details", params={"page": 2, "taille": 10}).json()
    assert p1["total"] == len(details)
    assert [x["id"] for x in p1["lignes"]] == [d["id"] for d in details[:10]]
    assert {x["id"] for x in p1["lignes"]}.isdisjoint({x["id"] for x in p2["lignes"]})
    assert api.get("/api/direction/factures_a_tort/details").status_code == 200


def test_details_indicateur_inconnu(api):
    assert api.get("/api/direction/inconnu/details").status_code == 404


# --- 2.1 À facturer lundi : moins de six semaines, encore facturable (MES-2.1) ---------------------

@pytest.fixture(scope="module")
def lundi(base):
    con, index = base
    return mesure.a_facturer_lundi(con, index, JOUR)


def test_a_facturer_lundi(base, lundi, fuite):
    con, index = base
    indicateur, details = lundi
    assert details
    for d in details:
        assert d["facture"] is None and d["montant_cents"] > 0
        assert SEUIL <= date.fromisoformat(d["date"]) <= JOUR
        assert date.fromisoformat(d["date_limite"]) == date.fromisoformat(d["date"]) + timedelta(days=42)
    assert [d["montant_cents"] for d in details] == sorted((d["montant_cents"] for d in details), reverse=True)
    assert indicateur["montant_cents"] == sum(d["montant_cents"] for d in details)
    assert {d["id"] for d in details}.isdisjoint({d["id"] for d in fuite[1]})
    passages = {p.id: p for p in mesure.passages(con)}
    pieces = mesure.pieces_posees(con)
    for d in details[:10]:                                    # la facture calculée est celle de la spec 04
        assert mesure.valoriser(passages[d["id"]], pieces, index).montant_cents == d["montant_cents"]


# --- 2.1 Garanties encore réclamables : pièce posée il y a moins de 60 jours (MES-2.2) ------------

@pytest.fixture(scope="module")
def garanties(base):
    con, index = base
    return mesure.garanties_reclamables(con, index, JOUR)


def test_garanties_reclamables(base, garanties):
    con, _ = base
    indicateur, details = garanties
    assert details
    deja = set(con.execute("SELECT intervention_id, ref_piece FROM garanties_constructeur").fetchall())
    for d in details:
        assert JOUR - timedelta(days=60) <= date.fromisoformat(d["date"]) <= JOUR
        assert date.fromisoformat(d["date_limite"]) >= JOUR
        assert (d["id"], d["ref_piece"]) not in deja           # jamais une pièce déjà réclamée
        assert d["marque"] and d["montant_cents"] > 0
    assert indicateur["montant_cents"] == sum(d["montant_cents"] for d in details)
    assert indicateur["nb_lignes"] == len(details)


def test_garanties_deja_deposees(base, garanties):
    con, _ = base
    indicateur, _ = garanties
    total, acceptees, avoirs = con.execute(
        "SELECT count(*), count(*) FILTER (WHERE statut = 'acceptée'), sum(avoir_cents) FROM garanties_constructeur"
    ).fetchone()
    assert indicateur["deposees"] == {"total": total, "acceptees": acceptees, "avoirs_cents": avoirs}


# --- 3.1 Lot de contrôle : 50 bons lyonnais hors contrat facturés, rejoués dans le flux complet -----

@pytest.fixture(scope="module")
def lot(base):
    con, index = base
    return mesure.lot_de_controle(con, index, n=50, graine=42)


def test_lot_tire_50_bons_lyonnais_hors_contrat_factures(base, lot):
    con, _ = base
    passages = {p.id: p for p in mesure.passages(con)}
    ids = [b["id"] for b in lot["bons"]]
    assert lot["n"] == len(ids) == len(set(ids)) == 50
    for i in ids:
        p = passages[i]
        assert p.agence == "Vénissieux" and p.formule is None and p.facture and p.facture_cents > 0


def test_lot_compare_au_montant_facture(lot):
    assert lot["mode"] == "regles"                             # pas de clé dans les tests
    exacts = [b for b in lot["bons"] if abs(b["ecart_cents"]) <= 100]
    assert lot["exacts"] == len(exacts)
    assert lot["part_exacte"] == round(len(exacts) / 50, 4)
    assert isinstance(lot["ecart_median_cents"], int) and lot["ecart_median_cents"] >= 0
    for b in lot["bons"]:
        assert b["ecart_cents"] == b["montant_decide_cents"] - b["facture_reelle_cents"]
        assert b["texte"].strip() and "pieces_reelles" in b and "pieces_trouvees" in b
    assert {b["id"] for b in lot["ecarts"]} == {b["id"] for b in lot["bons"] if abs(b["ecart_cents"]) > 100}


def test_lot_reproductible(base, lot):
    con, index = base
    assert mesure.lot_de_controle(con, index, n=50, graine=42) == lot          # propriété P1
    autre = mesure.lot_de_controle(con, index, n=50, graine=7)
    assert [b["id"] for b in autre["bons"]] != [b["id"] for b in lot["bons"]]


# --- 3.1 Cinq vrais bons historiques pour la démo (MES-3.4) ---------------------------------------

def test_exemples(base):
    con, _ = base
    exemples = mesure.exemples(con)
    assert len(exemples) == 5
    assert len({e["categorie"] for e in exemples}) == 5
    for e in exemples:
        assert {"texte", "technicien", "attendu", "numero_bon", "categorie"} <= set(e)
        assert e["numero_bon"].startswith("LY") and e["texte"].strip()
        assert donnees.technicien(con, e["technicien"]) is not None   # le front peut l'envoyer tel quel
    assert mesure.exemples(con) == exemples


def test_route_exemples(api, base):
    con, _ = base
    assert api.get("/api/exemples").json() == mesure.exemples(con)


# --- 3.2 GET /api/direction assemble tout (contrat d'API + colonnes de l'écran) -------------------

CLES_CONTRAT = {"fuite", "a_facturer_lundi", "garanties", "fluides", "taux_auto", "lot_controle"}


@pytest.fixture(scope="module")
def direction(api):
    from backend.app import validation
    validation.registre = validation.Registre()
    reponse = api.get("/api/direction")
    assert reponse.status_code == 200
    return reponse.json()


def test_direction_respecte_le_contrat(direction, fuite, lundi, garanties):
    assert CLES_CONTRAT <= set(direction)
    assert {"factures_a_tort", "premier_passage", "retours", "attente_piece", "date_donnees"} <= set(direction)
    assert direction["date_donnees"] == JOUR.isoformat()
    assert direction["fuite"]["montant_cents"] == fuite[0]["montant_cents"]
    assert direction["a_facturer_lundi"]["montant_cents"] == lundi[0]["montant_cents"]
    assert direction["garanties"]["montant_cents"] == garanties[0]["montant_cents"]
    assert direction["fluides"]["par_agence"]["Vénissieux"] == 1854
    assert direction["attente_piece"]["valeur"] == 43
    assert direction["taux_auto"] is None                     # aucune décision encore dans la file


def test_direction_lot_de_controle(direction, lot):
    resume = direction["lot_controle"]
    assert resume["mode"] == "regles" and resume["bons"] == 50
    assert resume["exacts"] == lot["exacts"]
    assert resume["exacts_pct"] == round(100 * lot["exacts"] / 50)
    assert "bons" not in resume or isinstance(resume["bons"], int)   # la liste est dans les détails


def test_colonnes_de_l_ecran_et_aucun_bouton_mort(api, direction):
    assert len(direction["colonnes"]) == 3
    chiffres = [c["principal"] for c in direction["colonnes"]]
    chiffres += [s for c in direction["colonnes"] for s in c["secondaires"]]
    for chiffre in chiffres:
        assert chiffre["unite"] in {"cents", "pourcent", "nombre"}
        assert chiffre["valeur"] is None or isinstance(chiffre["valeur"], int)
        details = api.get(f"/api/direction/{chiffre['indicateur']}/details")
        assert details.status_code == 200, chiffre["indicateur"]   # chaque chiffre ouvre ses lignes sources
        corps = details.json()
        assert {"titre", "colonnes", "lignes", "total"} <= set(corps)
        for ligne in corps["lignes"][:3]:
            assert {c["cle"] for c in corps["colonnes"]} <= set(ligne)
    for colonne in direction["colonnes"]:
        assert colonne["titre"] and colonne["phrase"]


def test_taux_auto_suit_la_file(api, base):
    from backend.app import validation
    con, index = base
    validation.registre = validation.Registre()
    validation.traiter_bon(con, index, "E059", "Pizzeria Fratelli, chambre froide ne descend plus, changé le "
                                               "compresseur COMP-KAL-114, 1h30 sur place, c'est reparti.")
    decisions = list(validation.registre.decisions.values())
    auto = sum(d.statut == "auto" for d in decisions)
    d = api.get("/api/direction").json()
    assert d["taux_auto"] == round(auto / len(decisions), 4)
    assert d["ia"]["bons"] == 1 and d["ia"]["decisions"] == len(decisions)
    validation.registre = validation.Registre()


def test_aucun_chiffre_de_la_direction_en_dur_dans_le_front(direction):
    # Propriété P2 : l'écran lit /api/direction ; les maquettes (web/mocks, NEXT_PUBLIC_MOCKS=1) sont à part.
    from pathlib import Path
    racine = Path(__file__).resolve().parents[2] / "web"
    chiffres = {str(direction["fuite"]["montant_cents"]), str(direction["a_facturer_lundi"]["montant_cents"]),
                str(direction["fuite"]["montant_cents"] // 100), str(direction["a_facturer_lundi"]["montant_cents"] // 100)}
    for fichier in racine.rglob("*.ts*"):
        if "node_modules" in fichier.parts or "mocks" in fichier.parts or ".next" in fichier.parts:
            continue
        texte = fichier.read_text(encoding="utf-8", errors="ignore").replace("_", "")
        assert not any(c in texte for c in chiffres), fichier
