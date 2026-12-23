import streamlit as st
import math
import json

# ==========================================
# 1. PAGE CONFIGURATION & GLOBAL STYLING
# ==========================================
st.set_page_config(page_title="Blood Bank Refrigerator Model", layout="wide", page_icon="🩸")

st.markdown("""
    <style>
        /* Import Premium Font */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;700&display=swap');
        
        /* Apply Font Globally */
        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }

        /* Professional Medical/Engineering Background Image */
        .stApp {
            background-image: url('https://images.unsplash.com/photo-1557683316-973673baf926?q=80&w=2029&auto=format&fit=crop');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }
        
        /* Main Content Glassmorphism Container */
        .block-container {
            background-color: rgba(255, 255, 255, 0.92);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border-radius: 16px;
            padding: 3rem !important;
            margin-top: 2rem;
            margin-bottom: 2rem;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
            max-width: 1400px !important;
        }
        
        /* Global Text Elements */
        p, li, [data-testid="stMarkdownContainer"] p, div[data-testid="stText"] {
            color: #334155 !important;
            font-size: 14px !important; 
        }
        
        /* Clean Headers */
        h1, h2, h3, h4, h5, h6 {
            color: #0f172a !important;
            font-weight: 700 !important;
            letter-spacing: -0.5px;
        }

        /* 🟡 YELLOW INPUT IDENTIFIERS - Number Input styling */
        div[data-baseweb="input"], div[data-baseweb="select"], div[role="radiogroup"] {
            background-color: #ffffff !important;
            border: 1px solid #cbd5e1 !important;
            border-left: 4px solid #facc15 !important; 
            border-radius: 6px !important;
            box-shadow: inset 0 2px 4px 0 rgba(0, 0, 0, 0.02);
            transition: all 0.2s ease-in-out;
            padding-left: 5px;
        }
        
        div[data-baseweb="input"] input {
            color: #0f172a !important;
            font-size: 14px !important; 
            font-weight: 600 !important;
        }
        
        div[data-baseweb="input"]:focus-within {
            border-color: #3b82f6 !important;
            border-left: 4px solid #3b82f6 !important;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2) !important;
        }

        /* 🟢 GREEN & 🟠 ORANGE OUTPUTS - Metric Cards */
        div[data-testid="stMetric"] {
            background: #ffffff !important;
            border: 1px solid #e2e8f0 !important;
            border-top: 4px solid #10b981 !important; /* Green Indicator by default */
            padding: 15px !important;
            border-radius: 8px !important;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03) !important;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-4px);
            box-shadow: 0 10px 15px -3px rgba(16, 185, 129, 0.15), 0 4px 6px -2px rgba(16, 185, 129, 0.05) !important;
        }
        div[data-testid="stMetricLabel"] {
            font-size: 13px !important;
            font-weight: 600 !important;
            color: #64748b !important;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        div[data-testid="stMetricValue"] {
            font-size: 22px !important;
            font-weight: 700 !important;
            color: #0f172a !important;
        }
        
        /* Expander Styling */
        [data-testid="stExpander"] {
            background: #f8fafc !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 8px !important;
            box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05) !important;
            margin-bottom: 0.5rem;
        }
        [data-testid="stExpander"] summary {
            font-weight: 700 !important;
            color: #1e293b !important;
            font-size: 16px !important;
            background-color: #ffffff;
            border-radius: 8px;
            padding: 10px;
        }
        
        /* Horizontal Rule */
        hr {
            border-color: #e2e8f0 !important; 
            margin-top: 1rem;
            margin-bottom: 1rem;
        }

        /* Custom UI classes */
        .row-text { padding-top: 8px; font-weight: 600; color: #1e293b; }
        .ref-text { padding-top: 8px; color: #64748b; font-size: 13px !important; font-style: italic;}
    </style>
""", unsafe_allow_html=True)

# Helper function to render "Calculated Yellow/Blue Cells" beautifully
def calc_box(label, value, unit="", format_str="{:,.4f}"):
    st.markdown(f"<div style='padding-top: 8px; font-weight: 700; color: #0284c7; font-size: 13px;'>{label}</div>", unsafe_allow_html=True)
    st.markdown(f"<div style='padding: 10px 12px; background: #f0f9ff; border: 1px solid #bae6fd; border-left: 4px solid #0ea5e9; border-radius: 6px; font-weight: 600; color: #0f172a; font-size: 14px; margin-bottom: 1rem; box-shadow: inset 0 2px 4px 0 rgba(0, 0, 0, 0.02);'>{format_str.format(value)} {unit}</div>", unsafe_allow_html=True)

# ==========================================
# 2. SESSION STATE MANAGEMENT & DEFAULTS
# ==========================================
defaults = {
    # Dimension & Transmission
    "w_int": 61.0, "w_ins": 8.0, "w_ext": 0.0,
    "d_int": 52.9, "d_ins": 8.0, "d_ext": 0.0,
    "h_int": 130.0, "h_ins": 8.0, "h_ext": 0.0,
    "k_puf": 0.0216, "t_int": 2.0, "t_ext": 25.0, "cp_load": 3.6,
    "enthalpy_amb": 56.0, "enthalpy_int": 12.8, "rho_air": 1.25,
    "door_spill": 60.0, "door_opens": 10.0,
    
    # Internal Equipment (Qint)
    "evap_fan_w": 10.0, "num_fans": 2.0, "led_w": 6.0,
    
    # Shelves and Blood Bags
    "num_shelves": 6.0, "bags_per_shelf": 50.0, "cp_hdpe": 1.9, "mass_per_basket": 2.0, "tot_plastic_mass_internal": 9.0,
    "tot_blood_bags_in": 300.0, "blood_fill_ml": 450.0, "rho_blood": 1.05, "mass_per_shelf": 4.0, "cp_steel": 0.5,

    # Door Configuration
    "door_type": "Glass Door",
    "frame_l": 1.6, "frame_w": 0.77, "u_glass": 1.4, 
    "dew_point": 23.2, "therm_trans": 0.08, "gasket_eff": 40.0,
    
    # Hidden Constants (Grey Rows - strictly internal)
    "hidden_glass_htr": 35.0, "hidden_q_inward_pct": 40.0,
    
    # Energy, Peak Load & Evaporator Geometry
    "ashrae_margin": 1.10, "sst": -4.0, "p_coil": 22.2, "t_ain": 4.0, "t_aout": 1.0,
    "cp_air": 1.005, "bypass_pct": 15.0, "safety_margin_flow": 6.0, "u_finned": 32.00,
    "core_h_mm": 101.6, "front_l_mm": 508.0, "tgt_vel": 2.38, "fin_density": 8.0, 
    "fin_height_mm": 110.0, "tube_row_deep": 4.0, "tube_row_high": 4.0, 
    "tube_od_m": 0.009525, "fin_thickness_mm": 0.15, "fin_pitch_mm": 3.175, 
    "collor_margin": 0.196, "fin_therm_eff": 76.0, "dyn_visc_air": 1.74e-5, 
    "staggered_factor": 0.886, "fanning_friction": 0.048, "manuf_smooth": 1.58,
    
    # Refrigerant & Frost
    "r134a_op": -4.0, "cond_temp": 45.0, "evap_enthalpy": 165.0, "spec_vol_r134a": 0.078, 
    "parallel_circuits": 2.0, "tube_inner_dia": 8.0, "eff_factor": 50.0, "buoyancy_mult": 2.0, 
    "w_out": 0.012, "w_in": 0.004, "frost_density": 145.0, "rough_fric_factor": 1.6, 
    "tube_blockage_factor": 1.5, "init_ice_temp": -4.0, "melt_point_temp": 0.0, 
    "cp_ice": 2.11, "lf_water": 334.0, "defrost_time_min": 20.0, "therm_defrost_eff": 15.0,
    "pitch_inch": 1.0, "loops_u_bends": 14.0, "liquid_density": 1294.0, "vapour_density": 14.5, 
    "liquid_mass_pct": 22.0, "vapour_mass_pct": 78.0, "minor_losses_bend": 0.2, 
    "two_phase_fric_factor": 0.024, "liquid_density_neg4": 1294.0, "lockhart_const": 4.8, 
    "surf_bound_prop": 0.64,
    
    # Condensor Validation
    "evap_op_press": 2.52, "h_suction": 399.8, "h_liquid": 256.4, "cond_press": 11.6,
    "h_discharge": 435.7, "elec_mech_eff": 30.0, "tec_voltage": 230.0, 
    "tec_current": 2.15, "tec_pf": 0.95,
    "cond_run_temp": 45.0, "cond_air_in": 25.0, "cond_air_out": 30.0, "cond_u_coeff": 45.0,
    "cond_w_in": 15.0, "cond_h_in": 6.5, "cond_d_in": 3.0, "cond_tube_od": 9.525,
    "cond_tube_id": 8.0, "cond_tube_rows": 3.0, "cond_tube_high": 3.0, "cond_fin_pitch": 14.0,
    "cond_pitch_mm": 25.4, "cond_fin_eff": 90.0, "cond_air_den": 1.18, "cond_cp_air": 1.005,
    "cond_dt_air": 5.0, "cond_turns": 17.0, "cond_rho_desup": 52.4, "cond_rho_condens": 330.0,
    "cond_rho_subcool": 1146.0, "cond_line_len": 1.1, "cond_line_dia": 0.00476,
    "cond_rho_line": 1146.0, "cond_filter_mass": 75.0, "cond_desup_pct": 10.0,
    "cond_condens_pct": 75.0, "cond_subcool_pct": 15.0
}

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def sync(key):
    st.session_state[key] = st.session_state[key + "_w"]


# ==========================================
# 3. INTERNAL CALCULATIONS (Backend Logic)
# ==========================================
# Phase 1: Core Thermodynamics
vol_cm3 = st.session_state.w_int * st.session_state.d_int * st.session_state.h_int
vol_m3 = vol_cm3 / 1000000.0
vol_liters = vol_m3 * 1000.0
surf_area_cm2 = 2 * ((st.session_state.w_int * st.session_state.d_int) + (st.session_state.w_int * st.session_state.h_int) + (st.session_state.d_int * st.session_state.h_int))
surf_area_m2 = surf_area_cm2 / 10000.0

u_coeff = st.session_state.k_puf / (st.session_state.w_ins / 100.0) if st.session_state.w_ins != 0 else 0.0
delta_t = st.session_state.t_ext - st.session_state.t_int
trans_heat_load = u_coeff * surf_area_m2 * delta_t

delta_h = st.session_state.enthalpy_amb - st.session_state.enthalpy_int
vol_exch_L = vol_liters * (st.session_state.door_spill / 100.0)
vol_exch_m3 = vol_exch_L / 1000.0
mass_exch = vol_exch_m3 * st.session_state.rho_air
energy_inj = mass_exch * delta_h
energy_inj_10 = st.session_state.door_opens * energy_inj
time_avg_w = energy_inj_10 * 1000.0 / 3600.0

# Phase 2: Equipment & Product Loads
total_evap_fan_power = st.session_state.evap_fan_w * st.session_state.num_fans
total_equip_wattage = total_evap_fan_power + st.session_state.led_w

total_blood_bags_calc = st.session_state.num_shelves * st.session_state.bags_per_shelf
blood_total_vol_l = (st.session_state.tot_blood_bags_in * st.session_state.blood_fill_ml) / 1000.0
blood_mass_kg = blood_total_vol_l * st.session_state.rho_blood

e_plastic = st.session_state.tot_plastic_mass_internal * st.session_state.cp_hdpe * delta_t
cooling_power_req_plastic = (e_plastic * 1000.0) / (8 * 3600.0)

total_shelves_mass = st.session_state.num_shelves * st.session_state.mass_per_shelf 
e_steel = total_shelves_mass * st.session_state.cp_steel * delta_t
e_blood = blood_mass_kg * st.session_state.cp_load * delta_t

rapid_6h = ((e_blood + e_steel) / (6 * 3600)) * 1000
rapid_8h = ((e_blood + e_steel) / (8 * 3600)) * 1000

# Phase 3: Dynamic Door Logic & Steady State Load
heat_transfer_glass = st.session_state.u_glass * st.session_state.frame_l * st.session_state.frame_w * delta_t
heat_transfer_puf = u_coeff * delta_t * st.session_state.frame_l * st.session_state.frame_w

# Internal Hidden Calculation (Grey Row logic entirely behind the scenes)
hidden_q_inward_calc = st.session_state.hidden_glass_htr * (st.session_state.hidden_q_inward_pct / 100.0)

if st.session_state.door_type == "Glass Door":
    dp_safety = st.session_state.dew_point + 1.0
    length_perimeter = (2 * st.session_state.frame_l) + (2 * st.session_state.frame_w)
    peak_temp_grad = dp_safety - st.session_state.t_int
    heat_loss_per_m = st.session_state.therm_trans * peak_temp_grad
    w_liner = heat_loss_per_m / (st.session_state.gasket_eff / 100.0) if st.session_state.gasket_eff != 0 else 0.0
    total_heater = w_liner * length_perimeter
    
    # Hidden backend variable mirroring your C47-C75+C73+C85 grey section
    internal_total_heat_load_doors = st.session_state.hidden_glass_htr + heat_transfer_glass - hidden_q_inward_calc 
    
    # Formula: Trans + AirExch + Qint + Glass - PUF + Heater
    total_steady_state_empty_box = trans_heat_load + time_avg_w + total_equip_wattage + heat_transfer_glass - heat_transfer_puf + total_heater
else:
    dp_safety = 0.0
    length_perimeter = 0.0
    peak_temp_grad = 0.0
    heat_loss_per_m = 0.0
    w_liner = 0.0
    total_heater = 0.0
    
    # Formula: Trans + AirExch + Qint
    total_steady_state_empty_box = trans_heat_load + time_avg_w + total_equip_wattage

# Total Actual Running Peak Load
total_actual_peak_load = total_steady_state_empty_box + cooling_power_req_plastic + rapid_8h
q_design = total_actual_peak_load * st.session_state.ashrae_margin
design_evap_load = q_design
actual_running_peak = design_evap_load

# Phase 4: Flow, LMTD & Coil Physics
temp_diff_c = st.session_state.t_ain - st.session_state.t_aout
temp_diff_k = temp_diff_c
density_4c = 1.25 
mass_flow_air = (design_evap_load / 1000.0) / (st.session_state.cp_air * temp_diff_k) if temp_diff_k != 0 else 0.0
vol_flow_rate = mass_flow_air / density_4c
vol_flow_adj_s = vol_flow_rate * (1 - (st.session_state.bypass_pct / 100.0))
vol_flow_adj_hr = vol_flow_adj_s * 3600.0
req_mass_flow_hr = vol_flow_adj_hr + (vol_flow_adj_hr * (st.session_state.safety_margin_flow / 100.0))
req_mass_flow_s = req_mass_flow_hr / 3600.0

dt_in = st.session_state.t_ain - st.session_state.sst
dt_out = st.session_state.t_aout - st.session_state.sst
lmtd = ((dt_in - dt_out) / math.log(dt_in / dt_out)) if (dt_in > 0 and dt_out > 0 and dt_in != dt_out) else 0.0
ua_conductance = design_evap_load / lmtd if lmtd != 0 else 0.0
aeff = ua_conductance / st.session_state.u_finned if st.session_state.u_finned != 0 else 0.0

