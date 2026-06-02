"""
AAO工艺参数计算器 v4.0 (课设更新版)
=====================================
基于《厌氧-缺氧-好氧活性污泥法污水处理工程技术规范》(HJ 576-2010)
完全匹配课设方案：汉中市某8万m³/d污水处理厂工程

更新内容：
- 进水水质调整（COD=420, BOD=180, TN=35, TP=4）
- HRT: 厌氧2.0h, 缺氧2.5h, 好氧10.0h
- 有效水深5.0m, 4廊道×10m, 2座并联
- 内回流比300%, 泥龄15d, Y=0.6, Kd=0.05
- 含硝化菌比增长速率校核、同化氮计算
- 含曝气器双条件选型（服务面积+供气量）
- 含管道计算（进/出/污泥回流/内回流/排泥管）
- 含完整设备选型+经济分析

作者: kw505212-svg
"""

# ============================================================
# 一、基础设计资料
# ============================================================

Q = 80000                # 平均日流量 (m³/d)
Q_m3h = Q / 24           # (m³/h)
Q_m3s = Q / 86400        # (m³/s)
Kz = 1.5                 # 总变化系数
Qmax = Q * Kz            # 最大日流量 (m³/d)
Qmax_m3s = Qmax / 86400  # (m³/s)
N_pools = 2              # AAO池分座数
Q_single = Q / N_pools   # 单座设计流量 (m³/d)
Q_single_m3h = Q_single / 24
Q_single_m3s = Q_single / 86400

# 进水水质 (mg/L)
params = {
    'COD':  420, 'BOD': 180, 'SS': 26,
    'TN':   35,  'NH3': 30, 'TP': 4,
}

# 出水标准 — 一级A (mg/L)
standards = {
    'COD': 50, 'BOD': 10, 'SS': 10,
    'TN': 15, 'NH3': 5, 'TP': 0.5,
}

# ============================================================
# 二、设计参数选取
# ============================================================

Ns = 0.0804          # BOD污泥负荷 (kgBOD₅/kgMLSS·d)
MLSS = 3500          # 污泥浓度 (mg/L)
f_vss = 0.70         # MLVSS/MLSS
MLVSS = MLSS * f_vss # (mg/L)
R = 0.80             # 污泥回流比 (80%)
Ri = 3.0             # 混合液回流比 (300%)
theta_c = 15         # 污泥龄 (d)
Y = 0.6              # 产率系数 (kgVSS/kgBOD)
Kd = 0.05            # 衰减系数 (d⁻¹)
h_eff = 5.0          # 有效水深 (m)
h_super = 0.8        # 超高 (m)
h_total = h_eff + h_super
T = 20               # 设计水温 (°C)

HRT_an = 2.0         # 厌氧 HRT (h)
HRT_ax = 2.5         # 缺氧 HRT (h)
HRT_ox = 10.0        # 好氧 HRT (h)

# 混合液回流比校核
eta_TN_need = (params['TN'] - standards['TN']) / params['TN']
eta_TN_Ri = Ri / (1 + Ri)
Ri_ok = eta_TN_Ri >= eta_TN_need

# ============================================================
# 三、各段容积计算
# ============================================================

V_an = Q / 24 * HRT_an       # 厌氧总容积
V_ax = Q / 24 * HRT_ax       # 缺氧总容积
V_ox = Q / 24 * HRT_ox       # 好氧总容积
V_total = V_an + V_ax + V_ox
HRT_total = V_total * 24 / Q

V_an_single = V_an / N_pools
V_ax_single = V_ax / N_pools
V_ox_single = V_ox / N_pools
V_total_single = V_total / N_pools

# ============================================================
# 四、BOD负荷校核
# ============================================================

BOD_removed = params['BOD'] - standards['BOD']
Ns_calc = 24 * Q_m3h * BOD_removed / (1000 * V_total * (MLSS/1000))
Lv = Q * params['BOD'] / (1000 * V_total)

Ns_ok = 0.05 <= Ns_calc <= 0.15
Lv_ok = 0.3 <= Lv <= 0.7

# ============================================================
# 五、污泥龄校核（硝化菌比增长速率）
# ============================================================

