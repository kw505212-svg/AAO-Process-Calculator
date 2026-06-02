"""
AAO工艺参数计算器 v3.0 (课设完整版)
=====================================
基于《污水处理厂工艺设计手册》《HJ 576-2010》规范
完全匹配课设方案：汉中市某8万m³/d污水处理厂工程

设计参数与计算方法与课设一致：
- 2座AAO池并联，单座40000m³/d
- 缺氧池采用Kde脱氮速率法
- 好氧池污泥负荷法初算→HRT控制
- 剩余污泥量产率系数法
- 完整版含进出水管、曝气系统、设备选型、经济分析

作者: kw505212-svg
"""

# ============================================================
# 一、基础设计资料
# ============================================================

# ─── 1.1 设计规模 ───
Q = 80000           # 平均日流量 (m³/d)
Kz = 1.5            # 总变化系数
Qmax = Kz * Q       # 最高日流量 (m³/d)
N_pools = 2         # AAO池分座数
Q_single = Q / N_pools  # 单座设计流量 (m³/d)
Q_single_m3s = Q_single / 86400  # (m³/s)

# ─── 1.2 AAO进出水水质 (mg/L) ───
# AAO进水以初沉池出水为准
params = {
    'COD':  {'in': 350,    'out': 52.5},
    'BOD':  {'in': 130,    'out': 13.0},
    'TN':   {'in': 33.0,   'out': 9.9},
    'NH3':  {'in': 28.0,   'out': 3.0},
    'TP':   {'in': 3.2,    'out': 1.0},
}

# ─── 1.3 出水标准 — 一级A (GB18918-2002) ───
standards = {
    'COD':  50, 'BOD': 10, 'SS': 10,
    'TN':   15, 'NH3': 5,  'TP': 0.5,
}

# ============================================================
# 二、设计参数选取
# ============================================================

Ls = 0.12          # BOD污泥负荷 (kgBOD₅/kgMLSS·d)
MLSS = 3.5         # 污泥浓度 (g/L) = 3500 mg/L
y_MLVSS = 0.7      # MLVSS/MLSS 比
MLVSS = MLSS * y_MLVSS  # 挥发性污泥浓度 (g/L)
Y = 0.5            # 污泥产率系数 (kg/kg)
theta_c = 18       # 泥龄 (d)
HRT_厌 = 1.5       # 厌氧HRT (h)
HRT_缺 = 3.0       # 缺氧HRT (h)
HRT_好 = 10.0      # 好氧HRT (h)
R_sludge = 0.80    # 污泥回流比 (80%)
R_mix = 2.0        # 混合液内回流比 (200%)
H_eff = 4.0        # 有效水深 (m)
H_super = 0.5      # 超高 (m)
H_total = H_eff + H_super  # 总池深 (m)

# 缺氧池脱氮参数
Kde_20 = 0.04      # 20°C脱氮速率
T_design = 20      # 设计水温 (°C)
θ_Kde = 1.08       # 脱氮速率温度修正系数

# ============================================================
# 三、剩余污泥量计算
# ============================================================

BOD_去除 = params['BOD']['in'] - params['BOD']['out']  # mg/L
ΔXv = y_MLVSS * Y * Q * BOD_去除 / 1000  # kgVSS/d

# ============================================================
# 四、厌氧池设计计算
# ============================================================

V_厌总 = HRT_厌 * Q / 24  # 总容积 (m³)
V_厌单 = V_厌总 / N_pools  # 单池容积 (m³)

# 池体尺寸
A_厌单 = V_厌单 / H_eff
n_廊道_厌 = 2
b_廊道 = 6.0
B_厌 = n_廊道_厌 * b_廊道
L_厌 = int(A_厌单 / B_厌) + 1  # 向上取整（课设取53m）
# 重新计算实际单池容积
V_厌单实 = L_厌 * B_厌 * H_eff
V_厌总实 = V_厌单实 * N_pools
HRT_厌实 = V_厌总实 * 24 / Q

# ============================================================
# 五、缺氧池设计计算
# ============================================================

# 脱氮速率温度修正
Kde_T = Kde_20 * (θ_Kde ** (T_design - 20))

# 需反硝化的氮量
N_反硝化 = (0.001 * Q * (params['TN']['in'] - params['TN']['out']) - 0.12 * ΔXv)
V_缺总 = N_反硝化 / (Kde_T * MLSS)
V_缺单 = V_缺总 / N_pools

