import json
import re
import requests
import pandas as pd
import streamlit as st
from ppv_module import detect_active_engine, analyze_spot_buys, escape_dollars

# ---------------------------------------------------------
# INITIALIZE AGENT CHAT MEMORY (EMOJI-FREE ENTERPRISE COPY)
# ---------------------------------------------------------
def init_agent_state():
    if "agent_messages" not in st.session_state:
        st.session_state.agent_messages = [
            {
                "role": "assistant",
                "content": (
                    "**NexusEMS AI Co-Pilot Online.** Issue natural-language commands to create ECO scenarios, "
                    "add sister-plant stock or BPAs, bridge MES shortages to Spot Buy PPV, or generate executive briefings.\n\n"
                    "**Example Commands:**\n"
                    "- *\"Bridge CAP-8821 to Spot Buy PPV\"*\n"
                    "- *\"Create a new RoHS Ban ECO replacing SNS-5010 (Cost $35, 300 on-hand, 100 ASN, 200 open PO, 50 aftermarket) with SNS-5099 (Cost $38, 8 days lead time) for WO-2050 on ADAS-Lidar-Module building 500 units starting in 2 days for 5 days at $3,500/day downtime\"*\n"
                    "- *\"Add 200 excess units of SNS-5099 at ORG-MI1 for $38 in 1 day, add BPA-5099 for SNS-5099 from Bosch at $38 in 8 days, and summarize\"*"
                )
            }
        ]

# ---------------------------------------------------------
# 3-TIER INTENT & JSON TOOL-CALL EXTRACTOR
# ---------------------------------------------------------
SYSTEM_TOOL_PROMPT = """You are an Enterprise Supply Chain & Procurement AI Co-Pilot. Extract user instructions into a strict JSON list of tool actions.
Return ONLY valid JSON with key "actions" (a list of objects) and "reply_tone" (short string). No markdown fences, no commentary.

Supported tools and exact schemas:
1. {"tool": "bridge_eco", "old_part": "CAP-8821"}
   - Use when user wants to send/bridge an ECO item's shortage from Module 01 to Module 02 Spot Buy PPV Queue.
2. {"tool": "add_interorg", "mpn": "CAP-9010", "source_org": "ORG-MI1", "org_location": "Troy Assembly, MI", "excess_qty": 400, "transfer_unit_cost": 14.50, "transit_days": 1}
   - Use when user wants to add or update intercompany/sister-plant excess inventory.
3. {"tool": "add_bpa", "bpa_id": "BPA-4310", "mpn": "CAP-9010", "supplier": "Kemet Automotive", "contract_price": 14.50, "lead_time_days": 6}
   - Use when user wants to add or update an active Blanket Purchase Agreement (BPA). Put vendor name in "supplier", NOT in "description".
4. {"tool": "add_spot_pr", "req_id": "PR-90201", "mpn": "CAP-9010", "description": "Urgent Spot Buy", "qty": 500, "daily_burn_rate": 100, "need_by_days": 3, "standard_cost": 14.50, "spot_supplier": "Spot Broker", "spot_unit_price": 25.00}
   - Use when user wants to add or update a spot buy requisition.
5. {"tool": "summarize", "scope": "all"}
   - Use when user asks for a summary, status, savings report, or explanation of ECO or PPV numbers.
6. {"tool": "create_eco_scenario", "old_part": "SNS-5010", "old_desc": "LiDAR Optical Sensor Rev A", "new_part": "SNS-5099", "new_desc": "LiDAR Optical Sensor Rev B (RoHS)", "commodity": "Sensors", "eco_reason": "RoHS Ban", "old_cost": 35.0, "new_cost": 38.0, "on_hand": 300, "asn_qty": 100, "open_po": 200, "aftermarket_qty": 50, "new_lead_time": 8, "work_order": "WO-2050", "parent_assembly": "ADAS-Lidar-Module", "customer": "Apex Motors", "build_qty": 500, "starts_in_days": 2, "duration_days": 5, "downtime_per_day": 3500}
   - Use when user introduces a brand-new ECO item, replacement part, and/or MES Work Order scenario. Valid eco_reason values: "Cost Optimization", "Safety Defect", "RoHS Ban", "Expired Shelf Life".
7. {"tool": "run_qa", "scope": "all"}
   - Use when user asks to run QA diagnostics, verify system health, audit data integrity, or check test cases.

If the user gives multiple instructions in one prompt, output multiple objects in "actions" in logical order."""
def _extract_json_block(raw_text):
    cleaned = raw_text.strip()
    if "```" in cleaned:
        cleaned = re.sub(r"^```(?:json)?|```$", "", cleaned, flags=re.MULTILINE).strip()
    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if match:
        return json.loads(match.group(0))
    return json.loads(cleaned)

