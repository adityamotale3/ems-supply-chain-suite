import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------------------------------------
# SYNTHETIC ELECTRONICS DATASETS (3 SEPARATE TABLES)
# ---------------------------------------------------------
def get_default_bpa_catalog():
    return pd.DataFrame([
        {
            "BPA_ID": "BPA-4012",
            "Item_Number": "CAP-0805-10UF",
            "Description": "CAPACITOR CERAMIC 10UF 25V X7R 0805 SMD REEL",
            "MPN": "GRM21BR61E106KA73L",
            "Contract_Supplier": "Murata Direct",
            "Contract_Price": 0.04,
            "Lead_Time_Days": 5
        },
        {
            "BPA_ID": "BPA-4088",
            "Item_Number": "MCU-STM32-F407",
            "Description": "MICROCONTROLLER 32-BIT ARM CORTEX-M4 1MB FLASH LQFP100",
            "MPN": "STM32F407VGT6",
            "Contract_Supplier": "Arrow Electronics",
            "Contract_Price": 6.80,
            "Lead_Time_Days": 14
        },
        {
            "BPA_ID": "BPA-4105",
            "Item_Number": "PCB-PWR-4L-V2",
            "Description": "BARE PCB 4-LAYER FR4 IMMERSION GOLD POWER CONVERTER REV B",
            "MPN": "PCB-8842-R2",
            "Contract_Supplier": "TTM Technologies",
            "Contract_Price": 11.50,
            "Lead_Time_Days": 10
        },
        {
            "BPA_ID": "BPA-4150",
            "Item_Number": "MOSFET-N-60V",
            "Description": "MOSFET N-CHANNEL 60V 30A SO-8 POWER PAK",
            "MPN": "BSC093N06NS5",
            "Contract_Supplier": "Infineon Authorized",
            "Contract_Price": 0.62,
            "Lead_Time_Days": 7
        },
        {
            "BPA_ID": "BPA-4201",
            "Item_Number": "CONN-USB-C-24P",
            "Description": "CONNECTOR USB TYPE-C RECEPTACLE 24-PIN RIGHT ANGLE SMD",
            "MPN": "12401832E402A",
            "Contract_Supplier": "Amphenol ICC",
            "Contract_Price": 0.85,
            "Lead_Time_Days": 6
        }
    ])

def get_default_interorg_stock():
    return pd.DataFrame([
        {
            "Item_Number": "CAP-0805-10UF",
            "MPN": "GRM21BR61E106KA73L",
            "Source_Org": "ORG-MX1",
            "Org_Location": "Guadalajara Plant, MX",
            "Excess_Qty": 15000,
            "Transfer_Unit_Cost": 0.04,
            "Transit_Lead_Time_Days": 4
        },
        {
            "Item_Number": "MCU-STM32-F407",
            "MPN": "STM32F407VGT6",
            "Source_Org": "ORG-TX2",
            "Org_Location": "El Paso Hub, TX",
            "Excess_Qty": 200,
            "Transfer_Unit_Cost": 6.85,
            "Transit_Lead_Time_Days": 2
        },
        {
            "Item_Number": "MOSFET-N-60V",
            "MPN": "BSC093N06NS5",
            "Source_Org": "ORG-MI1",
            "Org_Location": "Troy Assembly, MI",
            "Excess_Qty": 4000,
            "Transfer_Unit_Cost": 0.62,
            "Transit_Lead_Time_Days": 1
        },
        {
            "Item_Number": "CONN-USB-C-24P",
            "MPN": "12401832E402A",
            "Source_Org": "ORG-OH1",
            "Org_Location": "Columbus Distribution, OH",
            "Excess_Qty": 1200,
            "Transfer_Unit_Cost": 0.85,
            "Transit_Lead_Time_Days": 2
        }
    ])