mu_N = 0.47 * (1.103 ** (T - 15))
theta_c_min = 1 / mu_N
theta_c_min_safe = theta_c_min * 2.0
theta_c_ok = theta_c >= theta_c_min_safe

# ============================================================
# 六、TN/TP负荷校核
# ============================================================

TN_load_ox = Q * params['TN'] / (1000 * (MLVSS/1000) * V_ox)
TP_load_an = Q * params['TP'] / (1000 * (MLVSS/1000) * V_an)

TN_load_ok = TN_load_ox < 0.05
TP_load_ok = TP_load_an < 0.06

# ============================================================
# 七、剩余污泥量计算
# ============================================================

Yobs = Y / (1 + Kd * theta_c)

S0_Se = params['BOD'] - standards['BOD']
deltaX_VSS = Yobs * Q * S0_Se / 1000
deltaX_SS = deltaX_VSS / f_vss

# 进水SS惰性组分
SS_in = params['SS']
f_inert = 0.3
deltaX_inert = Q * SS_in * f_inert / 1000

deltaX_total = deltaX_SS + deltaX_inert
Q_sludge_wet = deltaX_total / ((1 - 0.992) * 1000)  # 含水率99.2%

# ============================================================
# 八、需氧量计算
# ============================================================

# 8.1 碳化需氧量
a_coeff = 0.5
b_coeff_endo = 0.12
O2_c = a_coeff * Q * S0_Se / 1000 + b_coeff_endo * V_total * (MLVSS/1000)

# 8.2 硝化需氧量
# 同化去除氮 = 0.125 × ΔX_VSS / Q × 1000
N_assim = 0.125 * deltaX_VSS / Q * 1000
N_nitri = params['NH3'] - standards['NH3'] - N_assim
O2_n = 4.57 * Q * N_nitri / 1000

# 8.3 反硝化回收氧
N_deni = params['TN'] - standards['TN'] - N_assim
O2_dn = 2.86 * Q * N_deni / 1000

# 8.4 实际需氧量
AOR = O2_c + O2_n - O2_dn
AOR_h = AOR / 24

# 8.5 标准需氧量
Cs_20 = 9.17
alpha = 0.82
beta = 0.95
CL = 2.0
SOR = AOR * Cs_20 / (alpha * (beta * Cs_20 - CL)) * (1.024 ** (T - 20))
SOR_h = SOR / 24

# 8.6 供气量
Ea = 0.20
rho_O2 = 0.300  # kgO₂/m³空气
Gs = SOR / (Ea * rho_O2)  # m³/d
Gs_m3h = Gs / 24
Gs_m3min = Gs_m3h / 60

# 气水比
air_water_ratio = Gs / Q

# 8.7 曝气器选型
A_ox = V_ox / h_eff
n1 = int(A_ox / 0.75) + 1       # 按服务面积
n2 = int(Gs_m3h / 2.5) + 1      # 按供气量
N_aerator = max(n1, n2)
area_per_aerator = A_ox / N_aerator
aera_density_ok = 0.5 <= area_per_aerator <= 1.0

# ============================================================
# 九、碱度校核
# ============================================================

ALK_in = 200             # 进水碱度 (mg/L CaCO₃)
ALK_nitri = 7.14 * N_nitri
ALK_deni_recovery = 3.57 * N_deni
ALK_out = ALK_in - ALK_nitri + ALK_deni_recovery
ALK_ok = ALK_out >= 70

# ============================================================
# 十、构筑物尺寸
# ============================================================

n_corr = 4               # 每座廊道数
b_corr = 10.0            # 廊道宽度 (m)
B_tank = n_corr * b_corr # 单座总宽 (m)
A_tank_single = V_total_single / h_eff
L_tank = round(A_tank_single / B_tank * 10) / 10  # 单廊道长度

# 各段长度
L_an = round(V_an / V_total * L_tank * 10) / 10
L_ax = round(V_ax / V_total * L_tank * 10) / 10
L_ox = round(V_ox / V_total * L_tank * 10) / 10

L_tank_round = round(L_tank)

# ============================================================
# 十一、管道计算
# ============================================================

import math

# 进水管 (单路流量)
Q_in_single = Qmax_m3s / 2
v_in = 0.88
D_in = math.sqrt(4 * Q_in_single / (math.pi * v_in)) * 1000
D_in_nom = 1000
v_in_act = 4 * Q_in_single / (math.pi * (D_in_nom/1000)**2)

