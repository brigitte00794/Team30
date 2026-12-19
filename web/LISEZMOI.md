# Kit de départ Brévane

À copier dans le dossier `web/` de votre fork (l'application Next.js).

1. `npm i @supabase/supabase-js papaparse zod`
2. Supabase > SQL Editor : coller `supabase/schema.sql`, puis Run
3. Créer `web/.env.local` avec `SUPABASE_URL=` et `SUPABASE_SECRET_KEY=` (clé secrète, jamais dans GitHub)
4. Depuis `web/` : `node --env-file=.env.local scripts/import.mjs`

Résultat attendu : 5 381 clients, 1 675 contrats, 28 580 machines, 571 pièces, 68 techniciens, 2464 lignes de stock camion.

## Ce qui a été nettoyé
- Dates et nombres de Lyon convertis (`05/09/25` devient `2025-09-05`, `11,15` devient `11.15`)
- Fin de garantie calculée par machine selon `garanties_fabricants.md`
- Pièces exclues de la garantie marquées (`exclue_garantie`)
- 16 doublons additionnés dans le stock des camions
- `pannes_12m` et `facture_interventions_12m_ht` : du 1er décembre 2025 au 30 novembre 2026
- Les cases vides d'origine restent vides (`charge_kg` manquante à Lyon, par exemple)

## Cas de démo (vérifié dans les données)
Technicien de Lyon, `Le Comptoir du Coin Gare 48` (`411LY2166`), chambre froide Glacéo `EQ-291274` :
> « Je sors du Comptoir du Coin Gare 48. La chambre froide Glacéo était en alarme, j'ai changé le régulateur, référence REGUL-GLA-100. 1h20 sur place. »

| Attendu | Montant HT |
|---|---|
| Déplacement Lyon | 69,00 € |
| Main-d'œuvre : 1h20, soit 1h30 facturée à 86 €/h | 129,00 € |
| Pièce REGUL-GLA-100 | 357,59 € |
| **Facture** | **555,59 €** |
| **Garantie Glacéo à réclamer** : 183,44 € + 65 € | **248,44 €** |
| Question à poser | Charge de gaz sur la plaque (vide dans la base) |