f130 = st.session_state.core_h_mm
f131 = f130 / 1000.0
f132 = f130 / 25.4
f135 = st.session_state.front_l_mm
f136 = f135 / 1000.0
f137 = f135 / 25.4
f139 = f131 * f136
f143 = req_mass_flow_s / f139 if f139 != 0 else 0.0
f144 = st.session_state.fin_density
f145 = f144 * f137
f146 = st.session_state.fin_height_mm
f147 = f146 / 25.4
f148 = st.session_state.tube_row_deep
f149 = st.session_state.tube_row_high
f150 = f148 * f149
f151 = st.session_state.tube_od_m
f152 = st.session_state.fin_thickness_mm
f153 = st.session_state.fin_pitch_mm
f154 = f153 - f152
f156 = 2 * ((f146 / 1000.0) * f131)
f157 = f150 * ((3.142 * (f151 ** 2)) / 4.0)
f158 = f156 - f157
f159 = f145 * f158
f163 = 3.142 * f151 * f150 * f136
f164 = 2 * ((f146 / 1000.0) * f131)
f165 = 2 * f150 * ((3.142 * (f151 ** 2)) / 4.0)
f166 = f164 - f165
f167 = f145 * f166
f168 = st.session_state.collor_margin
f169 = f167 + f163 + f168
f173 = st.session_state.fin_therm_eff
f174 = (f173 / 100.0) * f159 + f163
f178 = st.session_state.dyn_visc_air
f179 = f136 * (f146 / 1000.0)
f180 = f145 * (f152 / 1000.0)
f181 = f136 - f180
f182 = f149 * f151
f183 = st.session_state.staggered_factor
f184 = ((f146 / 1000.0) - f182) * f183
f185 = f181 * f184
f186 = f185 / f179 if f179 != 0 else 0.0
c131 = st.session_state.tgt_vel
f187 = c131 / f186 if f186 != 0 else 0.0
f188 = 2 * (f154 / 1000.0)
f189 = (density_4c * f187 * f188) / f178 if f178 != 0 else 0.0
f190 = st.session_state.fanning_friction
f191 = (2 * f190 * f131 * density_4c * (f187 ** 2)) / f188 if f188 != 0 else 0.0
f192 = st.session_state.manuf_smooth
f193 = f191 / f192 if f192 != 0 else 0.0
f194 = f193 * f192

# Phase 5: Refrigerant, Frost & Condensor Details
mass_flow_ref_s = (q_design / 1000.0) / st.session_state.evap_enthalpy if st.session_state.evap_enthalpy != 0 else 0.0
mass_flow_ref_hr = mass_flow_ref_s * 3600.0
mass_flow_ref_g_min = (mass_flow_ref_hr * 1000.0) / 60.0
vol_flow_ref_inlet_s = mass_flow_ref_s * st.session_state.spec_vol_r134a
vol_flow_ref_inlet_hr = vol_flow_ref_inlet_s * 3600.0
mass_flow_circuit = mass_flow_ref_s / st.session_state.parallel_circuits if st.session_state.parallel_circuits != 0 else 0.0
tube_cross_section = (3.142 * (st.session_state.tube_inner_dia / 1000.0)**2) / 4.0
mass_vel_g = mass_flow_circuit / tube_cross_section if tube_cross_section != 0 else 0.0
v_open = vol_m3 * (st.session_state.eff_factor / 100.0)
v_air_exchange_hr = v_open * st.session_state.door_opens
v_air_exchange_actual = v_air_exchange_hr * st.session_state.buoyancy_mult
w_out_g = st.session_state.w_out * 1000.0
w_in_g = st.session_state.w_in * 1000.0
delta_w = st.session_state.w_out - st.session_state.w_in
air_mass_per_hr = v_air_exchange_actual * st.session_state.rho_air
frost_mass_gen_hr = air_mass_per_hr * delta_w
v_frost_hr_m3 = frost_mass_gen_hr / st.session_state.frost_density if st.session_state.frost_density != 0 else 0.0
v_frost_hr_cc = v_frost_hr_m3 * 1000000.0
growth_rate_m_hr = v_frost_hr_m3 / f169 if f169 != 0 else 0.0
growth_rate_mm_hr = growth_rate_m_hr * 1000.0
t_frost_critical_fin_gap = f154 / ((f194 / f193)**0.2) if (f193 != 0 and (f194/f193) > 0) else 0.0
total_space_lost = f154 - t_frost_critical_fin_gap
t_critical = total_space_lost / 2.0
surf_roughness = st.session_state.rough_fric_factor * st.session_state.tube_blockage_factor
thickness_critical_actual = surf_roughness * t_critical
time_critical = thickness_critical_actual / growth_rate_mm_hr if growth_rate_mm_hr != 0 else 0.0
accum_frost_mass = frost_mass_gen_hr * time_critical
sensible_heat = accum_frost_mass * st.session_state.cp_ice * (st.session_state.melt_point_temp - st.session_state.init_ice_temp)
latent_heat = accum_frost_mass * st.session_state.lf_water
total_theo_heat = sensible_heat + latent_heat
theo_power_kw = total_theo_heat / (st.session_state.defrost_time_min * 60.0) if st.session_state.defrost_time_min != 0 else 0.0
req_elec_capacity = (theo_power_kw * 1000.0) / (st.session_state.therm_defrost_eff / 100.0) if st.session_state.therm_defrost_eff != 0 else 0.0
total_straight_run = f150 * f136
pitch_m = st.session_state.pitch_inch * 0.0254
centerline_bend_rad = pitch_m / 2.0
arc_length = 3.142 * centerline_bend_rad
total_return_bend = st.session_state.loops_u_bends * arc_length
total_developed_length = total_straight_run + total_return_bend
internal_vol_evap_m3 = total_developed_length * tube_cross_section
internal_vol_evap_cc = internal_vol_evap_m3 * 1000000.0
avg_density_evap = ((st.session_state.liquid_mass_pct / 100.0) * st.session_state.liquid_density) + ((st.session_state.vapour_mass_pct / 100.0) * st.session_state.vapour_density)
evap_ref_mass_kg = internal_vol_evap_m3 * avg_density_evap
evap_ref_mass_g = evap_ref_mass_kg * 1000.0
x_minor_loss = st.session_state.loops_u_bends * st.session_state.minor_losses_bend
total_dev_hyd_circuit = total_straight_run + x_minor_loss
press_drop_ref_kpa_raw = st.session_state.lockhart_const * ((st.session_state.two_phase_fric_factor * (total_dev_hyd_circuit / 2.0) * (mass_vel_g ** 2)) / (2.0 * st.session_state.liquid_density_neg4 * (st.session_state.tube_inner_dia / 1000.0))) if (st.session_state.liquid_density_neg4 != 0 and st.session_state.tube_inner_dia != 0) else 0.0
press_drop_ref_actual_kpa = press_drop_ref_kpa_raw * st.session_state.surf_bound_prop
press_drop_ref_actual_bar = press_drop_ref_actual_kpa / 100.0
press_drop_ref_actual_psi = press_drop_ref_actual_bar * 14.5

eff_cooling_work = st.session_state.h_suction - st.session_state.h_liquid
req_comp_work_1 = st.session_state.h_discharge - st.session_state.h_suction
req_comp_work_2 = req_comp_work_1 / (st.session_state.elec_mech_eff / 100.0) if st.session_state.elec_mech_eff != 0 else 0.0
cop_val = eff_cooling_work / req_comp_work_2 if req_comp_work_2 != 0 else 0.0
comp_elec_watt = q_design / cop_val if cop_val != 0 else 0.0
y_watts = st.session_state.tec_voltage * st.session_state.tec_current * st.session_state.tec_pf

q_condensor = q_design + comp_elec_watt
dt1_cond = st.session_state.cond_run_temp - st.session_state.cond_air_in
dt2_cond = st.session_state.cond_run_temp - st.session_state.cond_air_out
lmtd_cond = ((dt1_cond - dt2_cond) / math.log(dt1_cond / dt2_cond)) if (dt1_cond > 0 and dt2_cond > 0 and dt1_cond != dt2_cond) else (dt1_cond if dt1_cond == dt2_cond else 0.0)
cond_a_eff_req = q_condensor / (st.session_state.cond_u_coeff * lmtd_cond) if (st.session_state.cond_u_coeff * lmtd_cond) != 0 else 0.0
cond_w_mm = st.session_state.cond_w_in * 25.4
cond_h_mm = st.session_state.cond_h_in * 25.4
cond_d_mm = st.session_state.cond_d_in * 25.4
cond_num_tubes = st.session_state.cond_tube_rows * st.session_state.cond_tube_high
cond_str_len = cond_num_tubes * cond_w_mm / 1000.0
cond_tube_surf = 3.142 * (st.session_state.cond_tube_od / 1000.0) * cond_str_len
cond_n_fins = st.session_state.cond_w_in * st.session_state.cond_fin_pitch
cond_fin_raw = 2 * ((cond_h_mm / 1000.0) * (cond_d_mm / 1000.0))
cond_tube_holes = 2 * cond_num_tubes * (3.142 * ((st.session_state.cond_tube_od / 1000.0)**2) / 4.0)
cond_fin_net = cond_fin_raw - cond_tube_holes
cond_fin_ext = cond_n_fins * cond_fin_net
cond_a_eff_prov = ((st.session_state.cond_fin_eff / 100.0) * cond_fin_ext) + cond_tube_surf
cond_vol_air_s = (q_condensor / 1000.0) / (st.session_state.cond_air_den * st.session_state.cond_cp_air * st.session_state.cond_dt_air) if (st.session_state.cond_air_den * st.session_state.cond_cp_air * st.session_state.cond_dt_air) != 0 else 0.0
cond_vol_air_hr = cond_vol_air_s * 3600.0
cond_bend_rad = (st.session_state.cond_pitch_mm / 2.0) / 1000.0
cond_ret_bends = st.session_state.cond_turns * 3.142 * cond_bend_rad
cond_tot_len = cond_str_len + cond_ret_bends
cond_int_vol_m3 = ((3.142 * (st.session_state.cond_tube_id / 1000.0)**2) / 4.0) * cond_tot_len
cond_int_vol_cc = cond_int_vol_m3 * 1000000.0
m_desup = cond_int_vol_cc * (st.session_state.cond_desup_pct / 100.0) * (st.session_state.cond_rho_desup / 1000.0)
vol_condens = cond_int_vol_cc * (st.session_state.cond_condens_pct / 100.0)
m_condens = vol_condens * (st.session_state.cond_rho_condens / 1000.0)
vol_subcool = cond_int_vol_cc * (st.session_state.cond_subcool_pct / 100.0)
m_subcool = vol_subcool * (st.session_state.cond_rho_subcool / 1000.0)
v_line_m3 = ((3.142 * (st.session_state.cond_line_dia**2)) / 4.0) * st.session_state.cond_line_len
v_line_cc = v_line_m3 * 1000000.0
m_trans_line = v_line_cc * (st.session_state.cond_rho_line / 1000.0)
m_high_side_tot = m_desup + m_condens + m_subcool + m_trans_line + st.session_state.cond_filter_mass
total_system_charge_g = evap_ref_mass_g + m_high_side_tot