# 出水管
Q_out_single = Q_m3s / 2
v_out = 0.92
D_out = math.sqrt(4 * Q_out_single / (math.pi * v_out)) * 1000
D_out_nom = 800
v_out_act = 4 * Q_out_single / (math.pi * (D_out_nom/1000)**2)

# 污泥回流管
Qr = Q * R / 86400
Qr_single = Qr / 2
v_r = 1.89
D_r = math.sqrt(4 * Qr_single / (math.pi * v_r)) * 1000
D_r_nom = 500
v_r_act = 4 * Qr_single / (math.pi * (D_r_nom/1000)**2)

# 内回流管
Qri = Q * Ri / 86400
Qri_single = Qri / 2
v_ri = 1.46
D_ri = math.sqrt(4 * Qri_single / (math.pi * v_ri)) * 1000
D_ri_nom = 1100
v_ri_act = 4 * Qri_single / (math.pi * (D_ri_nom/1000)**2)

# 剩余污泥管
Qw = Q_sludge_wet / 86400
v_w = 0.60
D_w = math.sqrt(4 * Qw / (math.pi * v_w)) * 1000
D_w_nom = 150
v_w_act = 4 * Qw / (math.pi * (D_w_nom/1000)**2)

# ============================================================
# 十二、设备选型
# ============================================================

# 12.1 潜水搅拌机
P_mix_per_m3 = 6 / 1000  # 6 W/m³
P_mix_an = V_an * P_mix_per_m3
P_mix_ax = V_ax * P_mix_per_m3
P_mix_total = P_mix_an + P_mix_ax

# QJB2.2/6-320/3-960, 2.2kW
N_mix_an = int(P_mix_an / 2.2) + 1
N_mix_ax = int(P_mix_ax / 2.2) + 1
N_mix_all = N_mix_an + N_mix_ax

# 12.2 鼓风机
N_blower = 3               # 2用1备
Q_blower = Gs_m3h / (N_blower - 1)
P_blower_single = 250
P_blower_total = N_blower * P_blower_single

# 12.3 污泥回流泵
QR_m3h = Q * R / 24
Q_rpump = QR_m3h / 2 / 1   # 2座各2台(1用1备), 单台流量
N_rpump = 4
P_rpump = 37

# 12.4 内回流泵
QRi_m3h = Q * Ri / 24
Q_ripump = QRi_m3h / 2 / 2   # 2座各3台(2用1备), 单台
N_ripump = 6
P_ripump = 15

# 12.5 剩余污泥泵
Qwp = Q_sludge_wet / 24
N_wpump = 2
P_wpump = 3

# 总装机
P_total_install = P_mix_total + P_blower_total + N_rpump * P_rpump + N_ripump * P_ripump + N_wpump * P_wpump
E_daily = (P_mix_total * 24 + (N_blower - 1) * P_blower_single * 24 + N_rpump * P_rpump * (24/2) + N_ripump * P_ripump * (24*2/3) + N_wpump * P_wpump * (24/2))

# ============================================================
# 十三、经济分析
# ============================================================

C_const = V_total * 1200

# 设备费用 (万元)
C_aerator = N_aerator * 0.012
C_blower = N_blower * 35
C_mixer = N_mix_all * 1.8
C_rpump = N_rpump * 5.0
C_ripump = N_ripump * 8.0
C_wpump = N_wpump * 3.0
C_pipe_valve = 620.1
C_eqpmt = C_aerator + C_blower + C_mixer + C_rpump + C_ripump + C_wpump + C_pipe_valve

C_install = C_eqpmt * 0.15
C_other = (C_const / 10000 + C_eqpmt + C_install) * 0.10
C_total_invest = C_const / 10000 + C_eqpmt + C_install + C_other
C_unit = C_total_invest / (Q / 10000)

# 运行成本
# 电费
E_cost = E_daily * 0.65 / Q
# 药剂费
chem_cost = 0.02
# 人工费
labor_cost = 6 * 80000 / 365 / Q
# 污泥处置
sludge_cost = Q_sludge_wet * 30 / Q
# 维护费
maint_cost = C_eqpmt * 10000 * 0.02 / 365 / Q

