# Dicte: one voice note, every decision

> **A fridge technician says what he did. Dicte prepares the invoice, the warranty claim and the next visit. People only decide the doubtful cases.**

| Field | Details |
|---|---|
| **Team Name** | Team 30 |
| **Builders (2)** | Brigitte, product and frontend ([@brigitte00794](https://github.com/brigitte00794)) · Stéphane, backend and rules ([@Steph125](https://github.com/Steph125)) |
| **Live App URL** | **[team30-alpha.vercel.app](https://team30-alpha.vercel.app)** |
| **Demo Link** | **[Watch the demo video (1 min 46)](https://team30-alpha.vercel.app/demo.mp4)** · or [try it yourself in 60 seconds](#3-test-it-in-60-seconds) |
| **AI Orchestration Chart** | [Section 5](#5-how-we-built-it-with-ai) · [PNG](./assets/ai-orchestration.png) |

> **Judge access:** no login, no setup. Tap **EN** at the top right for English. What the technician says stays in French, because it is the evidence.

---

## 1. The problem, and who it is for

**Our user is a Lyon technician.** He fixes commercial fridges, fills in a paper slip, and barely uses a computer. Somebody in the office then has to read the slip, find the customer, check the contract, price the job and remember the warranty.

**What we found in Brévane's files**

| Finding | Where it comes from |
|---|---|
| About 1 in 11 out-of-contract repairs in Lyon was never invoiced. | `interventions_lyon.csv`, `factures_lyon_ebp.csv` |
| Our estimate of work done but never invoiced: about **€278k excl. VAT over two years**, both branches. | Interventions, invoices, contracts, price list |
| **155 parts** replaced under warranty with no claim on file: about **€37k**. | `pieces_utilisees.csv`, `garanties_constructeur.csv`, warranty memo |
| **34 %** of repairs need a return visit, in Lyon and in Paris alike. | Interventions, both branches |

**The warranty everyone forgot.** On 8 October, a Paris technician replaced the compressor of a one-year-old Glacéo cabinet at Maison Événements Gare 58 (job `INT-IDF-2026-18888`). The part is under a 24-month warranty. No claim was ever filed, although Paris already has a field app. Brévane can still recover **€567.30**, until 7 December. Our code finds **18 such parts in Paris and Lyon, worth €4,722.50**, still claimable on the 1 December data.

**The trap we nearly fell into.** A quick join says that 26 to 30 % of Lyon jobs were never invoiced. That is wrong: 1,721 Lyon invoices carry no job number. We matched 1,652 of them by exact amount before counting anything.

**Why another dashboard would fail.** Brévane's management does not want one more tool that nobody opens. So Dicte asks the technician for one thing he already does: say what happened.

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

![How a voice note becomes decisions](./assets/product-flow.png)

---

## 3. Test it in 60 seconds

1. Open **[team30-alpha.vercel.app](https://team30-alpha.vercel.app)**, tap **EN**, then **See a real case**. Dicte replays the 8 October job and finds the forgotten €567.30. The card shows a later deadline, because the job is replayed as if it happened today.
2. Go to **[/tech](https://team30-alpha.vercel.app/tech)**. A short guide shows the two main buttons, **Speak** and **Type**, the first time.
3. Pick any technician (a **Lyon** one if you want to dictate), then **Another job**.
4. Tap **A repair to invoice**, or tap **Speak** and read it aloud. You should see an invoice of **€555.59 excl. VAT**: €69 travel, €129 labour, €357.59 part.
5. Go back and try the two others: a **Premium** customer (nothing to invoice) and a **missing part** (€86, part to order).
6. Tap **Yes**, then **See in the back office**, and approve.

The examples are only sentences. The customer, the machine, the contract and the amounts are looked up and calculated live from Brévane's files. Edit a sentence and the result changes.

---

## 4. Business value

**For Brévane, with the same 150 people**
- Money that was earned gets invoiced, and warranty deadlines stop being missed.
- The office stops retyping slips and only handles exceptions.
- Technicians with limited written French can do the whole job by voice.

**Beyond Brévane.** Plumbers, lift engineers, heating and medical-equipment technicians all work the same way: the job is done on site and the money is lost on paper. A new company needs its own price list, contracts and customer file. The flow stays the same.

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

- **Who did what.** Claude was our coding and research agent on both sides: data profiling, code, tests and browser checks. We chose the user, the scope and the rules, and we tested on a real phone.
- **How we worked in parallel.** We wrote one API contract first ([`specs/CONTRAT-API.md`](./specs/CONTRAT-API.md)). The frontend ran on sample data until the backend was ready.
- **How we caught mistakes.** Amounts are tested against the price list and contract clauses. The best bug came from a real phone: the microphone wrote "40 cinq minutes" and Dicte understood 5 minutes instead of 45. It is fixed, and it now has a test.

**AI inside the product.** AI has one job: turning speech into fields. Each field must quote the technician's exact words, or it is thrown away. AI never outputs a price, a decision or a date. When the model does not answer, a rule-based parser takes over so the technician is never stuck. During the hackathon, Meta's API answered with a persistent 404, so this fallback was used, and we switched the live server to OpenAI (`gpt-4o-mini`) through the same OpenAI-compatible client. [`/api/health`](https://api-production-9f38c806.up.railway.app/api/health) shows which one is running (`modele` or `regles`).

---

## 6. Architecture and credits

| Part | Choice |
|---|---|
| Web app | Next.js 16, React 19, TypeScript, Tailwind CSS, on Vercel |
| API | FastAPI, Pydantic, DuckDB, RapidFuzz, on Railway |
| Voice | The browser's built-in speech recognition and speech synthesis, in French |
| Language model | OpenAI `gpt-4o-mini` on the live server (Meta Muse Spark was the first choice; any OpenAI-compatible API works through `MODEL_BASE_URL` / `MODEL_NOM`), with the rule-based fallback |
| Icons and fonts | Lucide, Inter, Instrument Serif |
| Data | Brévane's files, read-only. Amounts are integer cents. |

**Privacy.** The app does not store audio. The browser's own speech service may process the voice, as our [privacy page](https://team30-alpha.vercel.app/confidentialite) explains. Please do not enter real personal data.

**Limits we know**
- Speech recognition can mishear names. That is why the technician confirms the customer before anything goes on.
- Jobs live in memory and reset when the server restarts. No invoice or message is ever sent.
- The `/api/direction` endpoint still counts invoices without a job number as missing. Its total is too high, so we hid the page from the home screen. The €278k above comes from our corrected matching.
- The rule that suggests a maintenance contract is written but not connected yet.

**Repository:** [`web/`](./web) app · [`backend/`](./backend) API and rules · [`specs/`](./specs) specs · [`data/`](./data) Brévane files from the organisers.

*Built on 19 December 2026 at the Kaoly Hackathon, Paris. Brévane Froid & Cuisine and everyone in the data are fictional.*