# 4. REPORT GENERATION ENGINE (HTML & PDF Prep)
# ==========================================
# ==========================================
# 4. REPORT GENERATION ENGINE (HTML & PDF Prep)
# ==========================================
def generate_html_report():
    html_content = """
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                padding: 20px; 
                color: #1e293b; 
                background-color: #f8fafc;
            }
            .container {
                max-width: 1000px;
                margin: 0 auto;
                background: white;
                padding: 40px;
                border-radius: 8px;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            }
            .header-container {
                display: flex;
                justify-content: space-between;
                align-items: center;
                border-bottom: 3px solid #0ea5e9; 
                padding-bottom: 10px;
                margin-bottom: 30px;
            }
            h1 { 
                color: #0f172a; 
                margin: 0;
                font-size: 24px;
            }
            h3 { 
                color: #0284c7; 
                margin-top: 35px; 
                margin-bottom: 15px;
                font-size: 18px;
            }
            table { 
                border-collapse: collapse; 
                width: 100%; 
                margin-bottom: 20px; 
            }
            th, td { 
                text-align: left; 
                padding: 10px 12px; 
                border: 1px solid #e2e8f0; 
                font-size: 14px;
            }
            th { 
                background-color: #f1f5f9; 
                color: #0f172a; 
                font-weight: 600; 
            }
            
            /* ROW COLOR CLASSES BASED ON GUI */
            /* Yellow: User Inputs */
            tr.row-input { background-color: #fffbeb; }
            tr.row-input td:first-child { border-left: 4px solid #facc15; }
            
            /* Blue: Calculated Inputs (calc_box) */
            tr.row-calc { background-color: #f0f9ff; }
            tr.row-calc td:first-child { border-left: 4px solid #0ea5e9; }
            
            /* Green: Final Outputs / Metrics */
            tr.row-output { background-color: #ecfdf5; }
            tr.row-output td:first-child { border-left: 4px solid #10b981; }

            .print-btn {
                background-color: #0ea5e9;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 14px;
                cursor: pointer;
                transition: background 0.2s;
            }
            .print-btn:hover { background-color: #0284c7; }

            /* CSS specifically for the PDF print layout */
            @media print {
                * {
                    /* Forces browser to print the background colors */
                    -webkit-print-color-adjust: exact !important;
                    print-color-adjust: exact !important;
                }
                .no-print { display: none !important; }
                body { background-color: white; padding: 0; }
                .container { box-shadow: none; max-width: 100%; padding: 0; }
                h1 { font-size: 22px; border-bottom: 2px solid black; }
                table { page-break-inside: auto; }
                tr { page-break-inside: avoid; page-break-after: auto; }
                th { background-color: #e2e8f0 !important; }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header-container">
                <h1>🩸 Blood Bank Refrigerator Model</h1>
                <button class="no-print print-btn" onclick="window.print()">💾 Save as PDF</button>
            </div>
    """
    
    def make_table(title, data):
        tbl = f"<h3>{title}</h3>\n"
        tbl += "<table>\n<tr><th width='55%'>Parameter</th><th width='30%'>Value</th><th width='15%'>Unit</th></tr>\n"
        for item in data:
            label, value, unit, row_type = item
            
            if isinstance(value, float):
                val_str = f"{value:,.4f}"
            else:
                val_str = str(value)
                
            tbl += f"<tr class='row-{row_type}'><td>{label}</td><td><strong>{val_str}</strong></td><td>{unit}</td></tr>\n"
        return tbl + "</table>\n"
    
    html_content += make_table("Dimension Axis", [
        ("Cabinet Width W (Internal)", st.session_state.w_int, "cm", "input"),
        ("Cabinet Width W (Insulation)", st.session_state.w_ins, "cm", "input"),
        ("Cabinet Width W (External)", st.session_state.w_ext, "cm", "input"),
        ("Cabinet Depth D (Internal)", st.session_state.d_int, "cm", "input"),
        ("Cabinet Depth D (Insulation)", st.session_state.d_ins, "cm", "input"),
        ("Cabinet Depth D (External)", st.session_state.d_ext, "cm", "input"),
        ("Cabinet Height H (Internal)", st.session_state.h_int, "cm", "input"),
        ("Cabinet Height H (Insulation)", st.session_state.h_ins, "cm", "input"),
        ("Cabinet Height H (External)", st.session_state.h_ext, "cm", "input")
    ])
    
    html_content += make_table("Area Calculation", [
        ("Internal Volume", vol_cm3, "cm³", "output"),
        ("Internal Volume", vol_m3, "m³", "output"),
        ("Internal Volume", vol_liters, "Liters", "output"),
        ("Surface Area", surf_area_cm2, "cm²", "output"),
        ("Surface Area", surf_area_m2, "m²", "output")
    ])
    
    html_content += make_table("Transmission Heat Load", [
        ("Thermal conductivity of Polyurethane Foam (PUF)", st.session_state.k_puf, "W/m.k", "input"),
        ("Overall Heat trasfer Coefficient (U)", u_coeff, "W/m²", "calc"),
        ("Cabinet Interior steady Temperature", st.session_state.t_int, "°C", "input"),
        ("Outside room Temperature", st.session_state.t_ext, "°C", "input"),
        ("Temperature Difference (Delta T)", delta_t, "K", "calc"),
        ("Trassmission Heat Load", trans_heat_load, "W", "output"),
        ("Specific Heat", st.session_state.cp_load, "KJ/kg.K", "input")
    ])
    
    html_content += make_table("Determine Air Properties (Psychrometrics)", [
        ("Ambient Air (25°C ,60%) (Enthalpy (hambient))", st.session_state.enthalpy_amb, "Kj/kg", "input"),
        ("Intenal Air (2°C,90% RH) (Enthapy (hinternal))", st.session_state.enthalpy_int, "Kj/kg", "input"),
        ("Average Air Density", st.session_state.rho_air, "kg/m³", "input")
    ])
    
    html_content += make_table("Model Air Exchange per door openings", [
        ("Vertical door opens 60% of the cold air spill out", st.session_state.door_spill, "%", "input"),
        ("Volume exchanges per openings", vol_exch_L, "Liters", "output"),
        ("Energy Injected per Openings", energy_inj, "KJ", "output"),
        ("Door Openings", st.session_state.door_opens, "times per hour", "input"),
        ("Time_Averaged_Wattage", time_avg_w, "W", "output")
    ])
    
    html_content += make_table("Internal Equipment Heat Load (Qint)", [
        ("Evaporators Fans (1Fans)", st.session_state.evap_fan_w, "W", "input"),
        ("Number of fan", st.session_state.num_fans, "", "input"),
        ("Toal evaporator fan Power", total_evap_fan_power, "W", "calc"),
        ("LED Watts", st.session_state.led_w, "W", "input"),
        ("Total Wattage", total_equip_wattage, "W", "output")
    ])
    
    html_content += make_table("Shelves and Blood bags", [
        ("Number of Shelves", st.session_state.num_shelves, "", "input"),
        ("number of bags per Shelves", st.session_state.bags_per_shelf, "", "input"),
        ("Total Blood bags (Calculated)", total_blood_bags_calc, "bags", "output"),
        ("Specific Heat capacity for HDPE", st.session_state.cp_hdpe, "KJ/Kg.K", "input"),
        ("Mass per Basket", st.session_state.mass_per_basket, "kg", "input"),
        ("Total Plastic mass", st.session_state.tot_plastic_mass_internal, "kg", "output"),
        ("Calculate Total Heat Energy to Remove", e_plastic, "KJ", "output"),
        ("Calculate cooling Power required", cooling_power_req_plastic, "W", "output"),
        ("Total Blood bags (Input)", st.session_state.tot_blood_bags_in, "bags", "input"),
        ("blood fill s in tha one bag", st.session_state.blood_fill_ml, "ml", "input"),
        ("Total Volume", blood_total_vol_l, "Liters", "output"),
        ("Density of the blood", st.session_state.rho_blood, "kg/L", "input"),
        ("Mass calculation", blood_mass_kg, "kg", "output"),
        ("Specific Heat of the HDPE Plastic", st.session_state.cp_hdpe, "KJ/kg.K", "calc"),
        ("mass of the one Shelves", st.session_state.mass_per_shelf, "kg", "input"),
        ("Total mass of the Shelves", total_shelves_mass, "kg", "output"),
        ("Specific Heat of the G steel", st.session_state.cp_steel, "KJ/Kg.K", "input")
    ])
    
    if st.session_state.door_type == "Glass Door":
        door_data = [
            ("Door Type", st.session_state.door_type, "", "input"),
            ("overall heat transfer coefficient (U-value)", st.session_state.u_glass, "W/m²k", "input"),
            ("Frame Length", st.session_state.frame_l, "m", "input"),
            ("Width", st.session_state.frame_w, "m", "input"),
            ("Heat Transfer", heat_transfer_glass, "Watts", "output"),
            ("Dew point Temperature @25°C and 90% RH", st.session_state.dew_point, "°C", "input"),
            ("Add 1°C or 1K to Dew point as safty factor", dp_safety, "°C", "calc"),
            ("Length Perimeter", length_perimeter, "m", "calc"),
            ("The Peak Temperature Gradient (DiffT(prak))", peak_temp_grad, "K", "calc"),
            ("Thermal Transmittance (ψ)", st.session_state.therm_trans, "W/m.k", "input"),
            ("Heat loss per meter", heat_loss_per_m, "W/m", "calc"),
            ("Gasket Efficiency Loss Layer", st.session_state.gasket_eff, "%", "input"),
            ("Wliner", w_liner, "W/m", "calc"),
            ("Total Heater", total_heater, "W", "output"),
            ("Total steady state load (empty box)", total_steady_state_empty_box, "Watts", "output")
        ]
    else:
        door_data = [
            ("Door Type", st.session_state.door_type, "", "input"),
            ("Heat Transfer", heat_transfer_puf, "Watts", "output")
        ]
        
    html_content += make_table("Door Configuration & Heat Load", door_data)
    
    html_content += make_table("Total Energy to be removed", [
        ("Blood Energy Removal E blood", e_blood, "KJ", "output"),
        ("G steel Crated Energy Removall", e_steel, "KJ", "output"),
        ("Scenariao A 6 hours Rapid full down", rapid_6h, "W", "output"),
        ("Scenariao A 8 hours Rapid full down", rapid_8h, "W", "output"),
        ("Total Actual Running Peak Load", total_actual_peak_load, "W", "output"),
        ("Ashre Guidelines Mandate (10% to 15% safety factor)", st.session_state.ashrae_margin, "", "input"),
        ("Q design", q_design, "W", "output"),
        ("Design Evaporator Running at Peak Load", design_evap_load, "W", "output"),
        ("The actual Running Peak Load", actual_running_peak, "W", "calc"),
        ("Saturated Suction Temperature (SST)", st.session_state.sst, "°C", "input"),
        ("Coil Pressure (R134a)", st.session_state.p_coil, "psi", "input"),
        ("Air Inlet Temperature (T a,in)", st.session_state.t_ain, "°C", "input"),
        ("Air outlet temperature from coil", st.session_state.t_aout, "°C", "input"),
        ("Temperature difference (°C)", temp_diff_c, "°C", "output"),
        ("Temperature difference (K)", temp_diff_k, "K", "output")
    ])
    
    html_content += make_table("Calcute the required Air mass fow rate", [
        ("Cp of the air", st.session_state.cp_air, "KJ/kg.K", "input"),
        ("mass flow air", mass_flow_air, "kg/s", "output"),
        ("Density of air at 4°C", density_4c, "kg/s", "output"),
        ("Volume flow rate", vol_flow_rate, "m³/s", "output"),
        ("To compensate by pass", st.session_state.bypass_pct, "%", "input"),
        ("Volume flow rate (adjusted) (m³/s)", vol_flow_adj_s, "m³/s", "output"),
        ("Volume flow rate (adjusted) (m³/hr)", vol_flow_adj_hr, "m³/hr", "output"),
        ("6% safty margin flow", st.session_state.safety_margin_flow, "%", "input"),
        ("Required mass flow (m³/hr)", req_mass_flow_hr, "m³/hr", "output"),
        ("Required mass flow (m³/s)", req_mass_flow_s, "m³/s", "output")
    ])
    
    html_content += make_table("Log Mean Temperature Difference (LMTD)", [
        ("Air Temperature IN- SST", dt_in, "K", "calc"),
        ("Air Temperature OUT- SST", dt_out, "K", "calc"),
        ("LMTD", lmtd, "K", "output"),
        ("Thermal Conductance (UA)", ua_conductance, "W/K", "output"),
        ("Overall Heat Transfer Coefficient (U) fiined matrix", st.session_state.u_finned, "W/m²K", "input"),
        ("Aeff", aeff, "m²", "output")
    ])
    
    html_content += make_table("Evaporator Dimensions", [
        ("Core Height (mm)", st.session_state.core_h_mm, "mm", "input"),
        ("Target face velocity", st.session_state.tgt_vel, "m/s", "input"),
        ("Frontal Length", st.session_state.front_l_mm, "mm", "input"),
        ("Calculate the frontal area", f139, "m²", "output"),
        ("Velocity at front Face", f143, "m/s", "output"),
        ("fin density", st.session_state.fin_density, "FPI", "input"),
        ("Number of fins", f145, "fins", "calc"),
        ("Fin Height", st.session_state.fin_height_mm, "mm", "input"),
        ("number of tube row in deep", st.session_state.tube_row_deep, "", "input"),
        ("Number of Tubes in high", st.session_state.tube_row_high, "", "input"),
        ("Total tubes", f150, "", "calc"),
        ("Tube outer diameter (3/8)", st.session_state.tube_od_m, "m", "input"),
        ("Fin Thickness", st.session_state.fin_thickness_mm, "mm", "input"),
        ("Fins pitch spacing :8FPI", st.session_state.fin_pitch_mm, "mm", "input"),
        ("Clear air gap spcing", f154, "mm", "calc")
    ])
    
    html_content += make_table("Calculate Secondary surface area of Fins", [
        ("Area of one Fin sheet", f156, "m²", "calc"),
        ("Substractthe Tube Holes from ine fin", f157, "m²", "calc"),
        ("Net Area of per fin", f158, "m²", "calc"),
        ("Total Net of all fins", f159, "m²", "calc")
    ])
    
    html_content += make_table("Calcuate primary surface area of the tubes", [
        ("Total outer Tube surface area", f163, "m²", "calc"),
        ("Surface area of Fins (Afins)", f164, "m²", "calc"),
        ("Area of 16 holes (both sides)", f165, "m²", "calc"),
        ("Net area of one Single Fin sheet", f166, "m²", "calc"),
        ("Net total fin surface 160 sheet", f167, "m²", "calc"),
        ("Collor margin", st.session_state.collor_margin, "m²", "input"),
        ("Total Raw Area", f169, "m²", "calc")
    ])
    
    html_content += make_table("Total Effective area of the fin", [
        ("Fin thermal Effciency", st.session_state.fin_therm_eff, "%", "input"),
        ("Aeff", f174, "m²", "output")
    ])
    
    html_content += make_table("Air Pressure Drop", [
        ("Dynamic Viscosity of air", st.session_state.dyn_visc_air, "Pa.s", "input"),
        ("Aface", f179, "m²", "calc"),
        ("Total fin Blockage", f180, "m", "calc"),
        ("Net open Width", f181, "m", "calc"),
        ("Number of tube blockage", f182, "m", "calc"),
        ("Staggered factor", st.session_state.staggered_factor, "", "input"),
        ("Effective open Height Path", f184, "m", "calc"),
        ("Amin", f185, "m²", "calc"),
        ("Final Ratio (kays and London)", f186, "", "calc"),
        ("Vmax", f187, "m/s", "calc"),
        ("Hydraulic Diameter at narrow spacing", f188, "m", "calc"),
        ("Reynolds Number", f189, "", "output"),
        ("Fanning Friction factor", st.session_state.fanning_friction, "", "input"),
        ("Pressure drop (dry)", f191, "Pa", "output"),
        ("Manufacture smoothing reduce by", st.session_state.manuf_smooth, "", "input"),
        ("Dry air Pressure drop inside Evaporator", f193, "Pa", "output"),
        ("Pressure drop at wet", f194, "Pa", "output")
    ])
    
    html_content += make_table("Flow rate of the refrigerant", [
        ("For R134a Operating", st.session_state.r134a_op, "°C", "input"),
        ("condensing Temperature", st.session_state.cond_temp, "°C", "input"),
        ("Evapoarator Enathalpy", st.session_state.evap_enthalpy, "KJ/Kg", "input"),
        ("Mass flow rate (kg/s)", mass_flow_ref_s, "kg/s", "output"),
        ("Mass flow rate (kg/hr)", mass_flow_ref_hr, "kg/hr", "output"),
        ("Mass flow rate (grams/minute)", mass_flow_ref_g_min, "grams/minute", "output"),
        ("Specific Volume R134a", st.session_state.spec_vol_r134a, "m³/m", "input"),
        ("Volumetric Flow Rate at the Compressor inlet (m³/s)", vol_flow_ref_inlet_s, "m³/s", "calc"),
        ("Volumetric Flow Rate at the Compressor inlet (m³/hr)", vol_flow_ref_inlet_hr, "m³/hr", "calc"),
        ("Number of parallel Feed cicrcuit", st.session_state.parallel_circuits, "", "input"),
        ("Tube Inner diamter", st.session_state.tube_inner_dia, "mm", "input"),
        ("mass flow rate per circuit", mass_flow_circuit, "kg/s", "output"),
        ("Mass Velocity (G)", mass_vel_g, "kg/m².S", "output")
    ])
    
    html_content += make_table("Forst Fomation", [
        ("Total internal cabinet (m³)", vol_m3, "m³", "output"),
        ("Total internal cabinet (litres)", vol_liters, "litres", "output"),
        ("Effectiveness Factor (E_x)", st.session_state.eff_factor, "%", "input"),
        ("Vopen", v_open, "m³ per door opening", "calc"),
        ("Calculate the Hourly Air Infiltration Volume (Vair exchange)", v_air_exchange_hr, "m³/hr", "calc"),
        ("Bouyancy Height Multiplier", st.session_state.buoyancy_mult, "", "input"),
        ("V air exchange actual", v_air_exchange_actual, "m³/hr", "calc"),
        ("ω_out", st.session_state.w_out, "kg/kg", "input"),
        ("ω_out (grams of water per kilogran dry air)", w_out_g, "grams of water per kilogran dry air", "calc"),
        ("ω_in Inside cabinet air (2°C ,90%RH)", st.session_state.w_in, "kg/kg", "input"),
        ("ω_in (grams of water per kilogran dry air)", w_in_g, "grams of water per kilogran dry air", "calc"),
        ("Moisture Removed per air change (Delta w)", delta_w, "kg/ water /kg of air", "calc"),
        ("Air mass per hour", air_mass_per_hr, "kg/h of air", "calc"),
        ("Total hourly Frost Mass generationb(mfrost)", frost_mass_gen_hr, "kg/h of ice", "output"),
        ("Frost density", st.session_state.frost_density, "kg/m³", "input"),
        ("Vfrost per hour (m³/hr)", v_frost_hr_m3, "m³/hr", "calc"),
        ("Vfrost per hour (cc/hr)", v_frost_hr_cc, "cc/hr", "calc"),
        ("Growth Rate (m/hour)", growth_rate_m_hr, "m/hour", "calc"),
        ("Growth Rate (mm/hour)", growth_rate_mm_hr, "mm per hour", "calc"),
        ("Crtical Constructed Fin Gap (t frost)", t_frost_critical_fin_gap, "mm", "calc"),
        ("Total space lost", total_space_lost, "mm", "calc"),
        ("t critical", t_critical, "mm", "calc"),
        ("Roughness Friction Factor", st.session_state.rough_fric_factor, "", "input"),
        ("Tube blockage", st.session_state.tube_blockage_factor, "", "input"),
        ("Surafce Rougfness", surf_roughness, "", "calc"),
        ("Thickness critical Actual", thickness_critical_actual, "mm", "calc"),
        ("Time (critical)", time_critical, "hours", "output")
    ])
    
    html_content += make_table("Defrost Electrical Heat Capacity", [
        ("Accoumulation of frost Mass(mfrost)", accum_frost_mass, "kg", "calc"),
        ("Intial Ice Temperature", st.session_state.init_ice_temp, "°C", "input"),
        ("Melting Point Temperature", st.session_state.melt_point_temp, "°C", "input"),
        ("Specific Heat of Ice(cp ice)", st.session_state.cp_ice, "KJ/kg.K", "input"),
        ("Latent Heat of Fusion of water (lf)", st.session_state.lf_water, "KJ/kg.K", "input"),
        ("Senisble Heat Phase", sensible_heat, "KJ", "calc"),
        ("Latent Heat Phase", latent_heat, "KJ", "calc"),
        ("Total Theroretical Heat required", total_theo_heat, "KJ", "calc"),
        ("20 mintutes defrost timeline", st.session_state.defrost_time_min, "min", "input"),
        ("Theeoretical Power", theo_power_kw, "KW", "calc"),
        ("Thermal defrost Efficiency", st.session_state.therm_defrost_eff, "%", "input"),
        ("Required Electrical Capacity", req_elec_capacity, "Watts", "output")
    ])
    
    html_content += make_table("Charge calculation for Evaporator", [
        ("Total staright run of the tube", total_straight_run, "m", "calc"),
        ("Pitch", st.session_state.pitch_inch, "inch", "input"),
        ("Centerline Bend radious", centerline_bend_rad, "m", "calc"),
        ("Arc Length of a single 180°Bend", arc_length, "m", "calc"),
        ("loops U bends", st.session_state.loops_u_bends, "", "input"),
        ("Total Return Bend Length", total_return_bend, "m", "calc"),
        ("Total Developed Length", total_developed_length, "m", "calc"),
        ("Internal Volume (m³)", internal_vol_evap_m3, "m³", "output"),
        ("Internal Volume (CC)", internal_vol_evap_cc, "CC", "output"),
        ("Liquid density", st.session_state.liquid_density, "kg/m³", "input"),
        ("Vapour density", st.session_state.vapour_density, "kg/m^4", "input"),
        ("Liquid mass percenatge", st.session_state.liquid_mass_pct, "%", "input"),
        ("Vapour percenatge", st.session_state.vapour_mass_pct, "%", "input"),
        ("Average density of Evp", avg_density_evap, "kg/m³", "calc"),
        ("Evap Refrigerant mass (kg)", evap_ref_mass_kg, "kg", "output"),
        ("Evap Refrigerant mass (grams)", evap_ref_mass_g, "grams", "output")
    ])
    
    html_content += make_table("Pressure drop inside Evaporator", [
        ("Assuming minor losses of the bend its roughness", st.session_state.minor_losses_bend, "m", "input"),
        ("x", x_minor_loss, "m", "calc"),
        ("Total Developed Hydraulic Circuit Length", total_dev_hyd_circuit, "m", "calc"),
        ("integrated two-phase flow resistance", st.session_state.two_phase_fric_factor, "", "input"),
        ("Liquid density at -4°C", st.session_state.liquid_density_neg4, "kg/m³", "input"),
        ("Lockhart Martinelli two phse constant", st.session_state.lockhart_const, "", "input"),
        ("Pressure drop refrigerant inside Evaporator", press_drop_ref_kpa_raw, "kPa", "output"),
        ("defining for Internal Surface Boundary Properties", st.session_state.surf_bound_prop, "", "input"),
        ("Pressure Drop refrigernant actual (kPa)", press_drop_ref_actual_kpa, "kPa", "output"),
        ("Pressure Drop refrigernant actual (bar)", press_drop_ref_actual_bar, "bar", "output"),
        ("Pressure Drop refrigernant actual (psi)", press_drop_ref_actual_psi, "psi", "output")
    ])
    
    html_content += make_table("Condensor Design", [
        ("Evpoarator operating pressure at -4°C", st.session_state.evap_op_press, "bar", "input"),
        ("Enthalpy of Suction Gas (hsuction)", st.session_state.h_suction, "Kj/Kg", "input"),
        ("Enthalpy of Liquid (h_liquid)", st.session_state.h_liquid, "Kj/Kg", "input"),
        ("Condensing Pressure", st.session_state.cond_press, "bar", "input"),
        ("Enthalpy of Discharge Gas (h_discharge)", st.session_state.h_discharge, "Kj/Kg", "input"),
        ("Calculate the Effective Cooling Work", eff_cooling_work, "Kj/Kg", "calc"),
        ("calculate the Required Compressor Compression W", req_comp_work_1, "Kj/Kg", "calc"),
        ("Overall electromechanical effciency", st.session_state.elec_mech_eff, "%", "input"),
        ("calculate the Required Compressor Compression W", req_comp_work_2, "KJ/Kg", "calc"),
        ("COP", cop_val, "", "output"),
        ("Compressor Electrical watt", comp_elec_watt, "Watts", "output")
    ])
    
    html_content += make_table("Cross-Checking with Your Selected Inventory Datasheet", [
        ("Voltage", st.session_state.tec_voltage, "V", "input"),
        ("Current", st.session_state.tec_current, "A", "input"),
        ("Power Factor", st.session_state.tec_pf, "PF", "input"),
        ("y", y_watts, "Watts", "output")
    ])
    
    # 🟢 REPORT UPDATE: Section 1 of the original Condenser Tab
    html_content += make_table("Condensor Coil Sizing & High Side Charge", [
        ("Qcondensor", q_condensor, "Watts", "output"),
        ("condesor Running at", st.session_state.cond_run_temp, "°C", "input"),
        ("Condensor fan pulls fan air", st.session_state.cond_air_in, "°C", "input"),
        ("and expell", st.session_state.cond_air_out, "°C", "input"),
        ("LMTD", lmtd_cond, "K", "calc"),
        ("Overall Heat trasfer coefficent U", st.session_state.cond_u_coeff, "W/m²K", "input"),
        ("Aeffective", cond_a_eff_req, "m²", "output"),
        ("Width (inch)", st.session_state.cond_w_in, "inch", "input"),
        ("Width (mm)", cond_w_mm, "mm", "calc"),
        ("Height (inch)", st.session_state.cond_h_in, "inch", "input"),
        ("Height (mm)", cond_h_mm, "mm", "calc"),
        ("Depth (inch)", st.session_state.cond_d_in, "inch", "input"),
        ("Depth (mm)", cond_d_mm, "mm", "calc"),
        ("Tube outer diameter (3/8)\"", st.session_state.cond_tube_od, "mm", "input"),
        ("Tube inner dimater", st.session_state.cond_tube_id, "mm", "input"),
        ("Number of tube rows", st.session_state.cond_tube_rows, "", "input"),
        ("Number of tube in high side", st.session_state.cond_tube_high, "", "input"),
        ("Number of tubes", cond_num_tubes, "", "calc"),
        ("Fin pitch spacing", st.session_state.cond_fin_pitch, "FPI", "input"),
        ("Total srtaight Length", cond_str_len, "m", "calc"),
        ("Pitch", st.session_state.cond_pitch_mm, "mm", "input"),
        ("Coper Tube Surafce Area (Atubes)", cond_tube_surf, "m²", "calc"),
        ("Total number of fin plates (Nfins)", cond_n_fins, "Fins", "calc"),
        ("Raw Face Area of one fne sheet (both sides) (Afin raw)", cond_fin_raw, "m²", "calc"),
        ("Subtrcat 9 punched tube Holes (both side)", cond_tube_holes, "m²", "calc"),
        ("Net Surface Area per Fin sheet", cond_fin_net, "m²", "calc"),
        ("Total Extended Fin surface area", cond_fin_ext, "m²", "calc"),
        ("Fin Thermal Efficiency Factor (nf)", st.session_state.cond_fin_eff, "%", "input"),
        ("Area of effective", cond_a_eff_prov, "m²", "output"),
        ("Density of air", st.session_state.cond_air_den, "kg/m³", "input"),
        ("Cp", st.session_state.cond_cp_air, "kJ/kg", "input"),
        ("Temperature Difference", st.session_state.cond_dt_air, "K", "input"),
        ("Volumetric air flow rate (m³/s)", cond_vol_air_s, "m³/s", "output"),
        ("Volumetric air flow rate (m³/hr)", cond_vol_air_hr, "m³/hr", "output"),
        ("Bend Radious", cond_bend_rad, "m", "calc"),
        ("Number of turns", st.session_state.cond_turns, "", "input"),
        ("Total Return bends length", cond_ret_bends, "m", "calc")
    ])

    # 🟢 REPORT UPDATE: Section 2 - The New Charge Calculation Tab
    html_content += make_table("Charge Calculation for Condensor", [
        ("Total length", cond_tot_len, "m", "output"),
        ("The Interanl Tube Volume (m³)", cond_int_vol_m3, "m³", "output"),
        ("The Interanl Tube Volume (cc)", cond_int_vol_cc, "cc", "output"),
        ("Desuperheat Volume", st.session_state.cond_desup_pct, "%", "input"),
        ("op", st.session_state.cond_rho_desup, "kg/m³", "input"),
        ("M desuperheat", m_desup, "grams", "calc"),
        ("Condensing Volume sizes", st.session_state.cond_condens_pct, "%", "input"),
        ("z", st.session_state.cond_rho_condens, "kg/m³", "input"),
        ("Volume sizes", vol_condens, "cc", "calc"),
        ("Mass calculation Mcondensing", m_condens, "g", "calc"),
        ("Sub cooling Liquid Zone Vol", st.session_state.cond_subcool_pct, "%", "input"),
        ("v", st.session_state.cond_rho_subcool, "kg/m³", "input"),
        ("The sub cooling Liquid Zone", vol_subcool, "cc", "calc"),
        ("Msubcooling", m_subcool, "grams", "calc"),
        ("Using additional connectionto filter and expansion entry", st.session_state.cond_line_len, "m", "input"),
        ("Liquid line copper tubing(1/4\")", st.session_state.cond_line_dia, "m", "input"),
        ("Vline (m³)", v_line_m3, "m³", "calc"),
        ("v1 (cc)", v_line_cc, "cc", "calc"),
        ("r", st.session_state.cond_rho_line, "kg/m³", "input"),
        ("Mtransportline", m_trans_line, "grams", "calc"),
        ("xy Filter Mass", st.session_state.cond_filter_mass, "grams", "input"),
        ("Mhigh side Total", m_high_side_tot, "grams", "output")
    ])

    # 🟢 REPORT UPDATE: Section 3 - The New Total Charge Tab
    html_content += make_table("Total Charge", [
        ("Evap Refrigerant mass", evap_ref_mass_g, "grams", "output"),
        ("Mhigh side Total", m_high_side_tot, "grams", "output"),
        ("Total System Charge", total_system_charge_g, "grams", "output")
    ])
    
    html_content += "</div></body></html>"
    return html_content