oper_cost = E_cost + chem_cost + labor_cost + sludge_cost + maint_cost

# ============================================================
# 输出
# ============================================================

print("=" * 68)
print("      AAO 工艺参数计算器 v4.0 —— 课设更新版")
print("=" * 68)

print(f"\n【一、基础设计资料】")
print(f"   设计规模 Q = {Q} m³/d = {Q_m3h:.1f} m³/h = {Q_m3s:.4f} m³/s")
print(f"   总变化系数 Kz = {Kz}")
print(f"   最大日流量 Qmax = {Qmax} m³/d")
print(f"   AAO池分座数 = {N_pools} 座")
print(f"   单座设计流量 = {Q_single} m³/d = {Q_single_m3h:.1f} m³/h")

print(f"\n【二、AAO进出水水质】")
print(f"   {'指标':>8} {'进水(mg/L)':>12} {'标准(mg/L)':>12} {'去除率(%)':>10}")
print(f"   {'─'*42}")
for key in ['COD', 'BOD', 'SS', 'TN', 'NH3', 'TP']:
    p_in = params[key]
    p_out = standards.get(key, '—')
    rate = (p_in - p_out) / p_in * 100 if isinstance(p_out, (int, float)) else 0
    print(f"   {key:>8} {p_in:>12.1f} {p_out:>12} {rate:>9.1f}")

print(f"\n【三、设计参数选取】")
print(f"   BOD污泥负荷 Ns = {Ns} kgBOD₅/(kgMLSS·d)")
print(f"   MLSS = {MLSS} mg/L  |  MLVSS/MLSS = {f_vss}")
print(f"   污泥回流比 R = {R*100:.0f}%  |  内回流比 Ri = {Ri*100:.0f}%")
print(f"   设计泥龄 θc = {theta_c} d")
print(f"   产率系数 Y = {Y}  |  衰减系数 Kd = {Kd} d⁻¹")
print(f"   HRT: 厌氧 {HRT_an}h : 缺氧 {HRT_ax}h : 好氧 {HRT_ox}h")
print(f"   有效水深 h = {h_eff}m  |  超高 = {h_super}m  |  总深 = {h_total}m")
print(f"   设计水温 T = {T}°C")
print(f"   内回流校核: η需={eta_TN_need*100:.1f}%, η可={eta_TN_Ri*100:.1f}% ", end="")
print("✅ Ri充足" if Ri_ok else "⚠ Ri不足")

print(f"\n【四、各段容积计算】")
print(f"   厌氧池: V={V_an:>8,.0f} m³  |  HRT={HRT_an}h")
print(f"   缺氧池: V={V_ax:>8,.0f} m³  |  HRT={HRT_ax}h")
print(f"   好氧池: V={V_ox:>8,.0f} m³  |  HRT={HRT_ox}h")
print(f"   ─────────────────────────────────")
print(f"   总容积: V={V_total:>8,.0f} m³  |  总HRT={HRT_total:.2f}h")
print(f"   单座容积: {V_total_single:,.0f} m³ × {N_pools}座")

print(f"\n【五、BOD负荷校核】")
print(f"   污泥负荷 Ns = {Ns_calc:.4f} kgBOD₅/(kgMLSS·d) ", end="")
print("✅ (0.05~0.15)" if Ns_ok else "⚠")
print(f"   容积负荷 Lv = {Lv:.3f} kgBOD₅/(m³·d) ", end="")
print("✅ (0.30~0.70)" if Lv_ok else "⚠")

print(f"\n【六、污泥龄校核】")
print(f"   硝化菌比增长速率 μN = {mu_N:.4f} d⁻¹")
print(f"   硝化最小泥龄 = {theta_c_min:.2f} d")
print(f"   安全系数后泥龄 = {theta_c_min_safe:.1f} d")
print(f"   设计泥龄 {theta_c}d ≥ {theta_c_min_safe:.1f}d ", end="")
print("✅ 满足硝化要求" if theta_c_ok else "⚠")