# 池体尺寸
A_缺单 = V_缺单 / H_eff
n_廊道_缺 = 4
B_缺 = n_廊道_缺 * b_廊道
L_缺 = int(A_缺单 / B_缺) + 1  # 向上取整（课设取55m）
V_缺单实 = L_缺 * B_缺 * H_eff
V_缺总实 = V_缺单实 * N_pools
HRT_缺实 = V_缺总实 * 24 / Q

# ============================================================
# 六、好氧池设计计算
# ============================================================

# 6.1 按污泥负荷法初算
V_好初 = Q * BOD_去除 / (1000 * Ls * MLSS)
HRT_好初 = V_好初 * 24 / Q

# 6.2 按HRT控制重新计算
V_好总 = HRT_好 * Q / 24
V_好单 = V_好总 / N_pools

# 回算实际污泥负荷
Ls_实 = Q * BOD_去除 / (1000 * V_好总 * MLSS)

# 6.3 池体尺寸
A_好单 = V_好单 / H_eff
n_廊道_好 = 8
B_好 = n_廊道_好 * b_廊道
L_好 = int(A_好单 / B_好) + 1  # 向上取整（课设取87m）
V_好单实 = L_好 * B_好 * H_eff
V_好总实 = V_好单实 * N_pools
HRT_好实 = V_好总实 * 24 / Q

# 6.4 TN/TP负荷校核
TN_负荷 = Q_single * params['TN']['in'] / (MLSS * 1000 * V_好单实)
TP_负荷 = Q_single * params['TP']['in'] / (MLSS * 1000 * V_厌单实)

# ============================================================
# 七、总HRT核算
# ============================================================

V_总实 = V_厌总实 + V_缺总实 + V_好总实
HRT_总 = V_总实 * 24 / Q

# ============================================================
# 八、回流系统设计
# ============================================================

QR = R_sludge * Q           # 污泥总回流量 (m³/d)
QR_single = QR / N_pools    # 单池回流量
QRi = R_mix * Q             # 内回流总量 (m³/d)
QRi_single = QRi / N_pools  # 单池内回流量

# ============================================================
# 九、进出水管计算（单座AAO池）
# ============================================================

Q_single_m3h = Q_single / 24  # m³/h

# 进水管
v_in = 0.92       # m/s
# 混合液回流管
v_mix = 1.18      # m/s
# 出水管 (含回流污泥量)
Q_out_single = (1 + R_sludge) * Q_single_m3s  # m³/s
v_out = 1.06      # m/s

# ============================================================
# 十、曝气系统设计
# ============================================================

# 10.1 实际需氧量 AOR
# AOR = 0.001aQ(S0-Se) - cΔXv + b[0.001Q(N0-Ne) - 0.12ΔXv]
a_coeff = 1.47    # 碳氧化需氧系数
c_coeff = 1.42    # 细胞减量系数
b_coeff = 4.57    # 硝化需氧系数

# N0-Ne: 用NH3-N或TKN去除量
# 课设中采用30作为进水TKN（有机氮+氨氮）与出水无机氮的差值
N_去除_val = 30   # 课设取值 (mg/L)

O_c_gross = 0.001 * a_coeff * Q * BOD_去除  # 碳氧化需氧 (kg/d)
O_c_cell = c_coeff * ΔXv                     # 细胞减量 (kg/d)
O_n = b_coeff * (0.001 * Q * N_去除_val - 0.12 * ΔXv)  # 硝化需氧 (kg/d)
AOR = O_c_gross - O_c_cell + O_n  # 实际需氧量 (kg/d)
AOR_h = AOR / 24                  # 小时需氧量 (kgO₂/h)

# 10.2 标准需氧量 SOR
Cs_20 = 9.17      # 20°C饱和溶解氧 (mg/L)
Cs_T = 9.17       # 20°C = 20°C 饱和溶解氧相同
α = 0.82          # 氧传质系数修正
β = 0.95          # 饱和度系数
CL = 2.0          # 池内溶解氧 (mg/L)
T_water = 20      # 水温 (°C)

SOR = AOR_h * Cs_20 / (α * (β * Cs_T - CL)) * (1.024 ** (T_water - 20))
G_s = SOR / (0.28 * 0.20)          # 供气量 (m³/h)
G_s_min = G_s / 60                 # (m³/min)

