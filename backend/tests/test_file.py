"""Spec 10 — tâche 2.1 : la file, approuver / refuser / corriger (P1 : bloqué → 409 ; P2 : corriger la durée
recalcule la facture) ; spec 02 — tâche 2.1 : POST /api/bons/{id}/reponses."""
import json
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from backend.app import config, donnees, llm, main, validation
from backend.app.modeles import Decision
from backend.app.retrouver import construire_index
from backend.tests.test_llm import FauxClient

PIZZERIA = "Pizzeria Fratelli, la chambre froide de la cave. 1 h 20 sur place, c'est reparti."


# Fausses décisions, calculées à partir du bon (comme le feront les vraies, specs 04 à 07).
def facture(bon, recherche, jour):
    duree = bon.duree_sur_site_min
    return Decision(id="?", bon_id="?", type="facture", issue="valide" if duree else "a_valider", titre="Facture",
                    montant_cents=duree * 100 if duree else None, motif=f"{duree} min sur place")


def garantie(bon, recherche, jour):
    return Decision(id="?", bon_id="?", type="garantie", issue="a_valider", titre="Garantie", montant_cents=6500,
                    motif="à réclamer")


def fluides(bon, recherche, jour):
    return Decision(id="?", bon_id="?", type="fluides", issue="bloque", titre="Fluides", montant_cents=None,
                    motif="contrôle en retard")


@pytest.fixture(scope="module")
def api():
    con = donnees.charger()
    main.etat.update(con=con, index=construire_index(con), donnees_chargees=True)
    yield TestClient(main.app)
    main.etat.update(con=None, index=None, donnees_chargees=False)


@pytest.fixture(autouse=True)
def regles_et_fausses_decisions(monkeypatch):
    monkeypatch.delenv("MODEL_API_KEY", raising=False)
    config.reglages.cache_clear()
    llm.remettre_a_zero()
    monkeypatch.setattr(validation, "DECISIONS", [("facture", facture), ("garantie", garantie), ("fluides", fluides)])
    monkeypatch.setattr(validation, "registre", validation.Registre())
    yield
    config.reglages.cache_clear()


def nouveau_bon(api, texte=PIZZERIA, technicien="E059", **extra):
    r = api.post("/api/bons", json={"technicien": technicien, "texte": texte, **extra})
    assert r.status_code == 200, r.text
    return r.json()


def par_type(decisions):
    return {d["type"]: d for d in decisions}


# --- La file ----------------------------------------------------------------------------------------

def test_file_filtree_triee_avec_le_bon_complet(api):
    corps = nouveau_bon(api)
    file = api.get("/api/file", params={"statut": "en_attente"}).json()
    assert [d["type"] for d in file] == ["garantie", "fluides"]           # montant décroissant, sans montant à la fin
    assert all(d["statut"] == "en_attente" for d in file)
    # Le bon entier de CONTRAT-API (type DecisionFile du front), identique à celui de POST /api/bons.
    bon = file[0]["bon"]
    assert bon == corps["bon"]
    assert set(bon) == {"id", "technicien", "agence", "date", "texte", "client", "machine", "pieces",
                        "duree_sur_site_min", "resultat", "contrat", "citations"}
    assert bon["client"]["nom"] == "Pizzeria Fratelli Paris-15e" and bon["technicien"] == "E059"
    assert [d["type"] for d in api.get("/api/file", params={"statut": "en_attente", "type": "fluides"}).json()] == ["fluides"]
    assert [d["statut"] for d in api.get("/api/file", params={"statut": "auto"}).json()] == ["auto"]
    assert len(api.get("/api/file").json()) == 3                          # sans filtre : tout


# --- Approuver, refuser -----------------------------------------------------------------------------

def test_approuver(api):
    garantie_ = par_type(nouveau_bon(api)["decisions"])["garantie"]
    r = api.post(f"/api/decisions/{garantie_['id']}", json={"action": "approuver"})
    assert r.status_code == 200 and r.json()["statut"] == "approuvee"
    assert garantie_["id"] not in [d["id"] for d in api.get("/api/file", params={"statut": "en_attente"}).json()]


def test_p1_une_decision_bloquee_ne_s_approuve_pas(api):
    bloquee = par_type(nouveau_bon(api)["decisions"])["fluides"]
    r = api.post(f"/api/decisions/{bloquee['id']}", json={"action": "approuver"})
    assert r.status_code == 409
    assert validation.registre.decisions[bloquee["id"]].statut == "en_attente"


def test_refuser_exige_un_motif(api):
    garantie_ = par_type(nouveau_bon(api)["decisions"])["garantie"]
    assert api.post(f"/api/decisions/{garantie_['id']}", json={"action": "refuser"}).status_code == 422
    r = api.post(f"/api/decisions/{garantie_['id']}", json={"action": "refuser", "motif": "pièce hors garantie"})
    assert r.status_code == 200 and r.json()["statut"] == "refusee" and "pièce hors garantie" in r.json()["motif"]


# --- Corriger ---------------------------------------------------------------------------------------

