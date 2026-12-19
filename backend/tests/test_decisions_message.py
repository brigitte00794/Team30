"""Tests TDD de la spec 09 — Décision 7 : message au client (brouillon, jamais envoyé)."""
from datetime import date
import socket

import httpx

from backend.app.decisions.message import GABARITS, decider_message
from backend.app.modeles import (
    Bon,
    ClientResolu,
    MachineResolue,
    Resolution,
)


def _cas_message(*, resultat="resolu", machine_libelle="vitrine réfrigérée"):
    bon = Bon(
        id="BON-MSG-01",
        technicien="E012",
        agence="Gennevilliers",
        date="2026-12-01",
        texte="Intervention terminée.",
        duree_sur_site_min=45,
        resultat=resultat,
    )
    res = Resolution(
        agence="Gennevilliers",
        type_intervention="depannage",
        date=date(2026, 12, 1),
        client=ClientResolu(ref="CLI-00100", nom="Café de la Gare", confiance=0.95),
        machine=MachineResolue(
            id="EQ-000111",
            libelle=machine_libelle,
            marque="Polarys",
            confiance=0.95,
        ),
    )
    return bon, res


def test_msg_1_1_a_1_4_gabarits_par_issue_mention_non_envoye_et_a_valider():
    jour = date(2026, 12, 1)
    assert {"resolu", "piece_a_commander", "devis_a_faire"}.issubset(GABARITS.keys())

    # 1. Réparé (resolu)
    bon_r, res_r = _cas_message(resultat="resolu")
    dec_r = decider_message(bon_r, res_r, jour)
    assert dec_r is not None
    assert dec_r.type == "message_client"
    assert dec_r.issue == "a_valider"
    assert dec_r.statut == "en_attente"
    assert dec_r.montant_cents is None
    assert dec_r.brouillon is not None
    assert "vitrine réfrigérée" in dec_r.brouillon
    assert "réparé(e)" in dec_r.brouillon
    assert "non envoyé (données fictives)" in dec_r.brouillon

    # 2. Pièce à commander
    bon_p, res_p = _cas_message(resultat="piece_a_commander")
    dec_p = decider_message(bon_p, res_p, jour)
    assert dec_p is not None and dec_p.brouillon is not None
    assert "pièce est commandée" in dec_p.brouillon.lower()
    assert "non envoyé (données fictives)" in dec_p.brouillon
    assert dec_p.issue == "a_valider"

    # 3. Devis à faire
    bon_d, res_d = _cas_message(resultat="devis_a_faire")
    dec_d = decider_message(bon_d, res_d, jour)
    assert dec_d is not None and dec_d.brouillon is not None
    assert "préparons un devis" in dec_d.brouillon.lower()
    assert "non envoyé (données fictives)" in dec_d.brouillon
    assert dec_d.issue == "a_valider"


def test_p1_aucun_appel_reseau_sortant(monkeypatch):
    """P1 : patche httpx et socket pour prouver qu'aucun envoi réseau n'est déclenché."""
    appels_reseau: list[str] = []

    def interdire_httpx(*args, **kwargs):
        appels_reseau.append(f"httpx:{args}:{kwargs}")
        raise AssertionError("Appel réseau httpx interdit dans decider_message !")

    def interdire_socket(*args, **kwargs):
        appels_reseau.append(f"socket:{args}:{kwargs}")
        raise AssertionError("Connexion socket sortante interdite dans decider_message !")

    monkeypatch.setattr(httpx, "request", interdire_httpx)
    monkeypatch.setattr(httpx, "post", interdire_httpx)
    monkeypatch.setattr(httpx, "get", interdire_httpx)
    monkeypatch.setattr(httpx.Client, "send", interdire_httpx)
    monkeypatch.setattr(socket, "create_connection", interdire_socket)

    jour = date(2026, 12, 1)
    for resultat in ("resolu", "piece_a_commander", "devis_a_faire", "non_resolu"):
        bon, res = _cas_message(resultat=resultat)
        dec = decider_message(bon, res, jour)
        assert dec is not None
        assert "non envoyé (données fictives)" in (dec.brouillon or "")

    assert appels_reseau == []