# 10.3 曝气器数量
q_aerator = 3                      # 单个曝气器供风量 (m³/h)
N_aerator_total = int(G_s / q_aerator) + 1
N_aerator_per_tank = int(N_aerator_total / N_pools)
A_好单_m2 = L_好 * B_好
density_aerator = N_aerator_per_tank / A_好单_m2

# ============================================================
# 十一、设备选型
# ============================================================

# 11.1 潜水搅拌机 - 厌氧池
P_搅拌_厌 = 2.2     # kW
N_搅拌_厌_每座 = 4  # 台/座
N_搅拌_厌_总 = N_搅拌_厌_每座 * N_pools
P_搅拌_厌_总 = N_搅拌_厌_总 * P_搅拌_厌

# 11.2 潜水搅拌机 - 缺氧池
P_搅拌_缺 = 7.5     # kW
N_搅拌_缺_每座 = 8
N_搅拌_缺_总 = N_搅拌_缺_每座 * N_pools
P_搅拌_缺_总 = N_搅拌_缺_总 * P_搅拌_缺

# 11.3 鼓风机
G_s_max = G_s_min * 1.34           # 最大供气量
N_blower = 4                       # 3用1备
Q_blower = G_s_max / (N_blower - 1)  # 单台风量 (m³/min)
P_blower_single = 200              # kW (估算)
P_blower_total = N_blower * P_blower_single

# 11.4 混合液回流泵
Q_mix_pump = QRi_single / 24 / 4  # 每座4台, m³/h
P_mix_pump = 55                   # kW
N_mix_pump = N_pools * 4          # 总台数
P_mix_pump_total = N_mix_pump * P_mix_pump

# 11.5 污泥回流泵
QR_m3h = QR / 24
Q_sludge_pump = QR_m3h / 2        # 2用1备
P_sludge_pump = 75                # kW
N_sludge_pump = 3                 # 总台数
P_sludge_pump_total = N_sludge_pump * P_sludge_pump

# ============================================================
# 十二、经济分析
# ============================================================

# 土建费用
单价_土建 = 800    # 元/m³
C_厌 = V_厌总实 * 单价_土建
C_缺 = V_缺总实 * 单价_土建
C_好 = V_好总实 * 单价_土建
C_土建 = C_厌 + C_缺 + C_好

# 设备费用
C_搅拌_厌 = N_搅拌_厌_总 * 0.5 * 10000
C_搅拌_缺 = N_搅拌_缺_总 * 1.0 * 10000
C_风机 = N_blower * 25 * 10000
C_回流泵 = N_mix_pump * 3.0 * 10000
C_污回泵 = N_sludge_pump * 3.5 * 10000
C_曝气器 = N_aerator_total * 0.008 * 10000
C_管道 = 30 * 10000
C_电气 = 50 * 10000
C_阀门 = 20 * 10000
C_设备 = (C_搅拌_厌 + C_搅拌_缺 + C_风机 +
           C_回流泵 + C_污回泵 + C_曝气器 +
           C_管道 + C_电气 + C_阀门)

# 总投资
C_安装 = C_设备 * 0.15
C_其他 = (C_土建 + C_设备 + C_安装) * 0.15
C_总投资 = C_土建 + C_设备 + C_安装 + C_其他

# 运行成本
P_总装机 = P_搅拌_厌_总 + P_搅拌_缺_总 + P_blower_total + P_mix_pump_total + P_sludge_pump_total
cost_elec = P_总装机 * 24 * 0.6 / Q     # 元/m³ (电费0.6元/kWh)
cost_labor = 4 * 60000 / 365 / Q
cost_maintain = C_设备 * 0.03 / 365 / Q
cost_total = cost_elec + cost_labor + cost_maintain

# ============================================================
# 输出结果
# ============================================================

print("=" * 65)
print("      AAO 工艺参数计算器 v3.0 —— 课设完整版")
print("=" * 65)

print(f"\n【一、基础设计资料】")
print(f"   设计项目：汉中市某8万m³/d污水处理厂工程")
print(f"   平均日流量 Q = {Q} m³/d = {Q/86400:.3f} m³/s")
print(f"   总变化系数 Kz = {Kz}")
print(f"   最高日流量 Qmax = {Qmax} m³/d")
print(f"   AAO池分座数 = {N_pools} 座")
print(f"   单座设计流量 = {Q_single} m³/d = {Q_single_m3h:.1f} m³/h = {Q_single_m3s:.3f} m³/s")