def _python_fallback_parser(user_text):
    """Tier 3 deterministic parser so offline mode works with zero API/Ollama."""
    txt = user_text.strip()
    low = txt.lower()
    actions = []

    # 1. Detect ECO Bridge command
    if "bridge" in low or "send shortage" in low or "route" in low:
        part_match = re.search(r"\b([A-Z]{2,4}-\d{3,5})\b", txt.upper())
        if part_match:
            actions.append({"tool": "bridge_eco", "old_part": part_match.group(1)})

    # 2. Detect Add Inter-Org Stock command
    if "interorg" in low or "inter-org" in low or "excess" in low or "transfer" in low:
        mpn_m = re.search(r"\b(?!ORG-|BPA-|PR-|WO-)([A-Z0-9]{2,6}-[A-Z0-9-]{2,12})\b", txt.upper())
        org_m = re.search(r"\b(ORG-[A-Z0-9]+)\b", txt.upper())
        qty_m = re.search(r"(?:qty|quantity|units?|add)\s*[:=]?\s*(\d+)", low)
        cost_m = re.search(r"(?:cost|price|for|\$)\s*[:=]?\s*\$?\s*(\d+(?:\.\d+)?)", low)
        days_m = re.search(r"(\d+)\s*day", low)
        if mpn_m and qty_m:
            actions.append({
                "tool": "add_interorg",
                "mpn": mpn_m.group(1),
                "source_org": org_m.group(1) if org_m else "ORG-MI1",
                "org_location": "Sister Plant Hub",
                "excess_qty": int(qty_m.group(1)),
                "transfer_unit_cost": float(cost_m.group(1)) if cost_m else 10.0,
                "transit_days": int(days_m.group(1)) if days_m else 2
            })

    # 3. Detect Add BPA command
    if "bpa" in low or "contract" in low or "blanket" in low:
        bpa_m = re.search(r"\b(BPA-\d+)\b", txt.upper())
        for_mpn_m = re.search(r"\bfor\s+([A-Z0-9]{2,6}-[A-Z0-9-]{2,12})\b", txt, flags=re.IGNORECASE)
        any_mpn_m = re.search(r"\b(?!BPA-|ORG-|PR-|WO-)([A-Z0-9]{2,6}-[A-Z0-9-]{2,12})\b", txt.upper())
        chosen_mpn = for_mpn_m.group(1).upper() if for_mpn_m else (any_mpn_m.group(1) if any_mpn_m else None)

        sup_m = re.search(r"\bfrom\s+([A-Za-z0-9 &.-]+?)(?=\s+(?:at|for|with|in|\$|\d)|,|$)", txt, flags=re.IGNORECASE)
        bpa_sub = txt[txt.lower().find("bpa"):] if "bpa" in low else txt
        price_m = re.search(r"(?:price|cost|at|\$)\s*[:=]?\s*\$?\s*(\d+(?:\.\d+)?)", bpa_sub.lower())
        days_m = re.search(r"(\d+)\s*day", bpa_sub.lower())

        if chosen_mpn:
            actions.append({
                "tool": "add_bpa",
                "bpa_id": bpa_m.group(1) if bpa_m else "BPA-4999",
                "mpn": chosen_mpn,
                "supplier": sup_m.group(1).strip() if sup_m else "Authorized Supplier",
                "contract_price": float(price_m.group(1)) if price_m else 10.0,
                "lead_time_days": int(days_m.group(1)) if days_m else 5
            })

    # 4. Detect Add Spot Requisition command
    if ("spot" in low or "requisition" in low or "pr-" in low) and "bridge" not in low:
        pr_m = re.search(r"\b(PR-[A-Z0-9-]+)\b", txt.upper())
        mpn_m = re.search(r"\b(?!PR-|BPA-|ORG-|WO-)([A-Z0-9]{2,6}-[A-Z0-9-]{2,12})\b", txt.upper())
        qty_m = re.search(r"(?:qty|quantity|units?)\s*[:=]?\s*(\d+)", low)
        days_m = re.search(r"(\d+)\s*day", low)
        prices = re.findall(r"\$\s*(\d+(?:\.\d+)?)", low)
        if mpn_m and qty_m:
            std_c = float(prices[0]) if len(prices) >= 1 else 10.0
            spot_p = float(prices[1]) if len(prices) >= 2 else round(std_c * 1.6, 2)
            actions.append({
                "tool": "add_spot_pr",
                "req_id": pr_m.group(1) if pr_m else f"PR-{pd.Timestamp.now().strftime('%H%M%S')}",
                "mpn": mpn_m.group(1),
                "description": f"Agent Spot Request ({mpn_m.group(1)})",
                "qty": int(qty_m.group(1)),
                "daily_burn_rate": max(1, int(int(qty_m.group(1)) / 5)),
                "need_by_days": int(days_m.group(1)) if days_m else 3,
                "standard_cost": std_c,
                "spot_supplier": "Spot Market Broker",
                "spot_unit_price": spot_p
            })
    # 4b. Detect Run QA command
    if "qa" in low or "diagnostic" in low or "audit" in low or "verify" in low:
        actions.append({"tool": "run_qa", "scope": "all"})

    # 5. Default or explicit summary
    if not actions or "summar" in low or "status" in low or "report" in low or "saving" in low:
        actions.append({"tool": "summarize", "scope": "all"})

    return {"actions": actions, "source": "Tier 3: Python Deterministic Parser"}