# ==========================================
# 5. MAIN HEADER & REPORT EXPORT
# ==========================================
# Initialize a session state variable to toggle the report viewer

# ==========================================
# ==========================================
# 5. MAIN HEADER & REPORT EXPORT
# ==========================================
import pandas as pd
import io
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

# Initialize session state variables for the two viewer modes
if "view_report_mode" not in st.session_state:
    st.session_state.view_report_mode = False
if "view_customer_mode" not in st.session_state:
    st.session_state.view_customer_mode = False

# --- CUSTOMER DATA DEFINITION ---
# Extracting ONLY the specific items circled in the screenshots for the customer export
def get_customer_data():
    return [
        # Dimension Axis (All fields)
        ("Dimension Axis", "Cabinet Width W (Internal)", st.session_state.w_int, "cm", "input"),
        ("Dimension Axis", "Cabinet Width W (Insulation)", st.session_state.w_ins, "cm", "input"),
        ("Dimension Axis", "Cabinet Width W (External)", st.session_state.w_ext, "cm", "input"),
        ("Dimension Axis", "Cabinet Depth D (Internal)", st.session_state.d_int, "cm", "input"),
        ("Dimension Axis", "Cabinet Depth D (Insulation)", st.session_state.d_ins, "cm", "input"),
        ("Dimension Axis", "Cabinet Depth D (External)", st.session_state.d_ext, "cm", "input"),
        ("Dimension Axis", "Cabinet Height H (Internal)", st.session_state.h_int, "cm", "input"),
        ("Dimension Axis", "Cabinet Height H (Insulation)", st.session_state.h_ins, "cm", "input"),
        ("Dimension Axis", "Cabinet Height H (External)", st.session_state.h_ext, "cm", "input"),
        
        # Area Calculation (All fields)
        ("Area Calculation", "Internal Volume", vol_cm3, "cm³", "output"),
        ("Area Calculation", "Internal Volume", vol_m3, "m³", "output"),
        ("Area Calculation", "Internal Volume", vol_liters, "Liters", "output"),
        ("Area Calculation", "Surface Area", surf_area_cm2, "cm²", "output"),
        ("Area Calculation", "Surface Area", surf_area_m2, "m²", "output"),
        
        # Internal Equipment Heat Load (All fields)
        ("Internal Equipment Heat Load", "Evaporators Fans (1Fans)", st.session_state.evap_fan_w, "W", "input"),
        ("Internal Equipment Heat Load", "Number of fan", st.session_state.num_fans, "", "input"),
        ("Internal Equipment Heat Load", "Total evaporator fan Power", total_evap_fan_power, "W", "calc"),
        ("Internal Equipment Heat Load", "LED Watts", st.session_state.led_w, "W", "input"),
        ("Internal Equipment Heat Load", "Total Wattage", total_equip_wattage, "W", "output"),
        
        # Door Configuration (Specific fields only)
        ("Door Configuration", "Frame Length", st.session_state.frame_l, "m", "input"),
        ("Door Configuration", "Width", st.session_state.frame_w, "m", "input"),
        ("Door Configuration", "overall heat transfer coefficient (U-value)", st.session_state.u_glass, "W/m²k", "input"),
        
        # Evaporator Dimensions (Specific fields only)
        ("Evaporator Dimensions", "Core Height", st.session_state.core_h_mm, "mm", "input"),
        ("Evaporator Dimensions", "Frontal Length", st.session_state.front_l_mm, "mm", "input"),
        ("Evaporator Dimensions", "Fin Height", st.session_state.fin_height_mm, "mm", "input"),
        
        # Air Pressure Drop (Specific field only)
        ("Air Pressure Drop", "Dry air Pressure drop inside Evaporator", f193, "Pa", "output"),
        
        # Flow rate of the refrigerant (Specific field only)
        ("Flow rate of the refrigerant", "Mass flow rate", mass_flow_ref_s, "kg/s", "output")
    ]

