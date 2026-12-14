import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

def init_eco_state():
    if "item_master" not in st.session_state:
        st.session_state.item_master = pd.DataFrame([
            {"Part_Number": "PCB-1234", "Description": "Main Logic Board Rev A", "Commodity": "PCB", "Status": "Active (Old)", "Replacement_Part": "PCB-4321", "ECO_Reason": "Cost Optimization", "On_Hand_Qty": 500, "Inbound_ASN_Qty": 200, "Confirmed_PO_Qty": 300, "Unit_Cost": 50.00, "Aftermarket_Reserve": 150, "Lead_Time_Days": 0},
            {"Part_Number": "PCB-4321", "Description": "Main Logic Board Rev B", "Commodity": "PCB", "Status": "Pending Cutover (New)", "Replacement_Part": "-", "ECO_Reason": "-", "On_Hand_Qty": 0, "Inbound_ASN_Qty": 1200, "Confirmed_PO_Qty": 1500, "Unit_Cost": 42.00, "Aftermarket_Reserve": 0, "Lead_Time_Days": 7},
            {"Part_Number": "PCB-1290", "Description": "Power Distribution PCB Rev A", "Commodity": "PCB", "Status": "Active (Old)", "Replacement_Part": "PCB-4390", "ECO_Reason": "Cost Optimization", "On_Hand_Qty": 350, "Inbound_ASN_Qty": 100, "Confirmed_PO_Qty": 150, "Unit_Cost": 95.00, "Aftermarket_Reserve": 75, "Lead_Time_Days": 0},
            {"Part_Number": "PCB-4390", "Description": "Power Distribution PCB Rev B", "Commodity": "PCB", "Status": "Pending Cutover (New)", "Replacement_Part": "-", "ECO_Reason": "-", "On_Hand_Qty": 0, "Inbound_ASN_Qty": 900, "Confirmed_PO_Qty": 1000, "Unit_Cost": 81.00, "Aftermarket_Reserve": 0, "Lead_Time_Days": 9},
            {"Part_Number": "CAP-8821", "Description": "High-Temp Capacitor 100uF", "Commodity": "Passives", "Status": "Active (Old)", "Replacement_Part": "CAP-9010", "ECO_Reason": "Safety Defect", "On_Hand_Qty": 1200, "Inbound_ASN_Qty": 400, "Confirmed_PO_Qty": 500, "Unit_Cost": 12.00, "Aftermarket_Reserve": 200, "Lead_Time_Days": 0},
            {"Part_Number": "CAP-9010", "Description": "Automotive Grade Cap 100uF", "Commodity": "Passives", "Status": "Pending Cutover (New)", "Replacement_Part": "-", "ECO_Reason": "-", "On_Hand_Qty": 100, "Inbound_ASN_Qty": 2000, "Confirmed_PO_Qty": 3000, "Unit_Cost": 14.50, "Aftermarket_Reserve": 0, "Lead_Time_Days": 6},
            {"Part_Number": "CON-3109", "Description": "24-Pin Harness Connector (Leaded)", "Commodity": "Connectors", "Status": "Active (Old)", "Replacement_Part": "CON-3150", "ECO_Reason": "RoHS Ban", "On_Hand_Qty": 800, "Inbound_ASN_Qty": 100, "Confirmed_PO_Qty": 200, "Unit_Cost": 18.00, "Aftermarket_Reserve": 350, "Lead_Time_Days": 0},
            {"Part_Number": "CON-3150", "Description": "24-Pin Harness Connector (RoHS)", "Commodity": "Connectors", "Status": "Pending Cutover (New)", "Replacement_Part": "-", "ECO_Reason": "-", "On_Hand_Qty": 50, "Inbound_ASN_Qty": 1000, "Confirmed_PO_Qty": 1500, "Unit_Cost": 19.00, "Aftermarket_Reserve": 0, "Lead_Time_Days": 10},
            {"Part_Number": "MCU-7710", "Description": "32-Bit ARM Microcontroller (MSL-3)", "Commodity": "Semiconductors", "Status": "Active (Old)", "Replacement_Part": "MCU-7780", "ECO_Reason": "Expired Shelf Life", "On_Hand_Qty": 450, "Inbound_ASN_Qty": 50, "Confirmed_PO_Qty": 100, "Unit_Cost": 65.00, "Aftermarket_Reserve": 80, "Lead_Time_Days": 0},
            {"Part_Number": "MCU-7780", "Description": "32-Bit ARM Microcontroller Rev 2", "Commodity": "Semiconductors", "Status": "Pending Cutover (New)", "Replacement_Part": "-", "ECO_Reason": "-", "On_Hand_Qty": 0, "Inbound_ASN_Qty": 800, "Confirmed_PO_Qty": 1000, "Unit_Cost": 62.00, "Aftermarket_Reserve": 0, "Lead_Time_Days": 9},
            {"Part_Number": "IC-4402", "Description": "CAN Transceiver Chip", "Commodity": "Semiconductors", "Status": "Active (Old)", "Replacement_Part": "IC-4499", "ECO_Reason": "Cost Optimization", "On_Hand_Qty": 300, "Inbound_ASN_Qty": 0, "Confirmed_PO_Qty": 400, "Unit_Cost": 85.00, "Aftermarket_Reserve": 100, "Lead_Time_Days": 0},
            {"Part_Number": "IC-4499", "Description": "CAN Transceiver Chip Gen-2", "Commodity": "Semiconductors", "Status": "Pending Cutover (New)", "Replacement_Part": "-", "ECO_Reason": "-", "On_Hand_Qty": 0, "Inbound_ASN_Qty": 600, "Confirmed_PO_Qty": 800, "Unit_Cost": 71.00, "Aftermarket_Reserve": 0, "Lead_Time_Days": 6},
        ])

    if "bom_mes_schedule" not in st.session_state:
        st.session_state.bom_mes_schedule = pd.DataFrame([
            {"Work_Order": "WO-1001", "Parent_Assembly": "EV-Inverter-Gen3", "Customer": "Apex Motors", "Component_Part": "PCB-1234", "Qty_Per_Assembly": 1, "WO_Build_Qty": 400, "Starts_In_Days": 2, "Duration_Days": 4, "Downtime_Cost_Per_Day": 2500},
            {"Work_Order": "WO-1002", "Parent_Assembly": "EV-Charger-Onboard", "Customer": "VoltAuto", "Component_Part": "PCB-1234", "Qty_Per_Assembly": 1, "WO_Build_Qty": 350, "Starts_In_Days": 5, "Duration_Days": 4, "Downtime_Cost_Per_Day": 2200},
            {"Work_Order": "WO-1009", "Parent_Assembly": "EV-Inverter-Gen3", "Customer": "Apex Motors", "Component_Part": "PCB-1290", "Qty_Per_Assembly": 1, "WO_Build_Qty": 400, "Starts_In_Days": 3, "Duration_Days": 5, "Downtime_Cost_Per_Day": 2500},
            {"Work_Order": "WO-1003", "Parent_Assembly": "EV-Inverter-Gen3", "Customer": "Apex Motors", "Component_Part": "CAP-8821", "Qty_Per_Assembly": 2, "WO_Build_Qty": 600, "Starts_In_Days": 1, "Duration_Days": 5, "Downtime_Cost_Per_Day": 2500},
            {"Work_Order": "WO-1004", "Parent_Assembly": "ADAS-Radar-ECU", "Customer": "NovaDrive", "Component_Part": "CAP-8821", "Qty_Per_Assembly": 1, "WO_Build_Qty": 400, "Starts_In_Days": 4, "Duration_Days": 3, "Downtime_Cost_Per_Day": 3000},
            {"Work_Order": "WO-1005", "Parent_Assembly": "ADAS-Radar-ECU", "Customer": "NovaDrive", "Component_Part": "CON-3109", "Qty_Per_Assembly": 1, "WO_Build_Qty": 500, "Starts_In_Days": 3, "Duration_Days": 5, "Downtime_Cost_Per_Day": 3000},
            {"Work_Order": "WO-1006", "Parent_Assembly": "Body-Control-Module", "Customer": "Apex Motors", "Component_Part": "CON-3109", "Qty_Per_Assembly": 1, "WO_Build_Qty": 400, "Starts_In_Days": 8, "Duration_Days": 4, "Downtime_Cost_Per_Day": 1800},
            {"Work_Order": "WO-1007", "Parent_Assembly": "Infotainment-HeadUnit", "Customer": "VoltAuto", "Component_Part": "MCU-7710", "Qty_Per_Assembly": 1, "WO_Build_Qty": 450, "Starts_In_Days": 1, "Duration_Days": 6, "Downtime_Cost_Per_Day": 2000},
            {"Work_Order": "WO-1008", "Parent_Assembly": "ADAS-Radar-ECU", "Customer": "NovaDrive", "Component_Part": "IC-4402", "Qty_Per_Assembly": 1, "WO_Build_Qty": 250, "Starts_In_Days": 8, "Duration_Days": 3, "Downtime_Cost_Per_Day": 3000},
        ])

