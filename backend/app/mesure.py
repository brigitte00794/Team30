"""Spec 11 — Mesure : où Brévane perd de l'argent, avec un chiffre, et quoi faire lundi.

Chaque euro est calculé par les règles de la spec 04 (decider_facture) sur l'historique réel,
intervention par intervention : jamais une moyenne, jamais un chiffre écrit en dur. Tout est en
centimes entiers. Les données sont lues dans data/ (lecture seule) par la base de donnees.py.
"""
import random
import threading
from dataclasses import dataclass
from datetime import date, timedelta

from . import donnees, validation
from .comprendre import comprendre
from .decisions.facture import decider_facture
from .decisions.garantie import DELAI_RECLAMATION_JOURS, decider_garantie
from .modeles import (Bon, Clause, ClientResolu, ContratBon, ContratResolu, Decision, MachineResolue, PieceBon,
                      PieceResolue, Resolution)
from .retrouver import Candidat, rechercher, vers_resolution

# Règle de coupure comptable : passé six semaines, un bon non facturé ne le sera jamais.
DELAI_FACTURATION_JOURS = 42
CLAUSE_SIX_SEMAINES = Clause(
    document="conditions_contrats_2026.md",
    texte="Accounting cut-off rule: a report that has not been invoiced six weeks after the service call "
          "is never invoiced.",
)
RESULTATS = {"resolu", "piece_a_commander", "non_resolu", "devis_a_faire"}


# --- L'historique : une ligne par intervention terminée, avec son contrat et sa facture ------------

@dataclass(frozen=True)
class Passage:
    id: str
    agence: str
    date: date
    client_ref: str | None
    client_nom: str | None
    equipement_id: str | None
    type: str
    resultat: str | None
    duree_min: int | None
    technicien: str | None
    contrat_id: str | None
    formule: str | None
    facture: str | None             # numéro de la facture liée, None si aucune
    facture_cents: int | None


# Le contrat suit la règle de donnees.contrat_actif : une machine connue du parc n'est couverte que par
# son propre contrat ; sinon (bons lyonnais en texte libre), c'est le contrat du client à cette date.
SQL_PASSAGES = """
WITH i AS (SELECT DISTINCT ON (id) * FROM interventions ORDER BY id),   -- 326 identifiants en double à Paris
     -- Préparé à part pour que DuckDB fasse des jointures par égalité (rapides), pas des boucles.
     ct AS (SELECT contrat_id, formule, client_ref, CAST(date_debut AS DATE) AS debut,
                   coalesce(CAST(nullif(date_fin, '') AS DATE), DATE '9999-12-31') AS fin FROM contrats),
     pc AS (SELECT equipement_id, nullif(trim(contrat_id), '') AS contrat_id FROM parc)
SELECT i.id, i.agence, i.date, i.client_ref, cl.nom, i.equipement_id, i.type, i.resultat,
       i.duree_sur_site_min, i.technicien,
       CASE WHEN p.equipement_id IS NOT NULL THEN cm.contrat_id ELSE cc.contrat_id END,   -- machine du parc :
       CASE WHEN p.equipement_id IS NOT NULL THEN cm.formule ELSE cc.formule END,         -- son contrat seul
       f.numero, f.montant_ht_cents
FROM i
LEFT JOIN clients cl ON cl.ref = i.client_ref
LEFT JOIN pc p ON p.equipement_id = i.equipement_id
LEFT JOIN ct cm ON cm.contrat_id = p.contrat_id AND cm.debut <= i.date AND cm.fin >= i.date
LEFT JOIN ct cc ON cc.client_ref = i.client_ref AND cc.debut <= i.date AND cc.fin >= i.date
LEFT JOIN factures f ON f.intervention_id = i.id
WHERE i.statut = 'terminee'
QUALIFY row_number() OVER (PARTITION BY i.id ORDER BY cc.contrat_id NULLS LAST) = 1
ORDER BY i.id
"""