print(f"\n【七、TN/TP负荷校核】")
print(f"   好氧段TN负荷 = {TN_load_ox:.4f} kgTN/(kgMLVSS·d) ", end="")
print("✅ (<0.05)" if TN_load_ok else "⚠")
print(f"   厌氧段TP负荷 = {TP_load_an:.4f} kgTP/(kgMLVSS·d) ", end="")
print("✅ (<0.06)" if TP_load_ok else "⚠")

print(f"\n【八、剩余污泥量计算】")
print(f"   表观产率系数 Yobs = {Yobs:.4f} kgVSS/kgBOD")
print(f"   生物合成 ΔX_VSS = {deltaX_VSS:.1f} kgVSS/d")
print(f"   折算 ΔX_SS = {deltaX_SS:.1f} kgSS/d")
print(f"   惰性组分 = {deltaX_inert:.1f} kgSS/d")
print(f"   总剩余污泥 = {deltaX_total:.1f} kgSS/d")
print(f"   湿污泥量(含水99.2%) = {Q_sludge_wet:.1f} m³/d")

print(f"\n【九、需氧量计算】")
print(f"   碳化需氧 O₂_c = {O2_c:>8,.1f} kgO₂/d")
print(f"   硝化需氧 O₂_n = {O2_n:>8,.1f} kgO₂/d")
print(f"   反硝化回收    = {O2_dn:>8,.1f} kgO₂/d   (-)")
print(f"   ─────────────────────────────────")
print(f"   实际需氧量 AOR = {AOR:>8,.1f} kgO₂/d = {AOR_h:.1f} kgO₂/h")
print(f"   标准需氧量 SOR = {SOR:>8,.1f} kgO₂/d = {SOR_h:.1f} kgO₂/h")
print(f"   供气量 Gs = {Gs:>8,.0f} m³/d = {Gs_m3h:.1f} m³/h = {Gs_m3min:.1f} m³/min")
print(f"   气水比 = {air_water_ratio:.1f}:1")

print(f"\n   曝气器选型:")
print(f"   好氧池面积 = {A_ox:.0f} m²")
print(f"   按服务面积(0.75m²/个): n₁ = {n1} 个")
print(f"   按供气量(2.5m³/h·个): n₂ = {n2} 个")
print(f"   取曝气器数量 = {N_aerator} 个")
print(f"   实际服务面积 = {area_per_aerator:.2f} m²/个 ", end="")
print("✅ (0.5~1.0)" if aera_density_ok else "⚠")

print(f"\n【十、碱度校核】")
print(f"   进水碱度 = {ALK_in} mg/L")
print(f"   硝化消耗 = {ALK_nitri:.1f} mg/L")
print(f"   反硝化回收 = {ALK_deni_recovery:.1f} mg/L")
print(f"   出水剩余碱度 = {ALK_out:.1f} mg/L ", end="")
print("✅ (≥70)" if ALK_ok else "⚠ 需外加碱度")

print(f"\n【十一、构筑物尺寸】")
print(f"   系统数量 = {N_pools} 座, 每座廊道数 = {n_corr} 条")
print(f"   廊道宽度 = {b_corr}m, 单座总宽 = {B_tank}m")
print(f"   单座面积 = {A_tank_single:.0f} m²")
print(f"   单廊道长度 = {L_tank:.1f}m")
print(f"   池体总高 = {h_total}m (有效{h_eff}m+超高{h_super}m)")

print(f"   {'区段':>8} {'单廊道长(m)':>14} {'宽度(m)':>8} {'水深(m)':>8} {'HRT(h)':>8}")
print(f"   {'─'*46}")
print(f"   {'厌氧段':>8} {L_an:>14.1f} {b_corr:>8.1f} {h_eff:>8.1f} {HRT_an:>8.1f}")
print(f"   {'缺氧段':>8} {L_ax:>14.1f} {b_corr:>8.1f} {h_eff:>8.1f} {HRT_ax:>8.1f}")
print(f"   {'好氧段':>8} {L_ox:>14.1f} {b_corr:>8.1f} {h_eff:>8.1f} {HRT_ox:>8.1f}")
print(f"   {'─'*46}")
print(f"   {'合计':>8} {L_tank_round:>14} {B_tank:>8.1f} {'—':>8} {HRT_total:>8.2f}")
print(f"   单座尺寸: {L_tank_round}m × {B_tank}m × {h_total}m")
print(f"   总占地面积 ≈ {L_tank_round * B_tank * 2:.0f} m² (不含通道)")