def render_eco_module():
    st.subheader("Module 01 | PLM-ERP-MES Engineering Change Order (ECO) Decision Cockpit")
    st.caption(
        "Enterprise cutover simulator featuring Oracle-style Item Master search, multi-BOM MES schedule tracing, transparent audit math, and customizable 2D/3D risk analytics."
    )

    st.sidebar.divider()
    st.sidebar.markdown("#### ERP Financial & Plant Rules")
    po_cancel_fee_pct = st.sidebar.slider("Vendor PO Cancellation Fee (%)", 0, 100, 25, 5, help="Penalty charged by suppliers to cancel confirmed unshipped POs.")
    carrying_cost_pct = st.sidebar.slider("Annual Shelf Carrying Cost (%)", 5, 40, 20, 1, help="Annual cost of holding excess stock in storage.")
    months_on_shelf = st.sidebar.slider("Expected Months on Shelf", 1, 24, 6, help="Months surplus inventory sits before write-off or secondary use.")
    rtv_recovery_pct = st.sidebar.slider("Safety Defect RTV Credit (%)", 0, 100, 80, 5, help="Return-to-Vendor supplier warranty credit percentage on Safety defects.")
    bake_rework_cost = st.sidebar.number_input("Shelf-Life Bake/Rework ($/unit)", 0.0, 50.0, 3.5, 0.5, help="Per-unit cost to dry-bake or re-qualify expired shelf-life parts.")

    st.sidebar.divider()
    st.sidebar.markdown("#### ERP / PLM Data Integration")
    uploaded_file = st.sidebar.file_uploader("Upload Item Master (.xlsx or .csv)", type=["xlsx", "csv"], key="eco_upload")
    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith(".csv"):
                st.session_state.item_master = pd.read_csv(uploaded_file)
            else:
                st.session_state.item_master = pd.read_excel(uploaded_file)
            st.sidebar.success("Item Master loaded from file.")
        except Exception as e:
            st.sidebar.error(f"Error reading file: {e}")
    def evaluate_eco_part(old_pn):
        old_row = st.session_state.item_master[st.session_state.item_master["Part_Number"] == old_pn].iloc[0]
        new_pn = old_row["Replacement_Part"]
        new_match = st.session_state.item_master[st.session_state.item_master["Part_Number"] == new_pn]
        if not new_match.empty:
            new_row = new_match.iloc[0]
            new_part_eta = float(new_row["Lead_Time_Days"])
            new_on_hand = int(new_row["On_Hand_Qty"])
            new_desc = str(new_row["Description"])
            new_unit_cost = float(new_row["Unit_Cost"])
        else:
            new_part_eta = 7.0
            new_on_hand = 0
            new_desc = f"Replacement Part {new_pn}"
            new_unit_cost = float(old_row["Unit_Cost"])

        on_hand = int(old_row["On_Hand_Qty"])
        asn_qty = int(old_row["Inbound_ASN_Qty"])
        open_po = int(old_row["Confirmed_PO_Qty"])
        committed_stock = on_hand + asn_qty
        old_cost = float(old_row["Unit_Cost"])
        po_cancel_cost = open_po * old_cost * (po_cancel_fee_pct / 100.0)
        aftermarket_qty = int(old_row["Aftermarket_Reserve"])
        eco_reason = str(old_row["ECO_Reason"])

        wos_all = st.session_state.bom_mes_schedule.copy()
        wos_all["Total_Component_Req"] = wos_all["Qty_Per_Assembly"] * wos_all["WO_Build_Qty"]
        part_wos = wos_all[wos_all["Component_Part"] == old_pn].sort_values("Starts_In_Days")

        hard_downtime_cost = 0.0
        hard_downtime_days = 0.0
        roll_downtime_cost = 0.0
        roll_downtime_days = 0.0
        stock_pool = committed_stock
        used_in_prod = 0
        total_uncovered_units = 0
        earliest_wo_start = 999
        avg_daily_burn = 0.0

        for _, wo in part_wos.iterrows():
            wo_start = float(wo["Starts_In_Days"])
            wo_dur = float(wo["Duration_Days"])
            wo_req = int(wo["Total_Component_Req"])
            dt_rate = float(wo["Downtime_Cost_Per_Day"])
            daily_burn = wo_req / wo_dur if wo_dur > 0 else wo_req
            earliest_wo_start = min(earliest_wo_start, int(wo_start))
            avg_daily_burn = max(avg_daily_burn, daily_burn)

            if new_on_hand >= wo_req:
                gap_days = 0.0
            else:
                gap_days = max(0.0, min(wo_dur, new_part_eta - wo_start))

            hard_downtime_days += gap_days
            hard_downtime_cost += gap_days * dt_rate

            units_needed_during_gap = gap_days * daily_burn
            units_covered = min(stock_pool, units_needed_during_gap)
            stock_pool -= units_covered
            used_in_prod += int(round(units_covered))

            uncovered_units = max(0.0, units_needed_during_gap - units_covered)
            total_uncovered_units += int(round(uncovered_units))
            uncovered_days = uncovered_units / daily_burn if daily_burn > 0 else 0.0
            roll_downtime_days += uncovered_days
            roll_downtime_cost += uncovered_days * dt_rate

        if eco_reason == "Safety Defect":
            am_used_hard = 0
            am_used_roll = 0
            hard_surplus = committed_stock
            roll_surplus = committed_stock
            hard_scrap = committed_stock * old_cost * (1.0 - (rtv_recovery_pct / 100.0))
            hard_carry = 0.0
            roll_scrap = hard_scrap
            roll_carry = 0.0
            roll_downtime_days = hard_downtime_days
            roll_downtime_cost = hard_downtime_cost
            used_in_prod = 0
            total_uncovered_units = int(round(sum(
                max(0.0, min(float(w["Duration_Days"]), new_part_eta - float(w["Starts_In_Days"]))) *
                (int(w["Total_Component_Req"]) / float(w["Duration_Days"]))
                for _, w in part_wos.iterrows()
            )))
            recommendation = "Option D: Mandatory Hard Cutover (Safety RTV)"
        elif eco_reason == "RoHS Ban":
            am_used_hard = min(committed_stock, aftermarket_qty)
            am_used_roll = am_used_hard
            hard_surplus = max(0, committed_stock - am_used_hard)
            roll_surplus = hard_surplus
            hard_scrap = hard_surplus * old_cost
            hard_carry = hard_surplus * old_cost * (carrying_cost_pct / 100.0) * (months_on_shelf / 12.0)
            roll_scrap = hard_scrap
            roll_carry = hard_carry
            roll_downtime_days = hard_downtime_days
            roll_downtime_cost = hard_downtime_cost
            used_in_prod = 0
            total_uncovered_units = int(round(sum(
                max(0.0, min(float(w["Duration_Days"]), new_part_eta - float(w["Starts_In_Days"]))) *
                (int(w["Total_Component_Req"]) / float(w["Duration_Days"]))
                for _, w in part_wos.iterrows()
            )))
            recommendation = "Option D: Mandatory Hard Cutover (RoHS -> Legacy Spares)"
        elif eco_reason == "Expired Shelf Life":
            am_used_hard = min(committed_stock, aftermarket_qty)
            hard_surplus = max(0, committed_stock - am_used_hard)
            hard_scrap = (am_used_hard * bake_rework_cost) + (hard_surplus * old_cost)
            hard_carry = hard_surplus * old_cost * (carrying_cost_pct / 100.0) * (months_on_shelf / 12.0)
            rem_after_prod = max(0, committed_stock - used_in_prod)
            am_used_roll = min(rem_after_prod, aftermarket_qty)
            roll_surplus = max(0, rem_after_prod - am_used_roll)
            roll_scrap = ((used_in_prod + am_used_roll) * bake_rework_cost) + (roll_surplus * old_cost)
            roll_carry = roll_surplus * old_cost * (carrying_cost_pct / 100.0) * (months_on_shelf / 12.0)
            recommendation = (
                "Option C: Bake/Rework & Rolling Cutover"
                if (roll_scrap + roll_carry + roll_downtime_cost + po_cancel_cost)
                < (hard_scrap + hard_carry + hard_downtime_cost + po_cancel_cost)
                else "Option A: Hard Cutover"
            )
        else:
            am_used_hard = min(committed_stock, aftermarket_qty)
            hard_surplus = max(0, committed_stock - am_used_hard)
            hard_scrap = hard_surplus * old_cost
            hard_carry = hard_surplus * old_cost * (carrying_cost_pct / 100.0) * (months_on_shelf / 12.0)
            rem_after_prod = max(0, committed_stock - used_in_prod)
            am_used_roll = min(rem_after_prod, aftermarket_qty)
            roll_surplus = max(0, rem_after_prod - am_used_roll)
            roll_scrap = roll_surplus * old_cost
            roll_carry = roll_surplus * old_cost * (carrying_cost_pct / 100.0) * (months_on_shelf / 12.0)
            recommendation = (
                "Option B: Rolling Cutover (Phase-In/Out)"
                if (roll_scrap + roll_carry + roll_downtime_cost + po_cancel_cost)
                < (hard_scrap + hard_carry + hard_downtime_cost + po_cancel_cost)
                else "Option A: Hard Cutover (No Gap / AM Absorbed)"
            )

        hard_total = hard_scrap + hard_carry + hard_downtime_cost + po_cancel_cost
        roll_total = roll_scrap + roll_carry + roll_downtime_cost + po_cancel_cost
        net_savings = max(0.0, hard_total - roll_total)

        return {
            "Old_Part": old_pn, "New_Part": new_pn, "New_Desc": new_desc, "New_Unit_Cost": new_unit_cost,
            "ECO_Reason": eco_reason, "On_Hand": on_hand, "ASN_Qty": asn_qty, "Open_PO": open_po, "Old_Cost": old_cost,
            "Aftermarket_Qty": aftermarket_qty, "Committed_Stock": committed_stock,
            "New_Part_ETA_Days": int(new_part_eta), "PO_Cancel_Cost": po_cancel_cost,
            "Used_In_Prod": used_in_prod, "AM_Used_Hard": am_used_hard, "AM_Used_Roll": am_used_roll,
            "Hard_Surplus": hard_surplus, "Roll_Surplus": roll_surplus,
            "Hard_Scrap": hard_scrap, "Hard_Carry": hard_carry,
            "Hard_Downtime_Days": hard_downtime_days, "Hard_Downtime_Cost": hard_downtime_cost,
            "Hard_Total": hard_total, "Roll_Scrap": roll_scrap, "Roll_Carry": roll_carry,
            "Roll_Downtime_Days": roll_downtime_days, "Roll_Downtime_Cost": roll_downtime_cost,
            "Roll_Total": roll_total, "Net_Savings": net_savings, "Recommendation": recommendation,
            "Uncovered_Shortage_Units": total_uncovered_units,
            "Earliest_WO_Start": earliest_wo_start if earliest_wo_start < 999 else 3,
            "Peak_Daily_Burn": int(round(avg_daily_burn)) if avg_daily_burn > 0 else 50
        }
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "01 | ECO Impact Cockpit",
        "02 | Item Master & MES Editor",
        "03 | Calculation Audit & Formulas",
        "04 | Interactive Visual Analytics",
        "05 | EMS Glossary & Cutover Guide",
    ])

    with tab1:
        st.markdown("#### Step 1: Enterprise Item Master Search & Filtering")
        with st.expander("Open Search & Oracle-Style Operator Filters", expanded=True):
            all_pns = sorted(st.session_state.item_master["Part_Number"].unique().tolist())
            quick_pick_pns = st.multiselect(
                "Quick Part Picker (Leave blank for all, or type 'PCB', 'CAP' to filter):",
                options=all_pns,
                default=[],
                help="Type partial text like 'PCB' to filter the dropdown live, or leave blank to display all items.",
            )

            c_op1, c_op2, c_op3 = st.columns([1.5, 1.5, 2])
            text_col = c_op1.selectbox("Text Attribute", ["Part_Number", "Description", "Commodity", "ECO_Reason"])
            text_op = c_op2.selectbox("Text Operator", ["Contains", "Starts with", "Equals", "Does not equal"])
            text_val = c_op3.text_input("Search Value", value="", placeholder="e.g. PCB or Main Logic...")

            n_op1, n_op2, n_op3, n_op4 = st.columns([1.5, 1.5, 1, 1])
            num_col = n_op1.selectbox("Numeric Attribute", ["On_Hand_Qty", "Unit_Cost", "Inbound_ASN_Qty", "Confirmed_PO_Qty", "Lead_Time_Days"])
            num_op = n_op2.selectbox("Numeric Operator", ["All (No Filter)", "Between", "Greater than (>)", "Less than (<)", "Equals (=)", "Does not equal (!=)"])
            num_val1 = n_op3.number_input("Value / Min", value=0.0, step=10.0)
            num_val2 = n_op4.number_input("Max (for Between)", value=1000.0, step=50.0)

            auto_link_rep = st.checkbox("Automatically include linked Replacement Parts (New Rev) in search results", value=True)
            st.button("Apply Search & Filters", type="primary", use_container_width=True)

        df_items = st.session_state.item_master.copy()
        if quick_pick_pns:
            targets = set(quick_pick_pns)
            if auto_link_rep:
                targets.update(df_items[df_items["Part_Number"].isin(quick_pick_pns)]["Replacement_Part"].tolist())
            df_items = df_items[df_items["Part_Number"].isin(targets)]

        if text_val.strip():
            q = text_val.strip().lower()
            s_str = df_items[text_col].astype(str).str.lower()
            if text_op == "Contains":
                mask = s_str.str.contains(q, na=False)
            elif text_op == "Starts with":
                mask = s_str.str.startswith(q, na=False)
            elif text_op == "Equals":
                mask = s_str == q
            else:
                mask = s_str != q

            matched_df = df_items[mask]
            if auto_link_rep:
                reps = matched_df["Replacement_Part"].tolist()
                df_items = st.session_state.item_master[
                    st.session_state.item_master["Part_Number"].isin(set(matched_df["Part_Number"].tolist() + reps))
                ]
            else:
                df_items = matched_df

        if num_op != "All (No Filter)":
            c_num = pd.to_numeric(df_items[num_col], errors="coerce")
            if num_op == "Between":
                df_items = df_items[(c_num >= num_val1) & (c_num <= num_val2)]
            elif num_op == "Greater than (>)":
                df_items = df_items[c_num > num_val1]
            elif num_op == "Less than (<)":
                df_items = df_items[c_num < num_val1]
            elif num_op == "Equals (=)":
                df_items = df_items[c_num == num_val1]
            elif num_op == "Does not equal (!=)":
                df_items = df_items[c_num != num_val1]

        if df_items.empty:
            st.warning("No matching items found.")
        else:
            st.dataframe(
                df_items,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "On_Hand_Qty": st.column_config.NumberColumn("On-Hand", format="%d"),
                    "Inbound_ASN_Qty": st.column_config.NumberColumn("Inbound ASN", format="%d"),
                    "Confirmed_PO_Qty": st.column_config.NumberColumn("Open PO", format="%d"),
                    "Unit_Cost": st.column_config.NumberColumn("Unit Cost", format="$%.2f"),
                    "Aftermarket_Reserve": st.column_config.NumberColumn("AM Reserve", format="%d"),
                    "Lead_Time_Days": st.column_config.NumberColumn("Lead Time (d)", format="%d"),
                }
            )

        st.divider()
        st.markdown("#### Step 2: Select ECO Item(s) to Trace BOM Where-Used & MES Schedule Impact")
        eco_candidates = st.session_state.item_master[st.session_state.item_master["Status"] == "Active (Old)"]["Part_Number"].tolist()

        selected_old_parts = st.multiselect(
            "Select Active (Old) Item(s) — Leave blank to evaluate ALL Active Items:",
            options=eco_candidates,
            default=[],
            help="Leave blank to automatically simulate ALL Active (Old) parts in the Item Master, or pick specific parts.",
        )
        active_eval_parts = selected_old_parts if selected_old_parts else eco_candidates

        impacted_wos = st.session_state.bom_mes_schedule[
            st.session_state.bom_mes_schedule["Component_Part"].isin(active_eval_parts)
        ].copy()
        impacted_wos["Total_Component_Req"] = impacted_wos["Qty_Per_Assembly"] * impacted_wos["WO_Build_Qty"]
        impacted_wos["Daily_Burn_Rate"] = (impacted_wos["Total_Component_Req"] / impacted_wos["Duration_Days"]).round(1)

        st.markdown(f"**Impacted Parent Assemblies & Scheduled MES Work Orders ({len(impacted_wos)} Work Orders):**")
        st.dataframe(impacted_wos, use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("#### Step 3: Real-Time Cutover Simulation & Executive Recommendation")

        eval_records = [evaluate_eco_part(pn) for pn in active_eval_parts]
        sum_df = pd.DataFrame([
            {
                "Old_Part": r["Old_Part"],
                "New_Part": r["New_Part"],
                "ECO_Reason": r["ECO_Reason"],
                "Committed_Units": r["Committed_Stock"],
                "New_Part_ETA_Days": r["New_Part_ETA_Days"],
                "Uncovered_Shortage_Units": r["Uncovered_Shortage_Units"],
                "Hard_Cutover_Cost ($)": round(r["Hard_Total"], 2),
                "Rolling_Cutover_Cost ($)": round(r["Roll_Total"], 2),
                "Net_Savings ($)": round(r["Net_Savings"], 2),
                "Hard_Downtime_Days": round(r["Hard_Downtime_Days"], 1),
                "Hard_Scrap ($)": round(r["Hard_Scrap"], 2),
                "Hard_Carry ($)": round(r["Hard_Carry"], 2),
                "Roll_Scrap ($)": round(r["Roll_Scrap"], 2),
                "Roll_Carry ($)": round(r["Roll_Carry"], 2),
                "PO_Cancel ($)": round(r["PO_Cancel_Cost"], 2),
                "Hard_Downtime ($)": round(r["Hard_Downtime_Cost"], 2),
                "Roll_Downtime ($)": round(r["Roll_Downtime_Cost"], 2),
                "Recommendation": r["Recommendation"],
            }
            for r in eval_records
        ])

        st.session_state.last_summary = sum_df
        st.session_state.last_wos = impacted_wos

        k1, k2, k3 = st.columns(3)
        k1.metric("Combined Hard Cutover Cost", f"${sum_df['Hard_Cutover_Cost ($)'].sum():,.2f}")
        k2.metric("Combined Recommended Cost", f"${sum_df['Rolling_Cutover_Cost ($)'].sum():,.2f}")
        k3.metric("Total Net Savings Unlocked", f"${sum_df['Net_Savings ($)'].sum():,.2f}")

        disp_cols = [
            "Old_Part", "New_Part", "ECO_Reason", "Committed_Units",
            "New_Part_ETA_Days", "Uncovered_Shortage_Units",
            "Hard_Cutover_Cost ($)", "Rolling_Cutover_Cost ($)",
            "Net_Savings ($)", "Recommendation"
        ]
        st.dataframe(
            sum_df[disp_cols],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Committed_Units": st.column_config.NumberColumn("Committed Units", format="%d"),
                "New_Part_ETA_Days": st.column_config.NumberColumn("New ETA (d)", format="%d"),
                "Uncovered_Shortage_Units": st.column_config.NumberColumn("Shortage Units", format="%d"),
                "Hard_Cutover_Cost ($)": st.column_config.NumberColumn("Hard Cutover ($)", format="$%.2f"),
                "Rolling_Cutover_Cost ($)": st.column_config.NumberColumn("Recommended ($)", format="$%.2f"),
                "Net_Savings ($)": st.column_config.NumberColumn("Net Savings ($)", format="$%.2f"),
            }
        )

        # ---------------------------------------------------------
        # CROSS-MODULE SHORTAGE BRIDGE -> SPOT BUY PPV COCKPIT
        # ---------------------------------------------------------
        shortage_records = [r for r in eval_records if r["Uncovered_Shortage_Units"] > 0]
        if shortage_records:
            st.divider()
            st.markdown("#### Cross-Module Bridge: Route Uncovered ECO Shortages to Spot Buy PPV Cockpit")
            st.caption("When a replacement part's lead time leaves an uncovered MES line-down gap, route the exact shortage quantity to Module 02 to prevent spot-buy PPV.")

            b_col1, b_col2 = st.columns([2, 1])
            chosen_shortage_pn = b_col1.selectbox(
                "Select ECO Item with Uncovered MES Shortage:",
                options=[r["Old_Part"] for r in shortage_records],
                format_func=lambda x: next(
                    f"{r['Old_Part']} -> {r['New_Part']} ({r['Uncovered_Shortage_Units']:,} units short before ETA Day {r['New_Part_ETA_Days']})"
                    for r in shortage_records if r["Old_Part"] == x
                )
            )
            target_rec = next(r for r in shortage_records if r["Old_Part"] == chosen_shortage_pn)

            if b_col2.button("Send Shortage to Spot Buy PPV Queue", type="primary", use_container_width=True):
                new_req_id = f"PR-ECO-{target_rec['New_Part'].split('-')[-1]}"
                est_spot_price = round(target_rec["New_Unit_Cost"] * 1.85, 2)
                new_pr_row = pd.DataFrame([{
                    "Req_ID": new_req_id,
                    "Free_Text_Description": f"[ECO Bridge] {target_rec['New_Desc']} ({target_rec['ECO_Reason']})",
                    "Requested_MPN": target_rec["New_Part"],
                    "Qty": int(target_rec["Uncovered_Shortage_Units"]),
                    "Daily_Burn_Rate": int(target_rec["Peak_Daily_Burn"]),
                    "Need_By_Days": max(1, int(target_rec["Earliest_WO_Start"])),
                    "Standard_Cost": float(target_rec["New_Unit_Cost"]),
                    "Spot_Supplier": "Urgent Spot Broker Quote",
                    "Spot_Unit_Price": est_spot_price,
                    "Buyer_Reason": f"ECO {target_rec['Old_Part']}->{target_rec['New_Part']} cutover shortage bridge"
                }])
                existing = st.session_state.spot_data[st.session_state.spot_data["Req_ID"] != new_req_id]
                st.session_state.spot_data = pd.concat([new_pr_row, existing], ignore_index=True)
                st.session_state.suite_nav_index = 1
                st.rerun()

        with st.expander("Inspect Full Calculation & Formulas for Any Calculated Number Above", expanded=False):
            drill_pn = st.selectbox("Choose Part Number to View Exact Formulas & Math:", options=active_eval_parts, key="inline_drill")
            rec = evaluate_eco_part(drill_pn)
            st.markdown(f"**Formula Audit for `{rec['Old_Part']}` -> `{rec['New_Part']}` ({rec['Recommendation']})**")
            inline_audit = pd.DataFrame([
                {"Step": "Committed Physical Stock", "Formula": "On_Hand + Inbound_ASN", "Calculation": f"{rec['On_Hand']:,} + {rec['ASN_Qty']:,}", "Result": f"{rec['Committed_Stock']:,} units"},
                {"Step": "PO Cancel Penalty", "Formula": "Open_PO × Cost × Cancel_%", "Calculation": f"{rec['Open_PO']:,} × ${rec['Old_Cost']:,.2f} × {po_cancel_fee_pct}%", "Result": f"${rec['PO_Cancel_Cost']:,.2f}"},
                {"Step": "Option A: Hard Cutover Total", "Formula": "Hard_Scrap + Hard_Carry + Hard_Downtime + PO_Cancel", "Calculation": f"${rec['Hard_Scrap']:,.2f} + ${rec['Hard_Carry']:,.2f} + ${rec['Hard_Downtime_Cost']:,.2f} + ${rec['PO_Cancel_Cost']:,.2f}", "Result": f"${rec['Hard_Total']:,.2f}"},
                {"Step": "Option B/C/D: Recommended Total", "Formula": "Roll_Scrap + Roll_Carry + Roll_Downtime + PO_Cancel", "Calculation": f"${rec['Roll_Scrap']:,.2f} + ${rec['Roll_Carry']:,.2f} + ${rec['Roll_Downtime_Cost']:,.2f} + ${rec['PO_Cancel_Cost']:,.2f}", "Result": f"${rec['Roll_Total']:,.2f}"},
                {"Step": "Net Savings Unlocked", "Formula": "max(0, Hard_Total - Recommended_Total)", "Calculation": f"max(0, ${rec['Hard_Total']:,.2f} - ${rec['Roll_Total']:,.2f})", "Result": f"${rec['Net_Savings']:,.2f}"},
            ])
            st.table(inline_audit)
    with tab2:
        st.markdown("#### Live ERP Item Master & MES Schedule Database")
        st.caption("Double-click any cell to edit, click the '+' row at the bottom to add new records, or select rows and press Delete.")
        edited_items = st.data_editor(st.session_state.item_master, num_rows="dynamic", use_container_width=True, key="crud_items_editor")
        if st.button("Save Item Master Changes", type="primary"):
            st.session_state.item_master = edited_items.reset_index(drop=True)
            st.success("Item Master saved.")

        st.divider()
        edited_wos = st.data_editor(st.session_state.bom_mes_schedule, num_rows="dynamic", use_container_width=True, key="crud_wos_editor")
        if st.button("Save MES Schedule Changes", type="primary"):
            st.session_state.bom_mes_schedule = edited_wos.reset_index(drop=True)
            st.success("MES Schedule saved.")

    with tab3:
        st.markdown("#### Full Item Master Calculation Audit & Mathematical Formulas")
        st.caption("Select any Active item from the ERP Item Master below to verify its exact formulas and live numbers.")
        all_active_master = st.session_state.item_master[st.session_state.item_master["Status"] == "Active (Old)"]["Part_Number"].tolist()

        if not all_active_master:
            st.warning("No Active (Old) items found in Item Master.")
        else:
            chosen_audit_pn = st.selectbox("Select Any Part from Item Master to Audit:", options=all_active_master)
            rec = evaluate_eco_part(chosen_audit_pn)
            st.markdown(f"**Audit Breakdown for `{rec['Old_Part']}` -> `{rec['New_Part']}` ({rec['ECO_Reason']})**")

            audit_table = pd.DataFrame([
                {"Step": "1. Committed Physical Stock", "Formula": "On_Hand_Qty + Inbound_ASN_Qty", "Live Values": f"{rec['On_Hand']:,} + {rec['ASN_Qty']:,}", "Output": f"{rec['Committed_Stock']:,} units"},
                {"Step": "2. Confirmed Open PO Cancel Penalty", "Formula": "Confirmed_PO_Qty × Unit_Cost × (PO_Cancel_Fee_% / 100)", "Live Values": f"{rec['Open_PO']:,} × ${rec['Old_Cost']:,.2f} × {po_cancel_fee_pct}%", "Output": f"${rec['PO_Cancel_Cost']:,.2f}"},
                {"Step": "3. Hard Cutover Surplus Units", "Formula": "max(0, Committed_Stock - Eligible_Aftermarket_Qty)", "Live Values": f"max(0, {rec['Committed_Stock']:,} - {rec['AM_Used_Hard']:,})", "Output": f"{rec['Hard_Surplus']:,} units"},
                {"Step": "4. Hard Cutover Scrap / RTV / Rework", "Formula": "Surplus × Unit_Cost (or RTV% / Bake_Cost by ECO Gate)", "Live Values": f"Gate = {rec['ECO_Reason']}", "Output": f"${rec['Hard_Scrap']:,.2f}"},
                {"Step": "5. Hard Cutover Shelf Carrying Cost", "Formula": "Hard_Surplus × Unit_Cost × (Carrying_% / 100) × (Months / 12)", "Live Values": f"{rec['Hard_Surplus']:,} × ${rec['Old_Cost']:,.2f} × {carrying_cost_pct}% × ({months_on_shelf}/12)", "Output": f"${rec['Hard_Carry']:,.2f}"},
                {"Step": "6. Hard Cutover MES Downtime Cost", "Formula": "Sum(Work_Order_Gap_Days × Downtime_Cost_Per_Day)", "Live Values": f"{rec['Hard_Downtime_Days']:.1f} total gap days", "Output": f"${rec['Hard_Downtime_Cost']:,.2f}"},
                {"Step": "7. OPTION A: HARD CUTOVER TOTAL", "Formula": "Hard_Scrap + Hard_Carry + Hard_Downtime + PO_Cancel_Cost", "Live Values": f"${rec['Hard_Scrap']:,.2f} + ${rec['Hard_Carry']:,.2f} + ${rec['Hard_Downtime_Cost']:,.2f} + ${rec['PO_Cancel_Cost']:,.2f}", "Output": f"${rec['Hard_Total']:,.2f}"},
                {"Step": "8. Rolling Cutover Consumed in MES", "Formula": "min(Committed_Stock, Sum(Gap_Days × Daily_Burn_Rate))", "Live Values": f"Consumed before {rec['New_Part']} arrives", "Output": f"{rec['Used_In_Prod']:,} units"},
                {"Step": "9. Rolling Cutover Scrap / Rework", "Formula": "Remaining_Surplus × Unit_Cost (or Bake_Cost if Shelf-Life)", "Live Values": f"Surplus = {rec['Roll_Surplus']:,} units", "Output": f"${rec['Roll_Scrap']:,.2f}"},
                {"Step": "10. Rolling Cutover MES Downtime", "Formula": "Sum(Uncovered_Gap_Days × Downtime_Cost_Per_Day)", "Live Values": f"{rec['Roll_Downtime_Days']:.1f} uncovered days", "Output": f"${rec['Roll_Downtime_Cost']:,.2f}"},
                {"Step": "11. RECOMMENDED STRATEGY TOTAL", "Formula": "Roll_Scrap + Roll_Carry + Roll_Downtime + PO_Cancel_Cost", "Live Values": f"${rec['Roll_Scrap']:,.2f} + ${rec['Roll_Carry']:,.2f} + ${rec['Roll_Downtime_Cost']:,.2f} + ${rec['PO_Cancel_Cost']:,.2f}", "Output": f"${rec['Roll_Total']:,.2f}"},
                {"Step": "12. NET SAVINGS UNLOCKED", "Formula": "max(0, Hard_Cutover_Total - Recommended_Total)", "Live Values": f"max(0, ${rec['Hard_Total']:,.2f} - ${rec['Roll_Total']:,.2f})", "Output": f"${rec['Net_Savings']:,.2f}"},
            ])
            st.dataframe(audit_table, use_container_width=True, hide_index=True)

    with tab4:
        st.markdown("#### Customizable Visual Analytics: 2D Financial/Schedule & 3D Risk Simulation")
        sum_df = st.session_state.last_summary
        wos_df = st.session_state.last_wos

        v1, v2 = st.columns([2, 1])
        eco_chart_view = v1.selectbox(
            "Select Visualization View:",
            [
                "All Charts (Cost Drivers + MES Gantt + 3D Risk Cube)",
                "2D Stacked Cost Drivers (Hard vs. Recommended)",
                "2D MES Schedule Windows (Gantt Timeline)",
                "3D ECO Financial & Schedule Risk Cube",
            ]
        )
        eco_palette = v2.selectbox(
            "Chart Color Palette:",
            ["Enterprise Cobalt & Slate", "Corporate Teal & Amber", "High-Contrast Executive"]
        )

        if eco_palette == "Enterprise Cobalt & Slate":
            driver_colors = ["#1D4ED8", "#64748B", "#0F172A", "#D97706"]
        elif eco_palette == "Corporate Teal & Amber":
            driver_colors = ["#0D9488", "#3B82F6", "#6366F1", "#F59E0B"]
        else:
            driver_colors = ["#DC2626", "#2563EB", "#7C3AED", "#16A34A"]

        if eco_chart_view in ("All Charts (Cost Drivers + MES Gantt + 3D Risk Cube)", "2D Stacked Cost Drivers (Hard vs. Recommended)"):
            cost_melted = pd.DataFrame({
                "Part": list(sum_df["Old_Part"]) * 2,
                "Strategy": ["Hard Cutover"] * len(sum_df) + ["Rolling / Rework"] * len(sum_df),
                "Scrap / RTV / Rework ($)": list(sum_df["Hard_Scrap ($)"]) + list(sum_df["Roll_Scrap ($)"]),
                "Shelf Carrying ($)": list(sum_df["Hard_Carry ($)"]) + list(sum_df["Roll_Carry ($)"]),
                "PO Cancel Penalty ($)": list(sum_df["PO_Cancel ($)"]) + list(sum_df["PO_Cancel ($)"]),
                "MES Downtime ($)": list(sum_df["Hard_Downtime ($)"]) + list(sum_df["Roll_Downtime ($)"]),
            })
            fig_2d_cost = px.bar(
                cost_melted,
                x="Part",
                y=["Scrap / RTV / Rework ($)", "Shelf Carrying ($)", "PO Cancel Penalty ($)", "MES Downtime ($)"],
                facet_col="Strategy",
                title="2D Stacked Cost Drivers by Component & Cutover Strategy",
                color_discrete_sequence=driver_colors
            )
            st.plotly_chart(fig_2d_cost, use_container_width=True)

        if eco_chart_view in ("All Charts (Cost Drivers + MES Gantt + 3D Risk Cube)", "2D MES Schedule Windows (Gantt Timeline)"):
            if not wos_df.empty:
                sched_rows = []
                for _, wo in wos_df.iterrows():
                    comp = wo["Component_Part"]
                    eta_val = sum_df[sum_df["Old_Part"] == comp]["New_Part_ETA_Days"].values[0]
                    sched_rows.append({
                        "Label": f"{wo['Work_Order']} ({wo['Parent_Assembly']} | {comp})",
                        "Start": wo["Starts_In_Days"],
                        "Duration": wo["Duration_Days"],
                        "ETA": eta_val,
                        "Status": "At Risk" if wo["Starts_In_Days"] < eta_val else "Safe",
                    })
                s_df = pd.DataFrame(sched_rows)
                fig_sched = go.Figure()
                for _, r in s_df.iterrows():
                    fig_sched.add_trace(go.Bar(
                        y=[r["Label"]],
                        x=[r["Duration"]],
                        base=[r["Start"]],
                        orientation="h",
                        marker_color="#DC2626" if r["Status"] == "At Risk" else "#059669",
                        showlegend=False
                    ))
                fig_sched.update_layout(
                    title="2D MES Schedule Windows (Red = Starts Before Replacement Arrives, Green = Safe)",
                    xaxis_title="Days From Today",
                    barmode="overlay"
                )
                st.plotly_chart(fig_sched, use_container_width=True)

        if eco_chart_view in ("All Charts (Cost Drivers + MES Gantt + 3D Risk Cube)", "3D ECO Financial & Schedule Risk Cube"):
            fig_3d = px.scatter_3d(
                sum_df,
                x="Committed_Units",
                y="Hard_Downtime_Days",
                z="Hard_Cutover_Cost ($)",
                color="ECO_Reason",
                size="Hard_Cutover_Cost ($)",
                hover_name="Old_Part",
                title="3D ECO Financial & Schedule Risk Cube (Drag to Rotate)",
                color_discrete_sequence=driver_colors
            )
            st.plotly_chart(fig_3d, use_container_width=True)

    with tab5:
        st.markdown("#### EMS Cutover Options & Supply Chain Rules Glossary")
        st.markdown(
            "* **Option A — Hard Cutover (Immediate Effectivity):** Stops consumption of the old part immediately. Best when Work Orders start *after* the new part arrives (`No Gap`) or when Aftermarket/Warranty demand absorbs 100% of existing stock.\n"
            "* **Option B — Rolling Cutover (Phase-In / Phase-Out):** Continues running active MES Work Orders with existing On-Hand and In-Transit ASN stock until depleted, then switches to the new part. Minimizes scrap and line downtime on cost-optimization ECOs.\n"
            "* **Option C — Bake / Rework & Rolling Cutover:** Triggered on `Expired Shelf Life` / MSL-3 moisture breaches. Dry-bakes or re-qualifies existing stock at a per-unit rework cost so it can still be consumed in MES or Aftermarket instead of 100% scrap.\n"
            "* **Option D — Mandatory Compliance Hard Cutover (Safety RTV / RoHS):** Enforced when `Safety Defect` (blocks production & Aftermarket, applies Return-to-Vendor supplier credit) or `RoHS Ban` (blocks new regulated builds, allows Legacy Aftermarket spare transfers) prohibits shop-floor consumption."
        )