def passages(con) -> list[Passage]:
    """Toutes les interventions terminées, Paris et Lyon."""
    return [Passage(*ligne) for ligne in con.execute(SQL_PASSAGES).fetchall()]


def pieces_posees(con) -> dict[str, list[tuple[str, int]]]:
    """Pièces posées par intervention (pieces_utilisees.csv) : {intervention_id: [(ref, quantité)]}."""
    par_intervention: dict[str, list[tuple[str, int]]] = {}
    for intervention, ref, quantite in con.execute(
        """SELECT intervention_id, ref_piece, sum(coalesce(TRY_CAST(quantite AS INTEGER), 1))
           FROM pieces_utilisees GROUP BY ALL ORDER BY ALL"""
    ).fetchall():
        par_intervention.setdefault(intervention, []).append((ref, int(quantite)))
    return par_intervention


def bon_historique(p: Passage, pieces: list[tuple[str, int]], index) -> tuple[Bon, Resolution]:
    """Le bon et la résolution d'une intervention passée, pour la valoriser avec la spec 04.

    Client, machine et contrat sont des faits de l'historique : confiance 1,0.
    """
    catalogue = index.catalogue
    bon = Bon(id=p.id, technicien=p.technicien or "—", agence=p.agence, date=p.date, texte="",
              duree_sur_site_min=p.duree_min, resultat=p.resultat if p.resultat in RESULTATS else None,
              pieces=[PieceBon(ref=ref, libelle=catalogue[ref].libelle if ref in catalogue else ref, quantite=q,
                               confiance=1.0) for ref, q in pieces],
              contrat=ContratBon(id=p.contrat_id, formule=p.formule))
    pieces_res = []
    for ref, q in pieces:
        c = catalogue.get(ref)
        pieces_res.append(PieceResolue(ref=ref, libelle=c.libelle if c else ref, famille=c.famille if c else None,
                                       marque=c.marque if c else None, prix_achat_cents=c.prix_achat_cents if c else 0,
                                       prix_vente_cents=c.prix_vente_cents if c else 0, quantite=q, confiance=1.0))
    res = Resolution(agence=p.agence, type_intervention=p.type, date=p.date,
                     client=ClientResolu(ref=p.client_ref, nom=p.client_nom, confiance=1.0),
                     machine=_machine(p.equipement_id, index), pieces=pieces_res,
                     contrat=ContratResolu(id=p.contrat_id, formule=p.formule, confiance=1.0))
    return bon, res


def _machine(equipement_id: str | None, index) -> MachineResolue:
    """La fiche du parc de la machine (marque, mise en service, n° de série), utile à la garantie (spec 05)."""
    m = index.machine(equipement_id) if equipement_id else None
    if m is None:                     # bons lyonnais : machine décrite en texte libre, hors parc
        return MachineResolue(id=equipement_id, confiance=1.0)
    return MachineResolue(id=m.equipement_id, type=m.type, marque=m.marque, modele=m.modele,
                          localisation=m.localisation, date_mise_en_service=m.date_mise_en_service,
                          numero_serie=m.numero_serie, fluide=m.fluide, charge_kg=m.charge_kg,
                          dernier_controle=m.dernier_controle, confiance=1.0)


def valoriser(p: Passage, pieces: dict, index) -> Decision | None:
    """Ce que la spec 04 aurait facturé pour cette intervention.

    None si l'historique ne permet pas de la chiffrer : 408 interventions parisiennes ont une durée sur
    site négative (fin saisie avant le début). On ne devine pas une durée : elles sont comptées à part.
    """
    if p.duree_min is not None and p.duree_min < 0:
        return None
    bon, res = bon_historique(p, pieces.get(p.id, []), index)
    return decider_facture(bon, res, p.date)