print(f"\n【十二、管道计算】")
print(f"   {'管道':>14} {'管径DN(mm)':>12} {'流量(m³/d)':>12} {'流速(m/s)':>10} {'校核':>6}")
print(f"   {'─'*54}")
print(f"   {'进水管(×2)':>14} {D_in_nom:>12} {Q_in_single*86400:>10.0f} {v_in_act:>10.2f} {'✅' if v_in_act<=1.0 else '⚠'}")
print(f"   {'出水管(×2)':>14} {D_out_nom:>12} {Q_out_single*86400:>10.0f} {v_out_act:>10.2f} {'✅' if v_out_act<=1.0 else '⚠'}")
print(f"   {'污泥回流管(×2)':>14} {D_r_nom:>12} {Qr_single*86400:>10.0f} {v_r_act:>10.2f} {'✅' if v_r_act<=2.0 else '⚠'}")
print(f"   {'内回流管(×2)':>14} {D_ri_nom:>12} {Qri_single*86400:>10.0f} {v_ri_act:>10.2f} {'✅' if v_ri_act<=1.5 else '⚠'}")
print(f"   {'剩余污泥管':>14} {D_w_nom:>12} {Qw*86400:>10.1f} {v_w_act:>10.2f} {'✅' if v_w_act<=1.0 else '⚠'}")

print(f"\n【十三、设备选型】")
print(f"   13.1 潜水搅拌机 (QJB2.2/6-320/3-960)")
print(f"       厌氧段需功率 = {P_mix_an:.1f} kW → {N_mix_an} 台")
print(f"       缺氧段需功率 = {P_mix_ax:.1f} kW → {N_mix_ax} 台")
print(f"       合计 {N_mix_all} 台, 总功率 {N_mix_all*2.2:.1f} kW")
print(f"   13.2 鼓风机 (罗茨, 3台2用1备)")
print(f"       单台风量 {Q_blower:.0f} m³/h, 风压70kPa, 功率{250}kW")
print(f"       总功率 {P_blower_total} kW")
print(f"   13.3 污泥回流泵 (WQ系列)")
print(f"       单台流量 {Q_rpump:.0f} m³/h, 扬程6m, 功率{P_rpump}kW, {N_rpump}台")
print(f"   13.4 内回流泵 (穿墙式)")
print(f"       单台流量 {Q_ripump:.0f} m³/h, 扬程1.5m, 功率{P_ripump}kW, {N_ripump}台")
print(f"   13.5 剩余污泥泵 (WQ系列)")
print(f"       单台流量 {Qwp:.1f} m³/h, 扬程15m, 功率{P_wpump}kW, {N_wpump}台")
print(f"   13.6 微孔曝气器 (EPDM膜片式)")
print(f"       数量 {N_aerator} 个")

print(f"\n【十四、技术经济分析】")
print(f"   14.1 土建工程费")
print(f"       池容 {V_total:,.0f} m³ × 1200 元/m³ = {C_const/10000:.0f} 万元")
print(f"   14.2 设备购置费")
print(f"       微孔曝气器: {N_aerator}个×0.012 = {C_aerator:.1f} 万元")
print(f"       罗茨鼓风机: {N_blower}台×35 = {C_blower:.1f} 万元")
print(f"       潜水搅拌机: {N_mix_all}台×1.8 = {C_mixer:.1f} 万元")
print(f"       污泥回流泵: {N_rpump}台×5.0 = {C_rpump:.1f} 万元")
print(f"       内回流泵: {N_ripump}台×8.0 = {C_ripump:.1f} 万元")
print(f"       剩余污泥泵: {N_wpump}台×3.0 = {C_wpump:.1f} 万元")
print(f"       管道阀门及附件: {C_pipe_valve:.1f} 万元")
print(f"       设备小计: {C_eqpmt:.1f} 万元")
print(f"   14.3 总投资估算")
print(f"       土建工程费: {C_const/10000:.0f} 万元")
print(f"       设备购置费: {C_eqpmt:.1f} 万元")
print(f"       安装运输费: {C_install:.1f} 万元 (设备×15%)")
print(f"       其他费用:   {C_other:.1f} 万元 (合计×10%)")
print(f"       ─────────────────────────────────")
print(f"       总投资:     {C_total_invest:.0f} 万元")
print(f"       单位投资:   {C_unit:.0f} 元/(m³·d)")