def parse_agent_intent(user_text, engine_mode):
    full_prompt = f"{SYSTEM_TOOL_PROMPT}\n\nUser instruction: {user_text}"

    # Tier 1: Gemini Cloud API (supports AQ. and AIza keys)
    if engine_mode == "cloud":
        try:
            api_key = st.secrets["GEMINI_API_KEY"].strip()
            url = "https://googleapis.com"
            headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
            payload = {"contents": [{"parts": [{"text": full_prompt}]}]}
            r = requests.post(url, headers=headers, json=payload, timeout=15)
            if r.status_code == 200:
                raw = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                parsed = _extract_json_block(raw)
                parsed["source"] = "Tier 1: Gemini Cloud API (gemini-2.5-flash)"
                return parsed
        except Exception:
            pass

    # Tier 2: Local Ollama on MacBook
    if engine_mode.startswith("ollama:"):
        model_name = engine_mode.split(":", 1)[1]
        try:
            r = requests.post(
                "http://localhost:11434/api/generate",
                json={"model": model_name, "prompt": full_prompt, "stream": False},
                timeout=20
            )
            if r.status_code == 200:
                raw = r.json().get("response", "")
                parsed = _extract_json_block(raw)
                parsed["source"] = f"Tier 2: Local Ollama ({model_name})"
                return parsed
        except Exception:
            pass

    # Tier 3: Offline Python Fallback
    return _python_fallback_parser(user_text)