def get_default_spot_queue():
    return pd.DataFrame([
        {
            "Req_ID": "PR-90101",
            "Free_Text_Description": "Ceramic Cap 10uF 25V 0805 X7R SMD",
            "Requested_MPN": "GRM21BR61E106KA73L",
            "Qty": 25000,
            "Daily_Burn_Rate": 2500,
            "Need_By_Days": 7,
            "Standard_Cost": 0.04,
            "Spot_Supplier": "Global Broker Supply",
            "Spot_Unit_Price": 0.14,
            "Buyer_Reason": "Non-catalog requisition entered by buyer"
        },
        {
            "Req_ID": "PR-90102",
            "Free_Text_Description": "ARM Cortex M4 32bit MCU LQFP100 1MB",
            "Requested_MPN": "STM32F407VGT6",
            "Qty": 500,
            "Daily_Burn_Rate": 15,
            "Need_By_Days": 4,
            "Standard_Cost": 6.80,
            "Spot_Supplier": "FastChip Independent",
            "Spot_Unit_Price": 12.50,
            "Buyer_Reason": "Contract supplier lead time 14 days too slow"
        },
        {
            "Req_ID": "PR-90103",
            "Free_Text_Description": "4-Layer FR4 Bare Board Power Converter ENIG",
            "Requested_MPN": "PCB-8842-R2",
            "Qty": 300,
            "Daily_Burn_Rate": 25,
            "Need_By_Days": 12,
            "Standard_Cost": 11.50,
            "Spot_Supplier": "QuickTurn Circuits",
            "Spot_Unit_Price": 18.00,
            "Buyer_Reason": "Buyer used informal board description"
        },
        {
            "Req_ID": "PR-90104",
            "Free_Text_Description": "N-Ch Mosfet 60V 30A SO8",
            "Requested_MPN": "BSC093N06NS5",
            "Qty": 2000,
            "Daily_Burn_Rate": 400,
            "Need_By_Days": 3,
            "Standard_Cost": 0.62,
            "Spot_Supplier": "Apex Component Brokers",
            "Spot_Unit_Price": 1.35,
            "Buyer_Reason": "Engineering prototype rush"
        },
        {
            "Req_ID": "PR-90105",
            "Free_Text_Description": "USB Type C 24P Right Angle Connector",
            "Requested_MPN": "12401832E402A",
            "Qty": 1000,
            "Daily_Burn_Rate": 100,
            "Need_By_Days": 8,
            "Standard_Cost": 0.85,
            "Spot_Supplier": "SpotTech Parts",
            "Spot_Unit_Price": 0.87,
            "Buyer_Reason": "Minor price variance within tolerance"
        }
    ])
def init_ppv_state():
    if "spot_data" not in st.session_state:
        st.session_state.spot_data = get_default_spot_queue()
    if "bpa_data" not in st.session_state:
        st.session_state.bpa_data = get_default_bpa_catalog()
    if "interorg_data" not in st.session_state:
        st.session_state.interorg_data = get_default_interorg_stock()

def escape_dollars(text):
    return str(text).replace("$", r"\$")

@st.cache_data(ttl=30)
def detect_active_engine():
    try:
        if "GEMINI_API_KEY" in st.secrets and st.secrets["GEMINI_API_KEY"].strip():
            return "Tier 1: Gemini Cloud API", "cloud"
    except Exception:
        pass

    try:
        resp = requests.get("http://localhost:11434/api/tags", timeout=1.5)
        if resp.status_code == 200:
            models = [m["name"] for m in resp.json().get("models", [])]
            chosen = models[0] if models else "gemma4:e2b"
            return f"Tier 2: Local Ollama ({chosen})", f"ollama:{chosen}"
    except Exception:
        pass

    return "Tier 3: Python Rules + TF-IDF (Offline)", "rules"

def call_llm_or_fallback(prompt, fallback_text, engine_mode):
    if engine_mode == "cloud":
        try:
            api_key = st.secrets["GEMINI_API_KEY"].strip()
            url = "https://googleapis.com"
            headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            r = requests.post(url, headers=headers, json=payload, timeout=15)
            if r.status_code == 200:
                text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                return escape_dollars(text), "Generated via Gemini Cloud API (gemini-2.5-flash)"
        except Exception:
            pass

    if engine_mode.startswith("ollama:"):
        model_name = engine_mode.split(":", 1)[1]
        try:
            r = requests.post(
                "http://localhost:11434/api/generate",
                json={"model": model_name, "prompt": prompt, "stream": False},
                timeout=18
            )
            if r.status_code == 200:
                text = r.json().get("response", "")
                if text.strip():
                    return escape_dollars(text), f"Generated via Local Ollama ({model_name})"
        except Exception:
            pass

    return escape_dollars(fallback_text), "Generated via Python Deterministic Rules Engine"

