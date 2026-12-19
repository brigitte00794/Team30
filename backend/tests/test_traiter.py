"""Spec 10 — tâche 1.1 : traiter() (toutes les décisions, statuts, erreurs isolées) branché sur POST /api/bons."""
import json
from datetime import date

import pytest
from fastapi.testclient import TestClient

from backend.app import config, donnees, llm, main, validation
from backend.app.comprendre import Bon
from backend.app.contrat_api import Decision
from backend.app.retrouver import construire_index
from backend.tests.test_llm import FauxClient

JOUR = date(2026, 12, 1)
CLES_BON = {"id", "technicien", "agence", "date", "texte", "client", "machine", "pieces", "duree_sur_site_min",
            "resultat", "contrat", "citations"}


@pytest.fixture(scope="module")
def api():
    con = donnees.charger()
    main.etat.update(con=con, index=construire_index(con), donnees_chargees=True)
    yield TestClient(main.app)
    main.etat.update(con=None, index=None, donnees_chargees=False)


@pytest.fixture(autouse=True)
def sans_cle(monkeypatch):
    monkeypatch.delenv("MODEL_API_KEY", raising=False)
    config.reglages.cache_clear()
    llm.remettre_a_zero()
    yield
    config.reglages.cache_clear()
    llm.remettre_a_zero()


# --- traiter() avec de fausses décisions ------------------------------------------------------------

def fausse(type_, issue, n=1):
    def decider(bon, recherche, jour):
        ds = [Decision(id="?", bon_id="?", type=type_, issue=issue, titre="t", montant_cents=1000, motif="m")
              for _ in range(n)]
        return ds[0] if n == 1 else ds
    return decider


def plante(bon, recherche, jour):
    raise ZeroDivisionError("division par zéro")


def bon_minimal():
    return Bon(id="BON-TEST", technicien="E059", agence="Gennevilliers", date="2026-12-01", texte="t",
               client={"ref": None, "nom": None, "confiance": 0}, machine={"id": None, "libelle": None, "marque": None,
               "confiance": 0}, pieces=[], duree_sur_site_min=None, resultat=None,
               contrat={"id": None, "formule": None}, citations=[])


def test_statuts_et_erreur_isolee(monkeypatch):
    monkeypatch.setattr(validation, "DECISIONS", [
        ("facture", fausse("facture", "valide")), ("garantie", plante), ("fluides", fausse("fluides", "bloque")),
        ("piece_retour", fausse("piece_retour", "a_valider", n=2)),
    ])
    sorties = validation.traiter(bon_minimal(), None, JOUR)
    assert [(d.type, d.issue, d.statut) for d in sorties] == [
        ("facture", "valide", "auto"), ("garantie", "a_valider", "en_attente"), ("fluides", "bloque", "en_attente"),
        ("piece_retour", "a_valider", "en_attente"), ("piece_retour", "a_valider", "en_attente")]
    erreur = sorties[1]
    assert erreur.titre == "Erreur de calcul, à vérifier" and erreur.montant_cents is None
    assert "ZeroDivisionError" in erreur.motif
    assert all(d.bon_id == "BON-TEST" for d in sorties) and len({d.id for d in sorties}) == 5


def test_plus_de_deux_questions_rien_ne_part_seul(monkeypatch):
    monkeypatch.setattr(validation, "DECISIONS", [("facture", fausse("facture", "valide"))])
    [d] = validation.traiter(bon_minimal(), None, JOUR, trop_de_questions=True)
    assert (d.issue, d.statut) == ("a_valider", "en_attente") and "questions" in d.motif


def test_decisions_disponibles_tant_que_decisions_n_est_pas_fusionne():
    # Les fonctions de backend/app/decisions/ sont prises si elles existent ; aucune n'est inventée.
    assert all(callable(f) for _, f in validation.DECISIONS)


# --- POST /api/bons ---------------------------------------------------------------------------------

