import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
from urllib.parse import urlparse
from dotenv import load_dotenv
import pg8000.native

# Load environment variables
load_dotenv()

# Logo SVG Definitions for EcoSync
LOGO_SIDEBAR = '<div style="display: flex; align-items: center; margin-bottom: 20px;"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 50" width="160" height="34" style="vertical-align: middle;"><defs><linearGradient id="logo-grad-side" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#10B981" /><stop offset="100%" stop-color="#0284C7" /></linearGradient></defs><g transform="translate(5, 5)"><path d="M 20,4 A 16,16 0 0,1 36,20 A 16,16 0 0,1 27,33 L 25,30 A 12,12 0 0,0 32,20 A 12,12 0 0,0 20,8 L 20,12 L 14,7 L 20,2 Z" fill="url(#logo-grad-side)" /><path d="M 20,36 A 16,16 0 0,1 4,20 A 16,16 0 0,1 13,7 L 15,10 A 12,12 0 0,0 8,20 A 12,12 0 0,0 20,32 L 20,28 L 26,33 L 20,38 Z" fill="url(#logo-grad-side)" /><path d="M 17,20 C 17,14 20,14 23,17 C 23,23 20,23 17,20 Z" fill="#10B981" /><path d="M 23,20 C 23,26 20,26 17,23 C 17,17 20,17 23,20 Z" fill="#0284C7" /></g><text x="55" y="34" font-family=\'Outfit\', sans-serif font-size="28" font-weight="700" fill="#1E293B">Eco<tspan fill="#10B981">Sync</tspan></text></svg></div>'

LOGO_HERO = '<div style="display: flex; justify-content: center; margin-bottom: 25px; width: 100%;"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 50" width="220" height="46"><defs><linearGradient id="logo-grad-hero" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#10B981" /><stop offset="100%" stop-color="#0284C7" /></linearGradient></defs><g transform="translate(5, 5)"><path d="M 20,4 A 16,16 0 0,1 36,20 A 16,16 0 0,1 27,33 L 25,30 A 12,12 0 0,0 32,20 A 12,12 0 0,0 20,8 L 20,12 L 14,7 L 20,2 Z" fill="url(#logo-grad-hero)" /><path d="M 20,36 A 16,16 0 0,1 4,20 A 16,16 0 0,1 13,7 L 15,10 A 12,12 0 0,0 8,20 A 12,12 0 0,0 20,32 L 20,28 L 26,33 L 20,38 Z" fill="url(#logo-grad-hero)" /><path d="M 17,20 C 17,14 20,14 23,17 C 23,23 20,23 17,20 Z" fill="#10B981" /><path d="M 23,20 C 23,26 20,26 17,23 C 17,17 20,17 23,20 Z" fill="#0284C7" /></g><text x="55" y="34" font-family=\'Outfit\', sans-serif font-size="28" font-weight="700" fill="#1E293B">Eco<tspan fill="#10B981">Sync</tspan></text></svg></div>'

