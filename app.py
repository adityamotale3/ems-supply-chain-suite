import streamlit as st
from eco_module import render_eco_module, init_eco_state
from ppv_module import render_ppv_module, init_ppv_state, detect_active_engine
from agent_module import render_agent_bar, init_agent_state
from qa_module import render_qa_module

# ---------------------------------------------------------
# UNIFIED PAGE CONFIG (MUST BE FIRST STREAMLIT CALL)
# ---------------------------------------------------------
st.set_page_config(
    page_title="NexusEMS | Supply Chain & PPV Decision Suite",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize shared session state across all modules
init_eco_state()
init_ppv_state()
init_agent_state()

# ---------------------------------------------------------
# SHARED SIDEBAR: WORKSPACE NAVIGATION & THEME STUDIO
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### **NexusEMS** Enterprise Suite")
    st.caption("PLM × ERP × MES & Strategic Sourcing")

    nav_options = [
        "01 | ECO Impact Digital Twin",
        "02 | Spot Buy PPV Cockpit",
        "03 | QA Diagnostics & Audit"
    ]
    active_module = st.radio(
        "WORKSPACE NAVIGATION",
        nav_options,
        index=st.session_state.get("suite_nav_index", 0),
        key="suite_nav_radio"
    )
    st.session_state.suite_nav_index = nav_options.index(active_module)

    st.divider()
    st.markdown("#### Appearance & Brand Theme")
    surface_mode = st.selectbox(
        "Surface Mode",
        ["Executive Light", "Midnight Navy (Dark)", "Obsidian Slate (Dark)"],
        help="Switch between light and dark enterprise surface palettes."
    )
    accent_choice = st.selectbox(
        "Brand Accent Color",
        ["Enterprise Cobalt", "Emerald Operations", "Royal Indigo", "Amber Industrial"],
        help="Customize primary buttons, header gradients, and chart highlights."
    )

# ---------------------------------------------------------
# THEME & ACCENT PALETTE ENGINE (HIGH-CONTRAST ACCESSIBLE)
# ---------------------------------------------------------
ACCENT_PALETTES = {
    "Enterprise Cobalt": {"primary": "#1D4ED8", "secondary": "#0F172A"},
    "Emerald Operations": {"primary": "#047857", "secondary": "#064E3B"},
    "Royal Indigo": {"primary": "#4338CA", "secondary": "#1E1B4B"},
    "Amber Industrial": {"primary": "#B45309", "secondary": "#451A03"},
}
accent = ACCENT_PALETTES[accent_choice]
st.session_state.brand_accent = accent["primary"]

is_dark = surface_mode != "Executive Light"

if surface_mode == "Executive Light":
    bg_color = "#F4F6F9"
    sidebar_bg = "#FFFFFF"
    card_bg = "#FFFFFF"
    text_color = "#0F172A"
    subtext_color = "#334155"
    border_color = "#CBD5E1"
    input_bg = "#FFFFFF"
elif surface_mode == "Midnight Navy (Dark)":
    bg_color = "#0B132B"
    sidebar_bg = "#0F1A38"
    card_bg = "#162447"
    text_color = "#F8FAFC"
    subtext_color = "#CBD5E1"
    border_color = "#334155"
    input_bg = "#1E293B"
else:
    bg_color = "#111827"
    sidebar_bg = "#161F30"
    card_bg = "#1F2937"
    text_color = "#F9FAFB"
    subtext_color = "#D1D5DB"
    border_color = "#374151"
    input_bg = "#1F2937"

hero_grad = f"linear-gradient(135deg, {accent['secondary']} 0%, {accent['primary']} 100%)"

dark_mode_overrides = ""
if is_dark:
    dark_mode_overrides = f"""
        /* Force crisp high-contrast text across all Streamlit widgets in Dark Mode */
        .stApp p, .stApp span, .stApp label, .stApp li,
        .stApp h1, .stApp h2, .stApp h3, .stApp h4,
        div[data-testid="stMarkdownContainer"] p,
        div[data-testid="stMarkdownContainer"] li,
        div[data-testid="stCaptionContainer"],
        div[data-testid="stWidgetLabel"] p,
        div[data-testid="stRadio"] label p,
        div[data-testid="stCheckbox"] label p,
        button[data-baseweb="tab"] p {{
            color: {text_color} !important;
        }}
        section[data-testid="stSidebar"] {{
            background-color: {sidebar_bg} !important;
            border-right: 1px solid {border_color};
        }}
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] h4 {{
            color: {text_color} !important;
        }}
        div[data-testid="stExpander"] {{
            background-color: {card_bg} !important;
        }}
        div[data-testid="stExpander"] summary p {{
            color: {text_color} !important;
        }}
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div {{
            background-color: {input_bg} !important;
            color: {text_color} !important;
            border-color: {border_color} !important;
        }}
        /* Keep secondary buttons legible in dark mode */
        button[kind="secondary"] {{
            background-color: {card_bg} !important;
            color: {text_color} !important;
            border: 1px solid {border_color} !important;
        }}
    """

st.markdown(
    f"""
    <style>
        /* Remove blank top header gap while preserving sidebar expand button */
        header[data-testid="stHeader"] {{
            background: transparent !important;
            height: 2.2rem !important;
        }}
        .block-container {{
            padding-top: 0.6rem !important;
            padding-bottom: 2rem !important;
            max-width: 1440px;
        }}
        .stApp {{
            background-color: {bg_color};
            color: {text_color};
        }}

        /* Executive Hero Header Banner */
        .hero-banner {{
            background: {hero_grad};
            padding: 1.15rem 1.6rem;
            border-radius: 10px;
            color: #FFFFFF !important;
            margin-top: 0.25rem;
            margin-bottom: 1rem;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.18);
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            flex-wrap: wrap;
        }}
        .hero-title {{
            font-size: 1.38rem;
            font-weight: 700;
            margin: 0;
            color: #FFFFFF !important;
            letter-spacing: -0.015em;
        }}
        .hero-subtitle {{
            font-size: 0.85rem;
            color: #E2E8F0 !important;
            margin-top: 0.2rem;
        }}
        .hero-badge {{
            background: rgba(255, 255, 255, 0.16);
            border: 1px solid rgba(255, 255, 255, 0.32);
            padding: 0.38rem 0.85rem;
            border-radius: 6px;
            font-size: 0.76rem;
            font-weight: 600;
            letter-spacing: 0.03em;
            color: #FFFFFF !important;
        }}

        /* Elevated KPI Metric Cards */
        div[data-testid="stMetric"] {{
            background-color: {card_bg};
            border: 1px solid {border_color};
            border-left: 4px solid {accent['primary']};
            padding: 0.85rem 1.05rem;
            border-radius: 8px;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.06);
        }}
        div[data-testid="stMetricLabel"] p {{
            font-size: 0.76rem !important;
            font-weight: 700 !important;
            color: {subtext_color} !important;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        div[data-testid="stMetricValue"] div {{
            font-size: 1.48rem !important;
            font-weight: 700 !important;
            color: {text_color} !important;
        }}

        /* Primary Button Accent Override */
        button[kind="primary"] {{
            background-color: {accent['primary']} !important;
            border-color: {accent['primary']} !important;
            color: #FFFFFF !important;
            font-weight: 600 !important;
        }}
        button[kind="primary"] p {{
            color: #FFFFFF !important;
        }}

        /* Clean Tabs */
        button[data-baseweb="tab"] {{
            font-weight: 600 !important;
            padding: 0.5rem 0.95rem !important;
        }}

        {dark_mode_overrides}

        /* Mobile & Tablet Responsiveness */
        @media (max-width: 768px) {{
            .hero-banner {{
                padding: 0.95rem 1.1rem;
                flex-direction: column;
                align-items: flex-start;
            }}
            .hero-title {{
                font-size: 1.15rem;
            }}
            div[data-testid="stMetricValue"] div {{
                font-size: 1.25rem !important;
            }}
            button {{
                min-height: 44px !important;
            }}
        }}

        footer {{visibility: hidden;}}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# TOP EXECUTIVE HERO BANNER
# ---------------------------------------------------------
engine_label, _ = detect_active_engine()
st.markdown(
    f"""
    <div class="hero-banner">
        <div>
            <div class="hero-title">NexusEMS Supply Chain &amp; Procurement Decision Suite</div>
            <div class="hero-subtitle">PLM × ERP × MES Cutover Digital Twin • Pre-PO Spot Buy PPV Prevention • 3-Tier AI Co-Pilot</div>
        </div>
        <div class="hero-badge">ACTIVE ENGINE: {engine_label.upper()}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# PERSISTENT TOP AI AGENT CO-PILOT BAR
# ---------------------------------------------------------
render_agent_bar()

# ---------------------------------------------------------
# ROUTE TO SELECTED MODULE
# ---------------------------------------------------------
if st.session_state.suite_nav_index == 0:
    render_eco_module()
elif st.session_state.suite_nav_index == 1:
    render_ppv_module()
else:
    render_qa_module()