def _ligne(p: Passage, decision: Decision) -> dict:
    """Une ligne de détail cliquable : l'intervention, son client, et la facture calculée."""
    return {"id": p.id, "agence": p.agence, "date": p.date.isoformat(), "type": p.type,
            "client_ref": p.client_ref, "client_nom": p.client_nom, "formule": p.formule,
            "contrat_id": p.contrat_id, "facture": p.facture, "montant_cents": decision.montant_cents or 0,
            "lignes": [{"libelle": l.libelle, "total_cents": l.total_cents, "offert": l.offert}
                       for l in decision.lignes]}


def _trier(details: list[dict]) -> list[dict]:
    """Les plus gros montants d'abord (ce qui rapporte le plus à rattraper ou à expliquer)."""
    return sorted(details, key=lambda d: (-d["montant_cents"], d["date"], d["id"]))


def _taux(partie: int, total: int) -> float:
    """Une proportion (pas un montant) : 4 décimales suffisent à l'affichage."""
    return round(partie / total, 4) if total else 0.0


# --- 1.1 La fuite et les factures à tort -------------------------------------------------------------

def fuite(con, index, jour: date) -> tuple[dict, list[dict]]:
    """Interventions terminées sans facture, plus de six semaines avant `jour` (MES-1.1, MES-1.2).

    Par agence × type × formule : n terminées, sans facture, à facturer (la spec 04 donne plus de 0 €,
    c.-à-d. ce que le contrat ne couvre pas) et le montant HT perdu.
    """
    seuil = jour - timedelta(days=DELAI_FACTURATION_JOURS)
    pieces = pieces_posees(con)
    groupes: dict[tuple, dict] = {}
    details = []
    for p in passages(con):
        if p.date >= seuil:
            continue
        cle = (p.agence, p.type, p.formule or "hors contrat")
        g = groupes.setdefault(cle, {"agence": cle[0], "type": cle[1], "formule": cle[2],
                                     "n": 0, "sans_facture": 0, "a_facturer": 0, "montant_cents": 0,
                                     "non_valorisables": 0})
        g["n"] += 1
        if p.facture:
            continue
        g["sans_facture"] += 1
        decision = valoriser(p, pieces, index)
        if decision is None:                  # durée incohérente : comptée, pas chiffrée
            g["non_valorisables"] += 1
        elif decision.montant_cents:          # 0 € : tout était couvert par le contrat, rien de perdu
            g["a_facturer"] += 1
            g["montant_cents"] += decision.montant_cents
            details.append(_ligne(p, decision))

    par_groupe = sorted(groupes.values(), key=lambda g: (g["agence"], -g["montant_cents"], g["type"], g["formule"]))
    par_agence = {}
    for agence in sorted({g["agence"] for g in par_groupe}):
        du_site = [g for g in par_groupe if g["agence"] == agence]
        n, a_facturer = sum(g["n"] for g in du_site), sum(g["a_facturer"] for g in du_site)
        par_agence[agence] = {"n": n, "sans_facture": sum(g["sans_facture"] for g in du_site),
                              "a_facturer": a_facturer, "taux_a_facturer": _taux(a_facturer, n),
                              "non_valorisables": sum(g["non_valorisables"] for g in du_site),
                              "montant_cents": sum(g["montant_cents"] for g in du_site)}
    details = _trier(details)
    total = sum(g["montant_cents"] for g in par_groupe)
    return {
        "valeur": total, "unite": "centimes HT", "montant_cents": total, "nb_lignes": len(details),
        "seuil": seuil.isoformat(), "clause": CLAUSE_SIX_SEMAINES.model_dump(),
        "periode": f"jusqu'au {(seuil - timedelta(days=1)).isoformat()}",
        "methode": "Interventions terminées sans facture liée depuis plus de six semaines, chacune valorisée par "
                   "les règles de facturation (spec 04) avec son contrat du jour : ce que le contrat couvre vaut 0 €. "
                   "Les interventions à durée négative dans l'export ne sont pas chiffrées (non_valorisables).",
        "sources": "interventions_idf.csv, interventions_lyon.csv, factures_idf_sage.csv, factures_lyon_ebp.csv, "
                   "contrats_maintenance.csv, parc_equipements.csv, pieces_utilisees.csv, catalogue_pieces.csv",
        "par_agence": par_agence, "par_groupe": par_groupe,
    }, details


