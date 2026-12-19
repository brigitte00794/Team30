"""Spec 02 — tâche 2.1 : questions de relance (choix cliquables, plaque), 2 au plus, réponse du technicien."""
from decimal import Decimal

import pytest

from backend.app.comprendre import (MAX_QUESTIONS, Lecture, PieceLue, Question, construire_questions, lire_reponse,
                                    questions_a_poser)
from backend.app.retrouver import Candidat, Machine


def cand(ref, libelle, score):
    return Candidat(ref, libelle, score, score)


AMBIGUS = [cand("CLI-1", "Bar de la Mairie (Paris 10e)", 0.9), cand("CLI-2", "Bar de la Mairie Sud 71 (Massy)", 0.9),
           cand("CLI-3", "Bar de la Mairie Gare 56 (Paris 4e)", 0.9)]
SUR = [cand("CLI-10644", "Pizzeria Fratelli Paris-15e (Paris 15e)", 1.0), cand("CLI-2", "Autre (X)", 0.5)]


def machine(fluide="R404A", charge=None, type_="Armoire réfrigérée"):
    return Machine("EQ-249616", "411LY0450", "Vénissieux", type_, "Kalda", "KAL-AR1", "cave", fluide, charge, None, None, "")


def test_client_ambigu_une_question_a_choix_cliquables():
    [q] = construire_questions(AMBIGUS, [], [], None, Lecture())
    assert isinstance(q, Question) and q.id == "client" and q.texte == "C'est quel client ?"
    assert [c.valeur for c in q.choix] == ["CLI-1", "CLI-2", "CLI-3", "autre"]
    assert q.choix[0].libelle == "Bar de la Mairie (Paris 10e)" and q.choix[-1].libelle == "Autre"


def test_rien_a_demander_si_tout_est_sur():
    assert construire_questions(SUR, [cand("EQ-1", "Vitrine", 1.0)], [], machine(charge=Decimal("1.2")), Lecture()) == []


def test_aucun_candidat_pas_de_question_sans_choix():
    # Rien de proche : pas de choix à proposer, le bon partira « à valider » (spec 10).
    assert construire_questions([], [], [], None, Lecture()) == []


def test_machine_et_piece_ambigues():
    machines = [cand("EQ-171743", "Machine à glaçons Polarys — cuisine", 1.0),
                cand("EQ-171751", "Machine à glaçons Glacéo — toit (groupe)", 1.0)]
    pieces = [(PieceLue(mention="compresso"), [cand("COMP-KAL-100", "Compresseur hermétique Kalda 100", 0.7),
                                               cand("COMP-KAL-114", "Compresseur hermétique Kalda 114", 0.6)])]
    questions = construire_questions(SUR, machines, pieces, None, Lecture())
    assert [q.id for q in questions] == ["machine", "piece:0"]
    assert questions[1].texte == "Quelle pièce pour « compresso » ?"
    assert questions[1].choix[0].libelle == "COMP-KAL-100 — Compresseur hermétique Kalda 100"


def test_plaque_si_fluide_sans_charge_connue():
    [q] = construire_questions(SUR, [], [], machine(charge=None), Lecture())
    assert q.id == "plaque" and q.texte == "Tu peux me dire la charge et le fluide sur la plaque ?"
    assert [c.valeur for c in q.choix] == ["illisible"]      # sinon réponse libre, au micro
    # Pas de question : charge connue, machine sans fluide (lave-vaisselle), ou charge déjà lue en dictant.
    assert construire_questions(SUR, [], [], machine(charge=Decimal("0.74")), Lecture()) == []
    assert construire_questions(SUR, [], [], machine(fluide=None, charge=Decimal("0"), type_="Lave-vaisselle à capot"),
                                Lecture()) == []
    assert construire_questions(SUR, [], [], machine(), Lecture(charge_kg=Decimal("12.34"))) == []
    # Une charge à 0 sur une machine à fluide n'est pas une charge connue.
    assert [q.id for q in construire_questions(SUR, [], [], machine(charge=Decimal("0")), Lecture())] == ["plaque"]


def test_deux_questions_au_plus_dans_l_ordre():
    pieces = [(PieceLue(mention="joint"), [cand("JOINT-UNI-100", "Joint", 0.7), cand("JOINT-UNI-107", "Joint", 0.6)])]
    machines = [cand("EQ-1", "A", 0.9), cand("EQ-2", "B", 0.9)]
    toutes = construire_questions(AMBIGUS, machines, pieces, machine(), Lecture())
    assert [q.id for q in toutes] == ["client", "machine", "piece:0", "plaque"]
    assert MAX_QUESTIONS == 2
    assert [q.id for q in questions_a_poser(toutes)] == ["client", "machine"]


# --- Réponse du technicien --------------------------------------------------------------------------

def test_reponse_a_un_choix():
    [q] = construire_questions(AMBIGUS, [], [], None, Lecture())
    r = lire_reponse(q, "CLI-2")
    assert (r.champ, r.ref, r.confiance) == ("client", "CLI-2", 1.0)
    assert (r.citation.champ, r.citation.extrait) == ("client", "choisi par le technicien")
    assert lire_reponse(q, "autre").ref is None                # « autre » : un humain tranchera
    with pytest.raises(ValueError):
        lire_reponse(q, "CLI-999")                              # pas un des choix proposés


@pytest.mark.parametrize("valeur, charge, fluide", [
    ("12,34 kg de R404A", Decimal("12.34"), "R404A"), ("13 kg", Decimal("13"), None),
    ("r452a, 0.9 kilo", Decimal("0.9"), "R452A"), ("illisible", None, None),
])
def test_reponse_plaque(valeur, charge, fluide):
    [q] = construire_questions(SUR, [], [], machine(), Lecture())
    r = lire_reponse(q, valeur)
    assert (r.champ, r.charge_kg, r.fluide, r.confiance) == ("plaque", charge, fluide, 1.0)
    assert r.citation.extrait == valeur
