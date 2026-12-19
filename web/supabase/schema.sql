-- A coller dans Supabase > SQL Editor > Run
create table clients (
  id text primary key, nom text not null, agence text not null, segment text, adresse text,
  code_postal text, ville text, siret text, contact text, actif boolean not null,
  contrat_actif boolean not null, pannes_12m int not null, facture_interventions_12m_ht numeric not null
);
create table contrats (
  id text primary key, client_id text not null references clients(id), formule text not null, statut text not null,
  date_debut date not null, date_fin date, reconduction text, prix_annuel_ht numeric not null, nb_equipements int
);
create table machines (
  id text primary key, client_id text not null references clients(id), agence text not null, type text not null,
  marque text not null, modele text, numero_serie text, date_mise_en_service date, garantie_mois int not null,
  fin_garantie date, fluide text, charge_kg numeric, contrat_id text references contrats(id),
  dernier_controle_etancheite date, localisation text
);
create table pieces (
  ref text primary key, libelle text not null, famille text not null, marque text, prix_achat_ht numeric not null,
  prix_vente_ht numeric not null, exclue_garantie boolean not null, stock_gennevilliers int, stock_venissieux int, seuil_reappro int
);
create table techniciens (
  matricule text primary key, prenom text, nom text, initiales text, poste text, agence text not null
);
create table stock_vehicules (
  matricule text references techniciens(matricule), ref text references pieces(ref),
  quantite int not null, quantite_cible_kit int, primary key (matricule, ref)
);
-- Ce que l'application ecrit
create table bons (
  id uuid primary key default gen_random_uuid(), cree_le timestamptz not null default now(),
  transcription text not null, extraction jsonb, client_id text references clients(id), machine_id text references machines(id),
  decisions jsonb not null default '[]', total_ht numeric,
  statut text not null default 'a_valider' check (statut in ('incomplet','a_valider','valide_auto','valide','refuse')),
  valide_le timestamptz
);
create index on machines (client_id);
create index on contrats (client_id);
create index on clients (agence);
-- Securite : rien n'est lisible depuis le navigateur, seul le serveur Next.js (cle secrete) accede aux donnees
alter table clients enable row level security;
alter table contrats enable row level security;
alter table machines enable row level security;
alter table pieces enable row level security;
alter table techniciens enable row level security;
alter table stock_vehicules enable row level security;
alter table bons enable row level security;
grant select, insert, update, delete on clients, contrats, machines, pieces, techniciens, stock_vehicules, bons to service_role;