def factures_a_tort(con, index, jour: date) -> tuple[dict, list[dict]]:
    """Clients sous contrat facturés alors que la spec 04 ne facture rien : tout était couvert (MES-1.3)."""
    pieces = pieces_posees(con)
    details = []
    for p in passages(con):
        if not (p.formule and p.facture and p.facture_cents and p.date <= jour):
            continue
        decision = valoriser(p, pieces, index)
        if decision is not None and decision.montant_cents == 0:
            ligne = _ligne(p, decision)
            ligne["montant_facture_cents"] = p.facture_cents
            details.append(ligne)
    details.sort(key=lambda d: (-d["montant_facture_cents"], d["date"], d["id"]))
    total = sum(d["montant_facture_cents"] for d in details)
    par_formule = {}
    for d in details:
        f = par_formule.setdefault(d["formule"], {"n": 0, "montant_cents": 0})
        f["n"] += 1
        f["montant_cents"] += d["montant_facture_cents"]
    return {
        "valeur": total, "unite": "centimes HT", "montant_cents": total, "nb_lignes": len(details),
        "periode": f"jusqu'au {jour.isoformat()}",
        "methode": "Interventions facturées à un client sous contrat alors que les règles de facturation (spec 04) "
                   "donnent 0 € : déplacement, main-d'œuvre et pièces étaient couverts par la formule.",
        "sources": "factures_idf_sage.csv, factures_lyon_ebp.csv, contrats_maintenance.csv, parc_equipements.csv",
        "par_formule": par_formule,
    }, details


# --- 2.1 Ce qu'on peut encore rattraper lundi ---------------------------------------------------

def a_facturer_lundi(con, index, jour: date) -> tuple[dict, list[dict]]:
    """Interventions terminées non facturées de moins de six semaines : encore facturables (MES-2.1).

    Chaque ligne porte la facture calculée par la spec 04 et sa date limite (six semaines après le passage).
    """
    seuil = jour - timedelta(days=DELAI_FACTURATION_JOURS)
    pieces = pieces_posees(con)
    details = []
    for p in passages(con):
        if p.facture or not seuil <= p.date <= jour:
            continue
        decision = valoriser(p, pieces, index)
        if decision is not None and decision.montant_cents:
            ligne = _ligne(p, decision)
            ligne["date_limite"] = (p.date + timedelta(days=DELAI_FACTURATION_JOURS)).isoformat()
            details.append(ligne)
    details = _trier(details)
    total = sum(d["montant_cents"] for d in details)
    par_agence = {}
    for d in details:
        a = par_agence.setdefault(d["agence"], {"n": 0, "montant_cents": 0})
        a["n"] += 1
        a["montant_cents"] += d["montant_cents"]
    return {
        "valeur": total, "unite": "centimes HT", "montant_cents": total, "nb_lignes": len(details),
        "seuil": seuil.isoformat(), "clause": CLAUSE_SIX_SEMAINES.model_dump(),
        "periode": f"du {seuil.isoformat()} au {jour.isoformat()}",
        "methode": "Interventions terminées sans facture depuis moins de six semaines, chiffrées par les règles de "
                   "facturation (spec 04) ; les plus gros montants d'abord, chacune avec sa date limite.",
        "sources": "interventions_idf.csv, interventions_lyon.csv, factures_idf_sage.csv, factures_lyon_ebp.csv",
        "par_agence": par_agence,
    }, details