def build_action_communications(row_result, engine_mode):
    status = row_result["Status"]
    req_id = row_result["Req_ID"]
    desc = row_result["Item_Description"]
    mpn = row_result["MPN"]
    need_days = row_result["Need_By_Days"]

    interorg_qty = row_result["Interorg_Qty"]
    interorg_org = row_result["Interorg_Org"]
    interorg_loc = row_result["Interorg_Location"]
    interorg_cost = row_result["Interorg_Unit_Cost"]

    bpa_qty = row_result["BPA_Qty"]
    bpa_id = row_result["Matched_BPA"]
    bpa_supplier = row_result["BPA_Supplier"]
    bpa_price = row_result["BPA_Unit_Cost"]

    spot_qty = row_result["Spot_Qty"]
    spot_supplier = row_result["Spot_Supplier"]
    spot_quote = row_result["Spot_Price"]
    spot_target = row_result["Spot_Target_Price"]

    if status == "Auto-Approve":
        msg = (
            f"**No Mitigation Needed:** Requisition `{req_id}` is within the approved PPV policy threshold. "
            f"Proceed with standard PO release to **{spot_supplier}** for **{spot_qty:,} units** at **${spot_quote:.2f}/unit**."
        )
        return escape_dollars(msg), "Policy Rule Engine"

    sections = []
    prompt_parts = []

    if interorg_qty > 0:
        prompt_parts.append(
            f"1) Internal Inter-Org Transfer Request to {interorg_org} ({interorg_loc}) Materials Planner: "
            f"Request immediate transfer of {interorg_qty:,} units of {desc} (MPN: {mpn}) within {need_days} days to prevent external spot buy."
        )
        sections.append(
            f"**1. Internal Email -> {interorg_org} Inventory Planner ({interorg_loc})**\n"
            f"> **Subject:** Urgent Inter-Org Transfer Request – {mpn} ({interorg_qty:,} units)\n>\n"
            f"> Hi {interorg_org} Materials Team,\n>\n"
            f"> To avoid an external spot-buy PPV, please initiate an immediate Inter-Org Transfer Order for **{interorg_qty:,} units** "
            f"of **{desc}** (`{mpn}`) from **{interorg_loc}** at standard transfer cost (**${interorg_cost:.2f}/unit**) to arrive within **{need_days} days**.\n>\n"
            f"> Thanks,  \n> Supply Chain & Materials Management"
        )

    if bpa_qty > 0:
        step_bpa = 2 if interorg_qty > 0 else 1
        prompt_parts.append(
            f"{step_bpa}) Contract Release Email to {bpa_supplier} under {bpa_id}: "
            f"Confirm release of {bpa_qty:,} units of {desc} (MPN: {mpn}) at contracted price ${bpa_price:.2f}/unit."
        )
        sections.append(
            f"**{step_bpa}. Contract Release Email -> {bpa_supplier} ({bpa_id})**\n"
            f"> **Subject:** Blanket Release Order ({bpa_id}) – {mpn} ({bpa_qty:,} units)\n>\n"
            f"> Hi {bpa_supplier} Account Team,\n>\n"
            f"> Please confirm acceptance of a standard Blanket Release against **{bpa_id}** for **{bpa_qty:,} units** "
            f"of **{desc}** (`{mpn}`) at our agreed contract price of **${bpa_price:.2f}/unit**.\n>\n"
            f"> Best regards,  \n> Strategic Sourcing & Procurement"
        )

    if spot_qty > 0:
        step_num = (1 if interorg_qty > 0 else 0) + (1 if bpa_qty > 0 else 0) + 1
        prompt_parts.append(
            f"{step_num}) CONFIDENTIAL Spot Negotiation Email to {spot_supplier}: "
            f"Negotiate price down from ${spot_quote:.2f}/unit to target ${spot_target:.2f}/unit for {spot_qty:,} units needed in {need_days} days. "
            f"CRITICAL RULE: NEVER mention internal standard cost, BPA IDs, or contracted supplier names to the spot broker."
        )
        sections.append(
            f"**{step_num}. Confidential Spot Negotiation Email -> {spot_supplier} (Broker)**\n"
            f"> **Subject:** Immediate PO Award Review – {mpn} ({spot_qty:,} units)\n>\n"
            f"> Hi {spot_supplier} Sales Team,\n>\n"
            f"> We are prepared to award an immediate Purchase Order for **{spot_qty:,} units** of **{desc}** (`{mpn}`) "
            f"for delivery within **{need_days} days**.\n>\n"
            f"> Your quoted price of **${spot_quote:.2f}/unit** exceeds our market benchmark target for this volume. "
            f"If you can revise your quote to **${spot_target:.2f}/unit**, we can release the PO today.\n>\n"
            f"> Best regards,  \n> Procurement & Spot Sourcing Team"
        )

    fallback_combined = "\n\n---\n\n".join(sections)
    full_prompt = (
        "You are a Senior Electronics Procurement Specialist. Draft the exact required action email(s) below.\n"
        "STRICT CONFIDENTIALITY RULE: Never disclose internal Standard Cost, BPA contract numbers, or contracted supplier names in any email addressed to an external Spot Broker.\n\n"
        + "\n".join(prompt_parts)
    )
    return call_llm_or_fallback(full_prompt, fallback_combined, engine_mode)
