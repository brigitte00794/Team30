<div align="center">

# Dicte: one voice note, every decision

A fridge technician says what he did. Dicte prepares the invoice, the warranty claim and the next visit. People only decide the doubtful cases.

[![Live app](https://img.shields.io/badge/Live_app-team30--alpha.vercel.app-c8102e)](https://team30-alpha.vercel.app)
[![Demo video](https://img.shields.io/badge/Demo_video-2_min-141414)](https://team30-alpha.vercel.app/demo.mp4)
[![AI chart](https://img.shields.io/badge/AI_chart-Section_5-141414)](#5-how-we-built-it-with-ai)

<img src="./assets/product-flow.png" alt="How a voice note becomes decisions" width="100%">

</div>

| Field | Details |
|---|---|
| **Team Name** | Team 30 |
| **Builders (2)** | Brigitte, product and frontend ([@brigitte00794](https://github.com/brigitte00794)) · Stéphane, backend and rules ([@Steph125](https://github.com/Steph125)) |
| **Live App URL** | **[team30-alpha.vercel.app](https://team30-alpha.vercel.app)** |
| **Demo Link** | **[Watch the demo video (2 min)](https://team30-alpha.vercel.app/demo.mp4)** · or [try it yourself in 60 seconds](#3-test-it-in-60-seconds) |
| **AI Orchestration Chart** | [Section 5](#5-how-we-built-it-with-ai) · [PNG](./assets/ai-orchestration.png) |

> [!TIP]
> **Judge access:** no login, no setup. Tap **EN** at the top right for English. What the technician says stays in French, because it is the evidence.

### In numbers

| About €278k excl. VAT | 155 parts, about €37k | 40 of 50 (80 %) | €0 |
|:---:|:---:|:---:|:---:|
| our estimate of work done but never invoiced, over two years, both branches<br><sub>Interventions, invoices, contracts, price list</sub> | replaced under warranty with no claim on file<br><sub>`pieces_utilisees.csv`, `garanties_constructeur.csv`, warranty memo</sub> | real Lyon paper slips with the same amount as the real invoice, within €1<br><sub>50 slips drawn at random, seed 42 (section 3)</sub> | median gap with the real invoice<br><sub>Same 50 slips, compared with the invoices Brévane issued in EBP</sub> |

---

## 1. The problem, and who it is for

#### Our user is a Lyon technician

- He fixes commercial fridges, fills in a paper slip, and barely uses a computer.
- Somebody in the office then has to read the slip, find the customer, check the contract, price the job and remember the warranty.

#### What we found in Brévane's files

| Finding | Where it comes from |
|---|---|
| About 1 in 11 out-of-contract repairs in Lyon was never invoiced. | `interventions_lyon.csv`, `factures_lyon_ebp.csv` |
| Our estimate of work done but never invoiced: about **€278k excl. VAT over two years**, both branches. | Interventions, invoices, contracts, price list |
| **155 parts** replaced under warranty with no claim on file: about **€37k**. | `pieces_utilisees.csv`, `garanties_constructeur.csv`, warranty memo |
| **34 %** of repairs need a return visit, in Lyon and in Paris alike. | Interventions, both branches |

#### The warranty everyone forgot

- On 8 October, a Paris technician replaced the compressor of a one-year-old Glacéo cabinet at Maison Événements Gare 58 (job `INT-IDF-2026-18888`).
- The part is under a 24-month warranty. No claim was ever filed, although Paris already has a field app.
- Brévane can still recover **€567.30**, until 7 December.
- Our code finds **18 such parts in Paris and Lyon, worth €4,722.50**, still claimable on the 1 December data.

#### The trap we nearly fell into

- A quick join says that 26 to 30 % of Lyon jobs were never invoiced.
- That is wrong: **1,721** Lyon invoices carry no job number.
- We matched **1,652** of them by exact amount before counting anything.

#### Why another dashboard would fail

- Brévane's management does not want one more tool that nobody opens.
- So Dicte asks the technician for one thing he already does: say what happened.

---

## 2. What we built

1. **Speak.** The technician dictates on his phone, in everyday French. He can also type.
2. **Complete.** If something is missing, Dicte asks one question at a time: which customer, what work, how long, is it fixed. A simple "bonjour" never creates an invoice.
3. **Check.** "Here is what I understood": he reads it, or listens to it, then says yes or corrects it.
4. **Find.** Dicte spots money the technician did not mention, such as a part still under warranty, seconds after he speaks.
5. **Decide.** Code, not AI, prepares each decision, and every invoice line quotes the clause behind it.
6. **Approve.** Clear cases are done. Doubtful ones wait in the back office, which approves, corrects or refuses in one click.

| Decision | What Dicte prepares |
|---|---|
| Invoice | Travel, labour and parts, according to the customer's contract |
| Manufacturer warranty | Amount to claim, deadline, draft claim |
| Part and return visit | Part to order, return visit to plan, travel not billed twice |
| Refrigerant leak check | Mandatory check, computed from the charge on the nameplate |
| Replacement quote | Draft request, with prices left empty for the sales team |
| Customer message | A draft, never sent |

---

## 3. Test it in 60 seconds

1. **Open** **[team30-alpha.vercel.app](https://team30-alpha.vercel.app)**, tap **EN**, then **See a real case**. Dicte replays the 8 October job and finds the forgotten **€567.30**. The card shows a later deadline, because the job is replayed as if it happened today.
2. **Go** to **[/tech](https://team30-alpha.vercel.app/tech)**. A short guide shows the two main buttons, **Speak** and **Type**, the first time.
3. **Pick** any technician (a **Lyon** one if you want to dictate), then **Another job**.
4. **Tap** **A repair to invoice**, or tap **Speak** and read it aloud. You should see an invoice of **€555.59 excl. VAT**: €69 travel, €129 labour, €357.59 part.
5. **Go back** and try the two others: a **Premium** customer (nothing to invoice) and a **missing part** (**€86**, part to order).
6. **Tap** **Yes**, then **See in the back office**, and approve.

- The examples are only sentences.
- The customer, the machine, the contract and the amounts are looked up and calculated live from Brévane's files.
- Edit a sentence and the result changes.

### Proof on 50 real Lyon paper slips

- We did not only test our own sentences. We drew **50 real Lyon paper slips** at random (out-of-contract, already invoiced, seed 42).
- Each is replayed as a planned visit: the customer, the machine and the type of visit are known, as they are on the technician's phone.
- Dicte reads the slip's text (equipment, fault, observations, duration) with the language model, then prices the job with the rules.
- We compared its amount with the invoice Brévane actually issued in EBP.

| Result | |
|---|---|
| Same amount as the real invoice, within €1 | **40 of 50 (80 %)** |
| Median gap with the real invoice | **€0** |
| Parts identified exactly as on the slip | **41 of 50** |

<details>
<summary>The 10 gaps, honestly</summary>

- **5** of them go to a person before anything is invoiced.
- The other **5** would have passed on their own: that is the next thing to fix.
- Some gaps come from the real invoice, not from Dicte.
- On slip `LY25-0119` the technician wrote that he changed the steam generator of an oven (`GENVA-VUL-107`), yet Brévane invoiced **€86**. Dicte prices the visit with the part: **€596.15**.

</details>

- **See it in the app: [team30-alpha.vercel.app/preuve](https://team30-alpha.vercel.app/preuve)** (tap **EN**). The page recomputes every figure from the server's answer.
- Raw data: [`/api/direction/lot_controle/details?taille=50`](https://api-production-9f38c806.up.railway.app/api/direction/lot_controle/details?taille=50).
- Summary: [`/api/direction`](https://api-production-9f38c806.up.railway.app/api/direction), field `lot_controle`.
- Code: `lot_de_controle()` in [`mesure.py`](./backend/app/mesure.py).

---

## 4. Business value

#### For Brévane, with the same 150 people

- Money that was earned gets invoiced, and warranty deadlines stop being missed.
- The office stops retyping slips and only handles exceptions.
- Technicians with limited written French can do the whole job by voice.

#### Beyond Brévane

- Plumbers, lift engineers, heating and medical-equipment technicians all work the same way: the job is done on site and the money is lost on paper.
- A new company needs its own price list, contracts and customer file. The flow stays the same.

---

### Selling it to Marion

| | |
|---|---|
| **What Brévane gets on Monday** | Dicte on the phones of the 18 Lyon technicians first, who still use paper, then on the 44 Paris vans. The back office gets one queue of doubtful cases. Nothing to install: a web link. |
| **Price** | **€4,500 setup** (data import, price list, contracts, one training morning per branch), below the €10k investment limit of the safeguard plan. Then **€600 per month** for hosting, AI and updates. |
| **Our cost** | AI reads about one voice note per job. At `gpt-4o-mini` prices, 62 technicians cost a few euros a month in model calls `[estimate, to be measured]`, with a hard cap of $20 a day in the code ([`config.py:23`](./backend/app/config.py#L23)). Hosting (Vercel + Railway) is a few tens of euros a month `[estimate]`. The margin pays for support. |
| **Why Marion signs** | No hiring and no layoffs: the same office does less retyping and only handles exceptions. The 18 warranty claims still open on 1 December (€4,722.50) already pay for the setup, before counting a single invoice that would otherwise be forgotten. |

---

## For reviewers: check every promise in 5 minutes

Each promise points to the code that keeps it, and to the test that proves it.

| Promise | Code | Test |
|---|---|---|
| AI never writes a price. Amounts are integer cents computed by rules. | [`decisions/facture.py:222`](./backend/app/decisions/facture.py#L222), no float: [`facture.py:138-141`](./backend/app/decisions/facture.py#L138-L141) | [`test_comprendre.py:76`](./backend/tests/test_comprendre.py#L76): the text cannot dictate an amount |
| A field is kept only if the technician's exact words are quoted. | [`comprendre.py:86-108`](./backend/app/comprendre.py#L86-L108) | [`test_comprendre.py:47`](./backend/tests/test_comprendre.py#L47) |
| The model cannot claim it was the source: the code sets it. | [`comprendre.py:49`](./backend/app/comprendre.py#L49) | |
| If the model fails or the budget is reached, rules take over. | [`comprendre.py:333-339`](./backend/app/comprendre.py#L333-L339), [`llm.py:53-58`](./backend/app/llm.py#L53-L58) | [`test_llm.py`](./backend/tests/test_llm.py) |
| Only clear cases pass alone. Everything else waits for a person. | [`validation.py:102`](./backend/app/validation.py#L102); invoices from €1,500 excl. VAT always wait: [`facture.py:26`](./backend/app/decisions/facture.py#L26) | [`test_traiter.py`](./backend/tests/test_traiter.py) |
| A warranty part already claimed is never proposed again. | [`mesure.py:279-291`](./backend/app/mesure.py#L279-L291) | [`test_mesure.py:166-180`](./backend/tests/test_mesure.py#L166-L180) |
| No customer message is ever sent. | [`decisions/message.py:11`](./backend/app/decisions/message.py#L11) | [`test_decisions_message.py`](./backend/tests/test_decisions_message.py) |

#### Recompute our numbers yourself

- **Run** `python scripts/verifier_chiffres.py` (after `pip install -r backend/requirements.txt`). It recomputes the **18** warranty parts and **€4,722.50** from the raw files.
- The live API returns the same figures: [`/api/direction`](https://api-production-9f38c806.up.railway.app/api/direction), field `garanties`.
- **Run** the tests with `pytest`.

---

## 5. How we built it with AI

```mermaid
flowchart TB
    subgraph P1["1 · Discover"]
        direction LR
        RAW["<b>Brévane data room</b><br/>CSV + JSONL exports,<br/>memos, interviews"] --> A1["<b>Claude profiles the data</b><br/>two date formats, missing<br/>job numbers, duplicates"]
        RAW --> A2["<b>Claude reads the memos</b><br/>what people say vs<br/>what the files show"]
    end
    subgraph P2["2 · Decide"]
        direction LR
        H["<b>Brigitte + Stéphane</b><br/>one user: the technician.<br/>one rule: AI reads, code<br/>calculates, people decide"] --> SPEC["<b>Short specs +<br/>one API contract</b><br/>specs/CONTRAT-API.md"]
    end
    subgraph P3["3 · Build in parallel"]
        direction LR
        B1["<b>Stéphane + Claude</b><br/>FastAPI, DuckDB,<br/>decision rules"] <-->|"API contract"| B2["<b>Brigitte + Claude</b><br/>Next.js, voice, guided<br/>conversation, FR/EN"]
    end
    subgraph P4["4 · Verify"]
        direction LR
        T1["<b>Automated tests</b><br/>amounts vs price list<br/>and contract clauses"] --> T2["<b>Claude drives a browser</b><br/>replays full jobs,<br/>phone to back office"]
        T2 --> T3["<b>Brigitte dictates on<br/>a real phone</b><br/>finds what tests miss"]
    end
    subgraph P5["5 · Ship"]
        direction LR
        D["<b>GitHub main</b>"] --> E["<b>Vercel</b> web app<br/><b>Railway</b> API"]
    end
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 -.->|"bug found: fix + new test"| P3
    P4 --> P5

    classDef humain fill:#c8102e,color:#ffffff,stroke:#c8102e
    classDef ia fill:#141414,color:#ffffff,stroke:#141414
    class H,T3 humain
    class A1,A2,B1,B2,T2 ia
```

Red boxes are human decisions. Black boxes are AI work.

- Who did what: Claude was our coding and research agent on both sides: data profiling, code, tests and browser checks. We chose the user, the scope and the rules, and we tested on a real phone.
- How we worked in parallel: we wrote one API contract first ([`specs/CONTRAT-API.md`](./specs/CONTRAT-API.md)). The frontend ran on sample data until the backend was ready.
- How we caught mistakes:
  - Amounts are tested against the price list and contract clauses.
  - The best bug came from a real phone: the microphone wrote "40 cinq minutes" and Dicte understood **5** minutes instead of **45**. It is fixed, and it now has a test.

#### AI inside the product

> [!IMPORTANT]
> AI has one job: turning speech into fields. Each field must quote the technician's exact words, or it is thrown away. AI never outputs a price, a decision or a date.

- When the model does not answer, a rule-based parser takes over so the technician is never stuck.
- During the hackathon, Meta's API answered with a persistent 404, so this fallback was used, and we switched the live server to OpenAI (`gpt-4o-mini`) through the same OpenAI-compatible client.
- [`/api/health`](https://api-production-9f38c806.up.railway.app/api/health) shows which one is running (`modele` or `regles`).

---

## 6. Architecture and credits

<details>
<summary>Stack, tools and credits</summary>

| Part | Choice |
|---|---|
| Web app | Next.js 16, React 19, TypeScript, Tailwind CSS, on Vercel |
| API | FastAPI, Pydantic, DuckDB, RapidFuzz, on Railway |
| Voice | The browser's built-in speech recognition and speech synthesis, in French |
| Language model | OpenAI `gpt-4o-mini` on the live server (Meta Muse Spark was the first choice; any OpenAI-compatible API works through `MODEL_BASE_URL` / `MODEL_NOM`), with the rule-based fallback |
| Icons and fonts | Lucide, Inter, Instrument Serif |
| Data | Brévane's files, read-only. Amounts are integer cents. |

</details>

#### Privacy

- The app does not store audio.
- The browser's own speech service may process the voice, as our [privacy page](https://team30-alpha.vercel.app/confidentialite) explains.
- Please do not enter real personal data.

> [!NOTE]
> **Limits we know**
> - Speech recognition can mishear names. That is why the technician confirms the customer before anything goes on.
> - Jobs live in memory and reset when the server restarts. No invoice or message is ever sent.
> - The `/api/direction` endpoint still counts invoices without a job number as missing. Its total is too high, so we hid the page from the home screen. The €278k above comes from our corrected matching.
> - The rule that suggests a maintenance contract is written but not connected yet.

**Repository:** [`web/`](./web) app · [`backend/`](./backend) API and rules · [`specs/`](./specs) specs · [`data/`](./data) Brévane files from the organisers.

*Built on 19 December 2026 at the Kaoly Hackathon, Paris. Brévane Froid & Cuisine and everyone in the data are fictional.*