# ---------------------------------------------------------
# DETERMINISTIC TOOL EXECUTION & EXECUTIVE SUMMARIZER
# ---------------------------------------------------------
def _bridge_eco_part_to_ppv(old_pn):
    """Calculates uncovered MES shortage for an ECO part and adds it to Module 02 Spot Queue."""
    old_pn = str(old_pn).strip().upper()
    im = st.session_state.item_master
    wos = st.session_state.bom_mes_schedule.copy()

    match = im[im["Part_Number"].str.upper() == old_pn]
    if match.empty:
        return f"[NOT FOUND] Part `{old_pn}` was not found in the ECO Item Master."

    old_row = match.iloc[0]
    new_pn = str(old_row["Replacement_Part"]).strip()
    new_match = im[im["Part_Number"].str.upper() == new_pn.upper()]
    if not new_match.empty:
        new_row = new_match.iloc[0]
        new_eta = float(new_row["Lead_Time_Days"])
        new_on_hand = int(new_row["On_Hand_Qty"])
        new_desc = str(new_row["Description"])
        new_cost = float(new_row["Unit_Cost"])
    else:
        new_eta = 7.0
        new_on_hand = 0
        new_desc = f"Replacement Part {new_pn}"
        new_cost = float(old_row["Unit_Cost"])

    eco_reason = str(old_row["ECO_Reason"])
    committed = int(old_row["On_Hand_Qty"]) + int(old_row["Inbound_ASN_Qty"])
    stock_pool = 0 if eco_reason in ("Safety Defect", "RoHS Ban") else committed

    wos["Total_Req"] = wos["Qty_Per_Assembly"] * wos["WO_Build_Qty"]
    part_wos = wos[wos["Component_Part"].str.upper() == old_pn].sort_values("Starts_In_Days")

    total_shortage = 0
    earliest_start = 999
    peak_burn = 50

    for _, wo in part_wos.iterrows():
        wo_start = float(wo["Starts_In_Days"])
        wo_dur = float(wo["Duration_Days"])
        wo_req = int(wo["Total_Req"])
        daily_burn = wo_req / wo_dur if wo_dur > 0 else wo_req
        earliest_start = min(earliest_start, int(wo_start))
        peak_burn = max(peak_burn, int(round(daily_burn)))

        gap_days = 0.0 if new_on_hand >= wo_req else max(0.0, min(wo_dur, new_eta - wo_start))
        needed_gap = gap_days * daily_burn
        covered = min(stock_pool, needed_gap)
        stock_pool -= covered
        total_shortage += int(round(max(0.0, needed_gap - covered)))

    if total_shortage <= 0:
        return f"[INFO] `{old_pn}` -> `{new_pn}` has **0 uncovered shortage units** (no Spot Buy PR needed)."

    new_req_id = f"PR-ECO-{new_pn.split('-')[-1]}"
    est_spot = round(new_cost * 1.85, 2)
    need_days = earliest_start if earliest_start < 999 else 2

    new_pr = pd.DataFrame([{
        "Req_ID": new_req_id,
        "Free_Text_Description": f"[ECO Bridge] {new_desc} ({eco_reason})",
        "Requested_MPN": new_pn,
        "Qty": total_shortage,
        "Daily_Burn_Rate": peak_burn,
        "Need_By_Days": max(1, need_days),
        "Standard_Cost": new_cost,
        "Spot_Supplier": "Urgent Spot Broker Quote",
        "Spot_Unit_Price": est_spot,
        "Buyer_Reason": f"Agent ECO Bridge: {old_pn}->{new_pn}"
    }])

    existing = st.session_state.spot_data[st.session_state.spot_data["Req_ID"] != new_req_id]
    st.session_state.spot_data = pd.concat([new_pr, existing], ignore_index=True)
    st.session_state.suite_nav_index = 1
    return (
        f"[BRIDGED] **`{old_pn}` -> `{new_pn}`:** Created **`{new_req_id}`** for **{total_shortage:,} units** "
        f"(Need-By: **{need_days}d**, Std Cost: **${new_cost:.2f}**, Spot Quote: **${est_spot:.2f}**) and switched to Module 02."
    )