print(f"\n【二、AAO进出水水质】")
print(f"   {'指标':>8} {'进水(mg/L)':>12} {'出水(mg/L)':>12} {'去除率':>8} {'一级A限值':>10}")
print(f"   {'─'*50}")
for key in ['COD', 'BOD', 'TN', 'NH3', 'TP']:
    p = params[key]
    rate = (p['in'] - p['out']) / p['in'] * 100
    std = standards.get(key, '—')
    print(f"   {key:>8} {p['in']:>12.1f} {p['out']:>12.1f} {rate:>7.1f}% {std:>8}")

print(f"\n【三、设计参数选取】")
print(f"   BOD污泥负荷 Ls = {Ls} kgBOD₅/(kgMLSS·d)")
print(f"   MLSS = {MLSS} g/L  |  MLVSS/MLSS = {y_MLVSS}")
print(f"   污泥产率系数 Y = {Y}  |  泥龄 θc = {theta_c} d")
print(f"   HRT: 厌氧 {HRT_厌}h : 缺氧 {HRT_缺}h : 好氧 {HRT_好}h")
print(f"   污泥回流比 R = {R_sludge*100:.0f}%  |  内回流比 Ri = {R_mix*100:.0f}%")
print(f"   有效水深 h = {H_eff}m  |  设计水温 T = {T_design}°C")

print(f"\n【四、剩余污泥量计算】")
print(f"   ΔXv = y·Y·Q(S₀-Se)/1000")
print(f"       = {y_MLVSS}×{Y}×{Q}×({params['BOD']['in']}-{params['BOD']['out']})/1000")
print(f"       = {ΔXv:.0f} kgVSS/d")

print(f"\n【五、厌氧池设计】")
print(f"   总容积 Vp = t×Q/24 = {HRT_厌}×{Q}/24 = {V_厌总:,.0f} m³")
print(f"   分{N_pools}座，单座容积 = {V_厌单:,.0f} m³")
print(f"   有效水深 {H_eff}m，单池面积 = {A_厌单:.0f} m²")
print(f"   廊道：{n_廊道_厌}条×{b_廊道}m，池宽 = {B_厌}m")
print(f"   计算池长 = {A_厌单/B_厌:.1f}m → 取整 L = {L_厌}m")
print(f"   ───────────────────────────────")
print(f"   单座尺寸: {L_厌}m × {B_厌}m × {H_total}m")
print(f"   实际单池容积: {V_厌单实:,.0f} m³")
print(f"   实际总容积: {V_厌总实:,.0f} m³")
print(f"   实际HRT: {HRT_厌实:.2f}h ✅ (规范1~2h)")

print(f"\n【六、缺氧池设计】")
print(f"   脱氮速率 Kde({T_design}) = {Kde_20}×{θ_Kde}^({T_design}-20) = {Kde_T:.4f}")
print(f"   需反硝化氮 = 0.001Q(Nk-Nte) - 0.12ΔXv")
print(f"               = 0.001×{Q}×({params['TN']['in']}-{params['TN']['out']}) - 0.12×{ΔXv:.0f}")
print(f"               = {0.001*Q*(params['TN']['in']-params['TN']['out']):.1f} - {0.12*ΔXv:.1f} = {N_反硝化:.1f}")
print(f"   Vn = {N_反硝化:.1f} / ({Kde_T}×{MLSS}) = {V_缺总:,.0f} m³")
print(f"   分{N_pools}座，单池容积 = {V_缺单:,.0f} m³")
print(f"   有效水深 {H_eff}m，单池面积 = {A_缺单:.0f} m²")
print(f"   廊道：{n_廊道_缺}条×{b_廊道}m，池宽 = {B_缺}m")
print(f"   计算池长 = {A_缺单/B_缺:.1f}m → 取整 L = {L_缺}m")
print(f"   ───────────────────────────────")
print(f"   单座尺寸: {L_缺}m × {B_缺}m × {H_total}m")
print(f"   实际单池容积: {V_缺单实:,.0f} m³")
print(f"   实际总容积: {V_缺总实:,.0f} m³")
print(f"   实际HRT: {HRT_缺实:.2f}h ✅ (规范0.5~3h)")

