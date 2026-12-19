"""Spec 10 — tâche 2.2 : journal en ajout seul (qui, quand, avant, après) de chaque action (VAL-2.3)."""
import dataclasses
from datetime import datetime

import pytest

from backend.app import validation
from backend.tests.test_file import PIZZERIA, api, nouveau_bon, par_type, regles_et_fausses_decisions  # noqa: F401


def entrees(action=None):
    return [e for e in validation.registre.journal if action is None or e.action == action]


def test_creation_d_un_bon(api):
    corps = nouveau_bon(api)
    [e] = entrees("creer_bon")
    assert (e.qui, e.cible, e.avant) == ("E059", corps["bon"]["id"], None)
    assert e.apres["client"] == "CLI-10644" and e.apres["decisions"] == 3
    assert datetime.fromisoformat(e.quand)


def test_approuver_refuser_corriger(api):
    decisions = par_type(nouveau_bon(api)["decisions"])
    api.post(f"/api/decisions/{decisions['garantie']['id']}", json={"action": "approuver"})
    api.post(f"/api/decisions/{decisions['facture']['id']}", json={"action": "refuser", "motif": "doublon"})
    api.post(f"/api/decisions/{decisions['facture']['id']}",
             json={"action": "corriger", "champs": {"duree_sur_site_min": 95}})
    [approuver] = entrees("approuver")
    assert (approuver.qui, approuver.cible) == ("bureau", decisions["garantie"]["id"])
    assert (approuver.avant["statut"], approuver.apres["statut"]) == ("en_attente", "approuvee")
    [refuser] = entrees("refuser")
    assert refuser.apres["statut"] == "refusee" and refuser.detail == "doublon"
    [corriger] = entrees("corriger")
    assert corriger.detail == {"duree_sur_site_min": 95}
    assert (corriger.avant["bon"]["duree_sur_site_min"], corriger.apres["bon"]["duree_sur_site_min"]) == (80, 95)
    assert (corriger.avant["decision"]["montant_cents"], corriger.apres["decision"]["montant_cents"]) == (8000, 9500)


def test_reponse_du_technicien(api):
    corps = nouveau_bon(api, texte="Bar de la Mairie. Une heure.", technicien="E104", planif_id="PLAN-2026-0081")
    api.post(f"/api/bons/{corps['bon']['id']}/reponses", json={"question_id": "plaque", "valeur": "5,2 kg de R404A"})
    [e] = entrees("repondre")
    assert (e.qui, e.cible, e.detail) == ("E104", corps["bon"]["id"], {"plaque": "5,2 kg de R404A"})


def test_une_action_refusee_n_ecrit_rien(api):
    bloquee = par_type(nouveau_bon(api)["decisions"])["fluides"]
    avant = len(entrees())
    assert api.post(f"/api/decisions/{bloquee['id']}", json={"action": "approuver"}).status_code == 409
    assert len(entrees()) == avant


def test_ajout_seul(api):
    nouveau_bon(api)
    journal = validation.registre.journal
    assert isinstance(journal, tuple)                        # une copie en lecture : on ne peut ni retirer ni remplacer
    with pytest.raises(dataclasses.FrozenInstanceError):
        journal[0].qui = "quelqu'un d'autre"                 # une entrée ne se modifie pas
    assert not hasattr(validation.registre, "effacer_journal")
