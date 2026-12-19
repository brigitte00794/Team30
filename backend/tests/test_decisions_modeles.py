"""Tests unitaires des modèles partagés (CONTRAT-API + Resolution)."""
from datetime import date
from decimal import Decimal
from fractions import Fraction

import pytest
from pydantic import ValidationError

from backend.app.modeles import (
    Bon,
    Clause,
    Decision,
    Ligne,
    MachineResolue,
    PieceResolue,
    Preuve,
    Question,
    Resolution,
)


def test_contrat_api_formes_et_fraction_json():
    clause = Clause(
        document="grille_tarifaire_2026.md",
        texte="Labor billed per half-hour started, one-hour minimum.",
    )
    ligne = Ligne(
        libelle="Main-d'œuvre (1,5 h)",
        quantite=Fraction(3, 2),
        pu_cents=8600,
        total_cents=12900,
        offert=False,
        clause=clause,
    )
    assert isinstance(ligne.quantite, Fraction)
    assert not isinstance(ligne.pu_cents, float)

    dec = Decision(
        id="DEC-1",
        bon_id="BON-1",
        type="facture",
        issue="valide",
        titre="Facturer 129,00 € HT",
        montant_cents=12900,
        lignes=[ligne],
        motif="Dépannage hors contrat à Vénissieux.",
        clauses=[clause],
        preuves=[Preuve(source="clients_lyon_ebp.csv", cle="411LY0001", valeur="Bouchon")],
    )
    charge_json = dec.model_dump(mode="json")
    assert charge_json["lignes"][0]["quantite"] == 1.5
    assert charge_json["montant_cents"] == 12900

    relu = Decision.model_validate(charge_json)
    assert relu.lignes[0].quantite == Fraction(3, 2)


def test_refuse_float_dans_montants_centimes():
    clause = Clause(document="grille_tarifaire_2026.md", texte="Travel (flat fee)")
    with pytest.raises(ValidationError):
        Ligne(
            libelle="Déplacement",
            quantite=1,
            pu_cents=69.0,  # type: ignore[arg-type]
            total_cents=6900,
            offert=False,
            clause=clause,
        )
    with pytest.raises(ValidationError):
        PieceResolue(ref="POMPE-GLA-101", prix_achat_cents=100.5, prix_vente_cents=20000)  # type: ignore[arg-type]


def test_resolution_complet_et_conversions_lyon():
    bon = Bon(
        id="BON-LY-1",
        technicien="E091",
        agence="Vénissieux",
        date=date(2026, 12, 1),  # type: ignore[arg-type]
        texte="J'ai changé la pompe sur la vitrine Glacéo, 1 h 20 sur place.",
        duree_sur_site_min=80,
        resultat="resolu",
    )
    assert bon.date == "2026-12-01"

    res = Resolution(
        agence="Vénissieux",
        type_intervention="depannage",
        date=date(2026, 12, 1),
        client={"ref": "411LY0042", "nom": "Le Comptoir", "confiance": 0.95},
        machine=MachineResolue(
            id="EQ-241156",
            marque="Glacéo",
            date_mise_en_service="2025-02-10",  # type: ignore[arg-type]
            numero_serie="SN-12345",
            fluide="R404A",
            charge_kg="12,34",  # type: ignore[arg-type]
            dernier_controle="",  # type: ignore[arg-type]
            confiance=0.92,
        ),
        pieces=[
            PieceResolue(
                ref="POMPE-GLA-101",
                famille="POMPE",
                marque="Glacéo",
                prix_achat_cents=11200,
                prix_vente_cents=21430,
                quantite=1,
                confiance=0.9,
            )
        ],
        contrat={"id": None, "formule": None, "confiance": 1.0},
    )
    assert res.machine.charge_kg == Decimal("12.34")
    assert res.machine.dernier_controle is None
    assert res.pieces[0].prix_vente_cents == 21430

    q = Question(id="Q-1", texte="Quel client ?", choix=[{"valeur": "411LY0042", "libelle": "Le Comptoir"}])
    assert q.choix[0].valeur == "411LY0042"