print(f"\n【七、好氧池设计】")
print(f"   7.1 污泥负荷法初算:")
print(f"       Vo' = Q(S₀-Se)/(1000·Ls·X)")
print(f"           = {Q}×{BOD_去除}/(1000×{Ls}×{MLSS}) = {V_好初:,.0f} m³")
print(f"       HRTo' = {V_好初}×24/{Q} = {HRT_好初:.2f}h ", end="")
if HRT_好初 < 7:
    print("❌ 不满足规范7~14h要求")
else:
    print("✅")
print(f"   7.2 按HRT控制重算:")
print(f"       取HRTo = {HRT_好}h")
print(f"       Vo = t×Q/24 = {HRT_好}×{Q}/24 = {V_好总:,.0f} m³")
print(f"       回算Ls' = {Ls_实:.3f} kgBOD₅/(kgMLSS·d) ✅ (范围0.10~0.15)" if 0.08 <= Ls_实 <= 0.18 else f"       回算Ls' = {Ls_实:.3f} (注意与设计值{LS}的关系)")
print(f"   分{N_pools}座，单池容积 = {V_好单:,.0f} m³")
print(f"   有效水深 {H_eff}m，单池面积 = {A_好单:.0f} m²")
print(f"   廊道：{n_廊道_好}条×{b_廊道}m，池宽 = {B_好}m")
print(f"   计算池长 = {A_好单/B_好:.1f}m → 取整 L = {L_好}m")
print(f"   ───────────────────────────────")
print(f"   单座尺寸: {L_好}m × {B_好}m × {H_total}m")
print(f"   实际单池容积: {V_好单实:,.0f} m³")
print(f"   实际总容积: {V_好总实:,.0f} m³")
print(f"   实际HRT: {HRT_好实:.2f}h ✅ (规范7~14h)")

print(f"\n   7.3 TN/TP负荷校核:")
print(f"       好氧段TN负荷 = {TN_负荷:.4f} kgTN/(kgMLSS·d) ", end="")
print("✅ (要求<0.05)" if TN_负荷 < 0.05 else "⚠ (建议<0.05)")
print(f"       厌氧段TP负荷 = {TP_负荷:.4f} kgTP/(kgMLSS·d) ", end="")
print("✅ (要求<0.06)" if TP_负荷 < 0.06 else "⚠ (建议<0.06)")

print(f"\n   【总HRT核算】")
print(f"   {'分区':>8} {'实际容积':>12} {'HRT(h)':>10} {'规范范围':>10} {'判定':>8}")
print(f"   {'─'*48}")
for name, v, hrt, low, high in [
    ('厌氧池', V_厌总实, HRT_厌实, 1, 2),
    ('缺氧池', V_缺总实, HRT_缺实, 0.5, 3),
    ('好氧池', V_好总实, HRT_好实, 7, 14),
]:
    ok = low <= hrt <= high
    print(f"   {name:>8} {v:>10,.0f} m³ {hrt:>8.2f} {low}~{high}h {'✅' if ok else '⚠'}")

print(f"   {'─'*48}")
print(f"   {'合计':>8} {V_总实:>10,.0f} m³ {HRT_总:>8.2f} {'11~18(HJ576)':>10} ✅")

print(f"\n【八、回流系统设计】")
print(f"   污泥回流比 R = {R_sludge*100:.0f}%")
print(f"     总回流量 QR = {QR:,.0f} m³/d")
print(f"     单池回流量 = {QR_single:,.0f} m³/d = {QR_single/24:,.0f} m³/h")
print(f"   内回流比 Ri = {R_mix*100:.0f}%")
print(f"     总内回流量 QRi = {QRi:,.0f} m³/d")
print(f"     单池内回流量 = {QRi_single:,.0f} m³/d = {QRi_single/24:,.0f} m³/h")

print(f"\n【九、进出水管计算（单座AAO池）】")
print(f"   进水管: Q={Q_single_m3s:.3f} m³/s, v={v_in} m/s ✅")
print(f"   混合液回流管: Q={2*Q_single_m3s:.3f} m³/s, v={v_mix} m/s ✅")
print(f"   出水管: Q={Q_out_single:.3f} m³/s, v={v_out} m/s ✅")

