"""Spec 10 — tâche 3.1 : export CSV des factures approuvées ou automatiques (Sage / EBP), rien d'écrit dans data/."""
import hashlib
from pathlib import Path

import pytest

from backend.app import validation
from backend.app.validation import euros_ebp, euros_sage, tva_cents
from backend.tests.test_file import PIZZERIA, api, nouveau_bon, par_type, regles_et_fausses_decisions  # noqa: F401

DATA = Path(__file__).resolve().parents[2] / "data"
LYON = "Bar de la Mairie, l'armoire réfrigérée en cave. Une heure vingt sur place, ça marche."


@pytest.mark.parametrize("cents, sage, ebp", [(114000, "1140.00", "1 140,00"), (8000, "80.00", "80,00"),
                                              (979, "9.79", "9,79"), (1030498, "10304.98", "10 304,98")])
def test_formats_des_montants(cents, sage, ebp):
    assert (euros_sage(cents), euros_ebp(cents)) == (sage, ebp)


@pytest.mark.parametrize("ht, tva", [(8000, 1600), (1999, 400), (1, 0), (3, 1)])
def test_tva_20_pour_cent_arrondie_au_centime(ht, tva):
    assert tva_cents(ht) == tva


def preparer(api):
    """Une facture auto à Paris, une à Lyon, une refusée (exclue) ; renvoie les deux bons gardés."""
    paris = nouveau_bon(api)
    lyon = nouveau_bon(api, texte=LYON, technicien="E104", planif_id="PLAN-2026-0081")
    refuse = nouveau_bon(api)
    api.post(f"/api/decisions/{par_type(refuse['decisions'])['facture']['id']}",
             json={"action": "refuser", "motif": "doublon"})
    return paris["bon"], lyon["bon"]


def test_export_sage_gennevilliers(api):
    paris, _ = preparer(api)
    r = api.get("/api/export/factures.csv", params={"agence": "Gennevilliers"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
    assert "attachment" in r.headers["content-disposition"]
    lignes = r.content.decode("utf-8").splitlines()
    assert lignes[0] == "numero,date_facture,client_ref,client_libelle,nature,intervention_id,contrat_id,montant_ht,tva,montant_ttc"
    assert lignes[1:] == [f"PROV-FA-0001,2026-12-01,CLI-10644,Pizzeria Fratelli Paris-15e,intervention,{paris['id']},"
                          f"{paris['contrat']['id']},80.00,16.00,96.00"]


def test_export_ebp_venissieux(api):
    _, lyon = preparer(api)
    r = api.get("/api/export/factures.csv", params={"agence": "Vénissieux"})
    assert r.content.startswith(b"\xef\xbb\xbf")                     # BOM, comme les exports EBP
    lignes = r.content.decode("utf-8-sig").splitlines()
    assert lignes[0] == "N° pièce;Date;Code client;Client;Nature;Réf. bon;Total HT;TVA;Total TTC"
    assert lignes[1:] == [f"PROV-LY-F-0001;01/12/2026;411LY0450;BAR DE LA MAIRIE BIS 63;INTERVENTION;{lyon['id']};"
                          "80,00;16,00;96,00"]


def test_export_tout_sans_agence_et_agence_inconnue(api):
    preparer(api)
    lignes = api.get("/api/export/factures.csv").content.decode("utf-8").splitlines()
    assert lignes[0].startswith("agence,numero,") and len(lignes) == 3
    assert api.get("/api/export/factures.csv", params={"agence": "Marseille"}).status_code == 422


def empreintes() -> dict[str, str]:
    return {str(f.relative_to(DATA)): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in sorted(DATA.rglob("*")) if f.is_file()}


def test_p3_aucun_fichier_de_data_ne_change(api):
    avant = empreintes()
    _, lyon = preparer(api)
    corps = nouveau_bon(api, texte=LYON, technicien="E104", planif_id="PLAN-2026-0081")
    api.post(f"/api/bons/{corps['bon']['id']}/reponses", json={"question_id": "plaque", "valeur": "5,2 kg de R404A"})
    decisions = par_type(corps["decisions"])
    api.post(f"/api/decisions/{decisions['garantie']['id']}", json={"action": "approuver"})
    api.post(f"/api/decisions/{decisions['facture']['id']}", json={"action": "corriger",
                                                                   "champs": {"duree_sur_site_min": 30}})
    for agence in ("Gennevilliers", "Vénissieux", ""):
        api.get("/api/export/factures.csv", params={"agence": agence} if agence else None)
    api.get("/api/file")
    assert empreintes() == avant