print(f"\n   14.4 运行成本")
print(f"       总装机功率 ≈ {P_total_install:.0f} kW")
print(f"       日耗电 ≈ {E_daily:.0f} kWh/d")
print(f"       {'项目':>12} {'单价(元/m³)':>14}")
print(f"       {'─'*26}")
print(f"       {'电费':>12} {E_cost:>14.4f}")
print(f"       {'药剂费':>12} {chem_cost:>14.2f}")
print(f"       {'人工费':>12} {labor_cost:>14.4f}")
print(f"       {'污泥处置费':>12} {sludge_cost:>14.4f}")
print(f"       {'维护费':>12} {maint_cost:>14.4f}")
print(f"       {'─'*26}")
print(f"       {'合计':>12} {oper_cost:>14.4f}")

print(f"\n【十五、主要计算结果汇总】")
print(f"   {'序号':>4} {'项目':>24} {'数值':>16} {'单位':>12}")
print(f"   {'─'*56}")
items = [
    ('1', '设计水量Q', f'{Q:,}', 'm³/d'),
    ('2', '总变化系数Kz', f'{Kz}', '—'),
    ('3', '池总容积V', f'{V_total:,.0f}', 'm³'),
    ('4', '总HRT', f'{HRT_total:.2f}', 'h'),
    ('5', '厌氧段HRT/V', f'{HRT_an:.1f}h/{V_an:,.0f}', 'h/m³'),
    ('6', '缺氧段HRT/V', f'{HRT_ax:.1f}h/{V_ax:,.0f}', 'h/m³'),
    ('7', '好氧段HRT/V', f'{HRT_ox:.1f}h/{V_ox:,.0f}', 'h/m³'),
    ('8', 'MLSS', f'{MLSS}', 'mg/L'),
    ('9', '污泥负荷Ns', f'{Ns_calc:.4f}', 'kgBOD₅/kgMLSS·d'),
    ('10', '好氧TN负荷', f'{TN_load_ox:.4f}', 'kgTN/kgMLVSS·d'),
    ('11', '厌氧TP负荷', f'{TP_load_an:.4f}', 'kgTP/kgMLVSS·d'),
    ('12', '污泥龄θc', f'{theta_c}', 'd'),
    ('13', '污泥回流比R', f'{R*100:.0f}', '%'),
    ('14', '内回流比Ri', f'{Ri*100:.0f}', '%'),
    ('15', '总剩余污泥量', f'{deltaX_total:.1f}', 'kgSS/d'),
    ('16', '湿污泥量', f'{Q_sludge_wet:.1f}', 'm³/d'),
    ('17', 'AOR', f'{AOR:.0f}', 'kgO₂/d'),
    ('18', 'SOR', f'{SOR:.0f}', 'kgO₂/d'),
    ('19', '供气量Gs', f'{Gs:.0f}', 'm³/d'),
    ('20', '气水比', f'{air_water_ratio:.1f}:1', '—'),
    ('21', '曝气器数量', f'{N_aerator:,}', '个'),
    ('22', '曝气器服务面积', f'{area_per_aerator:.2f}', 'm²/个'),
    ('23', '系统数×廊道数', f'{N_pools}座×{n_corr}廊道', '—'),
    ('24', '进水管径', f'DN{D_in_nom}(×2)', '—'),
    ('25', '出水管径', f'DN{D_out_nom}(×2)', '—'),
    ('26', '单座总尺寸', f'{L_tank_round}×{B_tank}×{h_total}', 'm'),
    ('27', '出水剩余碱度', f'{ALK_out:.1f}', 'mg/L'),
    ('28', '工程总投资', f'{C_total_invest:.0f}', '万元'),
    ('29', '运行成本', f'{oper_cost:.3f}', '元/m³'),
]
for item in items:
    print(f"   {item[0]:>4} {item[1]:>24} {item[2]:>16} {item[3]:>12}")

print(f"\n" + "=" * 68)
print(f"   本计算书依据《HJ 576-2010》规范编制")
print("=" * 68)