def execute_agent_actions(parsed_plan, engine_mode):
    logs = []
    did_mutate = False

    for act in parsed_plan.get("actions", []):
        tool = act.get("tool", "")

        if tool == "bridge_eco":
            msg = _bridge_eco_part_to_ppv(act.get("old_part", ""))
            logs.append(msg)
            if msg.startswith("[BRIDGED]"):
                did_mutate = True

        elif tool == "add_interorg":
            mpn = str(act.get("mpn", "UNKNOWN")).strip().upper()
            org = str(act.get("source_org", "ORG-MI1")).strip().upper()
            loc = str(act.get("org_location", "Sister Plant Hub")).strip()
            qty = int(float(act.get("excess_qty", 0)))
            cost = float(act.get("transfer_unit_cost", 0.0))
            days = int(float(act.get("transit_days", 2)))

            df = st.session_state.interorg_data.copy()
            mask = (df["MPN"].astype(str).str.upper() == mpn) & (df["Source_Org"].astype(str).str.upper() == org)
            new_row = pd.DataFrame([{
                "Item_Number": mpn,
                "MPN": mpn,
                "Source_Org": org,
                "Org_Location": loc,
                "Excess_Qty": qty,
                "Transfer_Unit_Cost": cost,
                "Transit_Lead_Time_Days": days
            }])
            st.session_state.interorg_data = pd.concat([df[~mask], new_row], ignore_index=True)
            st.session_state.suite_nav_index = 1
            did_mutate = True
            logs.append(f"[UPDATED] **Inter-Org Stock:** `{mpn}` at **{org}** ({loc}) -> **{qty:,} units** @ **${cost:.2f}/unit** ({days}d transit).")

        elif tool == "add_bpa":
            bpa_id = str(act.get("bpa_id", "BPA-4999")).strip().upper()
            mpn = str(act.get("mpn", "UNKNOWN")).strip().upper()
            sup = str(act.get("supplier", "")).strip()
            raw_desc = str(act.get("description", "")).strip()

            if (not sup or sup in ("Authorized Supplier", "Authorized Contract Supplier")) and raw_desc and len(raw_desc.split()) <= 3:
                sup = raw_desc
                raw_desc = ""
            if not sup:
                sup = "Authorized Supplier"

            im_match = st.session_state.item_master[st.session_state.item_master["Part_Number"].str.upper() == mpn]
            if not raw_desc:
                desc = str(im_match.iloc[0]["Description"]) if not im_match.empty else f"Contracted Part {mpn}"
            else:
                desc = raw_desc

            price = float(act.get("contract_price", 0.0))
            days = int(float(act.get("lead_time_days", 5)))

            df = st.session_state.bpa_data.copy()
            mask = df["MPN"].astype(str).str.upper() == mpn
            new_row = pd.DataFrame([{
                "BPA_ID": bpa_id,
                "Item_Number": mpn,
                "Description": desc,
                "MPN": mpn,
                "Contract_Supplier": sup,
                "Contract_Price": price,
                "Lead_Time_Days": days
            }])
            st.session_state.bpa_data = pd.concat([df[~mask], new_row], ignore_index=True)
            st.session_state.suite_nav_index = 1
            did_mutate = True
            logs.append(f"[UPDATED] **Active BPA:** **{bpa_id}** for `{mpn}` ({sup}) -> **${price:.2f}/unit**, **{days}d** lead time.")
        elif tool == "add_spot_pr":
            req_id = str(act.get("req_id", f"PR-{pd.Timestamp.now().strftime('%H%M%S')}")).strip().upper()
            mpn = str(act.get("mpn", "UNKNOWN")).strip().upper()
            desc = str(act.get("description", f"Spot Request {mpn}")).strip()
            qty = int(float(act.get("qty", 100)))
            burn = int(float(act.get("daily_burn_rate", max(1, qty // 5))))
            days = int(float(act.get("need_by_days", 3)))
            std_c = float(act.get("standard_cost", 10.0))
            sup = str(act.get("spot_supplier", "Spot Broker")).strip()
            spot_p = float(act.get("spot_unit_price", round(std_c * 1.5, 2)))

            df = st.session_state.spot_data.copy()
            mask = df["Req_ID"].astype(str).str.upper() == req_id
            new_row = pd.DataFrame([{
                "Req_ID": req_id,
                "Free_Text_Description": desc,
                "Requested_MPN": mpn,
                "Qty": qty,
                "Daily_Burn_Rate": burn,
                "Need_By_Days": days,
                "Standard_Cost": std_c,
                "Spot_Supplier": sup,
                "Spot_Unit_Price": spot_p,
                "Buyer_Reason": "Entered via AI Supply Chain Co-Pilot"
            }])
            st.session_state.spot_data = pd.concat([new_row, df[~mask]], ignore_index=True)
            st.session_state.suite_nav_index = 1
            did_mutate = True
            logs.append(f"[ADDED] **Spot Requisition `{req_id}`:** `{mpn}` (**{qty:,} units**, Need-By: **{days}d**, Std: **${std_c:.2f}**, Spot: **${spot_p:.2f}**).")

        elif tool == "create_eco_scenario":
            old_pn = str(act.get("old_part", "NEW-OLD-1")).strip().upper()
            old_desc = str(act.get("old_desc", f"Legacy Component {old_pn}")).strip()
            new_pn = str(act.get("new_part", "NEW-REV-2")).strip().upper()
            new_desc = str(act.get("new_desc", f"New Revision {new_pn}")).strip()
            comm = str(act.get("commodity", "Electronics")).strip()
            reason = str(act.get("eco_reason", "Cost Optimization")).strip()
            old_c = float(act.get("old_cost", 25.0))
            new_c = float(act.get("new_cost", 22.0))
            oh = int(float(act.get("on_hand", 200)))
            asn = int(float(act.get("asn_qty", 100)))
            opo = int(float(act.get("open_po", 150)))
            am = int(float(act.get("aftermarket_qty", 50)))
            eta = int(float(act.get("new_lead_time", 7)))

            wo_id = str(act.get("work_order", f"WO-{pd.Timestamp.now().strftime('%H%M')}")).strip().upper()
            parent = str(act.get("parent_assembly", "EV-Control-Unit")).strip()
            cust = str(act.get("customer", "Apex Motors")).strip()
            b_qty = int(float(act.get("build_qty", 400)))
            s_days = int(float(act.get("starts_in_days", 2)))
            d_days = int(float(act.get("duration_days", 4)))
            dt_cost = float(act.get("downtime_per_day", 2500.0))

            im = st.session_state.item_master.copy()
            im = im[~im["Part_Number"].isin([old_pn, new_pn])]
            new_items = pd.DataFrame([
                {
                    "Part_Number": old_pn, "Description": old_desc, "Commodity": comm,
                    "Status": "Active (Old)", "Replacement_Part": new_pn, "ECO_Reason": reason,
                    "On_Hand_Qty": oh, "Inbound_ASN_Qty": asn, "Confirmed_PO_Qty": opo,
                    "Unit_Cost": old_c, "Aftermarket_Reserve": am, "Lead_Time_Days": 0
                },
                {
                    "Part_Number": new_pn, "Description": new_desc, "Commodity": comm,
                    "Status": "Pending Cutover (New)", "Replacement_Part": "-", "ECO_Reason": "-",
                    "On_Hand_Qty": 0, "Inbound_ASN_Qty": 1000, "Confirmed_PO_Qty": 1200,
                    "Unit_Cost": new_c, "Aftermarket_Reserve": 0, "Lead_Time_Days": eta
                }
            ])
            st.session_state.item_master = pd.concat([new_items, im], ignore_index=True)

            wos = st.session_state.bom_mes_schedule.copy()
            wos = wos[wos["Work_Order"] != wo_id]
            new_wo = pd.DataFrame([{
                "Work_Order": wo_id, "Parent_Assembly": parent, "Customer": cust,
                "Component_Part": old_pn, "Qty_Per_Assembly": 1, "WO_Build_Qty": b_qty,
                "Starts_In_Days": s_days, "Duration_Days": d_days, "Downtime_Cost_Per_Day": dt_cost
            }])
            st.session_state.bom_mes_schedule = pd.concat([new_wo, wos], ignore_index=True)

            st.session_state.suite_nav_index = 0
            did_mutate = True
            logs.append(
                f"[CREATED] **New ECO Scenario (`{old_pn}` -> `{new_pn}` | {reason}):**\n"
                f"- **Legacy Stock:** {oh:,} On-Hand + {asn:,} ASN ({opo:,} Open PO) @ **${old_c:.2f}/unit**\n"
                f"- **Replacement Part (`{new_pn}`):** **${new_c:.2f}/unit**, ETA **{eta} days**\n"
                f"- **MES Work Order (`{wo_id}`):** {b_qty:,} units of `{parent}` starting in **{s_days} days** ({d_days}d duration, **${dt_cost:,.0f}/day** downtime)."
            )
        elif tool == "run_qa":
            from qa_module import run_core_regression_checks, run_live_session_audits
            core_df = run_core_regression_checks()
            live_df, _ = run_live_session_audits()
            st.session_state.qa_core = core_df
            st.session_state.suite_nav_index = 2
            did_mutate = True

            c_pass = int(core_df["Result"].astype(str).str.contains("PASS").sum())
            l_pass = int(live_df["Status"].astype(str).str.contains("PASS").sum())
            total_checks = len(core_df) + len(live_df)
            total_passed = c_pass + l_pass
            status_tag = "VERIFIED (100% PASS)" if total_passed == total_checks else "ATTENTION REQUIRED"

            logs.append(
                f"[QA AUDIT] **System Diagnostics — {status_tag} ({total_passed}/{total_checks} Passed):**\n"
                f"- **Core Engine Regression:** {c_pass}/{len(core_df)} passed\n"
                f"- **Live Session Data Integrity:** {l_pass}/{len(live_df)} passed\n"
                f"- Switched workspace to **Module 03 | QA Diagnostics & Audit**."
            )

        elif tool == "summarize":
            analyzed = analyze_spot_buys(
                st.session_state.spot_data,
                st.session_state.bpa_data,
                st.session_state.interorg_data,
                ppv_threshold_pct=5
            )
            if not analyzed.empty:
                gross_ppv = analyzed["Unfavorable_PPV_$"].sum()
                saved_ppv = analyzed["Preventable_PPV_$"].sum()
                net_ppv = gross_ppv - saved_ppv
                flagged = int((analyzed["Status"] != "Auto-Approve").sum())
                top_row = analyzed.sort_values(by="Preventable_PPV_$", ascending=False).iloc[0]
                logs.append(
                    f"**Spot Buy PPV Executive Summary ({len(analyzed)} PRs | {flagged} Flagged):**\n"
                    f"- **Gross Unfavorable PPV:** `${gross_ppv:,.2f}`\n"
                    f"- **AI Preventable PPV Savings:** `${saved_ppv:,.2f}`\n"
                    f"- **Net Residual PPV:** `${net_ppv:,.2f}`\n"
                    f"- **Top Mitigation Opportunity:** `{top_row['Req_ID']}` (`{top_row['MPN']}`) — **{top_row['Status']}** saving **`${top_row['Preventable_PPV_$']:,.2f}`** ({top_row['Action_Plan']})."
                )
            if "last_summary" in st.session_state and not st.session_state.last_summary.empty:
                eco_df = st.session_state.last_summary
                logs.append(
                    f"**ECO Digital Twin Executive Summary ({len(eco_df)} Active Items):**\n"
                    f"- **Combined Hard Cutover Cost:** `${eco_df['Hard_Cutover_Cost ($)'].sum():,.2f}`\n"
                    f"- **Combined Recommended Cost:** `${eco_df['Rolling_Cutover_Cost ($)'].sum():,.2f}`\n"
                    f"- **Net ECO Cutover Savings Unlocked:** `${eco_df['Net_Savings ($)'].sum():,.2f}`"
                )

    source_badge = parsed_plan.get("source", "AI Co-Pilot")
    final_reply = "\n\n".join(logs) + f"\n\n*Executed via {source_badge}*"
    return escape_dollars(final_reply), did_mutate

# ---------------------------------------------------------
# PERSISTENT SPOTLIGHT AI CO-PILOT PANEL (OPEN BY DEFAULT)
# ---------------------------------------------------------
def render_agent_bar():
    engine_label, engine_mode = detect_active_engine()
    accent_hex = st.session_state.get("brand_accent", "#1D4ED8")

    st.markdown(
        f"""
        <style>
            div[data-testid="stExpander"] {{
                border: 1.5px solid {accent_hex} !important;
                border-radius: 10px !important;
                box-shadow: 0 3px 12px rgba(15, 23, 42, 0.06) !important;
                margin-bottom: 1.1rem !important;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.expander(f"AI SUPPLY CHAIN CO-PILOT — Natural Language Command Center ({engine_label})", expanded=True):
        st.caption("Execute multi-step ECO creation, shortage bridging, BPA/Inter-Org updates, or executive briefings without switching tabs.")

        q1, q2, q3, q4 = st.columns(4)
        quick_cmd = None
        if q1.button("Bridge CAP-8821 Shortage", use_container_width=True):
            quick_cmd = "Bridge CAP-8821 to Spot Buy PPV"
        if q2.button("Add CAP-9010 Inter-Org", use_container_width=True):
            quick_cmd = "Add interorg stock for CAP-9010 at ORG-MI1 (Troy Assembly, MI), qty 400, cost $14.50, transit 1 day"
        if q3.button("Add CAP-9010 BPA", use_container_width=True):
            quick_cmd = "Add BPA-4310 for CAP-9010 from Kemet Automotive at $14.50 with 6 days lead time"
        if q4.button("Run Executive Briefing", use_container_width=True):
            quick_cmd = "Summarize current ECO and Spot Buy PPV savings"

        chat_container = st.container(height=210)
        with chat_container:
            for msg in st.session_state.agent_messages:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        with st.form("agent_input_form", clear_on_submit=True):
            c_in, c_btn, c_clr = st.columns([5, 1, 0.8])
            user_prompt = c_in.text_input(
                "Command Input",
                placeholder="Type an instruction (e.g., Bridge CAP-8821, add 400 units of CAP-9010 at ORG-MI1 for $14.50 in 1 day, and summarize)...",
                label_visibility="collapsed"
            )
            submitted = c_btn.form_submit_button("Execute", type="primary", use_container_width=True)
            cleared = c_clr.form_submit_button("Clear", use_container_width=True)

        if cleared:
            st.session_state.agent_messages = st.session_state.agent_messages[:1]
            st.rerun()

        active_prompt = quick_cmd if quick_cmd else (user_prompt.strip() if submitted and user_prompt.strip() else None)

        if active_prompt:
            st.session_state.agent_messages.append({"role": "user", "content": escape_dollars(active_prompt)})
            parsed_plan = parse_agent_intent(active_prompt, engine_mode)
            reply_text, did_mutate = execute_agent_actions(parsed_plan, engine_mode)
            st.session_state.agent_messages.append({"role": "assistant", "content": reply_text})
            st.rerun()
