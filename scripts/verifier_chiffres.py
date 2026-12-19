"""Recalcule depuis les fichiers bruts de Brévane les garanties encore réclamables citées dans le README.

Usage, depuis la racine du dépôt :
    python scripts/verifier_chiffres.py

Rien n'est codé en dur : chaque chiffre vient du même code que l'API en ligne
(backend/app/mesure.py), appliqué aux exports de data/ au 1er décembre 2026.
"""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app import donnees, mesure  # noqa: E402
from backend.app.retrouver import construire_index  # noqa: E402

JOUR = date(2026, 12, 1)


def euros(cents: int) -> str:
    return f"{cents / 100:,.2f} €".replace(",", " ")


def main() -> None:
    con = donnees.charger()
    index = construire_index(con)

    garanties, lignes = mesure.garanties_reclamables(con, index, JOUR)
    print(f"Garanties encore réclamables au {JOUR} : {garanties['nb_lignes']} pièces, "
          f"{euros(garanties['montant_cents'])} HT")
    for d in lignes[:3]:
        print(f"  - {d['id']} ({d['agence']}) {d['ref_piece']} : {euros(d['montant_cents'])}, "
              f"à déposer avant le {d['date_limite']}")
    # mesure.fuite() n'est pas affichée ici : elle compte encore comme manquantes les factures lyonnaises
    # sans numéro d'intervention, et son total est trop haut (voir « Limits we know » dans le README).


if __name__ == "__main__":
    main()
