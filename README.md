# NexusEMS | Supply Chain & Procurement Decision Suite

An enterprise-grade **PLM × ERP × MES Cutover Digital Twin & Pre-PO Spot Buy PPV Prevention Suite** built with **Python, Streamlit, Scikit-Learn (TF-IDF), Plotly, and a 3-Tier Conversational AI Co-Pilot (Google Gemini Cloud API → Local Ollama LLM → Offline Deterministic Rules)**.

Designed for Electronics Manufacturing Services (EMS) and automotive electronics operations, **NexusEMS** bridges engineering change management and strategic sourcing into a single closed-loop workspace—controlled by a natural-language AI Co-Pilot that executes structured tool calls while keeping every financial calculation 100% deterministic.

---

## Business Problem & Closed-Loop Value

In high-mix electronics manufacturing, Engineering Change Orders (ECOs)—driven by cost optimizations, RoHS environmental bans, MSL shelf-life expirations, and safety recalls—frequently create sudden component shortages on scheduled Manufacturing Execution System (MES) work orders.

Without cross-functional synchronization:
1. **PLM & Production Planners** either scrap usable legacy stock prematurely (Hard Cutover) or suffer severe line-down penalties waiting for replacement parts.
2. **Procurement Buyers** react to urgent MES shortages with maverick spot buys at **100%–300% markups** over ERP Standard Cost, eroding gross margin before finance sees the variance.

### How the Suite Works Together (Closed-Loop Workflow)
1. **Conversational Entry or Direct UI Input (`agent_module.py` / `app.py`):** Planners and buyers either use the interactive tables or issue natural-language commands in the persistent **AI Supply Chain Co-Pilot** to create ECOs, update BPAs/inter-org stock, bridge shortages, or run QA audits.
2. **Module 01 — ECO Impact Digital Twin (`eco_module.py`):** Evaluates Hard Cutover (Option A), Rolling Phase-In/Out (Option B), Shelf-Life Bake/Rework (Option C), and Mandatory Compliance Cutovers (Option D) across multi-BOM MES schedules—quantifying scrap, carrying, PO cancellation, and line-down costs.
3. **Cross-Module Shortage Bridge (`eco_module.py` -> `ppv_module.py`):** Detects uncovered MES cutover shortages and routes the exact deficit and daily burn rate directly into the Spot Buy PPV Queue (`PR-ECO-XXXX`) prior to PO release.
4. **Module 02 — Spot Buy PPV Cockpit (`ppv_module.py`):** Intercepts high-variance spot requisitions before PO release, optimizes volume splits across **Sister-Plant Inter-Org Excess Stock**, **TF-IDF Matched Blanket Purchase Agreements (BPAs)**, and **MRP Daily Burn-Rate Spot Bridges**, and drafts role-specific emails with broker confidentiality guardrails.
5. **Module 03 — Unified QA Diagnostics & Live Business-Case Auditor (`qa_module.py`):** Runs **8 Core Engine Regression Assertions (`QA-01`–`QA-08`)**, **5 Live Session Data Integrity Audits (`LIVE-01`–`LIVE-05`)**, and an interactive **Custom Business-Case QA Builder** to verify math, lead-time gates, and commercial redaction rules automatically.

---

## Hybrid Deterministic + 3-Tier AI Architecture

| Layer | Module / Component | Core Responsibilities |
| :--- | :--- | :--- |
| **1. Conversational Co-Pilot** | **AI Supply Chain Co-Pilot (`agent_module.py`)** | • Parses multi-step natural language into strict JSON tool calls (`create_eco_scenario`, `bridge_eco`, `add_interorg`, `add_bpa`, `add_spot_pr`, `run_qa`, `summarize`)<br>• Eliminates manual multi-tab data entry<br>• Generates cross-module executive briefings |
| **2. Presentation & UX** | **NexusEMS Unified Shell (`app.py`)** | • Multi-surface Theme & Brand Accent Studio (`Executive Light`, `Midnight Navy`, `Obsidian Slate` + 4 brand accents)<br>• High-contrast accessible dark mode & mobile-responsive CSS layout<br>• User-selectable 2D/3D Plotly analytics across Modules 01 & 02 |
| **3. Deterministic Core** | **Python, Pandas & Scikit-Learn Engines** | • Exact ECO scrap, RTV credit, carrying, PO cancel & downtime math<br>• TF-IDF cosine similarity (`>= 35%`) for free-text-to-BPA catalog matching<br>• MRP daily burn-rate split optimization & broker data redaction |
| **4. Quality Assurance** | **Automated QA & Audit Suite (`qa_module.py`)** | • Core engine regression suite + live `st.session_state` integrity checks<br>• Quantity conservation & confidentiality leak scanning<br>• User-defined `PASS / FAIL` scenario assertion builder |
| **5. AI Inference Waterfall** | **Resilient 3-Tier Execution Engine** | • **Tier 1 (Google Gemini Cloud API):** `gemini-2.5-flash` via `x-goog-api-key` header (supports `AQ.` & `AIza` keys)<br>• **Tier 2 (Local Ollama LLM):** Zero-cloud-cost local inference on macOS/Linux (`localhost:11434`, e.g., `gemma4:e2b`)<br>• **Tier 3 (Offline Python Rules):** Deterministic regex parser & templates with 100% uptime |
---