# --- HTML PREVIEW GENERATOR FOR CUSTOMER DATA ---
def generate_customer_html_preview(data):
    html = """
    <style>
        .cust-table { border-collapse: collapse; width: 100%; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; font-size: 14px; color: #1e293b; background: white;}
        .cust-table th { background-color: #0f172a; color: white; padding: 12px; text-align: left; border: 1px solid #cbd5e1; }
        .cust-table td { padding: 10px 12px; border: 1px solid #e2e8f0; }
        
        /* GUI Color Matches */
        .cust-input { background-color: #fffbeb; }
        .cust-input td:first-child { border-left: 4px solid #facc15; }
        .cust-calc { background-color: #f0f9ff; }
        .cust-calc td:first-child { border-left: 4px solid #0ea5e9; }
        .cust-output { background-color: #ecfdf5; }
        .cust-output td:first-child { border-left: 4px solid #10b981; }
    </style>
    <table class="cust-table">
        <tr><th width="25%">Section</th><th width="45%">Parameter</th><th width="15%">Value</th><th width="15%">Unit</th></tr>
    """
    for sec, param, val, unit, r_type in data:
        if isinstance(val, float): val_str = f"{val:,.4f}"
        else: val_str = str(val)
        html += f"<tr class='cust-{r_type}'><td>{sec}</td><td>{param}</td><td><strong>{val_str}</strong></td><td>{unit}</td></tr>"
    
    html += "</table>"
    return html

# --- EXCEL GENERATOR ---
def generate_customer_excel(data):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Customer Export"
    
    ws.append(["Section", "Parameter", "Value", "Unit"])
    
    # Styling Setup
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    for col_num in range(1, 5):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        
    fills = {
        "input": PatternFill(start_color="FFFBEB", end_color="FFFBEB", fill_type="solid"),
        "calc": PatternFill(start_color="F0F9FF", end_color="F0F9FF", fill_type="solid"),
        "output": PatternFill(start_color="ECFDF5", end_color="ECFDF5", fill_type="solid")
    }
    
    border = Border(
        left=Side(style='thin', color='CBD5E1'), right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'), bottom=Side(style='thin', color='CBD5E1')
    )
    
    # Write Data
    for row_idx, item in enumerate(data, start=2):
        sec, param, val, unit, r_type = item
        val_formatted = round(val, 4) if isinstance(val, float) else val
            
        ws.append([sec, param, val_formatted, unit])
        fill = fills.get(r_type, fills["input"])
        
        for col_num in range(1, 5):
            cell = ws.cell(row=row_idx, column=col_num)
            cell.fill = fill
            cell.border = border
            cell.font = Font(name="Segoe UI", size=10)
            if col_num in [3, 4]:
                cell.alignment = Alignment(horizontal="right" if col_num==3 else "center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")
                
    # Auto-adjust column widths
    for col in ws.columns:
        max_length = 0
        col_letter = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length: max_length = len(cell.value)
            except: pass
        ws.column_dimensions[col_letter].width = max(max_length + 4, 15)
        
    output = io.BytesIO()
    wb.save(output)
    return output.getvalue()


# --- HEADER LAYOUT ---
header_c1, header_c2 = st.columns([3, 1.5]) 
with header_c1:
    st.markdown("<h1 style='font-size: 2.8rem; margin-bottom: 0;'>🩸 Blood Bank Refrigerator Model</h1>", unsafe_allow_html=True)
    st.markdown("<p style='font-size: 1.1rem; color: #475569;'>Click the section headers below to expand and adjust engineering parameters.</p>", unsafe_allow_html=True)
with header_c2:
    st.markdown("<div style='text-align: right; margin-top: 15px;'><span style='color: #64748b; font-weight: 600; font-size: 13px;'>CLIENT CONTACT</span><br><a href='mailto:vkesti@dovercorp.com' style='color: #0ea5e9; font-weight: 700; text-decoration: none; font-size: 16px;'>vkesti@dovercorp.com</a></div><br>", unsafe_allow_html=True)
    
    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        if st.button("👁️ View Full Report", use_container_width=True):
            st.session_state.view_report_mode = not st.session_state.view_report_mode
            st.session_state.view_customer_mode = False # Toggle off the other view
    with btn_col2:
        if st.button("📊 View Customer Data", use_container_width=True):
            st.session_state.view_customer_mode = not st.session_state.view_customer_mode
            st.session_state.view_report_mode = False # Toggle off the other view

# --- VIEW: FULL REPORT ---
if st.session_state.view_report_mode:
    st.markdown("<hr style='border-color: #cbd5e1; margin-top: 5px; margin-bottom: 15px;'>", unsafe_allow_html=True)
    close_c1, close_c2 = st.columns([4, 1])
    with close_c1:
        st.markdown("<h3 style='margin: 0; color: #0f172a;'>📄 Engineering Report Preview</h3>", unsafe_allow_html=True)
        st.caption("Click the 'Save as PDF' button inside the report below to export it.")
    with close_c2:
        if st.button("❌ Close Viewer", key="close_full", use_container_width=True):
            st.session_state.view_report_mode = False
            st.rerun()
            
    import streamlit.components.v1 as components
    components.html(generate_html_report(), height=800, scrolling=True)
    st.markdown("<hr style='border-color: #cbd5e1; margin-bottom: 30px;'>", unsafe_allow_html=True)