# ---------------------------------------------------------
# DETERMINISTIC ENGINE: TF-IDF + PARTIAL INTER-ORG + MRP SPLIT
# ---------------------------------------------------------
def analyze_spot_buys(spot_df, bpa_df, interorg_df, ppv_threshold_pct):
    if spot_df.empty:
        return pd.DataFrame()

    has_bpa = not bpa_df.empty
    if has_bpa:
        bpa_corpus = (bpa_df["Description"].fillna("") + " " + bpa_df["MPN"].fillna("")).tolist()
        req_corpus = (spot_df["Free_Text_Description"].fillna("") + " " + spot_df["Requested_MPN"].fillna("")).tolist()
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        bpa_matrix = vectorizer.fit_transform(bpa_corpus)
        req_matrix = vectorizer.transform(req_corpus)
        sim_scores = cosine_similarity(req_matrix, bpa_matrix)

    results = []
    for idx, row in spot_df.iterrows():
        if pd.isna(row.get("Qty")) or pd.isna(row.get("Standard_Cost")) or pd.isna(row.get("Spot_Unit_Price")):
            continue

        qty = max(0, int(float(row["Qty"])))
        burn_rate = max(0.0, float(row.get("Daily_Burn_Rate", 0)))
        std_cost = max(0.0, float(row["Standard_Cost"]))
        spot_price = max(0.0, float(row["Spot_Unit_Price"]))
        need_days = max(1, int(float(row["Need_By_Days"])))
        req_mpn = str(row["Requested_MPN"]).strip()

        spot_total = spot_price * qty
        std_total = std_cost * qty
        unfav_ppv_dollars = max(0.0, spot_total - std_total)
        ppv_pct = ((spot_price - std_cost) / std_cost * 100) if std_cost > 0 else 0.0

        # Step 1: TF-IDF Match to Active BPA
        match_score = 0.0
        bpa_row = None
        if has_bpa:
            best_bpa_idx = sim_scores[idx].argmax()
            match_score = float(sim_scores[idx][best_bpa_idx]) * 100
            if match_score >= 35.0:
                bpa_row = bpa_df.iloc[best_bpa_idx]

        # Rule 1: Auto-Approve if within policy threshold
        if ppv_pct <= ppv_threshold_pct or qty == 0:
            results.append({
                "Req_ID": row["Req_ID"],
                "Status": "Auto-Approve",
                "Item_Description": row["Free_Text_Description"],
                "MPN": req_mpn,
                "Qty": qty,
                "Need_By_Days": need_days,
                "Std_Cost": std_cost,
                "Spot_Price": spot_price,
                "PPV%": round(ppv_pct, 1),
                "Unfavorable_PPV_$": round(unfav_ppv_dollars, 2),
                "Matched_BPA": bpa_row["BPA_ID"] if bpa_row is not None else "None",
                "TFIDF_Match_%": round(match_score, 1),
                "Interorg_Qty": 0,
                "Interorg_Org": "None",
                "Interorg_Location": "",
                "Interorg_Unit_Cost": 0.0,
                "BPA_Qty": 0,
                "BPA_Supplier": bpa_row["Contract_Supplier"] if bpa_row is not None else "None",
                "BPA_Unit_Cost": float(bpa_row["Contract_Price"]) if bpa_row is not None else 0.0,
                "Spot_Qty": qty,
                "Spot_Supplier": row["Spot_Supplier"],
                "Spot_Target_Price": spot_price,
                "Recommended_Unit_Cost": spot_price,
                "Preventable_PPV_$": 0.0,
                "Action_Plan": "Within PPV tolerance. Proceed with standard PO."
            })
            continue

        # Step 2: Check Intercompany Excess Inventory
        remaining_qty = qty
        interorg_qty = 0
        interorg_org = "None"
        interorg_loc = ""
        interorg_unit_cost = 0.0

        if not interorg_df.empty:
            clean_interorg = interorg_df.dropna(subset=["MPN", "Excess_Qty", "Transit_Lead_Time_Days"]).copy()
            matching_orgs = clean_interorg[
                (clean_interorg["MPN"].astype(str).str.strip().str.upper() == req_mpn.upper()) &
                (pd.to_numeric(clean_interorg["Excess_Qty"], errors="coerce").fillna(0) > 0) &
                (pd.to_numeric(clean_interorg["Transit_Lead_Time_Days"], errors="coerce").fillna(999) <= need_days)
            ].sort_values(by=["Transfer_Unit_Cost", "Transit_Lead_Time_Days"])

            if not matching_orgs.empty:
                best_org = matching_orgs.iloc[0]
                avail_excess = int(float(best_org["Excess_Qty"]))
                interorg_qty = min(remaining_qty, avail_excess)
                remaining_qty -= interorg_qty
                interorg_org = str(best_org["Source_Org"])
                interorg_loc = str(best_org["Org_Location"])
                interorg_unit_cost = float(best_org["Transfer_Unit_Cost"])

        # Step 3: Allocate Remaining Net Shortage to BPA and/or MRP Bridge Spot Buy
        bpa_qty = 0
        bpa_unit_cost = 0.0
        bpa_supplier = bpa_row["Contract_Supplier"] if bpa_row is not None else "None"
        spot_qty = 0
        spot_target_price = round(std_cost * 1.10, 2)

        if remaining_qty > 0:
            if bpa_row is not None and pd.notna(bpa_row.get("Lead_Time_Days")) and pd.notna(bpa_row.get("Contract_Price")):
                bpa_lead = int(float(bpa_row["Lead_Time_Days"]))
                bpa_unit_cost = float(bpa_row["Contract_Price"])
                if bpa_lead <= need_days:
                    bpa_qty = remaining_qty
                else:
                    lead_gap_days = bpa_lead - need_days
                    if burn_rate > 0:
                        bridge_needed = int(round(burn_rate * lead_gap_days))
                    else:
                        bridge_needed = round(remaining_qty * 0.25)
                    spot_qty = min(remaining_qty, max(1, bridge_needed))
                    bpa_qty = remaining_qty - spot_qty
                    spot_target_price = round(std_cost * 1.15, 2)
            else:
                spot_qty = remaining_qty
                spot_target_price = round(std_cost * 1.10, 2)

        plan_steps = []
        if interorg_qty > 0:
            plan_steps.append(f"Transfer {interorg_qty:,} units from {interorg_org} (${interorg_unit_cost:.2f}/unit)")
        if bpa_qty > 0:
            plan_steps.append(f"Order {bpa_qty:,} units on {bpa_row['BPA_ID']} (${bpa_unit_cost:.2f}/unit)")
        if spot_qty > 0:
            plan_steps.append(f"Spot buy {spot_qty:,} urgent bridge units (target ${spot_target_price:.2f}/unit)")

        if interorg_qty == qty:
            status = "Mitigate: Full Inter-Org Transfer"
        elif interorg_qty > 0 and bpa_qty > 0 and spot_qty == 0:
            status = "Mitigate: Hybrid Inter-Org + BPA"
        elif bpa_qty == qty:
            status = "Mitigate: Flip to BPA"
        elif spot_qty > 0 and (interorg_qty > 0 or bpa_qty > 0):
            status = "Mitigate: Split Order + Spot Bridge"
        else:
            status = "Hold: Spot Negotiation Required"

        mitigated_total = (
            (interorg_qty * interorg_unit_cost)
            + (bpa_qty * bpa_unit_cost)
            + (spot_qty * spot_target_price)
        )
        recommended_unit_cost = mitigated_total / qty if qty > 0 else 0.0
        avoided_ppv = max(0.0, spot_total - mitigated_total)

        results.append({
            "Req_ID": row["Req_ID"],
            "Status": status,
            "Item_Description": row["Free_Text_Description"],
            "MPN": req_mpn,
            "Qty": qty,
            "Need_By_Days": need_days,
            "Std_Cost": std_cost,
            "Spot_Price": spot_price,
            "PPV%": round(ppv_pct, 1),
            "Unfavorable_PPV_$": round(unfav_ppv_dollars, 2),
            "Matched_BPA": bpa_row["BPA_ID"] if bpa_row is not None else "None",
            "TFIDF_Match_%": round(match_score, 1),
            "Interorg_Qty": interorg_qty,
            "Interorg_Org": interorg_org,
            "Interorg_Location": interorg_loc,
            "Interorg_Unit_Cost": interorg_unit_cost,
            "BPA_Qty": bpa_qty,
            "BPA_Supplier": bpa_supplier,
            "BPA_Unit_Cost": bpa_unit_cost,
            "Spot_Qty": spot_qty,
            "Spot_Supplier": row["Spot_Supplier"],
            "Spot_Target_Price": spot_target_price,
            "Recommended_Unit_Cost": round(recommended_unit_cost, 2),
            "Preventable_PPV_$": round(avoided_ppv, 2),
            "Action_Plan": " -> ".join(plan_steps)
        })

    return pd.DataFrame(results)
