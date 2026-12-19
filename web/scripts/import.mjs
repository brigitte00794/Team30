// Usage : node --env-file=.env.local scripts/import.mjs
// .env.local : SUPABASE_URL=...  SUPABASE_SECRET_KEY=...   (ne jamais committer ce fichier)
import { readFileSync } from "node:fs";
import { createClient } from "@supabase/supabase-js";
import Papa from "papaparse";

const { SUPABASE_URL, SUPABASE_SECRET_KEY } = process.env;
if (!SUPABASE_URL || !SUPABASE_SECRET_KEY) throw new Error("SUPABASE_URL ou SUPABASE_SECRET_KEY manquant dans .env.local");
const db = createClient(SUPABASE_URL, SUPABASE_SECRET_KEY, { auth: { persistSession: false } });

// L'ordre compte : un contrat a besoin de son client, une machine de son contrat.
const tables = [["clients", "id"], ["contrats", "id"], ["machines", "id"], ["pieces", "ref"], ["techniciens", "matricule"], ["stock_vehicules", "matricule,ref"]];
for (const [table, cle] of tables) {
  const csv = readFileSync(new URL(`../data-clean/${table}.csv`, import.meta.url), "utf8");
  const { data } = Papa.parse(csv, { header: true, skipEmptyLines: true, transform: (v) => (v === "" ? null : v) });
  for (let i = 0; i < data.length; i += 1000) {
    const { error } = await db.from(table).upsert(data.slice(i, i + 1000), { onConflict: cle });
    if (error) throw new Error(`${table}, ligne ${i} : ${error.message}`);
  }
  console.log(`OK ${table} : ${data.length} lignes`);
}