def garanties_reclamables(con, index, jour: date) -> tuple[dict, list[dict]]:
    """Pièces posées depuis moins de 60 jours, réclamables au fabricant selon la spec 05 (MES-2.2).

    Une pièce déjà réclamée (garanties_constructeur.csv) n'est jamais proposée une deuxième fois.
    """
    debut = jour - timedelta(days=DELAI_RECLAMATION_JOURS)
    deja = set(con.execute("SELECT intervention_id, ref_piece FROM garanties_constructeur").fetchall())
    pieces = pieces_posees(con)
    details = []
    for p in passages(con):
        if not (debut <= p.date <= jour and p.id in pieces):
            continue
        bon, res = bon_historique(p, pieces[p.id], index)
        for decision in decider_garantie(bon, res, jour, deja):
            ref = next(pr.cle for pr in decision.preuves if pr.source == "catalogue_pieces.csv")
            date_limite = next(pr.valeur for pr in decision.preuves if pr.cle == "date_limite")
            details.append({"id": p.id, "agence": p.agence, "date": p.date.isoformat(), "client_ref": p.client_ref,
                            "client_nom": p.client_nom, "machine": p.equipement_id, "marque": res.machine.marque,
                            "ref_piece": ref, "montant_cents": decision.montant_cents, "date_limite": date_limite,
                            "issue": decision.issue, "motif": decision.motif})
    details = _trier(details)
    total = sum(d["montant_cents"] for d in details)
    par_marque = {}
    for d in details:
        m = par_marque.setdefault(d["marque"], {"n": 0, "montant_cents": 0})
        m["n"] += 1
        m["montant_cents"] += d["montant_cents"]
    nb, acceptees, avoirs = con.execute(
        """SELECT count(*), count(*) FILTER (WHERE statut = 'acceptée'), coalesce(sum(avoir_cents), 0)
           FROM garanties_constructeur"""
    ).fetchone()
    return {
        "valeur": total, "unite": "centimes HT", "montant_cents": total, "nb_lignes": len(details),
        "periode": f"pièces posées du {debut.isoformat()} au {jour.isoformat()}",
        "methode": "Pièces posées depuis moins de 60 jours sur une machine encore sous garantie fabricant, "
                   "éligibles selon les règles de garantie (spec 05) et jamais réclamées ; montant réclamable = "
                   "prix d'achat de la pièce + forfait main-d'œuvre.",
        "sources": "pieces_utilisees.csv, parc_equipements.csv, catalogue_pieces.csv, garanties_constructeur.csv",
        "par_marque": par_marque,
        "deposees": {"total": nb, "acceptees": acceptees, "avoirs_cents": avoirs},
    }, details


# --- 3.1 Le lot de contrôle : Dicte refait-il les factures que Brévane a faites ? -------------------

TOLERANCE_CENTS = 100            # « exact » = à 1 € près (MES-3.2)
SQL_BONS_LYON = """SELECT "N° bon", "Client", "Matériel", "Panne signalée", "Observations", "Durée", "Tech"
                   FROM interventions_lyon"""


def texte_du_bon(client, materiel, panne, observations, duree) -> str:
    """Le texte d'un bon papier lyonnais, comme le technicien l'aurait dicté : le client (en-tête du bon),
    la machine, la panne signalée, ce qu'il a fait et la durée."""
    if duree and duree.strip().isdigit():     # Lyon note parfois des minutes nues (« 101 ») : c'est « 101 min »
        duree = f"{duree.strip()} min"
    morceaux = [client, materiel, panne, observations, f"Durée {duree}" if duree else None]
    return ". ".join(m.strip().rstrip(".") for m in morceaux if m and m.strip()) + "."


def _bons_lyonnais(con) -> dict[str, tuple]:
    return {ligne[0]: ligne[1:] for ligne in con.execute(SQL_BONS_LYON).fetchall()}