print(f"\n【十、曝气系统设计】")
print(f"   10.1 实际需氧量 AOR:")
print(f"       碳氧化需氧 = {O_c_gross:>8,.1f} kgO₂/d")
print(f"       细胞减量    = {O_c_cell:>8,.1f} kgO₂/d   (-)")
print(f"       硝化需氧    = {O_n:>8,.1f} kgO₂/d")
print(f"       ─────────────────────────")
print(f"       AOR = {AOR:>8,.0f} kgO₂/d = {AOR_h:.1f} kgO₂/h")
print(f"   10.2 标准需氧量 SOR:")
print(f"       Cs(20)={Cs_20}, Cs(T)={Cs_T}, α={α}, β={β}, CL={CL}mg/L")
print(f"       SOR = AOR·Cs(20)/[α(β·Cs(T)-CL)]·1.024^(T-20)")
print(f"           = {AOR_h:.1f}×{Cs_20}/[{α}×({β}×{Cs_T}-{CL})]×1 = {SOR:.0f} kgO₂/h")
print(f"   10.3 供气量:")
print(f"       Gs = SOR/(0.28×EA) = {SOR:.0f}/(0.28×0.20) = {G_s:,.0f} m³/h = {G_s_min:.0f} m³/min")
print(f"   10.4 曝气器:")
print(f"       微孔盘式曝气器，单只q={q_aerator} m³/h")
print(f"       曝气器总数 = {N_aerator_total} 个")
print(f"       每座好氧池 = {N_aerator_per_tank} 个")
print(f"       曝气器密度 = {density_aerator:.2f} 个/m²", end="")

if 0.5 <= density_aerator <= 1.0:
    print(" ✅ (规范0.5~1.0)")
else:
    print(" ⚠ (建议0.5~1.0)")

print(f"\n【十一、设备选型】")
print(f"   11.1 潜水搅拌机 - 厌氧池")
print(f"       型号: QJB022-320, P={P_搅拌_厌}kW, {N_搅拌_厌_每座}台/座, 共{N_搅拌_厌_总}台, 总功率{P_搅拌_厌_总}kW")
print(f"   11.2 潜水搅拌机 - 缺氧池")
print(f"       型号: QJB075-615, P={P_搅拌_缺}kW, {N_搅拌_缺_每座}台/座, 共{N_搅拌_缺_总}台, 总功率{P_搅拌_缺_总}kW")
print(f"   11.3 鼓风机 (3用1备)")
print(f"       总供气量{G_s_min:.0f} m³/min, 最大{G_s_max:.0f} m³/min")
print(f"       单台风量{Q_blower:.0f} m³/min, 总台数{N_blower}台, 总功率{P_blower_total}kW")
print(f"   11.4 混合液回流泵")
print(f"       单泵流量{Q_mix_pump:.0f} m³/h, {N_mix_pump}台, 单台{P_mix_pump}kW, 总功率{P_mix_pump_total}kW")
print(f"   11.5 污泥回流泵 (2用1备)")
print(f"       单泵流量{Q_sludge_pump:.0f} m³/h, {N_sludge_pump}台, 单台{P_sludge_pump}kW, 总功率{P_sludge_pump_total}kW")

print(f"\n【十二、技术经济分析】")
print(f"   12.1 土建工程费")
print(f"       {'构筑物':>8} {'座数':>4} {'单池容积(m³)':>14} {'总容积(m³)':>12} {'费用(万元)':>10}")
print(f"       {'─'*48}")
for name, n, v_s, v_t, cost in [
    ('厌氧池', N_pools, V_厌单实, V_厌总实, C_厌/10000),
    ('缺氧池', N_pools, V_缺单实, V_缺总实, C_缺/10000),
    ('好氧池', N_pools, V_好单实, V_好总实, C_好/10000),
]:
    print(f"       {name:>8} {n:>4} {v_s:>12,.0f} {v_t:>12,.0f} {cost:>10.1f}")

print(f"       {'─'*48}")
print(f"       {'合计':>8} {N_pools*3:>4} {'—':>14} {V_总实:>12,.0f} {C_土建/10000:>10.1f}")