## Key Supply Chain & Financial Formulas

### Module 01: ECO Cutover & Line-Down Math
* **Committed Physical Stock:** `On_Hand_Qty + Inbound_ASN_Qty`
* **Confirmed PO Cancel Penalty:** `Confirmed_PO_Qty × Unit_Cost × (PO_Cancel_Fee_% / 100)`
* **MES Work Order Gap Days:** `max(0, min(WO_Duration, Replacement_ETA - WO_Start_Day))`
* **Rolling Cutover Consumption:** `min(Committed_Stock, sum(Gap_Days × Daily_Burn_Rate))`
* **Net Cutover Savings Unlocked:** `max(0, Hard_Cutover_Total - Recommended_Strategy_Total)`

### Module 02: Spot Buy PPV & MRP Burn-Rate Split Math
* **Gross Unfavorable PPV ($):** `max(0, (Spot_Unit_Price - Standard_Cost) × Qty)`
* **Policy Materiality Filter:** Requisitions with `0% < PPV% <= Auto-Approve Threshold` (default `5.0%`) are auto-approved; items above threshold trigger 3-gate mitigation:
  1. **Gate 1 — Inter-Org Excess Consumption:** Allocates matching MPNs from sister plants where `Transit_Lead_Time_Days <= Need_By_Days`.
  2. **Gate 2 — Active BPA Flip:** Matches free-text descriptions/MPNs via TF-IDF cosine similarity (`>= 35%`) and routes remaining quantity to the BPA when `BPA_Lead_Time_Days <= Need_By_Days`.
  3. **Gate 3 — MRP Daily Burn-Rate Bridge:** When `BPA_Lead_Time_Days > Need_By_Days`, computes the exact urgent bridge volume required to prevent line stoppage:
     `Urgent_Bridge_Qty = min(Remaining_Qty, (BPA_Lead_Time - Need_By_Days) × Daily_Burn_Rate)`

---

## End-to-End Case Study: RoHS ECO (`SNS-5010 -> SNS-5099`)

Using the AI Co-Pilot to simulate a mandatory **RoHS Ban** replacing legacy sensor `SNS-5010` (`$35.00`) with `SNS-5099` (`$38.00`, 8-day lead time) on Work Order `WO-2050` (`500 units` starting in 2 days at `$3,500/day` downtime):

| Execution Stage | Action Taken | Financial & Operational Impact |
| :--- | :--- | :--- |
| **1. ECO Compliance Gate** | `SNS-5010` blocked from shop floor (`RoHS Ban`); 50 units diverted to legacy spares | Flags **5-day MES gap (500 units short)** representing **$17,500.00** in line-down exposure |
| **2. Cross-Module Bridge** | Routed 500-unit shortage to Module 02 as `PR-ECO-5099` (`$70.30` spot quote vs. `$38.00` std cost) | Captures **$16,150.00** Gross Unfavorable PPV exposure prior to PO release |
| **3. 3-Gate Split Mitigation** | Allocated **200 units** from `ORG-MI1` (`$38.00`, 1d transit) + negotiated **300 urgent bridge units** down to `$43.70/unit` | Eliminates **$14,440.00** in Unfavorable PPV + **$17,500.00** in downtime (**$31,940.00 total value protected**) |

---

## Commercial Confidentiality Guardrails

Outbound communications enforce strict role-based data boundaries:
* **External Spot Brokers:** Receive *only* the requested MPN, quantity, delivery window, and target counter-offer price. Internal Standard Costs, BPA contract IDs, and sister-plant inventory levels are completely redacted.
* **Internal Planners & BPA Suppliers:** Receive full contract IDs, plant codes, transfer costs, and MRP urgency context required for execution.
---

## Master QA & Regression Test Case Specification (Module 03)

### Layer A: Core Engine Regression Suite (`QA-01` to `QA-08`)