def _technicien(con, initiales: str | None, jour: date):
    """Le technicien du bon (initiales + Vénissieux, départagé par le planning) ; à défaut, l'agence seule."""
    tech = donnees.technicien(con, initiales, "Vénissieux", jour) if initiales else None
    return tech or donnees.Technicien(matricule="?", nom="?", initiales=initiales or "?", agence="Vénissieux",
                                      poste="")


def rejouer(con, index, p: Passage, brut: tuple) -> dict:
    """Rejoue un bon historique dans le flux complet : comprendre (02) → retrouver (03) → facturer (04).

    Comme dans l'application, le technicien part de sa visite planifiée : client, machine et type de
    visite (dépannage, retour, contrôle) sont connus ; le texte, lui, est lu et chiffré par Dicte.
    """
    client, materiel, panne, observations, duree, initiales = brut
    texte = texte_du_bon(client, materiel, panne, observations, duree)
    tech = _technicien(con, initiales, p.date)
    lecture = comprendre(texte)
    client_visite = Candidat(p.client_ref, p.client_nom or p.client_ref, 1.0, 1.0)
    machine_visite = Candidat(p.equipement_id, p.equipement_id, 1.0, 1.0) if p.equipement_id else None
    recherche = rechercher(con, index, lecture, texte, tech, p.date,
                           client_impose=client_visite, machine_imposee=machine_visite)
    bon = validation.assembler_bon(p.id, tech, p.date, texte, lecture, recherche, index)
    res = vers_resolution(recherche, index, tech, p.date).model_copy(update={"type_intervention": p.type})
    decision = decider_facture(bon, res, p.date)
    return {"texte": texte, "source": lecture.source, "decision": decision,
            "pieces_trouvees": sorted(pr.ref for pr in res.pieces if pr.ref and not pr.manquante)}


def _mediane(valeurs: list[int]) -> int:
    """Médiane en entiers (centimes) : pas de float."""
    if not valeurs:
        return 0
    v, m = sorted(valeurs), len(valeurs) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) // 2


def lot_de_controle(con, index, n: int = 50, graine: int = 42) -> dict:
    """Tire n bons lyonnais hors contrat facturés (graine fixe), les rejoue et compare au montant facturé
    (MES-3.1 à MES-3.3). Le mode indique si le texte a été lu par le modèle ou par les règles."""
    bruts = _bons_lyonnais(con)
    pieces = pieces_posees(con)
    candidats = sorted(p.id for p in passages(con)
                       if p.agence == "Vénissieux" and p.formule is None and p.facture_cents and p.id in bruts)
    tires = random.Random(graine).sample(candidats, n)
    par_id = {p.id: p for p in passages(con) if p.id in set(tires)}
    bons, sources = [], set()
    for bon_id in tires:
        p = par_id[bon_id]
        rejeu = rejouer(con, index, p, bruts[bon_id])
        sources.add(rejeu["source"])
        d = rejeu["decision"]
        decide = d.montant_cents or 0
        reelles = sorted(ref for ref, _ in pieces.get(bon_id, []))
        bons.append({"id": bon_id, "date": p.date.isoformat(), "type": p.type, "texte": rejeu["texte"],
                     "facture": p.facture, "facture_reelle_cents": p.facture_cents, "montant_decide_cents": decide,
                     "ecart_cents": decide - p.facture_cents, "issue": d.issue,
                     "lignes": [{"libelle": l.libelle, "total_cents": l.total_cents} for l in d.lignes],
                     "pieces_reelles": reelles, "pieces_trouvees": rejeu["pieces_trouvees"],
                     "piece_ok": reelles == rejeu["pieces_trouvees"]})
    exacts = [b for b in bons if abs(b["ecart_cents"]) <= TOLERANCE_CENTS]
    return {
        "mode": sources.pop() if len(sources) == 1 else "mixte", "n": len(bons), "graine": graine,
        "exacts": len(exacts), "part_exacte": _taux(len(exacts), len(bons)),
        "ecart_median_cents": _mediane([abs(b["ecart_cents"]) for b in bons]),
        "pieces_ok": sum(b["piece_ok"] for b in bons), "tolerance_cents": TOLERANCE_CENTS,
        "methode": f"{n} bons lyonnais hors contrat et facturés, tirés au hasard (graine {graine}). Chacun est rejoué "
                   "comme une visite planifiée (client, machine et type de visite connus) ; son texte (matériel, panne "
                   "signalée, observations, durée) est lu et chiffré par Dicte. On compare au montant réellement "
                   "facturé dans EBP, à 1 € près.",
        "sources": "interventions_lyon.csv, factures_lyon_ebp.csv, pieces_utilisees.csv",
        "bons": bons, "ecarts": [b for b in bons if abs(b["ecart_cents"]) > TOLERANCE_CENTS],
    }


