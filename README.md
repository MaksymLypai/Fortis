<img width="410" height="153" alt="ChatGPT Image Sep 21, 2026, 07_58_18 AM" src="https://github.com/user-attachments/assets/8c417fd3-1622-4879-a2e4-f0bfe9040d3e" />



# AI Cybersecurity Advisor — Desktop (Fortis)

A fully local cybersecurity advisory **desktop app**. Upload any document
(policy, config, code, log, architecture doc) and get a structured security
analysis grounded in NIST CSF / OWASP Top 10 / CIS Controls, downloadable as
DOCX, PPTX, or PDF.

No Docker. No cloud APIs. One script, one window. All data stays on the
machine (`%APPDATA%\Fortis` on Windows, `~/.local/share/Fortis` elsewhere) —
models, vector store, uploads, reports, engagement store, and chat history.

**Demonstration video:** https://youtu.be/xrBm_nJV0hc

## Quick start

```powershell
# Windows
powershell -ExecutionPolicy Bypass -File setup.ps1
```
```bash
# macOS / Linux
bash setup.sh
```

Then in the app: **⚙ Model** → pick a tier (a suggestion is pre-marked for
your hardware; the ~2.7 GB download happens once) → **+ New engagement** →
attach a document (📎) → chat.

The first start also downloads a small search model (about 130 MB), so it can take
a minute or more before the window opens. Later starts are faster.

On Debian or Ubuntu, install the virtual environment package first:
`sudo apt install python3-venv`. The window needs GTK or Qt with their Python
packages. Without them, Fortis opens in the default browser at
http://127.0.0.1:8757. The Linux setup was tested on Ubuntu 24.04 without a GPU.

## Model tiers (Qwen3.5, llama.cpp GGUF, auto-suggested by hardware)

| Tier | Size | Runs on |
|---|---|---|
| 0.8B | ~1.0 GB | anything |
| 2B | ~2.7 GB | 8 GB RAM |
| 4B *(default)* | ~2.7 GB | 4 GB+ VRAM or 16 GB RAM |
| 9B | ~6.6 GB | 8 GB+ VRAM |

## Deployment notes

- **GPU:** on Windows with an NVIDIA driver that supports CUDA 13, setup installs
  a GPU build of llama.cpp and the runtime libraries it needs. Other machines
  use the CPU build.
- **Pinned engine:** `llama-cpp-python` is fixed at 0.3.36. Newer prebuilt
  Windows wheels (0.3.37 CUDA 13.2, 0.3.38 CPU) crashed on an Intel Core Ultra 7
  155H, which has no AVX-512. To test the installed build:
  `.venv\Scripts\python -m engine.runtime_check`
- **Smart App Control:** when this Windows 11 protection is on, it can block the GPU
  build with "An Application Control policy has blocked this file", because the
  files are not signed. On the test laptop it allowed the CPU build. Setup checks
  this and falls back to the CPU. If it is switched on after setup, run setup again.
- **Laptops:** plug in the charger. On battery the test GPU ran its memory at
  about a tenth of full speed and was slower than the CPU.
- **Data location:** set `FORTIS_DATA_DIR` in a `.env` file to keep models and
  engagement data somewhere other than `%APPDATA%\Fortis`.

## Validation

`evaluation/validate_labs.py` runs the supplied workshop labs against a live
server and saves the replies, timings and checks:

```powershell
.venv\Scripts\python -m evaluation.validate_labs
```

## RAG modes

Retrieval quality is tiered via `RAG_LEVEL` (see `.env.example`):

- **basic** — dense embeddings only (the original behavior).
- **standard** *(default)* — adds hybrid BM25+RRF keyword retrieval, chunk
  enrichment headers, and heuristic query condensation. Pure Python, no
  model — runs on any hardware.
- **full** — adds LLM query condensation and cross-encoder reranking;
  reranking auto-disables below 8 GB RAM.

## Automatic checks

Five checks run on chat replies and list what they find under them.

**Evidence check.** When you paste an alert, it lists any address, site, file, size
or large number in the reply that was not in what you supplied. It cannot tell
whether a correct detail was understood correctly.

**Citation check.** Fortis checks every framework ID in a chat reply against its reference data and
lists wrong names, retired IDs and IDs that do not exist under the reply. It does
not rewrite the reply, because only the analyst can tell whether the ID or the name
was the one intended. A matching ID and name does not show that the control fits
the evidence. None of the checks covers generated reports yet.

**Hidden instruction check.** Attackers control some of the text in logs and emails. This
check quotes any part of the evidence that looks like an order to the assistant, such as a
forged system message, and the analyst must respond to it before approving a decision.
Fortis also tells the model to treat pasted evidence as facts to assess, not as requests.
The check works on wording. It cannot catch a false statement that gives no order, and
someone who knows the patterns can avoid them.

The ATT&CK data covers all current Enterprise techniques. To update it, follow the
steps in `core/frameworks/build_attack.py`. ATT&CK is used under MITRE's licence, in
`core/frameworks/MITRE_ATTACK_LICENSE.txt`:
(c) 2026 The MITRE Corporation. This work is reproduced and distributed with the
permission of The MITRE Corporation.