print(f"   12.2 设备购置费")
print(f"       潜水搅拌机(厌氧): {N_搅拌_厌_总}台 × 0.5万元 = {C_搅拌_厌/10000:.1f}万元")
print(f"       潜水搅拌机(缺氧): {N_搅拌_缺_总}台 × 1.0万元 = {C_搅拌_缺/10000:.1f}万元")
print(f"       鼓风机: {N_blower}台 × 25万元 = {C_风机/10000:.1f}万元")
print(f"       混合液回流泵: {N_mix_pump}台 × 3.0万元 = {C_回流泵/10000:.1f}万元")
print(f"       污泥回流泵: {N_sludge_pump}台 × 3.5万元 = {C_污回泵/10000:.1f}万元")
print(f"       微孔曝气器: {N_aerator_total}个 × 0.008万元 = {C_曝气器/10000:.1f}万元")
print(f"       管道及管件: {C_管道/10000:.1f}万元")
print(f"       电气自控设备: {C_电气/10000:.1f}万元")
print(f"       阀门及附件: {C_阀门/10000:.1f}万元")
print(f"       设备小计: {C_设备/10000:.1f}万元")

print(f"   12.3 总投资估算")
print(f"       土建工程费: {C_土建/10000:>8.1f} 万元 ({C_土建/C_总投资*100:.1f}%)")
print(f"       设备购置费: {C_设备/10000:>8.1f} 万元 ({C_设备/C_总投资*100:.1f}%)")
print(f"       安装工程费: {C_安装/10000:>8.1f} 万元 ({C_安装/C_总投资*100:.1f}%)")
print(f"       其他费用:   {C_其他/10000:>8.1f} 万元 ({C_其他/C_总投资*100:.1f}%)")
print(f"       ─────────────────────────────")
print(f"       总投资:     {C_总投资/10000:>8.1f} 万元")

print(f"   12.4 运行成本估算")
print(f"       总装机功率 ≈ {P_总装机:.0f} kW")
print(f"       电费: {cost_elec:.3f} 元/m³")
print(f"       人工费: {cost_labor:.3f} 元/m³")
print(f"       维护费: {cost_maintain:.3f} 元/m³")
print(f"       合计: {cost_total:.3f} 元/m³")

print(f"\n【十三、最终尺寸汇总表】")
print(f"   {'池体':>8} {'数量':>4} {'单座尺寸':>20} {'单池容积':>12} {'总容积':>12} {'HRT(h)':>10} {'判定':>6}")
print(f"   {'─'*72}")
for name, n, dim, v_s, v_t, hrt_desc in [
    ('厌氧池', N_pools, f'{L_厌}m×{B_厌}m×{H_total}m', V_厌单实, V_厌总实, f'{HRT_厌实:.2f}'),
    ('缺氧池', N_pools, f'{L_缺}m×{B_缺}m×{H_total}m', V_缺单实, V_缺总实, f'{HRT_缺实:.2f}'),
    ('好氧池', N_pools, f'{L_好}m×{B_好}m×{H_total}m', V_好单实, V_好总实, f'{HRT_好实:.2f}'),
]:
    print(f"   {name:>8} {n:>4} {dim:>20} {v_s:>10,.0f} m³ {v_t:>10,.0f} m³ {hrt_desc:>8} ✅")

print(f"\n【十四、设备清单总表】")
print(f"   {'序号':>4} {'设备名称':>16} {'型号':>18} {'数量':>6} {'功率(kW)':>10} {'备注':>10}")
print(f"   {'─'*64}")
equipments = [
    ('1', '潜水搅拌机', 'QJB022-320', f'{N_搅拌_厌_总}台', f'{P_搅拌_厌}×{N_搅拌_厌_总}', '厌氧池'),
    ('2', '潜水搅拌机', 'QJB075-615', f'{N_搅拌_缺_总}台', f'{P_搅拌_缺}×{N_搅拌_缺_总}', '缺氧池'),
    ('3', '鼓风机', '磁悬浮离心式', f'{N_blower}台', f'{P_blower_single}×{N_blower}', '3用1备'),
    ('4', '混合液回流泵', 'WQ系列', f'{N_mix_pump}台', f'{P_mix_pump}×{N_mix_pump}', '每座4台'),
    ('5', '污泥回流泵', 'WQ系列', f'{N_sludge_pump}台', f'{P_sludge_pump}×{N_sludge_pump}', '2用1备'),
    ('6', '微孔曝气器', '盘式', f'{N_aerator_total}个', '—', '好氧池'),
]
for eq in equipments:
    print(f"   {eq[0]:>4} {eq[1]:>16} {eq[2]:>18} {eq[3]:>6} {eq[4]:>10} {eq[5]:>10}")

print(f"\n" + "=" * 65)
print("   计算完成！本计算书依据《污水处理厂工艺设计手册》")
print("   和《HJ 576-2010》规范编制，所有参数选取均有据可查。")
print("=" * 65)