def test_bon_dicte_retrouve_et_au_format_du_contrat(api):
    texte = ("Pizzeria Fratelli, la chambre froide de la cave. J'ai changé le compresso, la réf COMP-KAL-114. "
             "1 h 20 sur place, c'est reparti.")
    r = api.post("/api/bons", json={"technicien": "E059", "texte": texte})
    assert r.status_code == 200
    corps = r.json()
    assert set(corps) == {"bon", "questions", "decisions"}
    bon = corps["bon"]
    assert set(bon) == CLES_BON
    assert (bon["technicien"], bon["agence"], bon["date"], bon["texte"]) == ("E059", "Gennevilliers", "2026-12-01", texte)
    assert bon["client"]["ref"] == "CLI-10644" and bon["client"]["confiance"] >= 0.85
    assert bon["machine"] == {"id": "EQ-110282", "libelle": "Chambre froide positive Kalda — cave", "marque": "Kalda",
                              "confiance": 1.0}
    assert bon["pieces"] == [{"ref": "COMP-KAL-114", "libelle": "Compresseur hermétique Kalda 114", "quantite": 1,
                              "confiance": 1.0}]
    assert (bon["duree_sur_site_min"], bon["resultat"]) == (80, "resolu")
    contrat = donnees.contrat_actif(main.etat["con"], "CLI-10644", "EQ-110282", JOUR)
    assert bon["contrat"] == {"id": contrat.id if contrat else None, "formule": contrat.formule if contrat else None}
    assert bon["citations"] and all(c["extrait"].lower() in texte.lower() for c in bon["citations"])
    assert corps["questions"] == []
    assert bon["id"] in validation.registre.bons


def test_bon_lie_a_une_visite_et_question_de_plaque(api):
    texte = "Bar de la Mairie, l'armoire réfrigérée en cave. Recharge de fluide FLUID-UNI-170, une heure vingt sur place, ça marche."
    r = api.post("/api/bons", json={"technicien": "E104", "texte": texte, "planif_id": "PLAN-2026-0081"})
    corps = r.json()
    assert (corps["bon"]["client"]["ref"], corps["bon"]["client"]["confiance"]) == ("411LY0450", 1.0)
    assert corps["bon"]["machine"]["id"] == "EQ-249616" and corps["bon"]["agence"] == "Vénissieux"
    assert [q["id"] for q in corps["questions"]] == ["plaque"]   # R404A sans charge connue


def test_client_ambigu_une_question(api, monkeypatch):
    # Le modèle lit « Bar de la Mairie » ; E059 n'y a pas de visite : 8 clients possibles à Gennevilliers.
    monkeypatch.setenv("MODEL_API_KEY", "cle-de-test")
    config.reglages.cache_clear()
    texte = "Bar de la Mairie, la vitrine, une heure, ça marche."
    faux = FauxClient(json.dumps({"client_mention": "Bar de la Mairie", "machine_mention": "la vitrine",
                                  "citations": [{"champ": "client_mention", "extrait": "Bar de la Mairie"},
                                                {"champ": "machine_mention", "extrait": "la vitrine"}]}))
    monkeypatch.setattr(llm, "_client", lambda: faux)
    corps = api.post("/api/bons", json={"technicien": "E059", "texte": texte}).json()
    assert corps["bon"]["client"]["ref"] is None and corps["bon"]["client"]["nom"] == "Bar de la Mairie"
    [q] = corps["questions"]
    assert q["id"] == "client" and len(q["choix"]) == 4


def test_decisions_renvoyees_avec_leur_statut(api, monkeypatch):
    monkeypatch.setattr(validation, "DECISIONS", [("facture", fausse("facture", "valide"))])
    corps = api.post("/api/bons", json={"technicien": "E059", "texte": "Pizzeria Fratelli, 1 h, ça marche."}).json()
    [d] = corps["decisions"]
    assert (d["statut"], d["bon_id"]) == ("auto", corps["bon"]["id"])
    assert d["id"] in validation.registre.decisions


def test_erreurs_de_requete(api):
    assert api.post("/api/bons", json={"technicien": "E999", "texte": "bonjour"}).status_code == 404
    assert api.post("/api/bons", json={"technicien": "E059", "texte": "   "}).status_code == 422
    assert api.post("/api/bons", json={"technicien": "E059", "texte": "x", "planif_id": "PLAN-0000"}).status_code == 404