# Set Streamlit page config
st.set_page_config(
    page_title="EcoSync: Institutional Green Upgrades",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Global DB execution helper using safe context management
def db_run(sql, **kwargs):
    db_conn_str = os.getenv("SUPABASE_DB_CONN")
    if not db_conn_str or "your-project" in db_conn_str:
        # Fallback for unconfigured local simulation
        return []
    
    url = urlparse(db_conn_str)
    try:
        conn = pg8000.native.Connection(
            user=url.username,
            password=url.password,
            host=url.hostname,
            port=url.port or 5432,
            database=url.path.lstrip('/')
        )
        res = conn.run(sql, **kwargs)
        return res
    except Exception as e:
        st.error(f"Database Error: {e}")
        return []
    finally:
        if 'conn' in locals() and conn:
            conn.close()

# Injected CSS for premium glassmorphism dark-themed circular economy aesthetics
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Inter:wght@300;400;600&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        color: #F8FAFC;
    }
    
    /* Premium glassmorphism cards override */
    div[data-testid="stVerticalBlockBorderDiv"] {
        background-color: #1E293B !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06) !important;
        transition: transform 0.2s ease, border-color 0.2s ease !important;
        margin-bottom: 12px;
    }
    div[data-testid="stVerticalBlockBorderDiv"]:hover {
        border-color: #10B981 !important;
    }
    
    .glow-text {
        text-shadow: 0 0 10px rgba(16, 185, 129, 0.2);
        color: #10B981;
    }
    
    .metric-value {
        font-family: 'Outfit', sans-serif;
        font-size: 30px;
        font-weight: 700;
        color: #F8FAFC;
        margin-bottom: 2px;
    }
    
    .metric-label {
        font-size: 13px;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 6px;
    }
    
    .timeline-circle {
        background-color: #10B981;
        color: #0F172A;
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        font-size: 16px;
        width: 36px;
        height: 36px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 12px;
        box-shadow: 0 0 12px rgba(16, 185, 129, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SESSION STATE -----------------
if "user" not in st.session_state:
    st.session_state.user = None
if "auth_page" not in st.session_state:
    st.session_state.auth_page = "login"
if "extracted_qty" not in st.session_state:
    st.session_state.extracted_qty = 1000
if "extracted_runtime" not in st.session_state:
    st.session_state.extracted_runtime = 10.0
if "extracted_tariff" not in st.session_state:
    st.session_state.extracted_tariff = 8.0

# ----------------- CHART RENDERING HELPER -----------------
def render_financial_charts(qty, runtime, tariff, leg_watts, upg_watts, cost_unit, is_standalone, sel_cat_name):
    capex = qty * cost_unit
    if is_standalone:
        annual_kwh_saved = qty * 4.0 * 365.0
    else:
        watts_saved = leg_watts - upg_watts
        annual_kwh_saved = (qty * watts_saved * runtime * 365) / 1000.0
        
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        with st.container(border=True):
            st.markdown("##### 10-Year TCO Break-Even Projection")
            st.caption("Comparing cumulative expenditures: Legacy operations vs. EcoSync upgrade.")
            
            years = np.arange(11)
            legacy_cumulative = []
            upgrade_cumulative = []
            
            leg_acc = 0.0
            upg_acc = capex
            
            for y in years:
                if y == 0:
                    legacy_cumulative.append(0.0)
                    upgrade_cumulative.append(capex)
                else:
                    if is_standalone:
                        annual_replacement_cost = 0.0
                        annual_legacy_energy_cost = annual_kwh_saved * tariff
                        annual_upgrade_energy_cost = 0.0
                    else:
                        maintenance_rate = 0.05 if "T8" in sel_cat_name else 0.02
                        replacement_unit_cost = 150.0 if "T8" in sel_cat_name else 1200.0
                        annual_replacement_cost = qty * maintenance_rate * replacement_unit_cost
                        annual_legacy_energy_cost = (qty * leg_watts * runtime * 365 / 1000.0) * tariff
                        annual_upgrade_energy_cost = (qty * upg_watts * runtime * 365 / 1000.0) * tariff
                        
                    leg_acc += annual_legacy_energy_cost + annual_replacement_cost
                    upg_acc += annual_upgrade_energy_cost
                    
                    legacy_cumulative.append(leg_acc)
                    upgrade_cumulative.append(upg_acc)
            
            df_tco = pd.DataFrame({
                'Legacy Setup': [v / 100000.0 for v in legacy_cumulative],
                'EcoSync Upgrade': [v / 100000.0 for v in upgrade_cumulative]
            }, index=years)
            
            st.line_chart(
                df_tco,
                color=['#F97316', '#10B981'],
                height=320,
                use_container_width=True
            )

    with chart_col2:
        with st.container(border=True):
            st.markdown("##### 5-Year Cumulative Expense Breakdown")
            st.caption("Comparing total cost compositions: Energy (OpEx) vs Maintenance (OpEx) vs Capital (CapEx).")
            
            if is_standalone:
                legacy_energy_total = annual_kwh_saved * tariff * 5
                legacy_maint_total = 0.0
                legacy_capex_total = 0.0
                
                upgrade_energy_total = 0.0
                upgrade_maint_total = 0.0
                upgrade_capex_total = capex
            else:
                legacy_energy_total = (qty * leg_watts * runtime * 365 / 1000.0) * tariff * 5
                legacy_maint_total = (qty * (0.05 if "T8" in sel_cat_name else 0.02) * (150.0 if "T8" in sel_cat_name else 1200.0) * 5)
                legacy_capex_total = 0.0
                
                upgrade_energy_total = (qty * upg_watts * runtime * 365 / 1000.0) * tariff * 5
                upgrade_maint_total = 0.0
                upgrade_capex_total = capex
            
            df_bar = pd.DataFrame({
                'Capital Expense (CapEx)': [legacy_capex_total / 100000.0, upgrade_capex_total / 100000.0],
                'Maintenance Cost': [legacy_maint_total / 100000.0, upgrade_maint_total / 100000.0],
                'Energy Cost': [legacy_energy_total / 100000.0, upgrade_energy_total / 100000.0]
            }, index=['Legacy Setup', 'EcoSync Upgrade'])
            
            st.bar_chart(
                df_bar,
                color=['#3B82F6', '#F97316', '#10B981'],
                height=320,
                use_container_width=True
            )

# ----------------- AUTHENTICATION HELPERS -----------------
def sign_in(email, password):
    res = db_run("SELECT id, email, role, associated_id FROM users WHERE email = :email AND password_text = :pwd", email=email, pwd=password)
    if res:
        # Check verification status for the profile if not admin
        user_id, user_email, role, assoc_id = res[0][0], res[0][1], res[0][2], res[0][3]
        is_verified = True
        
        if role == 'organization':
            check = db_run("SELECT is_verified FROM institutions WHERE id = :id", id=assoc_id)
            if check: is_verified = check[0][0]
        elif role == 'vendor':
            check = db_run("SELECT is_verified FROM vendors WHERE id = :id", id=assoc_id)
            if check: is_verified = check[0][0]
        elif role == 'recycler':
            check = db_run("SELECT is_verified FROM recyclers WHERE id = :id", id=assoc_id)
            if check: is_verified = check[0][0]
            
        st.session_state.user = {
            "id": user_id,
            "email": user_email,
            "role": role,
            "associated_id": assoc_id,
            "is_verified": is_verified
        }
        return True
    return False

def sign_up(email, password, role, name, extra_val=""):
    try:
        if role == "organization":
            res = db_run("INSERT INTO institutions (name, contact_email, location) VALUES (:name, :email, 'Kanpur, UP') RETURNING id", name=name, email=email)
            if not res: return False
            assoc_id = res[0][0]
        elif role == "vendor":
            res = db_run("INSERT INTO vendors (company_name, is_verified) VALUES (:name, FALSE) RETURNING id", name=name)
            if not res: return False
            assoc_id = res[0][0]
        elif role == "recycler":
            res = db_run("INSERT INTO recyclers (company_name, certification_id, is_verified) VALUES (:name, :extra, FALSE) RETURNING id", name=name, extra=extra_val)
            if not res: return False
            assoc_id = res[0][0]
            
        db_run("INSERT INTO users (email, password_text, role, associated_id) VALUES (:email, :pwd, :role, :assoc_id)", email=email, pwd=password, role=role, assoc_id=assoc_id)
        return True
    except Exception as e:
        st.error(f"Sign up error: {e}")
        return False

# ----------------- SIDEBAR & NAVIGATION -----------------
with st.sidebar:
    st.markdown(LOGO_SIDEBAR, unsafe_allow_html=True)
    st.markdown("Facilitating Green Tech Upgrades & Circular Compliance Logistics")
    st.markdown("---")
    
    if st.session_state.user:
        user_info = st.session_state.user
        role_label = user_info['role'].capitalize()
        st.markdown(f"**Logged in as:** `{user_info['email']}`")
        st.markdown(f"**Perspective:** `{role_label}`")
        if not user_info['is_verified'] and user_info['role'] != 'admin':
            st.warning("⚠️ Pending Admin Verification")
        else:
            st.success("✓ Verified Account")
            
        if st.button("Logout 🚪", use_container_width=True):
            st.session_state.user = None
            st.rerun()
    else:
        st.markdown("### Platform Access Portal")
        st.info("Log in or register to submit bidding quotes, create upgrades proposals, or certify CPCB disposal manifests.")
        
        if st.session_state.auth_page == "login":
            st.subheader("Login")
            login_email = st.text_input("Email", placeholder="e.g. admin@ecosync.com")
            login_pwd = st.text_input("Password", type="password")
            if st.button("Sign In 🔑", use_container_width=True):
                if sign_in(login_email, login_pwd):
                    st.success("Welcome back!")
                    st.rerun()
                else:
                    st.error("Invalid credentials.")
            st.markdown("<p style='font-size:13px; text-align:center;'>Don't have an account?</p>", unsafe_allow_html=True)
            if st.button("Register / Sign Up", use_container_width=True):
                st.session_state.auth_page = "signup"
                st.rerun()
        else:
            st.subheader("Sign Up")
            reg_role = st.selectbox("I want to register as an:", ["Organization", "Vendor", "Recycler"])
            reg_name = st.text_input("Organization / Company Name", placeholder="e.g. Axis College")
            reg_email = st.text_input("Login Email")
            reg_pwd = st.text_input("Password", type="password")
            
            reg_extra = ""
            if reg_role == "Recycler":
                reg_extra = st.text_input("CPCB Recycling Certification ID")
                
            if st.button("Submit Registration 🚀", use_container_width=True):
                if reg_name and reg_email and reg_pwd:
                    role_map = {"Organization": "organization", "Vendor": "vendor", "Recycler": "recycler"}
                    if sign_up(reg_email, reg_pwd, role_map[reg_role], reg_name, reg_extra):
                        st.success("Registration submitted! Pending Admin Verification.")
                        st.session_state.auth_page = "login"
                        st.rerun()
                    else:
                        st.error("Registration failed. Email might already exist.")
                else:
                    st.warning("Please fill all required fields.")
                    
            if st.button("Back to Login", use_container_width=True):
                st.session_state.auth_page = "login"
                st.rerun()

# ----------------- MAIN PAGES CONTENT -----------------

# Render guest dashboard landing page if not logged in
if st.session_state.user is None:
    # ----------------- HERO SECTION -----------------
    # CSS must be in a separate st.markdown to avoid Streamlit sanitizer issues
    st.markdown("""
    <style>
        .hero-container {
            text-align: center;
            padding: 50px 20px 30px 20px;
        }
        .hero-badge {
            display: inline-block;
            background: linear-gradient(135deg, rgba(16,185,129,0.15), rgba(56,189,248,0.15));
            border: 1px solid rgba(16,185,129,0.35);
            color: #059669;
            font-family: 'Inter', sans-serif;
            font-size: 13px;
            font-weight: 600;
            letter-spacing: 0.5px;
            padding: 7px 20px;
            border-radius: 999px;
            margin-bottom: 28px;
            animation: heroGlow 2.5s ease-in-out infinite;
        }
        @keyframes heroGlow {
            0%, 100% { box-shadow: 0 0 0 0 rgba(16,185,129,0.25); }
            50% { box-shadow: 0 0 24px 6px rgba(16,185,129,0.18); }
        }
        .hero-headline {
            font-family: 'Outfit', sans-serif;
            font-size: 2.8rem;
            font-weight: 700;
            line-height: 1.2;
            color: #1E293B;
            margin-bottom: 18px;
            max-width: 780px;
            margin-left: auto;
            margin-right: auto;
        }
        .hero-headline .green-word {
            background: linear-gradient(135deg, #059669, #10B981);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        .hero-sub {
            font-family: 'Inter', sans-serif;
            font-size: 1.05rem;
            font-weight: 400;
            color: #475569;
            max-width: 600px;
            margin: 0 auto 0 auto;
            line-height: 1.75;
        }
    </style>
    """, unsafe_allow_html=True)

    # Hero headline + subtitle (simple HTML — no deep nesting)
    st.markdown(f"""<div class="hero-container">
{LOGO_HERO}
<div class="hero-badge">\u26a1 Real-Time B2B Circular Procurement</div>
<div class="hero-headline">Synchronize Infrastructure Upgrades with <span class="green-word">Circular Logistics</span></div>
<div class="hero-sub">Calculate your total cost of ownership (TCO) savings, list your hardware requirements in the B2B marketplace, and automatically route old hardware into verified recycler streams.</div>
</div>""", unsafe_allow_html=True)

    # Stats bar as native Streamlit columns for reliability
    stat_c1, stat_c2, stat_c3, stat_c4 = st.columns(4)
    with stat_c1:
        with st.container(border=True):
            st.markdown("<p style='font-size:10px; font-weight:600; text-transform:uppercase; letter-spacing:1.2px; color:#64748B; margin-bottom:2px;'>Toxic Waste Diverted</p>", unsafe_allow_html=True)
            st.markdown("<p style='font-family:Outfit,sans-serif; font-size:1.5rem; font-weight:700; color:#059669; margin:0;'>42,850+ kg</p>", unsafe_allow_html=True)
    with stat_c2:
        with st.container(border=True):
            st.markdown("<p style='font-size:10px; font-weight:600; text-transform:uppercase; letter-spacing:1.2px; color:#64748B; margin-bottom:2px;'>Carbon Offsets (CO\u2082e)</p>", unsafe_allow_html=True)
            st.markdown("<p style='font-family:Outfit,sans-serif; font-size:1.5rem; font-weight:700; color:#0284C7; margin:0;'>1,240+ Tons</p>", unsafe_allow_html=True)
    with stat_c3:
        with st.container(border=True):
            st.markdown("<p style='font-size:10px; font-weight:600; text-transform:uppercase; letter-spacing:1.2px; color:#64748B; margin-bottom:2px;'>Total TCO Saved</p>", unsafe_allow_html=True)
            st.markdown("<p style='font-family:Outfit,sans-serif; font-size:1.5rem; font-weight:700; color:#D97706; margin:0;'>\u20b98.4M+</p>", unsafe_allow_html=True)
    with stat_c4:
        with st.container(border=True):
            st.markdown("<p style='font-size:10px; font-weight:600; text-transform:uppercase; letter-spacing:1.2px; color:#64748B; margin-bottom:2px;'>Active B2B Partners</p>", unsafe_allow_html=True)
            st.markdown("<p style='font-family:Outfit,sans-serif; font-size:1.5rem; font-weight:700; color:#7C3AED; margin:0;'>120+ Companies</p>", unsafe_allow_html=True)


    # 2. Interactive ROI Calculator Container
    st.markdown("### 📊 Interactive Decarbonization & TCO Simulation")
    st.markdown("Configure your current hardware layout to dynamically project operational utility savings and circular e-waste payloads.")
    
    col_calc_input, col_calc_metrics = st.columns([3, 2], gap="large")
    
    # Fetch comparison categories dynamically from Supabase
    db_categories = db_run("SELECT name, legacy_power_watts, upgrade_power_watts, cost_per_unit, is_standalone FROM comparison_categories")
    
    # Fallback to defaults if DB query fails or empty
    if not db_categories:
        categories_list = [
            ("Legacy T8 (36W) to Modern LED (18W)", 36.0, 18.0, 250.0, False),
            ("Standard Fan (75W) to BLDC Fan (28W)", 75.0, 28.0, 3000.0, False),
            ("Solar Panel Installation - On-Grid", None, None, 50000.0, True),
            ("Solar Panel Installation - Off-Grid", None, None, 75000.0, True),
            ("Solar Panel Installation - Hybrid", None, None, 95000.0, True)
        ]
    else:
        categories_list = [(r[0], float(r[1]) if r[1] is not None else None, float(r[2]) if r[2] is not None else None, float(r[3]), r[4]) for r in db_categories]
    
    category_names = [c[0] for c in categories_list]
    
    with col_calc_input:
        with st.container(border=True):
            st.markdown("##### Infrastructure Settings")
            sel_cat_name = st.selectbox("Upgrade Category / Option", category_names)
            
            # Find selected category parameters
            sel_cat = next(c for c in categories_list if c[0] == sel_cat_name)
            name, leg_watts, upg_watts, cost_unit, is_standalone = sel_cat
            
            qty = st.slider("Quantity of Hardware to Upgrade", min_value=10, max_value=5000, value=500, step=50)
            
            # Runtime is not required for purely standalone updates like solar (which produces avg 4 hours/day of light energy)
            if is_standalone:
                runtime = 4.0
                st.info("ℹ️ Standalone dynamic parameters preset to average daylight production (4.0 hrs/day).")
            else:
                runtime = st.slider("Daily Runtime (Hours / Day)", min_value=1, max_value=24, value=12)
                
            tariff = st.slider("Electricity Tariff Rate (INR / kWh)", min_value=1, max_value=24, value=8)
            
            capex = qty * cost_unit
            st.markdown(f"<p style='font-size: 15px; font-weight: bold; margin-top: 15px;'>Total Upfront Capital Cost (CapEx): <span style='color: #10B981;'>₹{capex:,.0f}</span></p>", unsafe_allow_html=True)

    # Dynamic metrics calculations
    if is_standalone:
        # Standalone upgrade like solar panel produces on-grid energy directly.
        # We assume 1 kW panel costs ₹50,000 to ₹95,000 (unit cost).
        # A 1 kW system produces ~4 kWh of electricity per day.
        annual_kwh_saved = qty * 4.0 * 365.0
    else:
        # Standard power savings formula
        watts_saved = leg_watts - upg_watts
        annual_kwh_saved = (qty * watts_saved * runtime * 365) / 1000.0
        
    annual_roi_savings = annual_kwh_saved * tariff
    co2_tons = (annual_kwh_saved * 0.82) / 1000.0
    payback_years = capex / annual_roi_savings if annual_roi_savings > 0 else 0.0
    
    # Standalone modules (like Solar PV) weigh ~18kg each, legacy lamps weigh 0.25kg, fans 8kg
    unit_weight = 18.0 if is_standalone else (8.0 if "Fan" in sel_cat_name else 0.25)
    ewaste_weight_kg = qty * unit_weight

    with col_calc_metrics:
        with st.container(border=True):
            st.markdown("##### Projected Outcomes")
            r_col1, r_col2 = st.columns(2)
            with r_col1:
                with st.container(border=True):
                    st.markdown("<p class='metric-label'>Annual ROI Savings</p>", unsafe_allow_html=True)
                    st.markdown(f"<p class='metric-value' style='color:#10B981;'>₹{annual_roi_savings:,.0f}</p>", unsafe_allow_html=True)
                    st.caption("Operational savings per year")
                with st.container(border=True):
                    st.markdown("<p class='metric-label'>CO₂ Emissions Reduced</p>", unsafe_allow_html=True)
                    st.markdown(f"<p class='metric-value' style='color:#38BDF8;'>{co2_tons:.2f} Tons</p>", unsafe_allow_html=True)
                    st.caption("Offset annually (CO₂e)")
            with r_col2:
                with st.container(border=True):
                    st.markdown("<p class='metric-label'>Payback Period</p>", unsafe_allow_html=True)
                    st.markdown(f"<p class='metric-value' style='color:#F59E0B;'>{payback_years:.2f} Yrs</p>", unsafe_allow_html=True)
                    st.caption("Break-even ROI point")
                with st.container(border=True):
                    st.markdown("<p class='metric-label'>Pending E-Waste Load</p>", unsafe_allow_html=True)
                    st.markdown(f"<p class='metric-value' style='color:#EF4444;'>{ewaste_weight_kg:,.0f} kg</p>", unsafe_allow_html=True)
                    st.caption("Hardware routed to recyclers")

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. Dual Charts Rendering
    render_financial_charts(qty, runtime, tariff, leg_watts, upg_watts, cost_unit, is_standalone, sel_cat_name)

    st.markdown("<br>", unsafe_allow_html=True)

    # 4. Timeline
    with st.container(border=True):
        st.markdown("##### Hardware Life & E-waste Recycling Cycle")
        st.caption("Timeline of events triggered by the deployment of upgrade options.")
        
        t_col1, t_col2, t_col3, t_col4 = st.columns(4)
        with t_col1:
            st.markdown("<div class='timeline-circle'>01</div>", unsafe_allow_html=True)
            st.markdown("**Audit & Log**")
            st.markdown("<p style='font-size: 13px; color: #94A3B8;'>Old facility assets are catalogued and logged inside the Supabase repository.</p>", unsafe_allow_html=True)
        with t_col2:
            st.markdown("<div class='timeline-circle'>02</div>", unsafe_allow_html=True)
            st.markdown("**Bidding & Tender**")
            st.markdown("<p style='font-size: 13px; color: #94A3B8;'>Tenders go live. Verified regional vendor bids are received and reviewed by the campus board.</p>", unsafe_allow_html=True)
        with t_col3:
            st.markdown("<div class='timeline-circle'>03</div>", unsafe_allow_html=True)
            st.markdown("**Compliant Install**")
            st.markdown("<p style='font-size: 13px; color: #94A3B8;'>New hardware is deployed. Old legacy elements are safely contained for recycler collection.</p>", unsafe_allow_html=True)
        with t_col4:
            st.markdown("<div class='timeline-circle'>04</div>", unsafe_allow_html=True)
            st.markdown("**Certified Disposal**")
            st.markdown("<p style='font-size: 13px; color: #94A3B8;'>Recyclers process elements, issuing legal e-waste compliance manifests and green credits.</p>", unsafe_allow_html=True)

else:
    # ----------------- AUTHENTICATED ROLES CONTROLS -----------------
    user = st.session_state.user
    
    if user['role'] == "admin":
        # ----------------- ADMIN VIEW -----------------
        st.markdown("### 👑 Administrator Governance Dashboard")
        admin_tab_verify, admin_tab_categories = st.tabs(["🔒 Accounts Verification", "⚙️ Comparison Categories Manager"])
        
        with admin_tab_verify:
            st.markdown("##### Process Pending Registrations")
            st.write("Review and verify institutional organizations, marketplace vendors, and recycling companies.")
            
            # Fetch unverified organizations
            unverified_orgs = db_run("SELECT id, name, contact_email FROM institutions WHERE is_verified = FALSE")
            unverified_vendors = db_run("SELECT id, company_name FROM vendors WHERE is_verified = FALSE")
            unverified_recyclers = db_run("SELECT id, company_name, certification_id FROM recyclers WHERE is_verified = FALSE")
            
            # Display lists
            if not unverified_orgs and not unverified_vendors and not unverified_recyclers:
                st.success("No pending verifications found!")
                
            if unverified_orgs:
                st.markdown("##### Pending Organizations (Institutions)")
                for org in unverified_orgs:
                    with st.container(border=True):
                        col_o1, col_o2 = st.columns([4, 1])
                        with col_o1:
                            st.markdown(f"**Name:** {org[1]} &nbsp;&nbsp;&nbsp; **Email:** {org[2]}")
                        with col_o2:
                            if st.button("Approve 🏫", key=f"verify_org_{org[0]}"):
                                db_run("UPDATE institutions SET is_verified = TRUE WHERE id = :id", id=org[0])
                                st.success(f"Approved {org[1]}!")
                                st.rerun()
                                
            if unverified_vendors:
                st.markdown("##### Pending Marketplace Vendors")
                for vend in unverified_vendors:
                    with st.container(border=True):
                        col_v1, col_v2 = st.columns([4, 1])
                        with col_v1:
                            st.markdown(f"**Company Name:** {vend[1]}")
                        with col_v2:
                            if st.button("Approve 💼", key=f"verify_vend_{vend[0]}"):
                                db_run("UPDATE vendors SET is_verified = TRUE WHERE id = :id", id=vend[0])
                                st.success(f"Approved {vend[1]}!")
                                st.rerun()
                                
            if unverified_recyclers:
                st.markdown("##### Pending E-Waste Recyclers")
                for rec in unverified_recyclers:
                    with st.container(border=True):
                        col_r1, col_r2 = st.columns([4, 1])
                        with col_r1:
                            st.markdown(f"**Recycler:** {rec[1]} &nbsp;&nbsp;&nbsp; **CPCB Cert ID:** `{rec[2]}`")
                        with col_r2:
                            if st.button("Approve ♻️", key=f"verify_rec_{rec[0]}"):
                                db_run("UPDATE recyclers SET is_verified = TRUE WHERE id = :id", id=rec[0])
                                st.success(f"Approved {rec[1]}!")
                                st.rerun()
                                
        with admin_tab_categories:
            st.markdown("##### Add Upgrades Comparison Category / Option")
            with st.container(border=True):
                cat_name = st.text_input("Upgrade Option Name", placeholder="e.g. Standard Fan (75W) to BLDC Fan (28W)")
                is_stand = st.checkbox("Is Standalone Upgrade? (e.g. Solar PV)")
                
                leg_w = None
                upg_w = None
                
                if not is_stand:
                    col_w1, col_w2 = st.columns(2)
                    with col_w1:
                        leg_w = st.number_input("Legacy Device Power (Watts)", min_value=1.0, value=40.0)
                    with col_w2:
                        upg_w = st.number_input("Modern Upgrade Power (Watts)", min_value=1.0, value=18.0)
                        
                cost_u = st.number_input("Upfront Capital Cost per Unit (INR)", min_value=1.0, value=250.0)
                
                if st.button("Create Upgrade Category ⚙️"):
                    if cat_name:
                        db_run("""
                            INSERT INTO comparison_categories (name, legacy_power_watts, upgrade_power_watts, cost_per_unit, is_standalone)
                            VALUES (:name, :leg, :upg, :cost, :stand)
                        """, name=cat_name, leg=leg_w, upg=upg_w, cost=cost_u, stand=is_stand)
                        st.success("New upgrade category successfully registered!")
                        st.rerun()
                    else:
                        st.warning("Category name is required.")
                        
    elif user['role'] == "organization":
        # ----------------- ORGANIZATION VIEW -----------------
        st.markdown("### 🏫 Institutional Upgrades Board")
        org_tab_analyze, org_tab_procure, org_tab_dispose = st.tabs([
            "📊 Analyze & Create Tender", 
            "🤝 Marketplace Bids", 
            "🔄 Circular Disposal Loop"
        ])
        
        # Pull categories for dropdown
        db_categories = db_run("SELECT name, legacy_power_watts, upgrade_power_watts, cost_per_unit, is_standalone FROM comparison_categories")
        if not db_categories:
            categories_list = [("Legacy T8 (36W) to Modern LED (18W)", 36.0, 18.0, 250.0, False)]
        else:
            categories_list = [(r[0], float(r[1]) if r[1] is not None else None, float(r[2]) if r[2] is not None else None, float(r[3]), r[4]) for r in db_categories]
        category_names = [c[0] for c in categories_list]
        
        with org_tab_analyze:
            st.markdown("##### Simulate Upgrades and Publish Requirement Tenders")
            
            # Blueprint Extractor Uploader
            st.markdown("### 📁 Blueprint & Utility Bill AI Extractor")
            uploaded_file = st.file_uploader(
                "Upload a PDF or CSV blueprint / utility bill to extract facility parameters automatically",
                type=["pdf", "csv"]
            )
            
            if uploaded_file is not None:
                file_key = f"processed_{uploaded_file.name}_{uploaded_file.size}"
                if st.session_state.get("last_uploaded_file_key") != file_key:
                    # Enforce checking of GEMINI_API_KEY presence
                    gemini_key = os.getenv("GEMINI_API_KEY")
                    if not gemini_key:
                        st.error("🔑 GEMINI_API_KEY is not configured! Please configure it in your `.env` file to use the AI Extractor.")
                    else:
                        with st.spinner("🤖 EcoSync AI Auditor is analyzing the uploaded file..."):
                            # Ensure temp directory exists
                            os.makedirs("./temp_uploads", exist_ok=True)
                            temp_path = os.path.join("./temp_uploads", uploaded_file.name)
                            
                            try:
                                with open(temp_path, "wb") as f:
                                    f.write(uploaded_file.getbuffer())
                                
                                from agent_extractor import extract_facility_data
                                import asyncio
                                
                                extracted_data = asyncio.run(extract_facility_data(temp_path))
                                
                                # Update session state
                                st.session_state.extracted_qty = int(extracted_data.legacy_t8_count)
                                st.session_state.extracted_runtime = float(extracted_data.daily_runtime_hours)
                                st.session_state.extracted_tariff = float(extracted_data.local_tariff_inr)
                                st.session_state.last_uploaded_file_key = file_key
                                st.success("🎉 Successfully extracted facility parameters!")
                            except Exception as e:
                                st.error(f"Failed to extract blueprint data: {e}")
                            finally:
                                if os.path.exists(temp_path):
                                    os.remove(temp_path)
            
            col_o_i, col_o_m = st.columns([3, 2], gap="large")
            with col_o_i:
                with st.container(border=True):
                    st.subheader("Configure Upgrade Requirements")
                    sel_cat_name = st.selectbox("Category Select", category_names)
                    sel_cat = next(c for c in categories_list if c[0] == sel_cat_name)
                    name, leg_watts, upg_watts, cost_unit, is_standalone = sel_cat
                    
                    o_qty = st.number_input(
                        "Required Units Quantity", 
                        min_value=1, 
                        max_value=5000, 
                        key="extracted_qty", 
                        step=50
                    )
                    
                    if is_standalone:
                        o_runtime = 4.0
                    else:
                        o_runtime = st.number_input(
                            "Expected Daily Runtime (Hours)", 
                            min_value=1.0, 
                            max_value=24.0, 
                            key="extracted_runtime", 
                            step=1.0
                        )
                        
                    o_tariff = st.number_input(
                        "Tariff Rate (INR/kWh)", 
                        min_value=1.0, 
                        max_value=24.0, 
                        key="extracted_tariff", 
                        step=1.0
                    )
                    
                    o_capex = o_qty * cost_unit
                    
                    if st.button("Publish Marketplace Tender / Requirement 🚀"):
                        db_run("""
                            INSERT INTO requirements (institution_id, equipment_type, quantity, status)
                            VALUES (:inst_id, :eq_type, :qty, 'open')
                        """, inst_id=user['associated_id'], eq_type=sel_cat_name, qty=o_qty)
                        st.success("Tender proposal has been successfully posted to the verified B2B marketplace!")
                        st.rerun()
                        
            # Calculations
            if is_standalone:
                o_annual_kwh = o_qty * 4.0 * 365.0
            else:
                o_annual_kwh = (o_qty * (leg_watts - upg_watts) * o_runtime * 365) / 1000.0
            o_savings = o_annual_kwh * o_tariff
            o_payback = o_capex / o_savings if o_savings > 0 else 0.0
            o_co2 = (o_annual_kwh * 0.82) / 1000.0
            
            with col_o_m:
                with st.container(border=True):
                    st.subheader("Interactive Metrics Summary")
                    st.write(f"Estimated Upfront CapEx: **₹{o_capex:,.0f}**")
                    st.write(f"Projected Annual Utility Savings: **₹{o_savings:,.0f}**")
                    st.write(f"Estimated Payback Window: **{o_payback:.2f} Years**")
                    st.write(f"Carbon Footprint Reduction: **{o_co2:.2f} Tons CO₂/year**")
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.subheader("📊 Projected Upgrade Financials")
            render_financial_charts(o_qty, o_runtime, o_tariff, leg_watts, upg_watts, cost_unit, is_standalone, sel_cat_name)
                    
        with org_tab_procure:
            st.markdown("##### Active Tenders & Bidding Proposals")
            
            # Fetch posted requirements
            reqs = db_run("SELECT id, equipment_type, quantity, status FROM requirements WHERE institution_id = :id", id=user['associated_id'])
            
            if not reqs:
                st.info("No active tenders published yet. Go to the 'Analyze & Create Tender' tab to post your requirements.")
            else:
                for req in reqs:
                    req_id, eq_type, quantity, status = req[0], req[1], req[2], req[3]
                    
                    with st.container(border=True):
                        st.markdown(f"##### Project: {eq_type} ({quantity} Units) &nbsp;&nbsp;&nbsp;&nbsp; Status: `{status.upper()}`")
                        
                        # Fetch bids on this requirement (including proposal_text)
                        bids = db_run("""
                            SELECT b.id, v.company_name, b.total_cost_inr, b.warranty_years, b.status, b.proposal_text 
                            FROM bids b 
                            JOIN vendors v ON b.vendor_id = v.id 
                            WHERE b.requirement_id = :id
                        """, id=req_id)
                        
                        if not bids:
                            st.caption("Waiting for verified vendors to submit bid quotes...")
                        else:
                            # AI Normalization comparison matrix
                            raw_bids_text_list = []
                            for b in bids:
                                v_name = b[1]
                                total_cost = float(b[2])
                                warranty = b[3]
                                raw_text = b[5]
                                
                                raw_bids_text_list.append(
                                    f"Vendor Name: {v_name}\n"
                                    f"Total Cost: ₹{total_cost:,.0f}\n"
                                    f"Warranty: {warranty} years\n"
                                    f"Proposal Details: {raw_text}\n"
                                    "---"
                                )
                            
                            aggregated_bids_text = "\n".join(raw_bids_text_list)
                            cache_key = f"normalized_{req_id}_{len(bids)}"
                            
                            if cache_key not in st.session_state:
                                gemini_key = os.getenv("GEMINI_API_KEY")
                                if not gemini_key:
                                    st.warning("🔑 Configure GEMINI_API_KEY in `.env` to enable side-by-side AI Bid Comparison Matrix.")
                                    st.session_state[cache_key] = None
                                else:
                                    with st.spinner("🤖 EcoSync AI is parsing and normalizing bids..."):
                                        try:
                                            from agent_normalizer import normalize_bids
                                            import asyncio
                                            
                                            normalized_list = asyncio.run(normalize_bids(aggregated_bids_text))
                                            normalized_dicts = [nb.model_dump() for nb in normalized_list]
                                            st.session_state[cache_key] = normalized_dicts
                                        except Exception as e:
                                            st.error(f"Failed to normalize bids: {e}")
                                            st.session_state[cache_key] = None
                                            
                            normalized_data = st.session_state.get(cache_key)
                            if normalized_data:
                                st.markdown("##### 📋 AI Side-by-Side Bid Comparison Matrix")
                                df = pd.DataFrame(normalized_data)
                                # Rename columns for a polished look
                                df.columns = [
                                    "Vendor Name", 
                                    "Total Cost (INR)", 
                                    "Warranty (Years)", 
                                    "Installation Included", 
                                    "Taxes Included"
                                ]
                                st.dataframe(df, use_container_width=True)
                                st.markdown("---")
                                
                            for bid in bids:
                                bid_id, v_name, cost, warranty, b_status, b_prop_text = bid[0], bid[1], float(bid[2]), bid[3], bid[4], bid[5]
                                col_b1, col_b2, col_b3, col_b4 = st.columns([2, 1, 1, 1])
                                with col_b1:
                                    st.markdown(f"**Vendor:** {v_name}")
                                with col_b2:
                                    st.markdown(f"**Cost:** ₹{cost:,.0f}")
                                with col_b3:
                                    st.markdown(f"**Warranty:** {warranty} Yrs")
                                with col_b4:
                                    if status == 'open':
                                        if st.button("Accept Bid 🤝", key=f"accept_{bid_id}"):
                                            # Accept Bid execution logic
                                            db_run("UPDATE bids SET status = 'accepted' WHERE id = :id", id=bid_id)
                                            db_run("UPDATE bids SET status = 'rejected' WHERE id != :id AND requirement_id = :req_id", id=bid_id, req_id=req_id)
                                            db_run("UPDATE requirements SET status = 'bidding_closed' WHERE id = :req_id", req_id=req_id)
                                            
                                            # Auto-assign to a CPCB recycler
                                            # We fetch the first verified recycler for dynamic mock pairing
                                            recycler_list = db_run("SELECT id FROM recyclers WHERE is_verified = TRUE LIMIT 1")
                                            rec_id = recycler_list[0][0] if recycler_list else None
                                            
                                            if rec_id:
                                                # AI-powered hazardous weight estimation
                                                gemini_key = os.getenv("GEMINI_API_KEY")
                                                if gemini_key:
                                                    with st.spinner("🤖 AI Agent estimating hazardous material weight..."):
                                                        try:
                                                            from agent_manifest import estimate_hazardous_weight
                                                            import asyncio
                                                            est_weight = asyncio.run(estimate_hazardous_weight(eq_type, quantity))
                                                        except Exception:
                                                            # Fallback to hardcoded multiplier
                                                            weight_multiplier = 18.0 if "Solar" in eq_type else (8.0 if "Fan" in eq_type else 0.25)
                                                            est_weight = quantity * weight_multiplier
                                                else:
                                                    # Fallback to hardcoded multiplier when no API key
                                                    weight_multiplier = 18.0 if "Solar" in eq_type else (8.0 if "Fan" in eq_type else 0.25)
                                                    est_weight = quantity * weight_multiplier
                                                
                                                db_run("""
                                                    INSERT INTO ewaste_manifests (accepted_bid_id, recycler_id, estimated_hazardous_weight_kg, manifest_status)
                                                    VALUES (:bid_id, :rec_id, :weight, 'pending_pickup')
                                                """, bid_id=bid_id, rec_id=rec_id, weight=est_weight)
                                                
                                            st.success(f"Accepted bid from {v_name}! The mandatory e-waste disposal loop is initialized.")
                                            st.rerun()
                                    else:
                                        status_text = "ACCEPTED ✓" if b_status == 'accepted' else "REJECTED"
                                        st.markdown(f"**{status_text}**")
                                        
        with org_tab_dispose:
            st.markdown("##### Mandatory Circular Disposal Tracking")
            
            # Fetch e-waste manifests with institution and vendor names for PDF generation
            manifests = db_run("""
                SELECT m.id, r.equipment_type, r.quantity, rec.company_name, 
                       m.estimated_hazardous_weight_kg, m.manifest_status,
                       i.name AS institution_name, v.company_name AS vendor_name
                FROM ewaste_manifests m 
                JOIN bids b ON m.accepted_bid_id = b.id 
                JOIN requirements r ON b.requirement_id = r.id 
                JOIN recyclers rec ON m.recycler_id = rec.id 
                JOIN institutions i ON r.institution_id = i.id
                JOIN vendors v ON b.vendor_id = v.id
                WHERE r.institution_id = :id
            """, id=user['associated_id'])
            
            if not manifests:
                st.info("No active e-waste manifests. Accept vendor bids in the 'Marketplace Bids' tab to trigger logistics.")
            else:
                for man in manifests:
                    man_id = man[0]
                    eq_type = man[1]
                    quantity = man[2]
                    rec_name = man[3]
                    weight = float(man[4])
                    m_status = man[5]
                    inst_name = man[6]
                    vendor_name = man[7]
                    
                    with st.container(border=True):
                        col_m1, col_m2 = st.columns(2)
                        with col_m1:
                            st.markdown(f"**Manifest Reference:** `{man_id}`")
                            st.markdown(f"**Replaced Hardware:** {eq_type} ({quantity} Units)")
                            st.markdown(f"**Assigned Processor:** {rec_name}")
                        with col_m2:
                            st.markdown(f"**Estimated Hazardous Weight:** `{weight:,.1f} kg`")
                            status_c = "#D97706" if m_status == 'pending_pickup' else "#059669"
                            st.markdown(f"**Compliance Status:** <span style='background-color:{status_c}; color:white; padding:3px 8px; border-radius:4px;'>{m_status.upper()}</span>", unsafe_allow_html=True)
                            
                            # Generate PDF manifest for download
                            from agent_manifest import generate_manifest_pdf
                            pdf_bytes = generate_manifest_pdf(
                                manifest_id=str(man_id),
                                institution_name=inst_name,
                                vendor_name=vendor_name,
                                equipment_type=eq_type,
                                quantity=quantity,
                                recycler_name=rec_name,
                                estimated_weight_kg=weight
                            )
                            st.download_button(
                                label="Download E-Waste Manifest PDF ♻️",
                                data=pdf_bytes,
                                file_name=f"manifest_{str(man_id)[:8]}.pdf",
                                mime="application/pdf",
                                key=f"pdf_{man_id}"
                            )
                            
    elif user['role'] == "vendor":
        # ----------------- VENDOR VIEW -----------------
        st.markdown("### 💼 Green Tech Vendor Action Portal")
        
        if not user['is_verified']:
            st.warning("⚠️ **Account Pending Approval**: You cannot place bids or proposal prices until your vendor profile has been verified and approved by the platform administrator.")
        else:
            vendor_tab_tenders, vendor_tab_mybids = st.tabs(["🤝 Active Marketplace Tenders", "📋 My Submitted Proposals"])
            
            with vendor_tab_tenders:
                st.markdown("##### Browse Open Upgrade Tenders")
                
                # Fetch open requirements
                open_reqs = db_run("""
                    SELECT r.id, i.name, r.equipment_type, r.quantity, r.status 
                    FROM requirements r 
                    JOIN institutions i ON r.institution_id = i.id 
                    WHERE r.status = 'open'
                """)
                
                if not open_reqs:
                    st.success("No open upgrade tenders found at this moment.")
                else:
                    for req in open_reqs:
                        req_id, inst_name, eq_type, quantity, req_status = req[0], req[1], req[2], req[3], req[4]
                        
                        with st.container(border=True):
                            col_t1, col_t2 = st.columns([4, 1])
                            with col_t1:
                                st.markdown(f"##### Institution: {inst_name}")
                                st.markdown(f"Upgrade Requirement: **{eq_type} ({quantity} units)**")
                            with col_t2:
                                # Bid Input form toggle
                                with st.expander("Submit Bid Quote 🤝"):
                                    bid_cost = st.number_input("Total Proposal Cost (INR)", min_value=1.0, value=quantity * 250.0, key=f"cost_{req_id}")
                                    bid_warranty = st.number_input("Warranty Length (Years)", min_value=1, max_value=20, value=5, key=f"warranty_{req_id}")
                                    bid_proposal_text = st.text_area(
                                        "Bid Proposal Details (Raw Text)",
                                        placeholder="e.g. Price includes full installation and local GST taxes.",
                                        key=f"proposal_{req_id}"
                                    )
                                    
                                    if st.button("Confirm Quote Bidding 🚀", key=f"btn_{req_id}"):
                                        # Submit bid
                                        db_run("""
                                            INSERT INTO bids (requirement_id, vendor_id, total_cost_inr, warranty_years, proposal_text, status)
                                            VALUES (:req_id, :v_id, :cost, :warranty, :prop_text, 'pending')
                                        """, req_id=req_id, v_id=user['associated_id'], cost=bid_cost, warranty=bid_warranty, prop_text=bid_proposal_text)
                                        st.success("Your competitive quote bid has been submitted!")
                                        st.rerun()
                                        
            with vendor_tab_mybids:
                st.markdown("##### Tracking Your Quotes Proposals")
                
                my_bids = db_run("""
                    SELECT b.id, r.equipment_type, r.quantity, b.total_cost_inr, b.warranty_years, b.status 
                    FROM bids b 
                    JOIN requirements r ON b.requirement_id = r.id 
                    WHERE b.vendor_id = :id
                """, id=user['associated_id'])
                
                if not my_bids:
                    st.info("No bids submitted yet.")
                else:
                    for bid in my_bids:
                        bid_id, eq_type, qty, cost, warranty, status = bid[0], bid[1], bid[2], float(bid[3]), bid[4], bid[5]
                        with st.container(border=True):
                            col_myb1, col_myb2 = st.columns(2)
                            with col_myb1:
                                st.markdown(f"**Target Project:** {eq_type} ({qty} units)")
                                st.markdown(f"**Submitted Cost:** ₹{cost:,.0f} &nbsp;&nbsp;&nbsp;&nbsp; **Warranty:** {warranty} Years")
                            with col_myb2:
                                status_col = "#D97706" if status == 'pending' else "#059669" if status == 'accepted' else "#EF4444"
                                st.markdown(f"**Proposal Status:** <span style='background-color:{status_col}; color:white; padding:3px 8px; border-radius:4px;'>{status.upper()}</span>", unsafe_allow_html=True)
                                
    elif user['role'] == "recycler":
        # ----------------- RECYCLER VIEW -----------------
        st.markdown("### ♻️ E-Waste Circular Recycler Portal")
        
        if not user['is_verified']:
            st.warning("⚠️ **Account Pending Approval**: You cannot process e-waste manifests or issue compliance certifications until your recycler profile has been verified and approved by the platform administrator.")
        else:
            st.markdown("##### Assigned E-Waste Compliance Manifests")
            
            # Fetch recycler's manifests
            manifests = db_run("""
                SELECT m.id, i.name, r.equipment_type, r.quantity, m.estimated_hazardous_weight_kg, m.manifest_status 
                FROM ewaste_manifests m 
                JOIN bids b ON m.accepted_bid_id = b.id 
                JOIN requirements r ON b.requirement_id = r.id 
                JOIN institutions i ON r.institution_id = i.id 
                WHERE m.recycler_id = :id
            """, id=user['associated_id'])
            
            if not manifests:
                st.success("No active e-waste collection jobs assigned to your company.")
            else:
                for man in manifests:
                    man_id, inst_name, eq_type, qty, weight, status = man[0], man[1], man[2], man[3], float(man[4]), man[5]
                    
                    with st.container(border=True):
                        col_rec1, col_rec2 = st.columns(2)
                        with col_rec1:
                            st.markdown(f"**Manifest ID:** `{man_id}`")
                            st.markdown(f"**Source Institution:** {inst_name}")
                            st.markdown(f"**Upgrade Waste details:** {eq_type} ({qty} Replaced Units)")
                            st.markdown(f"**Estimated Weight:** `{weight:,.1f} kg`")
                        with col_rec2:
                            status_col = "#D97706" if status == 'pending_pickup' else "#059669"
                            st.markdown(f"**Manifest Status:** <span style='background-color:{status_col}; color:white; padding:3px 8px; border-radius:4px;'>{status.upper()}</span>", unsafe_allow_html=True)
                            st.markdown("<br>", unsafe_allow_html=True)
                            
                            # Pickup collection triggers
                            if status == 'pending_pickup':
                                if st.button("Complete Circular Pickup & Certify ♻️", key=f"collect_{man_id}"):
                                    db_run("UPDATE ewaste_manifests SET manifest_status = 'disposed_safely' WHERE id = :id", id=man_id)
                                    st.success("E-waste pickup logged and certified CPCB compliance code issued!")
                                    st.rerun()
                            else:
                                st.button("Disposed & Certified ✓", key=f"cert_{man_id}", disabled=True)
