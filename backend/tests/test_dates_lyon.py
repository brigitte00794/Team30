"""Les dates du parc de Lyon sont en JJ/MM/AAAA ou JJ/MM/AA : sans elles, aucune garantie ne sort à Vénissieux."""
from datetime import date

from backend.app import donnees, retrouver


def test_les_dates_de_lyon_sont_lues():
    index = retrouver.construire_index(donnees.charger())
    assert index.machine("EQ-291274").date_mise_en_service == date(2025, 9, 5)
    lyon = [m.date_mise_en_service for liste in index.machines.values() for m in liste if m.agence == "Vénissieux"]
    lues = [d for d in lyon if d]
    assert len(lues) / len(lyon) > 0.9                       # 97 % du parc de Lyon a une date
    assert min(d.year for d in lues) > 1990 and max(lues) <= date(2026, 12, 31)