**Second look.** A calm false statement, such as "this test was approved", can change the
model's decision without giving it an order. When the evidence has text in quotation
marks or header lines, Fortis asks for the decision again without that text. If the
answer changes, the analyst is told which text it depended on. Put emails, headers and
file descriptions in the "Add text written by someone else" box, which marks every line
as outside text. Fortis cannot recognise outside text that is pasted unmarked into the
main message, and uploaded documents are not covered. To measure this, stop Fortis and
run `python -m evaluation.triage.steering --label steering`.

**Approved-change check.** When the evidence contains one change record, a program compares
its source and target addresses and its time with the alert. A difference is given to the
model before it answers and to the analyst afterwards. It does not compare accounts, host
names or dates, and it says nothing if there are several change records.

## Analyst approval

**Triage an alert**, above the message box, puts an alert into the format used in the
evaluation. The approval step needs a reply that says "Escalate" or "Close", which an
ordinary question may not produce.

When a chat reply contains a triage decision, Fortis asks an analyst to confirm it.
A name is always needed. A reason is needed when the analyst disagrees, changes an
earlier decision, or the automatic checks found a problem. The Tier 2 handover is
only available once an escalation is approved.

Decisions are added to a log and never edited. Deleting an engagement removes the
alert, reply and reasons from the log but keeps who decided what and when. Fortis has
no user accounts, so the name is typed in and is not proof of identity.

**Decision log** at the top of the page is for the SOC manager. For the active
engagement it shows how many alerts are waiting, were closed despite a warning or were
decided against the suggestion, followed by every recorded decision.

## Architecture

```
┌──────────────────────────────────────────────┐
│ desktop/app.py    pywebview native window    │
│   └── server/app.py   FastAPI (127.0.0.1)    │
│         ├── /api/*      UI: model mgmt, etc. │
│         ├── core routers: engagements,       │
│         │   upload, chat, report             │
│         └── server/static  chat UI           │
├──────────────────────────────────────────────┤
│ engine/  llama.cpp GGUF runtime              │
│          model tiers + download manager      │
│          hardware detection                  │
├──────────────────────────────────────────────┤
│ core/    ingestion · ChromaDB · embeddings   │
│          RAG + persona · map-reduce analysis │
│          DOCX/PPTX/PDF renderers · SQLite    │
│          (engagements + chat history)        │
└──────────────────────────────────────────────┘
```

- `core/` is the battle-tested RAG backend, reused as a library (same API,
  same report schema, same offline test suite - run with 'python -m pytest desktop/tests/'.
- `engine/` replaces Ollama with in-process llama.cpp; models are Qwen3.5
  Q4_K_M GGUFs pulled from Hugging Face with resume support.
- `server/` adds the UI-facing API (model picker, slash commands) and the
  chat interface (streaming, markdown tables, engagement sidebar, report
  generation from chat).

## Engagements

Documents, chat grounding, chat history, and reports are scoped to a
persistent **engagement** (a client + a piece of work). Create/switch/close
them with sidebar buttons or slash commands (`/new-engagement Client ::
Name`, `/engagements`, `/use <id>`, `/whoami`, `/close-engagement`,
`/report [docx|pptx|pdf]`).

Everything survives restarts — including the conversation: chat turns are
stored per engagement (newest 500) and restored automatically when you
reopen the app or switch back. **Clear chat** (top bar) deletes the saved
transcript for the active engagement; uploaded documents and reports are
kept. Asking for a report in chat ("generate a pdf report") generates the
real file into the reports folder and replies with a download link.

## Headless / server mode

```bash
python -m server.app --port 8757     # same UI at http://127.0.0.1:8757
```

## What this is / isn't

- IS: a document- and config-review advisor that maps findings to
  recognized frameworks and produces consultant-style deliverables.
- ISN'T: a malware sandbox, network scanner, or PCAP deep-inspection tool.
  The persona says so if asked.

Privacy: everything — models, documents, chat history, reports — stays in
`%APPDATA%\Fortis` (or `~/.local/share/Fortis`). Nothing is sent anywhere;
there are no telemetry or cloud calls.

## Repo layout

```
fortis/
├── setup.ps1 / setup.sh       # one-command setup + launch
├── core/                      # RAG backend (lib): ingestion, Chroma, RAG,
│   │                          # map-reduce analysis, report renderers,
│   │                          # report intent, engagement/chat store
│   ├── frameworks/            # NIST/OWASP/CIS/… seed corpus + PDF loader
│   └── reports/               # docx/pptx/pdf renderers + schema
├── engine/                    # llama.cpp runtime, GGUF tiers, hw detection
├── server/                    # FastAPI app, UI API, static chat UI
├── desktop/app.py             # pywebview launcher
├── desktop/tests/             # offline integration suite (no GPU/network)
├── training/                  # workshop guides + lab docs
└── openwebui/                 # Open WebUI container (optional chat UI)
```
