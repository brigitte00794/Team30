# Dicte — un vocal, toutes les décisions

**Produit :** le technicien de Brévane dicte son bon en français depuis son téléphone (« J'ai changé la pompe, 1 h 20 sur
place »). L'agent retrouve le client, la machine, la pièce et le contrat, puis **décide** : facturer ou offrir, réclamer la
garantie, commander la pièce et planifier le retour, signaler le contrôle des fluides, proposer un contrat ou un devis,
préparer le message au client. Les cas clairs passent seuls ; les cas douteux attendent un clic de l'assistante.

**Règle d'or :** l'IA comprend, le code calcule, l'humain tranche les cas douteux. Aucun montant ne vient du modèle.

Specs écrites le 19 décembre 2026 après 10 h, pendant le hackathon. Format : chaque dossier `NN-sujet/` contient
`requirements.md` (critères EARS, IDs `PRÉFIXE-n.m`), `design.md` et `tasks.md` (`_Exigences : …_`, durée, rôle, priorité).
Contrat d'interface partagé front / back : [`CONTRAT-API.md`](CONTRAT-API.md). On ne renumérote jamais.

## Index
| Spec | Côté | Sujet | Préfixe | Qui | Priorité |
|---|---|---|---|---|---|
| [00](00-socle-deploiement/) | back | FastAPI + front servi, Docker, mise en ligne, santé | SOC | S | P1 · avant 11 h 45 |
| [01](01-donnees/) | back | Chargement Paris + Lyon dans DuckDB, vues unifiées | DON | S | P1 · avant 12 h 15 |
| [02](02-comprendre/) | back | Vocal ou texte → bon structuré avec citations, relances | CMP | S | P1 · avant 13 h 00 |
| [03](03-retrouver/) | back | Client, machine, pièce, contrat, camion, avec confiance | RES | S | P1 · avant 13 h 15 |
| [04](04-facturer/) | back | Décision 1 : facturer ou offrir (grille + contrats) | FAC | S | P1 · avant 13 h 45 |
| [05](05-garantie/) | back | Décision 2 : réclamer la garantie fabricant | GAR | S | P1 · avant 14 h 15 |
| [06](06-piece-retour/) | back | Décision 3 : pièce (camion, magasin, commande) et retour | PIE | S | P2 · avant 15 h 00 |
| [07](07-fluides/) | back | Décision 4 : contrôle d'étanchéité dû, charge manquante | FLU | S | P2 · avant 15 h 15 |
| [08](08-vente/) | back | Décisions 5 et 6 : proposition de contrat, brouillon de devis | VEN | S | P3 |
| [09](09-message-client/) | back | Décision 7 : message au client (brouillon, jamais envoyé) | MSG | S | P3 |
| [10](10-validation/) | back | Trois issues, file « à valider », corrections, journal, export | VAL | S | P1 · avant 14 h 00 |
| [11](11-mesure/) | back | Fuite chiffrée, à facturer lundi, lot de contrôle | MES | S | P2 · avant 15 h 30 |
| [12](12-ecran-technicien/) | front | Mobile : visites du jour, micro, cartes de décision | TEC | B | P1 · avant 14 h 00 |
| [13](13-ecran-bureau/) | front | File à valider, détail avec citations, export | BUR | B | P1 · avant 14 h 30 |
| [14](14-ecran-direction/) | front | Compteurs de la présidente, lot de contrôle | DIR | B | P2 · avant 15 h 30 |
| [15](15-design-motion/) | front | Jetons, typographie, couleurs, animations | DSN | B | P1 (jetons) · P2 (motion) |
| [16](16-mcp/) | les deux | MCP de développement + serveur MCP Dicte (bonus) | MCP | S | P1 (dev) · P3 (serveur) |
| [17](17-soumission-demo/) | les deux | README, schéma d'orchestration, vidéo, check, pitch | SOU | S + B | P1 · 16 h 15 → 17 h 15 |

## Jalons (chaque jalon = un commit qui marche, en ligne)
| Heure | Jalon |
|---|---|
| 11 h 45 | URL en ligne : page d'accueil + `/api/health` (spec 00) |
| 13 h 15 | Un texte de bon → client, machine, contrat retrouvés (01–03) |
| 14 h 15 | Facture et garantie décidées, file à valider, écrans technicien et bureau en ligne (04, 05, 10, 12, 13) |
| 15 h 30 | Pièce, fluides, direction, lot de contrôle (06, 07, 11, 14) |
| 16 h 15 | **Gel des fonctionnalités** ; P3 seulement si tout est vert |
| 17 h 15 | README, schéma, vidéo, `check_submission.py`, dépôt BuilderBase (17) |

## Ordre de coupe si on est en retard
Couper d'abord 16 (serveur), 09, 08, puis 14 (remplacer par une carte de chiffres sur l'écran bureau), puis 07. Ne jamais
couper : 00, 01, 02, 03, 04, 10, 12, 13, 17.