# --- 3.1 Cinq vrais bons pour la démo (MES-3.4) -------------------------------------------------------

# Une catégorie par situation que l'agent doit savoir traiter ; machine identifiée dans « Matériel ».
CATEGORIES_EXEMPLES = [
    ("hors_contrat", lambda p: p.type == "depannage" and p.formule is None and p.resultat == "resolu"
                               and p.facture is not None),
    ("sous_contrat", lambda p: p.type == "depannage" and p.formule is not None and p.resultat == "resolu"),
    ("retour", lambda p: p.type == "revisite"),
    ("controle_etancheite", lambda p: p.type == "controle_etancheite"),
    ("piece_manquante", lambda p: p.resultat == "piece_a_commander"),
]


def exemples(con) -> list[dict]:
    """Pour chaque catégorie, le bon lyonnais le plus récent dont le technicien est connu (règle fixe)."""
    bruts = _bons_lyonnais(con)
    recents = sorted((p for p in passages(con) if p.agence == "Vénissieux" and p.equipement_id and p.id in bruts),
                     key=lambda p: (p.date, p.id), reverse=True)
    choisis = []
    for categorie, convient in CATEGORIES_EXEMPLES:
        for p in recents:
            client, materiel, panne, observations, duree, initiales = bruts[p.id]
            tech = donnees.technicien(con, initiales, "Vénissieux", p.date) if initiales else None
            if convient(p) and client and observations and tech:     # le client nommé : la démo le retrouve
                choisis.append({
                    "numero_bon": p.id, "categorie": categorie, "technicien": tech.matricule,
                    "texte": texte_du_bon(client, materiel, panne, observations, duree),
                    "attendu": {"date": p.date.isoformat(), "type": p.type, "resultat": p.resultat,
                                "contrat": p.formule, "facture": p.facture, "facture_cents": p.facture_cents},
                })
                break
    return choisis


# --- Tous les indicateurs, calculés une fois par jour et gardés en mémoire --------------------------

INDICATEURS = {"fuite": fuite, "factures_a_tort": factures_a_tort, "a_facturer_lundi": a_facturer_lundi,
               "garanties": garanties_reclamables}

_cache: dict[date, dict] = {}
_verrou = threading.Lock()


def vider_cache() -> None:
    with _verrou:
        _cache.clear()


def calculer(con, index, jour: date) -> dict:
    """{indicateur: (chiffres, lignes de détail)} pour ce jour ; recalculé seulement si le jour change."""
    with _verrou:
        if jour not in _cache:
            _cache[jour] = {nom: calcul(con, index, jour) for nom, calcul in INDICATEURS.items()}
        return _cache[jour]


def details(con, index, jour: date, indicateur: str, page: int, taille: int) -> dict:
    """Les lignes sources d'un indicateur, page par page (MES-1.4). KeyError si l'indicateur n'existe pas."""
    lignes = calculer(con, index, jour)[indicateur][1]
    debut = (page - 1) * taille
    return {"indicateur": indicateur, "page": page, "taille": taille, "total": len(lignes),
            "lignes": lignes[debut:debut + taille]}