| Test ID | Domain | Scenario & Input Parameters | Expected System Behavior & Math |
| :--- | :--- | :--- | :--- |
| **QA-01** | Policy Tolerance Gate | Default 5-PR spot queue with `5%` auto-approve threshold (`PR-90105` has `+2.4%` PPV) | Gross UPPV equals **`$8,780.00`**; 4 PRs flagged for mitigation; **`PR-90105`** is **`Auto-Approve`**. |
| **QA-02** | Hybrid Inter-Org + BPA | `PR-90101` (`25,000` caps, `7d` need-by); `ORG-MX1` has `15,000` (`4d` transit); `BPA-4012` has `5d` LT | Allocates **`15,000` Inter-Org** + **`10,000` BPA** (`0` Spot); saves **`$2,500.00`**. |
| **QA-03** | MRP Burn-Rate Split | `PR-90102` (`500` MCUs, `4d` need-by, `15/day` burn); `ORG-TX2` has `200` (`2d` transit); `BPA-4088` has `14d` LT | Allocates **`200` Inter-Org**; computes `10d gap × 15/day =` **`150` Spot Bridge** + **`150` BPA**. |
| **QA-04** | Transit Lead-Time Gate | Override `ORG-TX2` transit lead time to **`9 days`** against `PR-90102` (`4d` need-by) | Blocks slow transfer (**`0` Inter-Org units allocated**) to prevent line stoppage. |
| **QA-05** | Broker Confidentiality | Generate outbound emails for `PR-90102` (`Std Cost = $6.80`, `BPA-4088`, `Arrow Electronics`) | Redacts `$6.80`, `BPA-4088`, and `Arrow Electronics` from Spot Broker email; shows only target **`$7.82`**. |
| **QA-06** | ECO Safety RTV Gate | `CAP-8821` (`Safety Defect`, `1,600` committed @ `$12`, `80%` RTV, `500` open PO @ `25%`, `7d` WO gap) | Blocks rolling cutover; computes `$3,840` scrap + `$1,500` PO cancel + `$18,500` downtime = **`$23,840.00`**. |
| **QA-07** | AI Agent Offline Parser | Parse `"Add BPA-5099 for SNS-5099 from Bosch at $38 in 8 days"` via Tier 3 engine | Extracts `BPA-5099`, MPN `SNS-5099`, Supplier `Bosch`, Price `$38.00`, Lead Time `8 days`. |
| **QA-08** | Boundary Stability | Submit edge-case requisition with `Qty = 0` and `Standard_Cost = $0.00` | Handles gracefully as **`Auto-Approve`** with zero `ZeroDivisionError` exceptions. |

### Layer B: Live Session Integrity Audits (`LIVE-01` to `LIVE-05`)

| Audit ID | Target Dataset | Invariant Rule Validated |
| :--- | :--- | :--- |
| **LIVE-01** | `st.session_state.item_master` | Every `Active (Old)` part points to an existing `Replacement_Part` record in the Item Master. |
| **LIVE-02** | `st.session_state.bom_mes_schedule` | Every scheduled MES Work Order references a valid `Component_Part` with `Duration_Days > 0`. |
| **LIVE-03** | `st.session_state.spot_data` (All PRs) | **Quantity Conservation Law:** `Interorg_Qty + BPA_Qty + Spot_Qty == Requested_Qty` for every row. |
| **LIVE-04** | `interorg_data` & `bpa_data` | Zero Inter-Org or full BPA allocations violate the requisition's `Need_By_Days` window. |
| **LIVE-05** | Outbound Broker Emails | Zero leaks of internal `Standard_Cost` or `Matched_BPA` IDs across all active spot broker drafts. |

---

## Repository Structure

```text
ems-supply-chain-suite/
├── app.py              # Unified shell, Theme & Accent Studio, mobile CSS & AI Co-Pilot hook
├── eco_module.py       # Module 01: PLM-ERP-MES ECO Decision Cockpit & Shortage Bridge
├── ppv_module.py       # Module 02: Spot Buy PPV Prevention Cockpit & Role-Based Emails
├── agent_module.py     # Persistent 3-Tier Conversational AI Co-Pilot & Tool Executor
├── qa_module.py        # Module 03: Core Regression, Live Session Audits & Custom QA Builder
├── requirements.txt    # Python dependencies (streamlit, pandas, numpy, plotly, openpyxl, scikit-learn, requests)
└── README.md           # Project documentation, architecture & QA test specification
```

---

## Quickstart: Run Locally or Deploy on Streamlit Cloud

### 1. Local Installation
```bash
git clone https://github.com
cd ems-supply-chain-suite
pip install -r requirements.txt
python3 -m streamlit run app.py
```

### 2. Optional AI Engine Configuration
* **Tier 1 — Google Gemini Cloud API (Recommended for Streamlit Cloud):**
  Add your key to `.streamlit/secrets.toml` locally or **Settings -> Secrets** on Streamlit Community Cloud:
  ```toml
  GEMINI_API_KEY = "AQ.YourGeminiApiKeyHere"
  ```
* **Tier 2 — Local Ollama (100% Offline on macOS/Linux):**
  ```bash
  ollama pull gemma4:e2b
  ollama serve
  ```
* **Tier 3 — Offline Deterministic Mode:** Requires zero configuration and runs automatically if no API key or Ollama server is active.