# --- VIEW: CUSTOMER DATA PREVIEW ---
if st.session_state.view_customer_mode:
    st.markdown("<hr style='border-color: #cbd5e1; margin-top: 5px; margin-bottom: 15px;'>", unsafe_allow_html=True)
    
    cust_data = get_customer_data()
    
    preview_c1, preview_c2, preview_c3 = st.columns([2.5, 1, 1])
    with preview_c1:
        st.markdown("<h3 style='margin: 0; color: #0f172a;'>📊 Customer Data Preview</h3>", unsafe_allow_html=True)
        st.caption("Specific parameters prepared for client distribution.")
    with preview_c2:
        st.download_button(
            label="💾 Save as Excel",
            data=generate_customer_excel(cust_data),
            file_name="Customer_Export.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    with preview_c3:
        if st.button("❌ Close Viewer", key="close_cust", use_container_width=True):
            st.session_state.view_customer_mode = False
            st.rerun()
            
    # Render the styled HTML preview for the customer data
    st.markdown(generate_customer_html_preview(cust_data), unsafe_allow_html=True)
    st.markdown("<hr style='border-color: #cbd5e1; margin-bottom: 30px;'>", unsafe_allow_html=True)

# ==========================================
# 6. MAIN GUI EXPANDERS & INPUTS
# ==========================================
with st.expander("📐 Dimension Axis", expanded=False):
    h_cols = st.columns([1.5, 1.2, 1.2, 1.5, 2])
    h_cols[0].markdown("**Dimension Axis**")
    h_cols[1].markdown("**Internal Chamber (cm)**")
    h_cols[2].markdown("**Insulation Addition (cm)**")
    h_cols[3].markdown("**Final External Footprint (cm)**")
    h_cols[4].markdown("**Reference (Approx / Ext mm)**")
    st.markdown("<hr>", unsafe_allow_html=True)
    
    w_cols = st.columns([1.5, 1.2, 1.2, 1.5, 2])
    w_cols[0].markdown("<div class='row-text'>Cabinet Width W</div>", unsafe_allow_html=True)
    w_cols[1].number_input("w_int", value=st.session_state.w_int, key="w_int_w", on_change=sync, args=("w_int",), step=0.1, label_visibility="collapsed")
    w_cols[2].number_input("w_ins", value=st.session_state.w_ins, key="w_ins_w", on_change=sync, args=("w_ins",), step=0.1, label_visibility="collapsed")
    w_cols[3].number_input("w_ext", value=st.session_state.w_ext, key="w_ext_w", on_change=sync, args=("w_ext",), step=0.1, label_visibility="collapsed")
    w_cols[4].markdown("<div class='ref-text'>approx 650 mm &nbsp;|&nbsp; <b>770 mm</b></div>", unsafe_allow_html=True)

    d_cols = st.columns([1.5, 1.2, 1.2, 1.5, 2])
    d_cols[0].markdown("<div class='row-text'>Cabinet Depth D</div>", unsafe_allow_html=True)
    d_cols[1].number_input("d_int", value=st.session_state.d_int, key="d_int_w", on_change=sync, args=("d_int",), step=0.1, label_visibility="collapsed")
    d_cols[2].number_input("d_ins", value=st.session_state.d_ins, key="d_ins_w", on_change=sync, args=("d_ins",), step=0.1, label_visibility="collapsed")
    d_cols[3].number_input("d_ext", value=st.session_state.d_ext, key="d_ext_w", on_change=sync, args=("d_ext",), step=0.1, label_visibility="collapsed")
    d_cols[4].markdown("<div class='ref-text'>approx 650 mm &nbsp;|&nbsp; <b>660 mm</b></div>", unsafe_allow_html=True)

    ht_cols = st.columns([1.5, 1.2, 1.2, 1.5, 2])
    ht_cols[0].markdown("<div class='row-text'>Cabinet Height H</div>", unsafe_allow_html=True)
    ht_cols[1].number_input("h_int", value=st.session_state.h_int, key="h_int_w", on_change=sync, args=("h_int",), step=0.1, label_visibility="collapsed")
    ht_cols[2].number_input("h_ins", value=st.session_state.h_ins, key="h_ins_w", on_change=sync, args=("h_ins",), step=0.1, label_visibility="collapsed")
    ht_cols[3].number_input("h_ext", value=st.session_state.h_ext, key="h_ext_w", on_change=sync, args=("h_ext",), step=0.1, label_visibility="collapsed")
    ht_cols[4].markdown("<div class='ref-text'>approx 1180 mm &nbsp;|&nbsp; <b>1200 mm</b></div>", unsafe_allow_html=True)

with st.expander("📊 Area Calculation", expanded=False):
    st.markdown("**Internal Volume Metrics**")
    v_c1, v_c2, v_c3 = st.columns(3)
    v_c1.metric("🟢 Internal Volume (cm³)", f"{vol_cm3:,.0f}")
    v_c2.metric("🟢 Internal Volume (m³)", f"{vol_m3:,.6f}")
    v_c3.metric("🟢 Internal Volume (Liters)", f"{vol_liters:,.3f}")
    st.markdown("<hr style='margin-top: 0.5rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    st.markdown("**Internal Surface Area Verification**")
    s_c1, s_c2 = st.columns(2)
    s_c1.metric("🟢 Surface Area (cm²)", f"{surf_area_cm2:,.1f}")
    s_c2.metric("🟢 Surface Area (m²)", f"{surf_area_m2:,.5f}")

with st.expander("🌡️ Transmission Heat Load", expanded=False):
    t_c1, t_c2 = st.columns(2)
    with t_c1:
        st.number_input("Thermal conductivity of Polyurethane Foam (PUF) (W/m.k)", value=st.session_state.k_puf, key="k_puf_w", on_change=sync, args=("k_puf",), step=0.0001, format="%.4f")
        st.number_input("Cabinet Interior steady Temperature (°C)", value=st.session_state.t_int, key="t_int_w", on_change=sync, args=("t_int",), step=0.1)
        st.number_input("Specific Heat (KJ/kg.K)", value=st.session_state.cp_load, key="cp_load_w", on_change=sync, args=("cp_load",), step=0.1)
    with t_c2:
        calc_box("Overall Heat trasfer Coefficient (U)", u_coeff, "W/m²")
        st.number_input("Oustide room Temperature (°C)", value=st.session_state.t_ext, key="t_ext_w", on_change=sync, args=("t_ext",), step=0.1)
        calc_box("Temperature Difference (Delta T)", delta_t, "K", "{:,.1f}")
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    thl_col, _ = st.columns([1, 1])
    thl_col.metric("🟢 Trassmission Heat Load (W)", f"{trans_heat_load:,.8f} W")

with st.expander("🌬️ Determine Air Properties (Psychrometrics)", expanded=False):
    p_c1, p_c2, p_c3 = st.columns(3)
    with p_c1: st.number_input("Ambient Air (25°C ,60%) (Enthalpy (hambient)) (Kj/kg)", value=st.session_state.enthalpy_amb, key="enthalpy_amb_w", on_change=sync, args=("enthalpy_amb",), step=0.1)
    with p_c2: st.number_input("Intenal Air (2°C,90% RH) (Enthapy (hinternal)) (Kj/kg)", value=st.session_state.enthalpy_int, key="enthalpy_int_w", on_change=sync, args=("enthalpy_int",), step=0.1)
    with p_c3: st.number_input("Average Air Density (kg/m³)", value=st.session_state.rho_air, key="rho_air_w", on_change=sync, args=("rho_air",), step=0.01)

with st.expander("🚪 Model Air Exchange per door openings", expanded=False):
    a_c1, a_c2 = st.columns(2)
    with a_c1: st.number_input("Vertical door opens 60% of the cold air spill out instally spill o (%)", value=st.session_state.door_spill, key="door_spill_w", on_change=sync, args=("door_spill",), step=1.0)
    with a_c2: st.number_input("Door Openings (times per hour)", value=st.session_state.door_opens, key="door_opens_w", on_change=sync, args=("door_opens",), step=1.0)
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    o_c1, o_c2, o_c3 = st.columns(3)
    o_c1.metric("🟠 Volume exchanges per openings (Liters)", f"{vol_exch_L:,.4f} L")
    o_c2.metric("🟢 Energy Injected per Openings (KJ)", f"{energy_inj:,.6f} KJ")
    o_c3.metric("🟢 Time_Averaged_Wattage (W)", f"{time_avg_w:,.5f} W")

with st.expander("⚙️ Internal Equipment Heat Load (Qint)", expanded=False):
    qint_c1, qint_c2 = st.columns(2)
    with qint_c1:
        st.number_input("Evaporators Fans (1Fans) (W)", value=st.session_state.evap_fan_w, key="evap_fan_w_w", on_change=sync, args=("evap_fan_w",), step=1.0)
        st.number_input("Number of fan", value=st.session_state.num_fans, key="num_fans_w", on_change=sync, args=("num_fans",), step=1.0)
    with qint_c2:
        calc_box("Toal evaporator fan Power", total_evap_fan_power, "W", "{:,.0f}")
        st.number_input("LED Watts", value=st.session_state.led_w, key="led_w_w", on_change=sync, args=("led_w",), step=1.0)
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    st.metric("🟠 Total Wattage (W)", f"{total_equip_wattage:,.0f} W")

with st.expander("🧊 Shelves and Blood bags", expanded=False):
    s_c1, s_c2, s_c3 = st.columns(3)
    with s_c1:
        st.number_input("Number of Shelves", value=st.session_state.num_shelves, key="num_shelves_w", on_change=sync, args=("num_shelves",), step=1.0)
        st.number_input("number of bags per Shelves", value=st.session_state.bags_per_shelf, key="bags_per_shelf_w", on_change=sync, args=("bags_per_shelf",), step=1.0)
    with s_c2:
        st.number_input("Specific Heat capacity for HDPE(high density Polyethylene /Poly (KJ/Kg.K)", value=st.session_state.cp_hdpe, key="cp_hdpe_w", on_change=sync, args=("cp_hdpe",), step=0.1)
        st.number_input("Mass per Basket (kg)", value=st.session_state.mass_per_basket, key="mass_per_basket_w", on_change=sync, args=("mass_per_basket",), step=1.0)
    with s_c3:
        st.metric("🟢 Total Plastic mass (kg)", f"{st.session_state.tot_plastic_mass_internal:,.0f} kg")
        
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    sm_c1, sm_c2, sm_c3 = st.columns(3)
    sm_c1.metric("🟢 Total Blood bags", f"{total_blood_bags_calc:,.0f} bags")
    sm_c2.metric("🟢 Calculate Total Heat Energy to Remove", f"{e_plastic:,.1f} KJ")
    sm_c3.metric("🟢 Calculate cooling Power required", f"{cooling_power_req_plastic:,.5f} W")

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    b_c1, b_c2, b_c3 = st.columns(3)
    with b_c1:
        st.number_input("Total Blood bags", value=st.session_state.tot_blood_bags_in, key="tot_blood_bags_in_w", on_change=sync, args=("tot_blood_bags_in",), step=1.0)
        st.number_input("blood fill s in tha one bag (ml)", value=st.session_state.blood_fill_ml, key="blood_fill_ml_w", on_change=sync, args=("blood_fill_ml",), step=10.0)
    with b_c2:
        st.number_input("Density of the blood (kg/L)", value=st.session_state.rho_blood, key="rho_blood_w", on_change=sync, args=("rho_blood",), step=0.01)
        calc_box("Specific Heat of the HDPE Plastic", st.session_state.cp_hdpe, "KJ/kg.K", "{:,.1f}")
    with b_c3:
        st.metric("🟢 Total Volume (Liters)", f"{blood_total_vol_l:,.0f} L")
        st.metric("🟢 Mass calculation (kg)", f"{blood_mass_kg:,.2f} kg")

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    st_c1, st_c2 = st.columns(2)
    with st_c1:
        st.number_input("mass of the one Shelves (kg)", value=st.session_state.mass_per_shelf, key="mass_per_shelf_w", on_change=sync, args=("mass_per_shelf",), step=1.0)
        st.number_input("Specific Heat of the G steel (KJ/Kg.K)", value=st.session_state.cp_steel, key="cp_steel_w", on_change=sync, args=("cp_steel",), step=0.1)
    with st_c2:
        st.metric("🟢 Total mass of the Shelves (kg)", f"{total_shelves_mass:,.0f} kg")

# --- UNIFIED DOOR CONFIGURATION EXPANDER ---
with st.expander("🚪 Door Configuration & Heat Load", expanded=True):
    st.radio("Select Door Type", ["Glass Door", "PUF Door (Solid)"], key="door_type_w", on_change=sync, args=("door_type",), horizontal=True)
        
    if st.session_state.door_type == "Glass Door":
        st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
        d_c1, d_c2 = st.columns(2)
        with d_c1:
            st.number_input("Frame Length (m)", value=st.session_state.frame_l, key="frame_l_w", on_change=sync, args=("frame_l",), step=0.1)
            st.number_input("Width (m)", value=st.session_state.frame_w, key="frame_w_w", on_change=sync, args=("frame_w",), step=0.1)
            st.number_input("overall heat transfer coefficient (U-value) (W/m²k)", value=st.session_state.u_glass, key="u_glass_w", on_change=sync, args=("u_glass",), step=0.1)
        with d_c2:
            st.markdown("#### ♨️ Glass wire heater")
            st.number_input("Dew point Temperature @25°C and 90% RH (°C)", value=st.session_state.dew_point, key="dew_point_w", on_change=sync, args=("dew_point",), step=0.1)
            st.number_input("Thermal Transmittance (ψ) (W/m.k)", value=st.session_state.therm_trans, key="therm_trans_w", on_change=sync, args=("therm_trans",), step=0.01)
            st.number_input("Gasket Efficiency Loss Layer (%)", value=st.session_state.gasket_eff, key="gasket_eff_w", on_change=sync, args=("gasket_eff",), step=1.0)
            
        st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
        
        gc_1, gc_2, gc_3 = st.columns(3)
        with gc_1:
            calc_box("Add 1°C or 1K to Dew point as safty factor (°C)", dp_safety, "°C", "{:,.1f}")
            calc_box("Length Perimeter (m)", length_perimeter, "m", "{:,.2f}")
        with gc_2:
            calc_box("The Peak Temperature Gradient (DiffT(prak))", peak_temp_grad, "K", "{:,.1f}")
            calc_box("Heat loss per meter (W/m)", heat_loss_per_m, "W/m", "{:,.3f}")
        with gc_3:
            calc_box("Wliner (W/m)", w_liner, "W/m", "{:,.2f}")
            
        st.markdown("<br>", unsafe_allow_html=True)
        go_1, go_2, go_3 = st.columns(3)
        go_1.metric("🟢 Heat Transfer (Glass)", f"{heat_transfer_glass:,.4f} Watts")
        go_2.metric("🟢 Total Heater", f"{total_heater:,.4f} W")
        go_3.metric("🟢 Total steady state load (empty box)", f"{total_steady_state_empty_box:,.4f} Watts")

    else:
        st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
        po_1, _ = st.columns([1, 1])
        po_1.metric("🟢 Heat Transfer", f"{heat_transfer_puf:,.5f} Watts")

with st.expander("⚡ Total Energy to be removed", expanded=False):
    eo_c1, eo_c2, eo_c3, eo_c4 = st.columns(4)
    eo_c1.metric("🟢 Blood Energy Removal E blood (KJ)", f"{e_blood:,.1f} KJ")
    eo_c2.metric("🟢 G steel Crated Energy Removall", f"{e_steel:,.0f} KJ") 
    eo_c3.metric("🟢 Scenariao A 6 hours Rapid full down (W)", f"{rapid_6h:,.5f} W")
    eo_c4.metric("🟢 Scenariao A 8 hours Rapid full down (W)", f"{rapid_8h:,.5f} W")
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    po_c1, po_c2 = st.columns(2)
    with po_c1: po_c1.metric("🟢 Total Actual Running Peak Load (W)", f"{total_actual_peak_load:,.0f} W")
    with po_c2: st.number_input("Ashre Guidelines Mandate (10% to 15% safety factor)", value=st.session_state.ashrae_margin, key="ashrae_margin_w", on_change=sync, args=("ashrae_margin",), step=0.01)
    po_c3, po_c4 = st.columns(2)
    po_c3.metric("🟢 Q design (W)", f"{q_design:,.2f} W")
    po_c4.metric("🟢 Design Evaporator Running at Peak Load (W)", f"{design_evap_load:,.2f} W")
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    tp_c1, tp_c2 = st.columns(2)
    with tp_c1:
        calc_box("The actual Running Peak Load", actual_running_peak, "W", "{:,.0f}")
        st.number_input("Saturated Suction Temperature (SST) °C", value=st.session_state.sst, key="sst_w", on_change=sync, args=("sst",), step=1.0)
        st.number_input("Coil Pressure (R134a) psi", value=st.session_state.p_coil, key="p_coil_w", on_change=sync, args=("p_coil",), step=0.1)
    with tp_c2:
        st.number_input("Air Inlet Temperature (T a,in) °C", value=st.session_state.t_ain, key="t_ain_w", on_change=sync, args=("t_ain",), step=1.0)
        st.number_input("Air outlet temperature from coil °C", value=st.session_state.t_aout, key="t_aout_w", on_change=sync, args=("t_aout",), step=1.0)
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    td_c1, td_c2 = st.columns(2)
    td_c1.metric("🟢 Temperature difference (°C)", f"{temp_diff_c:.0f} C")
    td_c2.metric("🟢 Temperature difference (K)", f"{temp_diff_k:.0f} K")

with st.expander("💨 Calcute the required Air mass fow rate", expanded=False):
    amf_c1, amf_c2, amf_c3 = st.columns(3)
    with amf_c1:
        st.number_input("Cp of the air (KJ/kg.K)", value=st.session_state.cp_air, key="cp_air_w", on_change=sync, args=("cp_air",), step=0.001, format="%.3f")
        st.number_input("To compensate by pass (%)", value=st.session_state.bypass_pct, key="bypass_pct_w", on_change=sync, args=("bypass_pct",), step=1.0)
    with amf_c2:
        st.number_input("6% safty margin flow (%)", value=st.session_state.safety_margin_flow, key="safety_margin_flow_w", on_change=sync, args=("safety_margin_flow",), step=1.0)
    with amf_c3:
        st.info("Bypass factor 85% air hits target temperature 15% by pass it To compensate", icon="ℹ️")

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    m_c1, m_c2, m_c3 = st.columns(3)
    m_c1.metric("🟢 mass flow air (kg/s)", f"{mass_flow_air:,.8f} kg/s")
    m_c2.metric("🟠 Density of air at 4°C (kg/s)", f"{density_4c:,.2f} kg/s")
    m_c3.metric("🟢 Volume flow rate (m³/s)", f"{vol_flow_rate:,.8f} m³/s")
    st.markdown("<br>", unsafe_allow_html=True)
    a_c1, a_c2, a_c3, a_c4 = st.columns(4)
    a_c1.metric("🟢 Volume flow rate (adjusted) (m³/s)", f"{vol_flow_adj_s:,.8f} m³/s")
    a_c2.metric("🟢 Volume flow rate (adjusted) (m³/hr)", f"{vol_flow_adj_hr:,.7f} m³/hr")
    a_c3.metric("🟢 Required mass flow (m³/hr)", f"{req_mass_flow_hr:,.7f} m³/hr")
    a_c4.metric("🟢 Required mass flow (m³/s)", f"{req_mass_flow_s:,.8f} m³/s")

with st.expander("🌡️ Log Mean Temperature Difference (LMTD)", expanded=False):
    lm_c1, lm_c2 = st.columns(2)
    with lm_c1:
        calc_box("Air Temperature IN- SST (K)", dt_in, "K", "{:,.0f}")
        calc_box("Air Temperature OUT- SST (K)", dt_out, "K", "{:,.0f}")
    with lm_c2:
        st.number_input("Overall Heat Transfer Coefficient (U) fiined matrix (W/m²K)", value=st.session_state.u_finned, key="u_finned_w", on_change=sync, args=("u_finned",), step=0.1)
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    l_c1, l_c2, l_c3 = st.columns(3)
    l_c1.metric("🟢 LMTD (K)", f"{lmtd:,.2f} K")
    l_c2.metric("🟢 Thermal Conductance (UA) (W/K)", f"{ua_conductance:,.2f} W/K")
    l_c3.metric("🟢 Aeff (m²)", f"{aeff:,.2f} m²")

with st.expander("📏 Evaporator Dimensions", expanded=False):
    ev1_c1, ev1_c2, ev1_c3 = st.columns(3)
    with ev1_c1:
        st.number_input("Core Height (mm)", value=st.session_state.core_h_mm, key="core_h_mm_w", on_change=sync, args=("core_h_mm",), step=1.0)
        st.number_input("Frontal Length (mm)", value=st.session_state.front_l_mm, key="front_l_mm_w", on_change=sync, args=("front_l_mm",), step=1.0)
        st.number_input("Target face velocity (m/s)", value=st.session_state.tgt_vel, key="tgt_vel_w", on_change=sync, args=("tgt_vel",), step=0.1)
    with ev1_c2:
        st.number_input("fin density (FPI)", value=st.session_state.fin_density, key="fin_density_w", on_change=sync, args=("fin_density",), step=1.0)
        st.number_input("Fin Height (mm)", value=st.session_state.fin_height_mm, key="fin_height_mm_w", on_change=sync, args=("fin_height_mm",), step=1.0)
        st.number_input("number of tube row in deep", value=st.session_state.tube_row_deep, key="tube_row_deep_w", on_change=sync, args=("tube_row_deep",), step=1.0)
    with ev1_c3:
        st.number_input("Number of Tubes in high", value=st.session_state.tube_row_high, key="tube_row_high_w", on_change=sync, args=("tube_row_high",), step=1.0)
        st.number_input("Tube outer diameter (3/8) (m)", value=st.session_state.tube_od_m, key="tube_od_m_w", on_change=sync, args=("tube_od_m",), step=0.0001, format="%.6f")
        st.number_input("Fin Thickness (mm)", value=st.session_state.fin_thickness_mm, key="fin_thickness_mm_w", on_change=sync, args=("fin_thickness_mm",), step=0.01)
        st.number_input("Fins pitch spacing :8FPI (mm)", value=st.session_state.fin_pitch_mm, key="fin_pitch_mm_w", on_change=sync, args=("fin_pitch_mm",), step=0.01)

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    calc_c1, calc_c2, calc_c3 = st.columns(3)
    with calc_c1: calc_box("Number of fins", f145, "fins", "{:,.0f}")
    with calc_c2: calc_box("Total tubes", f150, "", "{:,.0f}")
    with calc_c3: calc_box("Clear air gap spcing", f154, "mm")
    st.markdown("<br>", unsafe_allow_html=True)
    o1_c1, o1_c2 = st.columns(2)
    o1_c1.metric("🟢 Calculate the frontal area (m²)", f"{f139:,.7f} m²")
    o1_c2.metric("🟢 Velocity at front Face (m/s)", f"{f143:,.8f} m/s")

with st.expander("📐 Calculate Secondary surface area of Fins", expanded=False):
    sec_c1, sec_c2 = st.columns(2)
    with sec_c1:
        calc_box("Area of one Fin sheet", f156, "m²")
        calc_box("Substract the Tube Holes from one fin", f157, "m²", "{:,.7f}")
    with sec_c2:
        calc_box("Net Area of per fin", f158, "m²", "{:,.8f}")
        calc_box("Total Net of all fins", f159, "m²")

with st.expander("🧮 Calcuate primary surface area of the tubes", expanded=False):
    pri_c1, pri_c2 = st.columns(2)
    with pri_c1:
        calc_box("Total outer Tube surface area", f163, "m²", "{:,.8f}")
        calc_box("Surface area of Fins (Afins)", f164, "m²")
        calc_box("Area of 16 holes (both sides)", f165, "m²", "{:,.8f}")
    with pri_c2:
        calc_box("Net area of one Single Fin sheet", f166, "m²", "{:,.8f}")
        calc_box("Net total fin surface 160 sheet", f167, "m²", "{:,.7f}")
        st.number_input("Collor margin (m²)", value=st.session_state.collor_margin, key="collor_margin_w", on_change=sync, args=("collor_margin",), step=0.01)
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    calc_box("Total Raw Area", f169, "m²")

with st.expander("✨ Total Effective area of the fin", expanded=False):
    eff_c1, eff_c2 = st.columns(2)
    with eff_c1: st.number_input("Fin thermal Effciency (%)", value=st.session_state.fin_therm_eff, key="fin_therm_eff_w", on_change=sync, args=("fin_therm_eff",), step=1.0)
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    st.metric("🟢 Aeff (m²)", f"{f174:,.8f} m²")

with st.expander("💨 Air Pressure Drop", expanded=False):
    ap_c1, ap_c2 = st.columns(2)
    with ap_c1:
        st.number_input("Dynamic Viscosity of air (Pa.s)", value=st.session_state.dyn_visc_air, key="dyn_visc_air_w", on_change=sync, args=("dyn_visc_air",), step=1e-6, format="%.2e")
        st.number_input("Staggered factor", value=st.session_state.staggered_factor, key="staggered_factor_w", on_change=sync, args=("staggered_factor",), step=0.01)
    with ap_c2:
        st.number_input("Fanning Friction factor", value=st.session_state.fanning_friction, key="fanning_friction_w", on_change=sync, args=("fanning_friction",), step=0.001, format="%.3f")
        st.number_input("Manufacture smoothing reduce by", value=st.session_state.manuf_smooth, key="manuf_smooth_w", on_change=sync, args=("manuf_smooth",), step=0.01)
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    cb_c1, cb_c2, cb_c3 = st.columns(3)
    with cb_c1:
        calc_box("Aface", f179, "m²", "{:,.4f}")
        calc_box("Number of tube blockage", f182, "m", "{:,.4f}")
        calc_box("Final Ratio (kays and London)", f186, "", "{:,.8f}")
    with cb_c2:
        calc_box("Total fin Blockage", f180, "m", "{:,.3f}")
        calc_box("Effective open Height Path", f184, "m", "{:,.6f}")
        calc_box("Vmax", f187, "m/s", "{:,.8f}")
    with cb_c3:
        calc_box("Net open Width", f181, "m", "{:,.3f}")
        calc_box("Amin", f185, "m²", "{:,.8f}")
        calc_box("Hydraulic Diameter at narrow spacing", f188, "m", "{:,.5f}")
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    res_c1, res_c2 = st.columns(2)
    res_c1.metric("🟢 Reynolds Number", f"{f189:,.2e}")
    res_c1.metric("🟢 Dry air Pressure drop inside Evaporator (Pa)", f"{f193:,.8f} Pa")
    res_c2.metric("🟢 Pressure drop (dry) (Pa)", f"{f191:,.8f} Pa")
    res_c2.metric("🟢 Pressure drop at wet (Pa)", f"{f194:,.8f} Pa")

with st.expander("🌊 Flow rate of the refrigerant", expanded=False):
    fr_c1, fr_c2 = st.columns(2)
    with fr_c1:
        st.number_input("For R134a Operating (°C)", value=st.session_state.r134a_op, key="r134a_op_w", on_change=sync, args=("r134a_op",), step=1.0)
        st.number_input("condensing Temperature (°C)", value=st.session_state.cond_temp, key="cond_temp_w", on_change=sync, args=("cond_temp",), step=1.0)
        st.number_input("Evapoarator Enathalpy (KJ/Kg)", value=st.session_state.evap_enthalpy, key="evap_enthalpy_w", on_change=sync, args=("evap_enthalpy",), step=1.0)
    with fr_c2:
        st.number_input("Specific Volume R134a (m³/m)", value=st.session_state.spec_vol_r134a, key="spec_vol_r134a_w", on_change=sync, args=("spec_vol_r134a",), step=0.001, format="%.3f")
        calc_box("Volumetric Flow Rate at the Compressor inlet (m³/s)", vol_flow_ref_inlet_s, "m³/s", "{:,.8f}")
        calc_box("Volumetric Flow Rate at the Compressor inlet (m³/hr)", vol_flow_ref_inlet_hr, "m³/hr", "{:,.8f}")

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    fr2_c1, fr2_c2 = st.columns(2)
    with fr2_c1:
        st.number_input("Number of parallel Feed cicrcuit", value=st.session_state.parallel_circuits, key="parallel_circuits_w", on_change=sync, args=("parallel_circuits",), step=1.0)
    with fr2_c2:
        st.number_input("Tube Inner diamter (mm)", value=st.session_state.tube_inner_dia, key="tube_inner_dia_w", on_change=sync, args=("tube_inner_dia",), step=1.0)

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    fr3_c1, fr3_c2, fr3_c3 = st.columns(3)
    fr3_c1.metric("🟢 Mass flow rate (kg/s)", f"{mass_flow_ref_s:,.8f} kg/s")
    fr3_c2.metric("🟢 Mass flow rate (kg/hr)", f"{mass_flow_ref_hr:,.8f} kg/hr")
    fr3_c3.metric("🟢 Mass flow rate (grams/minute)", f"{mass_flow_ref_g_min:,.8f} g/m")
    
    fr4_c1, fr4_c2 = st.columns(2)
    fr4_c1.metric("🟢 mass flow rate per circuit (kg/s)", f"{mass_flow_circuit:,.8f} kg/s")
    fr4_c2.metric("🟢 Mass Velocity (G) (kg/m².S)", f"{mass_vel_g:,.8f} kg/m².S")

with st.expander("❄️ Forst Fomation", expanded=False):
    ff_c1, ff_c2 = st.columns(2)
    with ff_c1:
        st.number_input("Effectiveness Factor (E_x) of exactly 0.50 (%)", value=st.session_state.eff_factor, key="eff_factor_w", on_change=sync, args=("eff_factor",), step=1.0)
        calc_box("Vopen (m³ per door opening)", v_open, "m³", "{:,.6f}")
        calc_box("Calculate the Hourly Air Infiltration Volume (Vair exchange)", v_air_exchange_hr, "m³/hr", "{:,.6f}")
    with ff_c2:
        st.number_input("Bouyancy Height Multiplier", value=st.session_state.buoyancy_mult, key="buoyancy_mult_w", on_change=sync, args=("buoyancy_mult",), step=1.0)
        calc_box("V air exchange actual (m³/hr)", v_air_exchange_actual, "m³/hr", "{:,.5f}")

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    ff2_c1, ff2_c2 = st.columns(2)
    with ff2_c1:
        st.number_input("ω_out (kg/kg)", value=st.session_state.w_out, key="w_out_w", on_change=sync, args=("w_out",), step=0.001, format="%.3f")
        calc_box("ω_out (grams of water per kilogran dry air)", w_out_g, "g/kg")
        st.number_input("ω_in Inside cabinet air (2°C ,90%RH) (kg/kg)", value=st.session_state.w_in, key="w_in_w", on_change=sync, args=("w_in",), step=0.001, format="%.3f")
        calc_box("ω_in (grams of water per kilogran dry air)", w_in_g, "g/kg")
    with ff2_c2:
        calc_box("Moisture Removed per air change (Delta w)", delta_w, "kg/kg", "{:,.3f}")
        calc_box("Air mass per hour (kg/h)", air_mass_per_hr, "kg/h", "{:,.6f}")

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    ff3_c1, ff3_c2 = st.columns(2)
    with ff3_c1:
        st.metric("🟢 Total hourly Frost Mass generationb(mfrost)", f"{frost_mass_gen_hr:,.7f} kg/h")
        st.number_input("Frost density (kg/m³)", value=st.session_state.frost_density, key="frost_density_w", on_change=sync, args=("frost_density",), step=1.0)
        calc_box("Vfrost per hour (m³/hr)", v_frost_hr_m3, "m³/hr", "{:,.8f}")
        calc_box("Vfrost per hour (cc/hr)", v_frost_hr_cc, "cc/hr", "{:,.6f}")
        calc_box("Growth Rate (m/hour)", growth_rate_m_hr, "m/hour", "{:,.2e}")
        calc_box("Growth Rate (mm/hour)", growth_rate_mm_hr, "mm/hour", "{:,.8f}")
    with ff3_c2:
        calc_box("Crtical Constructed Fin Gap (t frost) (mm)", t_frost_critical_fin_gap, "mm", "{:,.8f}")
        calc_box("Total space lost (mm)", total_space_lost, "mm", "{:,.8f}")
        calc_box("t critical (mm)", t_critical, "mm", "{:,.8f}")
        st.number_input("Roughness Friction Factor", value=st.session_state.rough_fric_factor, key="rough_fric_factor_w", on_change=sync, args=("rough_fric_factor",), step=0.1)
        st.number_input("Tube blockage", value=st.session_state.tube_blockage_factor, key="tube_blockage_factor_w", on_change=sync, args=("tube_blockage_factor",), step=0.1)
        calc_box("Surafce Rougfness", surf_roughness, "", "{:,.2f}")
        calc_box("Thickness critical Actual (mm)", thickness_critical_actual, "mm", "{:,.8f}")

    st.markdown("<br>", unsafe_allow_html=True)
    st.metric("🟢 Time (critical) (hours)", f"{time_critical:,.8f} hours")

with st.expander("⚡ Defrost Electrical Heat Capacity", expanded=False):
    de_c1, de_c2 = st.columns(2)
    with de_c1:
        calc_box("Accoumulation of frost Mass(mfrost) (kg)", accum_frost_mass, "kg", "{:,.8f}")
        st.number_input("Intial Ice Temperature (°C)", value=st.session_state.init_ice_temp, key="init_ice_temp_w", on_change=sync, args=("init_ice_temp",), step=1.0)
        st.number_input("Melting Point Temperature (°C)", value=st.session_state.melt_point_temp, key="melt_point_temp_w", on_change=sync, args=("melt_point_temp",), step=1.0)
        st.number_input("Specific Heat of Ice(cp ice) (KJ/kg.K)", value=st.session_state.cp_ice, key="cp_ice_w", on_change=sync, args=("cp_ice",), step=0.01)
    with de_c2:
        st.number_input("Latent Heat of Fusion of water (lf) (KJ/kg.K)", value=st.session_state.lf_water, key="lf_water_w", on_change=sync, args=("lf_water",), step=1.0)
        calc_box("Senisble Heat Phase (warming the ice from -4°C to 0°C)", sensible_heat, "KJ", "{:,.8f}")
        calc_box("Latent Heat Phase", latent_heat, "KJ", "{:,.6f}")
        calc_box("Total Theroretical Heat required", total_theo_heat, "KJ", "{:,.8f}")
        
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    de2_c1, de2_c2 = st.columns(2)
    with de2_c1:
        st.number_input("20 mintutes defrost timeline (min)", value=st.session_state.defrost_time_min, key="defrost_time_min_w", on_change=sync, args=("defrost_time_min",), step=1.0)
        calc_box("Theeoretical Power (KW)", theo_power_kw, "KW", "{:,.8f}")
        st.number_input("Thermal defrost Efficiency (%)", value=st.session_state.therm_defrost_eff, key="therm_defrost_eff_w", on_change=sync, args=("therm_defrost_eff",), step=1.0)
    with de2_c2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.metric("🟢 Required Electrical Capacity (Watts)", f"{req_elec_capacity:,.6f} Watts")

with st.expander("🔋 Charge calculation for Evaporator", expanded=False):
    cc_c1, cc_c2 = st.columns(2)
    with cc_c1:
        calc_box("Total staright run of the tube (m)", total_straight_run, "m", "{:,.3f}")
        st.number_input("Pitch (inch)", value=st.session_state.pitch_inch, key="pitch_inch_w", on_change=sync, args=("pitch_inch",), step=0.1)
        calc_box("Centerline Bend radious (m)", centerline_bend_rad, "m", "{:,.4f}")
        calc_box("Arc Length of a single 180°Bend (m)", arc_length, "m", "{:,.6f}")
    with cc_c2:
        st.number_input("loops U bends", value=st.session_state.loops_u_bends, key="loops_u_bends_w", on_change=sync, args=("loops_u_bends",), step=1.0)
        calc_box("Total Return Bend Length (m)", total_return_bend, "m", "{:,.6f}")
        calc_box("Total Developed Length (m)", total_developed_length, "m", "{:,.6f}")

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    cc2_c1, cc2_c2 = st.columns(2)
    cc2_c1.metric("🟢 Internal Volume (m³)", f"{internal_vol_evap_m3:,.8f} m³")
    cc2_c2.metric("🟢 Internal Volume (CC)", f"{internal_vol_evap_cc:,.6f} CC")

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    cc3_c1, cc3_c2 = st.columns(2)
    with cc3_c1:
        st.number_input("Liquid density (kg/m³)", value=st.session_state.liquid_density, key="liquid_density_w", on_change=sync, args=("liquid_density",), step=1.0)
        st.number_input("Vapour density (kg/m³)", value=st.session_state.vapour_density, key="vapour_density_w", on_change=sync, args=("vapour_density",), step=0.1)
        st.number_input("Liquid mass percenatge (%)", value=st.session_state.liquid_mass_pct, key="liquid_mass_pct_w", on_change=sync, args=("liquid_mass_pct",), step=1.0)
    with cc3_c2:
        st.number_input("Vapour percenatge (%)", value=st.session_state.vapour_mass_pct, key="vapour_mass_pct_w", on_change=sync, args=("vapour_mass_pct",), step=1.0)
        calc_box("Average density of Evp (kg/m³)", avg_density_evap, "kg/m³", "{:,.2f}")
        
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    cc4_c1, cc4_c2 = st.columns(2)
    cc4_c1.metric("🟢 Evap Refrigerant mass (kg)", f"{evap_ref_mass_kg:,.8f} kg")
    cc4_c2.metric("🟢 Evap Refrigerant mass (grams)", f"{evap_ref_mass_g:,.6f} grams")

with st.expander("📉 Pressure drop inside Evaporator", expanded=False):
    pd_c1, pd_c2 = st.columns(2)
    with pd_c1:
        st.number_input("Assuming minor losses of the bend its roughness (m)", value=st.session_state.minor_losses_bend, key="minor_losses_bend_w", on_change=sync, args=("minor_losses_bend",), step=0.1)
        calc_box("x (m)", x_minor_loss, "m", "{:,.1f}")
        calc_box("Total Developed Hydraulic Circuit Length (m)", total_dev_hyd_circuit, "m", "{:,.3f}")
    with pd_c2:
        st.number_input("The integrated two-phase flow resistance uses a liquid-equivalent friction factor (f)", value=st.session_state.two_phase_fric_factor, key="two_phase_fric_factor_w", on_change=sync, args=("two_phase_fric_factor",), step=0.001, format="%.3f")
        st.number_input("Liquid density at -4°C (kg/m³)", value=st.session_state.liquid_density_neg4, key="liquid_density_neg4_w", on_change=sync, args=("liquid_density_neg4",), step=1.0)
        st.number_input("Lockhart Martinelli two phse constant", value=st.session_state.lockhart_const, key="lockhart_const_w", on_change=sync, args=("lockhart_const",), step=0.1)

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    st.metric("🟢 Pressure drop refrigerant inside Evaporator (kPa)", f"{press_drop_ref_kpa_raw:,.8f} kPa")

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    pd2_c1, pd2_c2 = st.columns(2)
    with pd2_c1:
        st.number_input("defining for Internal Surface Boundary Properties:", value=st.session_state.surf_bound_prop, key="surf_bound_prop_w", on_change=sync, args=("surf_bound_prop",), step=0.01)
        st.caption("Because a smooth lubricating oil film forms along the inner walls of the copper tubes, it acts as a micro-hydraulic cushion. This boundary layer reduction drops the raw shear friction by roughly 35%, settling your true operating pressure drop at its final targeted engineering parameter.")
    with pd2_c2:
        st.metric("🟢 Pressure Drop refrigernant actual (kPa)", f"{press_drop_ref_actual_kpa:,.8f} kPa")
        st.metric("🟢 Pressure Drop refrigernant actual (bar)", f"{press_drop_ref_actual_bar:,.8f} bar")
        st.metric("🟢 Pressure Drop refrigernant actual (psi)", f"{press_drop_ref_actual_psi:,.8f} psi")

with st.expander("⚙️ Condensor Design", expanded=False):
    st.caption("Evaporating at -4°C (2.52 bar) with a target superheat gas temperature of 4°C entering the suction valve.")
    st.caption("High-Pressure Side (Condenser): Condensing at 45°C (11.60 bar) with a liquid subcooling point of 40°C entering the capillary tube")
    st.markdown("<hr style='margin-top: 0.5rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    
    cd_c1, cd_c2 = st.columns(2)
    with cd_c1:
        st.number_input("Evpoarator operating pressure at -4°C (bar)", value=st.session_state.evap_op_press, key="evap_op_press_w", on_change=sync, args=("evap_op_press",), step=0.1)
        st.number_input("Enthalpy of Suction Gas (hsuction) (Kj/Kg)", value=st.session_state.h_suction, key="h_suction_w", on_change=sync, args=("h_suction",), step=0.1)
        st.number_input("Enthalpy of Liquid (h_liquid) (Kj/Kg)", value=st.session_state.h_liquid, key="h_liquid_w", on_change=sync, args=("h_liquid",), step=0.1)
        st.number_input("Condensing Pressure (bar)", value=st.session_state.cond_press, key="cond_press_w", on_change=sync, args=("cond_press",), step=0.1)
    with cd_c2:
        st.number_input("Enthalpy of Discharge Gas (h_discharge) (Kj/Kg)", value=st.session_state.h_discharge, key="h_discharge_w", on_change=sync, args=("h_discharge",), step=0.1)
        calc_box("Calculate the Effective Cooling Work", eff_cooling_work, "Kj/Kg", "{:,.1f}")
        calc_box("calculate the Required Compressor Compression Work", req_comp_work_1, "Kj/Kg", "{:,.1f}")
        st.number_input("Overall electromechanical effciency (%)", value=st.session_state.elec_mech_eff, key="elec_mech_eff_w", on_change=sync, args=("elec_mech_eff",), step=1.0)
        calc_box("alculate the Required Compressor Compression Work", req_comp_work_2, "KJ/Kg", "{:,.8f}")

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    cd2_c1, cd2_c2 = st.columns(2)
    cd2_c1.metric("🟢 COP", f"{cop_val:,.8f}")
    cd2_c2.metric("🟢 Compressor Electrical watt", f"{comp_elec_watt:,.8f} Watts")

with st.expander("📋 Cross-Checking with Your Selected Inventory Datasheet", expanded=False):
    st.markdown("**Nomainal Power draw**")
    tc_c1, tc_c2, tc_c3 = st.columns(3)
    with tc_c1:
        st.number_input("Voltage (V)", value=st.session_state.tec_voltage, key="tec_voltage_w", on_change=sync, args=("tec_voltage",), step=1.0)
    with tc_c2:
        st.number_input("Current (A)", value=st.session_state.tec_current, key="tec_current_w", on_change=sync, args=("tec_current",), step=0.1)
    with tc_c3:
        st.number_input("Power Factor (PF)", value=st.session_state.tec_pf, key="tec_pf_w", on_change=sync, args=("tec_pf",), step=0.01)

    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    tc2_c1, _ = st.columns([1, 2])
    tc2_c1.metric("🟢 y (Watts)", f"{y_watts:,.3f} Watts")
    st.caption("its matched")

with st.expander("🌀 Condensor Coil Sizing & High Side Charge", expanded=False):
    st.markdown("### Condensor Heat Load & LMTD")
    cc_h1, cc_h2, cc_h3 = st.columns(3)
    with cc_h1:
        st.number_input("condesor Running at (°C)", value=st.session_state.cond_run_temp, key="cond_run_temp_w", on_change=sync, args=("cond_run_temp",), step=1.0)
        st.number_input("Condensor fan pulls fan air (°C)", value=st.session_state.cond_air_in, key="cond_air_in_w", on_change=sync, args=("cond_air_in",), step=1.0)
        st.number_input("and expell (°C)", value=st.session_state.cond_air_out, key="cond_air_out_w", on_change=sync, args=("cond_air_out",), step=1.0)
    with cc_h2:
        st.number_input("Overall Heat trasfer coefficent U (W/m²K)", value=st.session_state.cond_u_coeff, key="cond_u_coeff_w", on_change=sync, args=("cond_u_coeff",), step=1.0)
        calc_box("LMTD (K)", lmtd_cond, "K", "{:,.8f}")
    with cc_h3:
        st.metric("🟢 Qcondensor (Watts)", f"{q_condensor:,.2f} W")
        st.metric("🟢 Aeffective (m²)", f"{cond_a_eff_req:,.8f} m²")

    st.markdown("<hr style='margin-top: 1.5rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    
    st.markdown("### Dimension & Tube Details")
    cc_d1, cc_d2, cc_d3 = st.columns(3)
    with cc_d1:
        st.number_input("Width (inch)", value=st.session_state.cond_w_in, key="cond_w_in_w", on_change=sync, args=("cond_w_in",), step=1.0)
        st.number_input("Height (inch)", value=st.session_state.cond_h_in, key="cond_h_in_w", on_change=sync, args=("cond_h_in",), step=0.1)
        st.number_input("Depth (inch)", value=st.session_state.cond_d_in, key="cond_d_in_w", on_change=sync, args=("cond_d_in",), step=0.1)
        calc_box("Width (mm)", cond_w_mm, "mm", "{:,.1f}")
        calc_box("Height (mm)", cond_h_mm, "mm", "{:,.1f}")
        calc_box("Depth (mm)", cond_d_mm, "mm", "{:,.1f}")
    with cc_d2:
        st.number_input("Tube outer diameter (3/8)\" (mm)", value=st.session_state.cond_tube_od, key="cond_tube_od_w", on_change=sync, args=("cond_tube_od",), step=0.001, format="%.3f")
        st.number_input("Tube inner dimater (mm)", value=st.session_state.cond_tube_id, key="cond_tube_id_w", on_change=sync, args=("cond_tube_id",), step=0.1)
        st.number_input("Number of tube rows", value=st.session_state.cond_tube_rows, key="cond_tube_rows_w", on_change=sync, args=("cond_tube_rows",), step=1.0)
        st.number_input("Number of tube in high side", value=st.session_state.cond_tube_high, key="cond_tube_high_w", on_change=sync, args=("cond_tube_high",), step=1.0)
        calc_box("Number of tubes", cond_num_tubes, "", "{:,.0f}")
        calc_box("Total straight Length (m)", cond_str_len, "m", "{:,.3f}")
    with cc_d3:
        st.number_input("Fin pitch spacing (FPI)", value=st.session_state.cond_fin_pitch, key="cond_fin_pitch_w", on_change=sync, args=("cond_fin_pitch",), step=1.0)
        st.number_input("Pitch (mm)", value=st.session_state.cond_pitch_mm, key="cond_pitch_mm_w", on_change=sync, args=("cond_pitch_mm",), step=0.1)
        st.number_input("Fin Thermal Efficiency Factor (nf) (%)", value=st.session_state.cond_fin_eff, key="cond_fin_eff_w", on_change=sync, args=("cond_fin_eff",), step=1.0)
        calc_box("Coper Tube Surafce Area (Atubes)", cond_tube_surf, "m²", "{:,.8f}")
        calc_box("Total number of fin plates (Nfins)", cond_n_fins, "Fins", "{:,.0f}")
    
    st.markdown("<hr style='margin-top: 1rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    
    fin_c1, fin_c2 = st.columns(2)
    with fin_c1:
        calc_box("Raw Face Area of one fne sheet (both sides) (Afin raw)", cond_fin_raw, "m²", "{:,.8f}")
        calc_box("Subtrcat 9 punched tube Holes (both side)", cond_tube_holes, "m²", "{:,.8f}")
    with fin_c2:
        calc_box("Net Surface Area per Fin sheet", cond_fin_net, "m²", "{:,.8f}")
        calc_box("Total Extended Fin surface area", cond_fin_ext, "m²", "{:,.8f}")
        
    st.markdown("<br>", unsafe_allow_html=True)
    st.metric("🟢 Area of effective (m²)", f"{cond_a_eff_prov:,.8f} m²")
    st.info("Sizing Reconciliation: The real physical core provides 4.613 m², which heavily exceeds your first-principles requirement of 1.303 m². This large safety factor ensures that even if hospital dust blocks up to 70% of the fin channels over time, the system will still successfully dump the 1.02 kW load without spiking head pressures.")

    st.markdown("<hr style='margin-top: 1.5rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    
    st.markdown("### Airflow & Returns")
    air_c1, air_c2 = st.columns(2)
    with air_c1:
        st.number_input("Density of air (kg/m³)", value=st.session_state.cond_air_den, key="cond_air_den_w", on_change=sync, args=("cond_air_den",), step=0.01)
        st.number_input("Cp (kJ/kg)", value=st.session_state.cond_cp_air, key="cond_cp_air_w", on_change=sync, args=("cond_cp_air",), step=0.001, format="%.3f")
        st.number_input("Temperature Difference (K)", value=st.session_state.cond_dt_air, key="cond_dt_air_w", on_change=sync, args=("cond_dt_air",), step=1.0)
        st.number_input("Number of turns", value=st.session_state.cond_turns, key="cond_turns_w", on_change=sync, args=("cond_turns",), step=1.0)
    with air_c2:
        calc_box("Bend Radious (m)", cond_bend_rad, "m", "{:,.4f}")
        calc_box("Total Return bends length (m)", cond_ret_bends, "m", "{:,.6f}")
        st.metric("🟢 Volumetric air flow rate (m³/s)", f"{cond_vol_air_s:,.8f} m³/s")
        st.metric("🟢 Volumetric air flow rate (m³/hr)", f"{cond_vol_air_hr:,.6f} m³/hr")
    
    st.info("Squeezing 618 m³/h through the tight 1.81 mm fin gaps creates an air-side friction resistance of 28 Pascals (Pa). To overcome this, the Tecumseh baseplate integrates a 230 mm stamped aluminum axial blade driven by a 10 Watt mechanical output shaft motor spinning at 1300 RPM. This motor draws 32 Watts of electrical input power, matching your electrical spreadsheet balance.")

# 🟢 GUI UPDATE: New Tab for Charge Calculation for Condensor
with st.expander("🔋 Charge Calculation for Condensor", expanded=False):
    st.markdown("### Mass & Phase Change Sizing")
    vol_c1, vol_c2 = st.columns(2)
    with vol_c1:
        st.metric("🟢 Total length (m)", f"{cond_tot_len:,.6f} m")
    with vol_c2:
        st.metric("🟢 The Interanl Tube Volume (m³)", f"{cond_int_vol_m3:,.8f} m³")
        st.metric("🟢 The Interanl Tube Volume (cc)", f"{cond_int_vol_cc:,.8f} cc")
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    m_c1, m_c2, m_c3 = st.columns(3)
    with m_c1:
        st.caption("The Physics: Hot vapor enters the top rows of the condenser from the compressor at 75°C. The first portion of the coil volume cools this gas down into a saturated vapor at 45°C.")
        st.number_input("Desuperheat Volume (%)", value=st.session_state.cond_desup_pct, key="cond_desup_pct_w", on_change=sync, args=("cond_desup_pct",), step=1.0)
        st.number_input("op (kg/m³)", value=st.session_state.cond_rho_desup, key="cond_rho_desup_w", on_change=sync, args=("cond_rho_desup",), step=0.1)
        st.caption("saturated R134a vapor at these high-temperature nodes has a light density of approximately 52.4 kg/m³ (or 0.0524 g/cc).")
        calc_box("M desuperheat (grams)", m_desup, "g", "{:,.8f}")
        
    with m_c2:
        st.caption("The Physics: This represents the main middle section where the refrigerant undergoes a latent phase change, actively turning from a gas into a liquid at a constant 45°C.")
        st.number_input("Condensing Volume sizes (%)", value=st.session_state.cond_condens_pct, key="cond_condens_pct_w", on_change=sync, args=("cond_condens_pct",), step=1.0)
        st.number_input("z (kg/m³)", value=st.session_state.cond_rho_condens, key="cond_rho_condens_w", on_change=sync, args=("cond_rho_condens",), step=1.0)
        st.caption("Integrated Two-Phase Flow Density: Inside these tubes, a dense liquid film layers the walls while vapor travels down the center core. Applying the industry-standard Premoli void fraction integration, the time-averaged mixed density scales to exactly 330.0 kg/m³.")
        calc_box("Volume sizes (cc)", vol_condens, "cc", "{:,.8f}")
        calc_box("Mass calculation Mcondensing (grams)", m_condens, "g", "{:,.8f}")

    with m_c3:
        st.caption("Pure Liquid Density: Saturated pure liquid R134a at 40°C is dense and heavy, scaling to 1,146 kg/m³.")
        st.number_input("Sub cooling Liquid Zone Vol (%)", value=st.session_state.cond_subcool_pct, key="cond_subcool_pct_w", on_change=sync, args=("cond_subcool_pct",), step=1.0)
        st.number_input("v (kg/m³)", value=st.session_state.cond_rho_subcool, key="cond_rho_subcool_w", on_change=sync, args=("cond_rho_subcool",), step=1.0)
        calc_box("The sub cooling Liquid Zone (cc)", vol_subcool, "cc", "{:,.8f}")
        calc_box("Msubcooling (grams)", m_subcool, "g", "{:,.8f}")

    st.markdown("<hr style='margin-top: 1.5rem; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)
    
    l_c1, l_c2 = st.columns(2)
    with l_c1:
        st.caption("Mass Calculation: Because this line must be completely packed with 100% solid subcooled liquid at 40°C to feed the valve smoothly, we multiply by the solid liquid density parameter.")
        st.number_input("Using additional connectionto filter and expansion entry (m)", value=st.session_state.cond_line_len, key="cond_line_len_w", on_change=sync, args=("cond_line_len",), step=0.1)
        st.number_input("Liquid line copper tubing(1/4\") (m)", value=st.session_state.cond_line_dia, key="cond_line_dia_w", on_change=sync, args=("cond_line_dia",), step=0.0001, format="%.5f")
        calc_box("Vline (m³)", v_line_m3, "m³", "{:,.8e}")
        calc_box("v1 (cc)", v_line_cc, "cc", "{:,.8f}")
    with l_c2:
        st.number_input("r (kg/m³)", value=st.session_state.cond_rho_line, key="cond_rho_line_w", on_change=sync, args=("cond_rho_line",), step=1.0)
        calc_box("Mtransportline (grams)", m_trans_line, "g", "{:,.8f}")
        st.caption("Adding the Filter Drier Core Chamber Inventory: The structural desiccant core chamber inside a commercial liquid filter drier holds an auxiliary liquid volume capacity of exactly 65.5 cc. Because this internal volume is filled with porous solid beads, the space effectively splits, trapping an extra 75.1 grams of solid liquid R134a mass inside the mesh frame.")
        st.number_input("xy (grams) Filter Mass", value=st.session_state.cond_filter_mass, key="cond_filter_mass_w", on_change=sync, args=("cond_filter_mass",), step=1.0)

    st.markdown("<br>", unsafe_allow_html=True)
    fin_col, _ = st.columns([1, 1])
    fin_col.metric("🟢 Mhigh side Total (grams)", f"{m_high_side_tot:,.6f} grams")

# 🟢 GUI UPDATE: New Tab for Total Charge
with st.expander("⚖️ Total Charge", expanded=False):
    tc_c1, tc_c2, tc_c3 = st.columns(3)
    tc_c1.metric("🟢 Evap Refrigerant mass (grams)", f"{evap_ref_mass_g:,.6f} grams")
    tc_c2.metric("🟢 Mhigh side Total (grams)", f"{m_high_side_tot:,.6f} grams")
    tc_c3.metric("🟢 Total System Charge (grams)", f"{total_system_charge_g:,.6f} grams")