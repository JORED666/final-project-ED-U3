"""
escenarios.py
Modelo predictivo aplicado a caso real (hogar)
Análisis de escenarios: distintos diámetros, alturas iniciales

Integrante 1 + 2: modelo predictivo + interpretación
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
import os

os.makedirs("output", exist_ok=True)

# ─────────────────────────────────────────
# FUNCIÓN GENERAL DEL MODELO
# ─────────────────────────────────────────
def simular_vaciado(H0, r_orificio, R_tanque=0.30, Cd=0.61, g=9.81):
    """
    Simula el vaciado de un tanque cilíndrico.

    Parámetros
    ----------
    H0         : Altura inicial del agua [m]
    r_orificio : Radio del orificio de salida [m]
    R_tanque   : Radio del tanque [m]
    Cd         : Coeficiente de descarga (adimensional)
    g          : Gravedad [m/s²]

    Retorna
    -------
    t, h : Arrays de tiempo [s] y altura [m]
    """
    A_T = np.pi * R_tanque**2
    A_o = np.pi * r_orificio**2
    k   = Cd * (A_o / A_T) * np.sqrt(2 * g)

    t_vacio = 2 * np.sqrt(H0) / k
    t_eval  = np.linspace(0, t_vacio * 1.02, 1500)

    sol = solve_ivp(
        fun    = lambda t, h: [-k * np.sqrt(max(h[0], 0))],
        t_span = (0, t_vacio * 1.02),
        y0     = [H0],
        t_eval = t_eval,
        method = "RK45",
        rtol   = 1e-7,
    )
    return sol.t, np.maximum(sol.y[0], 0.0), k, t_vacio


# ─────────────────────────────────────────
# ESCENARIO BASE (tinaco doméstico estándar)
# ─────────────────────────────────────────
print("=" * 55)
print("  MODELO PREDICTIVO — VACIADO DE TINACO DOMÉSTICO")
print("=" * 55)

H0_base   = 1.20   # m  → tinaco lleno (aprox. 340 L)
r_base    = 0.01   # m  → llave de 2 cm diámetro
R_tanque  = 0.30   # m

t_base, h_base, k_base, tv_base = simular_vaciado(H0_base, r_base)
V_total = np.pi * R_tanque**2 * H0_base * 1000  # en litros

print(f"\n  Volumen total del tinaco : {V_total:.0f} L")
print(f"  Tiempo de vaciado total  : {tv_base/60:.1f} min ({tv_base:.0f} s)")
print(f"  Velocidad inicial salida : {np.sqrt(2*9.81*H0_base):.2f} m/s")


# ─────────────────────────────────────────
# CONSUMO DOMÉSTICO ESTIMADO
# (fuente: CONAGUA — promedio México)
# ─────────────────────────────────────────
CONSUMO_DIARIO_L  = 150    # Litros por persona por día (promedio México)
PERSONAS          = 4      # Familia tipo
CONSUMO_FAMILIA_L = CONSUMO_DIARIO_L * PERSONAS

print(f"\n  Familia de {PERSONAS} personas")
print(f"  Consumo estimado         : {CONSUMO_FAMILIA_L} L/día")
print(f"  Duración del tinaco      : {V_total/CONSUMO_FAMILIA_L:.1f} días")


# ─────────────────────────────────────────
# ESCENARIO 1 — Variación del diámetro del orificio
# ─────────────────────────────────────────
diametros_cm = [1.0, 1.5, 2.0, 2.5, 3.0]   # Diámetros en cm
colores = ["#1565C0", "#1976D2", "#2196F3", "#64B5F6", "#BBDEFB"]

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle("Análisis de Escenarios — Vaciado de Tanque", fontsize=13, fontweight="bold")

ax1 = axes[0]
tiempos_vaciado = []

for diam_cm, color in zip(diametros_cm, colores):
    r = diam_cm / 2 / 100   # Convertir cm → m
    t_s, h_s, _, tv = simular_vaciado(H0_base, r)
    ax1.plot(t_s / 60, h_s, color=color, lw=2,
             label=f"Ø = {diam_cm} cm  ({tv/60:.0f} min)")
    tiempos_vaciado.append(tv / 60)

ax1.set_xlabel("Tiempo [min]")
ax1.set_ylabel("Altura del agua h [m]")
ax1.set_title("Efecto del diámetro del orificio")
ax1.legend(fontsize=8)
ax1.grid(True, alpha=0.3)
ax1.set_ylim(0, H0_base * 1.05)

# ─────────────────────────────────────────
# ESCENARIO 2 — Variación de la altura inicial
# ─────────────────────────────────────────
ax2 = axes[1]
alturas_iniciales = [0.30, 0.60, 0.90, 1.20]   # Cuartos del tinaco
colores2 = ["#E53935", "#FB8C00", "#43A047", "#1E88E5"]

for H_ini, color in zip(alturas_iniciales, colores2):
    fraccion = int(H_ini / 1.20 * 100)
    t_s, h_s, _, tv = simular_vaciado(H_ini, r_base)
    v_litros = np.pi * R_tanque**2 * H_ini * 1000
    ax2.plot(t_s / 60, h_s, color=color, lw=2,
             label=f"{fraccion}% lleno  ({v_litros:.0f} L, {tv/60:.0f} min)")

ax2.set_xlabel("Tiempo [min]")
ax2.set_ylabel("Altura del agua h [m]")
ax2.set_title("Efecto del nivel inicial del tanque")
ax2.legend(fontsize=8)
ax2.grid(True, alpha=0.3)
ax2.set_ylim(0, H0_base * 1.05)

plt.tight_layout()
plt.savefig("output/grafica_escenarios.png", dpi=150, bbox_inches="tight")
plt.show()
plt.close()
print("\n  [OK] Guardada: output/grafica_escenarios.png")


# ─────────────────────────────────────────
# ESCENARIO 3 — Tiempo de vaciado vs diámetro
# ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 4))

d_range = np.linspace(0.5, 5.0, 200)   # Diámetros de 0.5 a 5 cm
tv_range = []
for d in d_range:
    r = d / 2 / 100
    _, _, _, tv = simular_vaciado(H0_base, r)
    tv_range.append(tv / 60)

ax.plot(d_range, tv_range, color="#7B1FA2", lw=2.5)
ax.fill_between(d_range, tv_range, alpha=0.1, color="#7B1FA2")

# Marcar el caso base
ax.axvline(2.0, color="#E53935", lw=1.2, ls="--", label=f"Caso base: Ø=2 cm → {tv_base/60:.0f} min")
ax.scatter([2.0], [tv_base / 60], color="#E53935", s=60, zorder=5)

ax.set_xlabel("Diámetro del orificio [cm]")
ax.set_ylabel("Tiempo de vaciado [min]")
ax.set_title("Tiempo de vaciado vs Diámetro del orificio")
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("output/grafica_tiempo_diametro.png", dpi=150, bbox_inches="tight")
plt.show()
plt.close()
print("  [OK] Guardada: output/grafica_tiempo_diametro.png")


# ─────────────────────────────────────────
# TABLA RESUMEN DE RESULTADOS
# ─────────────────────────────────────────
print("\n" + "=" * 55)
print("  TABLA RESUMEN — Escenario de diámetros")
print("=" * 55)
print(f"  {'Diám. [cm]':>12} | {'t_vaciado [min]':>16} | {'Vel. ini. [m/s]':>16}")
print("  " + "-" * 50)
for diam_cm in diametros_cm:
    r = diam_cm / 2 / 100
    _, _, _, tv = simular_vaciado(H0_base, r)
    v_ini = 0.61 * np.sqrt(2 * 9.81 * H0_base)
    print(f"  {diam_cm:>12.1f} | {tv/60:>16.1f} | {v_ini:>16.3f}")

print("\n  [OK] Todos los análisis completados.")
print("  Gráficas guardadas en: output/")