def test_p2_corriger_la_duree_recalcule_la_facture(api):
    corps = nouveau_bon(api)
    facture_ = par_type(corps["decisions"])["facture"]
    assert facture_["montant_cents"] == 8000                               # 80 min
    r = api.post(f"/api/decisions/{facture_['id']}", json={"action": "corriger", "champs": {"duree_sur_site_min": 95}})
    assert r.status_code == 200
    assert (r.json()["type"], r.json()["montant_cents"], r.json()["statut"]) == ("facture", 9500, "corrigee")
    dossier = validation.registre.bons[corps["bon"]["id"]]
    assert dossier.bon.duree_sur_site_min == 95
    assert {validation.registre.decisions[i].type for i in dossier.decisions} == {"facture", "garantie", "fluides"}


def test_corriger_client_et_machine(api):
    corps = nouveau_bon(api, texte="Une heure sur place, c'est reparti.", technicien="E072")
    facture_ = par_type(corps["decisions"])["facture"]
    r = api.post(f"/api/decisions/{facture_['id']}",
                 json={"action": "corriger", "champs": {"client": "CLI-10644", "machine": "EQ-110282"}})
    assert r.status_code == 200
    bon = validation.registre.bons[corps["bon"]["id"]].bon
    assert (bon.client.ref, bon.client.confiance, bon.machine.id) == ("CLI-10644", 1.0, "EQ-110282")
    assert bon.contrat.id == donnees.contrat_actif(main.etat["con"], "CLI-10644", "EQ-110282", validation.registre
                                                    .bons[bon.id].jour).id


def test_corrections_invalides(api):
    facture_ = par_type(nouveau_bon(api)["decisions"])["facture"]
    url = f"/api/decisions/{facture_['id']}"
    assert api.post(url, json={"action": "corriger", "champs": {"client": "CLI-INCONNU"}}).status_code == 422
    assert api.post(url, json={"action": "corriger", "champs": {"machine": "EQ-100002"}}).status_code == 422  # autre client
    assert api.post(url, json={"action": "corriger", "champs": {}}).status_code == 422
    assert api.post(url, json={"action": "supprimer"}).status_code == 422
    assert api.post("/api/decisions/BON-9999-D1", json={"action": "approuver"}).status_code == 404


# --- Réponses du technicien (spec 02, tâche 2.1) ----------------------------------------------------

def test_reponse_a_la_question_client(api, monkeypatch):
    monkeypatch.setenv("MODEL_API_KEY", "cle-de-test")
    config.reglages.cache_clear()
    texte = "Bar de la Mairie, la vitrine, une heure, ça marche."
    faux = FauxClient(json.dumps({"client_mention": "Bar de la Mairie", "machine_mention": "la vitrine",
                                  "citations": [{"champ": "client_mention", "extrait": "Bar de la Mairie"},
                                                {"champ": "machine_mention", "extrait": "la vitrine"}]}))
    monkeypatch.setattr(llm, "_client", lambda: faux)
    llm.remettre_a_zero()   # une panne simulée par un autre test ne doit pas couper le modèle ici
    corps = nouveau_bon(api, texte=texte)
    [question] = corps["questions"]
    choix = question["choix"][0]["valeur"]
    r = api.post(f"/api/bons/{corps['bon']['id']}/reponses", json={"question_id": "client", "valeur": choix})
    assert r.status_code == 200
    apres = r.json()
    assert (apres["bon"]["client"]["ref"], apres["bon"]["client"]["confiance"]) == (choix, 1.0)
    assert "client" not in [q["id"] for q in apres["questions"]]
    assert {"champ": "client", "extrait": "choisi par le technicien"} in apres["bon"]["citations"]
    assert {d["type"] for d in apres["decisions"]} == {"facture", "garantie", "fluides"}   # décisions recalculées


def test_reponse_plaque(api):
    texte = "Bar de la Mairie, l'armoire réfrigérée en cave. Une heure vingt sur place, ça marche."
    corps = nouveau_bon(api, texte=texte, technicien="E104", planif_id="PLAN-2026-0081")
    assert [q["id"] for q in corps["questions"]] == ["plaque"]
    r = api.post(f"/api/bons/{corps['bon']['id']}/reponses", json={"question_id": "plaque", "valeur": "5,2 kg de R404A"})
    assert r.status_code == 200 and r.json()["questions"] == []
    lecture = validation.registre.bons[corps["bon"]["id"]].lecture
    assert (lecture.charge_kg, lecture.fluide) == (Decimal("5.2"), "R404A")


def test_reponses_invalides(api):
    corps = nouveau_bon(api, texte="Bar de la Mairie. Une heure.", technicien="E104", planif_id="PLAN-2026-0081")
    url = f"/api/bons/{corps['bon']['id']}/reponses"
    assert api.post(url, json={"question_id": "client", "valeur": "CLI-1"}).status_code == 404   # pas posée
    assert api.post("/api/bons/BON-9999/reponses", json={"question_id": "plaque", "valeur": "x"}).status_code == 404