# ---------------------------------------------------------
# MAIN PPV MODULE UI RENDERER
# ---------------------------------------------------------
def render_ppv_module():
    engine_label, engine_mode = detect_active_engine()
    accent_hex = st.session_state.get("brand_accent", "#1D4ED8")

    with st.sidebar:
        st.divider()
        st.markdown("#### AI Engine & Policy Controls")
        st.info(f"Active Engine: {engine_label}")
        ppv_threshold = st.slider("Auto-Approve PPV Threshold (%)", min_value=0, max_value=20, value=5)

        st.divider()
        st.markdown("#### Custom CSV Ingestion")
        up_spot = st.file_uploader("1. Spot Requisitions CSV", type=["csv"], key="up_spot")
        if up_spot is not None:
            st.session_state.spot_data = pd.read_csv(up_spot)

        up_bpa = st.file_uploader("2. Active BPA Catalog CSV", type=["csv"], key="up_bpa")
        if up_bpa is not None:
            st.session_state.bpa_data = pd.read_csv(up_bpa)

        up_interorg = st.file_uploader("3. Intercompany Excess Stock CSV", type=["csv"], key="up_interorg")
        if up_interorg is not None:
            st.session_state.interorg_data = pd.read_csv(up_interorg)

        if st.button("Reset PPV Tables to Default", use_container_width=True):
            st.session_state.spot_data = get_default_spot_queue()
            st.session_state.bpa_data = get_default_bpa_catalog()
            st.session_state.interorg_data = get_default_interorg_stock()
            st.rerun()

        with st.expander("Download Sample CSV Templates"):
            st.download_button(
                "Sample Spot Queue CSV",
                get_default_spot_queue().to_csv(index=False),
                file_name="sample_spot_queue.csv",
                mime="text/csv"
            )
            st.download_button(
                "Sample BPA Catalog CSV",
                get_default_bpa_catalog().to_csv(index=False),
                file_name="sample_bpa_catalog.csv",
                mime="text/csv"
            )
            st.download_button(
                "Sample Intercompany Excess CSV",
                get_default_interorg_stock().to_csv(index=False),
                file_name="sample_interorg_excess.csv",
                mime="text/csv"
            )

    analyzed_df = analyze_spot_buys(
        st.session_state.spot_data,
        st.session_state.bpa_data,
        st.session_state.interorg_data,
        ppv_threshold
    )

    st.subheader("Module 02 | Spot Buy PPV Prevention & Mitigation Cockpit")
    st.caption("Pre-PO variance interception using Inter-Org Excess Consumption, TF-IDF Contract Matching, MRP Burn-Rate Splits, and Confidential Negotiation Drafting.")

    if not analyzed_df.empty:
        total_spot_spend = (st.session_state.spot_data["Qty"] * st.session_state.spot_data["Spot_Unit_Price"]).sum()
        total_unfav_ppv = analyzed_df["Unfavorable_PPV_$"].sum()
        total_preventable_ppv = analyzed_df["Preventable_PPV_$"].sum()
        flagged_count = (analyzed_df["Status"] != "Auto-Approve").sum()
    else:
        total_spot_spend = total_unfav_ppv = total_preventable_ppv = flagged_count = 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Spot Buy Exposure", f"${total_spot_spend:,.2f}")
    c2.metric("Gross Unfavorable PPV", f"${total_unfav_ppv:,.2f}", delta=f"{flagged_count} Flagged PRs", delta_color="inverse")
    c3.metric("AI Preventable PPV Savings", f"${total_preventable_ppv:,.2f}", delta="Cost Avoidance")
    c4.metric("Net Residual PPV", f"${(total_unfav_ppv - total_preventable_ppv):,.2f}")

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs([
        "01 | PPV Action Queue & Co-Pilot",
        "02 | Interactive PPV Analytics",
        "03 | Edit Requisitions, BPAs & Stock",
        "04 | Formula & Architecture Audit"
    ])

    with tab1:
        st.markdown("#### Mitigation Evaluation Queue")
        if analyzed_df.empty:
            st.info("No requisitions in the queue. Add rows in Tab 03 or reset default data in the sidebar.")
        else:
            st.dataframe(
                analyzed_df[[
                    "Req_ID", "Status", "Item_Description", "Qty", "Need_By_Days",
                    "Std_Cost", "Spot_Price", "PPV%", "Unfavorable_PPV_$",
                    "Interorg_Qty", "BPA_Qty", "Spot_Qty", "Preventable_PPV_$"
                ]],
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Req_ID": st.column_config.TextColumn("PR ID"),
                    "Item_Description": st.column_config.TextColumn("Description"),
                    "Qty": st.column_config.NumberColumn("Qty", format="%d"),
                    "Need_By_Days": st.column_config.NumberColumn("Need-By (d)", format="%d"),
                    "Std_Cost": st.column_config.NumberColumn("Std Cost", format="$%.2f"),
                    "Spot_Price": st.column_config.NumberColumn("Spot Quote", format="$%.2f"),
                    "PPV%": st.column_config.NumberColumn("PPV %", format="%.1f%%"),
                    "Unfavorable_PPV_$": st.column_config.NumberColumn("Gross UPPV", format="$%.2f"),
                    "Interorg_Qty": st.column_config.NumberColumn("Inter-Org", format="%d"),
                    "BPA_Qty": st.column_config.NumberColumn("BPA Qty", format="%d"),
                    "Spot_Qty": st.column_config.NumberColumn("Spot Qty", format="%d"),
                    "Preventable_PPV_$": st.column_config.NumberColumn("Savings", format="$%.2f"),
                }
            )

            st.divider()
            st.markdown("#### Buyer Execution & Confidential Communication Co-Pilot")
            selected_req = st.selectbox(
                "Select a Requisition to Inspect & Generate Action Emails:",
                analyzed_df["Req_ID"].tolist(),
                format_func=lambda x: f"{x} — {analyzed_df.loc[analyzed_df['Req_ID']==x, 'Item_Description'].values[0]} ({analyzed_df.loc[analyzed_df['Req_ID']==x, 'Status'].values[0]})"
            )

            sel_row = analyzed_df[analyzed_df["Req_ID"] == selected_req].iloc[0]

            col_left, col_right = st.columns([1, 1.3])
            with col_left:
                st.markdown("**Deterministic Allocation Breakdown**")
                st.write(f"**Decision Status:** `{sel_row['Status']}`")
                st.write(f"**TF-IDF Contract Match:** `{sel_row['Matched_BPA']}` (**{sel_row['TFIDF_Match_%']}%** similarity)")
                st.write(f"**Sourcing Split:** `{sel_row['Interorg_Qty']:,}` Inter-Org | `{sel_row['BPA_Qty']:,}` BPA | `{sel_row['Spot_Qty']:,}` Spot")
                st.write(f"**Initial Spot Total:** ${(sel_row['Spot_Price'] * sel_row['Qty']):,.2f}")
                st.write(f"**Mitigated Total:** ${(sel_row['Recommended_Unit_Cost'] * sel_row['Qty']):,.2f}")
                st.success(f"**Projected Cost Avoidance:** ${sel_row['Preventable_PPV_$']:,.2f}")
                st.info(escape_dollars(f"**Execution Plan:** {sel_row['Action_Plan']}"))

            with col_right:
                st.markdown("**Role-Specific Action & Negotiation Emails**")
                comm_text, source_note = build_action_communications(sel_row, engine_mode)
                st.markdown(comm_text)
                st.caption(f"{source_note} • Commercial Confidentiality Guardrail Active")

    with tab2:
        st.markdown("#### Customizable Spot Buy PPV Analytics")
        if analyzed_df.empty:
            st.info("No data available to plot.")
        else:
            v_col1, v_col2 = st.columns([2, 1])
            chart_choice = v_col1.selectbox(
                "Select Visualization Type:",
                [
                    "Grouped Bar: Initial Spot Spend vs. Mitigated Spend by PR",
                    "Horizontal Bar: Preventable PPV Savings Ranking by PR",
                    "Donut Chart: Total Unit Sourcing Allocation Mix (Inter-Org vs. BPA vs. Spot)"
                ]
            )
            palette_choice = v_col2.selectbox(
                "Chart Color Scheme:",
                ["Brand Accent & Slate", "Corporate Teal & Navy", "High-Contrast Executive"]
            )

            if palette_choice == "Brand Accent & Slate":
                c_pair = ["#94A3B8", accent_hex]
                c_trio = [accent_hex, "#0F172A", "#D97706"]
            elif palette_choice == "Corporate Teal & Navy":
                c_pair = ["#64748B", "#0D9488"]
                c_trio = ["#0D9488", "#1E3A8A", "#F59E0B"]
            else:
                c_pair = ["#DC2626", "#16A34A"]
                c_trio = ["#2563EB", "#16A34A", "#DC2626"]

            plot_df = analyzed_df.copy()
            plot_df["Initial_Spend"] = plot_df["Spot_Price"] * plot_df["Qty"]
            plot_df["Mitigated_Spend"] = plot_df["Recommended_Unit_Cost"] * plot_df["Qty"]

            if "Grouped Bar" in chart_choice:
                fig = go.Figure(data=[
                    go.Bar(name="Initial Spot Spend ($)", x=plot_df["Req_ID"], y=plot_df["Initial_Spend"], marker_color=c_pair[0]),
                    go.Bar(name="Mitigated Spend ($)", x=plot_df["Req_ID"], y=plot_df["Mitigated_Spend"], marker_color=c_pair[1]),
                ])
                fig.update_layout(barmode="group", title="Initial Spot Spend vs. Mitigated Spend ($)", yaxis_title="USD ($)")
                st.plotly_chart(fig, use_container_width=True)

            elif "Horizontal Bar" in chart_choice:
                ranked = plot_df.sort_values(by="Preventable_PPV_$", ascending=True)
                fig = px.bar(
                    ranked,
                    x="Preventable_PPV_$",
                    y="Req_ID",
                    orientation="h",
                    text_auto="$.2f",
                    title="Preventable PPV Savings by Requisition ($)",
                    color_discrete_sequence=[c_pair[1]]
                )
                fig.update_layout(xaxis_title="Preventable PPV Savings ($)", yaxis_title="Requisition ID")
                st.plotly_chart(fig, use_container_width=True)

            else:
                totals = {
                    "Sourcing Channel": ["Inter-Org Transfer", "Contract BPA Release", "Urgent Spot Bridge"],
                    "Total Units": [
                        int(plot_df["Interorg_Qty"].sum()),
                        int(plot_df["BPA_Qty"].sum()),
                        int(plot_df["Spot_Qty"].sum()),
                    ]
                }
                fig = px.pie(
                    pd.DataFrame(totals),
                    names="Sourcing Channel",
                    values="Total Units",
                    hole=0.48,
                    title="Total Volume Allocation Across Sourcing Channels",
                    color_discrete_sequence=c_trio
                )
                st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.markdown("#### Interactive Spot Requisition Editor")
        st.caption("Edit any cell or click '+' at the bottom to add a row, then click Save below to update the Action Queue.")
        edited_spot = st.data_editor(
            st.session_state.spot_data,
            num_rows="dynamic",
            use_container_width=True,
            key="spot_editor"
        )
        if st.button("Save Spot Requisition Changes", type="primary"):
            st.session_state.spot_data = edited_spot.reset_index(drop=True)
            st.success("Spot Requisitions updated.")

        st.divider()
        st.markdown("#### Intercompany Excess Inventory")
        edited_interorg = st.data_editor(
            st.session_state.interorg_data,
            num_rows="dynamic",
            use_container_width=True,
            key="interorg_editor"
        )
        if st.button("Save Intercompany Stock Changes", type="primary"):
            st.session_state.interorg_data = edited_interorg.reset_index(drop=True)
            st.success("Intercompany Excess Stock saved.")

        st.divider()
        st.markdown("#### Active Blanket Purchase Agreements (BPAs)")
        edited_bpa = st.data_editor(
            st.session_state.bpa_data,
            num_rows="dynamic",
            use_container_width=True,
            key="bpa_editor"
        )
        if st.button("Save BPA Catalog Changes", type="primary"):
            st.session_state.bpa_data = edited_bpa.reset_index(drop=True)
            st.success("BPA Catalog saved.")

    with tab4:
        st.markdown("#### End-to-End Supply Chain & AI Rules Architecture")
        st.write("1. **Gross Unfavorable PPV ($):** max(0, (Spot_Unit_Price - Standard_Cost) × Qty)")
        st.write("2. **PPV %:** ((Spot_Unit_Price - Standard_Cost) / Standard_Cost) × 100")
        st.write("3. **Gate 1 (Policy Tolerance):** Auto-approve if PPV % <= Auto-Approve Threshold.")
        st.write("4. **Gate 2 (Intercompany Excess Inventory):** Check matching MPN across sister plants where Transit_Lead_Time_Days <= Need_By_Days. Consume all available excess stock first (partial or full).")
        st.write("5. **Gate 3 (Contracted BPA):** Match free-text description + MPN via TF-IDF cosine similarity (>= 35%). Route remaining net shortage to BPA if BPA Lead_Time_Days <= Need_By_Days.")
        st.write("6. **Gate 4 (MRP Burn-Rate Split):** Compute urgent bridge quantity as Daily_Burn_Rate × (BPA_Lead_Time - Need_By_Days) when BPA lead time exceeds Need_By_Days.")
        st.write("7. **Confidential Communication Routing:** Internal Planner for Inter-Org transfers, BPA Supplier for contract releases, and confidential counter-offer for Spot Brokers.")
