"""
modelo.py
Modelado y Simulación del Vaciado de un Tanque
Ley de Torricelli — Resolución numérica con scipy

Integrante 1: modelo matemático + gráficas
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

# ─────────────────────────────────────────
# PARÁMETROS DEL SISTEMA (tinaco doméstico)
# ─────────────────────────────────────────
R_TANQUE  = 0.30       # Radio del tanque [m]  → diámetro ~60 cm
A_TANQUE  = np.pi * R_TANQUE**2   # Área transversal del tanque [m²]

r_orificio = 0.01      # Radio del orificio de salida [m] → 2 cm diámetro
A_ORIFICIO = np.pi * r_orificio**2  # Área del orificio [m²]

Cd = 0.61              # Coeficiente de descarga (orificio circular estándar)
g  = 9.81              # Aceleración gravitacional [m/s²]

H0 = 1.20              # Altura inicial del agua [m]  (tinaco lleno)

# Constante k de Torricelli:  dh/dt = -k * sqrt(h)
# k = Cd * (A_ORIFICIO / A_TANQUE) * sqrt(2g)
k = Cd * (A_ORIFICIO / A_TANQUE) * np.sqrt(2 * g)

print("=" * 50)
print("  PARÁMETROS DEL MODELO")
print("=" * 50)
print(f"  Área tanque    A  = {A_TANQUE:.4f} m²")
print(f"  Área orificio  a  = {A_ORIFICIO:.6f} m²")
print(f"  Coef. descarga Cd = {Cd}")
print(f"  Constante k       = {k:.5f} m^(1/2)/s")
print(f"  Altura inicial H0 = {H0} m")
print("=" * 50)


# ─────────────────────────────────────────
# MODELO MATEMÁTICO — Ley de Torricelli
# ─────────────────────────────────────────
# La ecuación diferencial que describe el vaciado:
#
#   A_T · dh/dt = -Cd · a · √(2g·h)
#
# Despejando:
#   dh/dt = -k · √(h)      con  k = Cd·(a/A_T)·√(2g)
#
# Solución analítica:
#   h(t) = (√H0 - k/2 · t)²   para  0 ≤ t ≤ t_vacio
#   t_vacio = 2√H0 / k
# ─────────────────────────────────────────

def dh_dt(t, h):
    """EDO del vaciado. Corte en h=0 para evitar raíz de negativo."""
    h_val = max(h[0], 0.0)
    return [-k * np.sqrt(h_val)]


# Tiempo máximo teórico de vaciado (solución analítica)
t_vacio_analitico = 2 * np.sqrt(H0) / k
print(f"\n  Tiempo de vaciado (analítico) = {t_vacio_analitico:.1f} s  "
      f"({t_vacio_analitico/60:.1f} min)")

T_MAX = t_vacio_analitico * 1.05   # Un poco más para ver que se estabiliza
t_span = (0, T_MAX)
t_eval = np.linspace(0, T_MAX, 2000)


# ─────────────────────────────────────────
# RESOLUCIÓN NUMÉRICA  (scipy solve_ivp)
# ─────────────────────────────────────────
sol = solve_ivp(
    fun      = dh_dt,
    t_span   = t_span,
    y0       = [H0],
    t_eval   = t_eval,
    method   = "RK45",       # Runge-Kutta de orden 4/5
    max_step = 1.0,
    rtol     = 1e-6,
    atol     = 1e-8,
)

t_num = sol.t
h_num = np.maximum(sol.y[0], 0.0)   # Recortar valores negativos numéricos


# ─────────────────────────────────────────
# SOLUCIÓN ANALÍTICA (para comparación)
# ─────────────────────────────────────────
def h_analitica(t):
    val = np.sqrt(H0) - (k / 2) * t
    return np.maximum(val, 0.0) ** 2

h_anal = h_analitica(t_num)


# ─────────────────────────────────────────
# GRÁFICA 1 — Altura vs Tiempo
# ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle("Vaciado de Tanque — Ley de Torricelli", fontsize=14, fontweight="bold")

ax1 = axes[0]
ax1.plot(t_num / 60, h_num,  color="#2196F3", lw=2.5, label="Numérica (RK45)")
ax1.plot(t_num / 60, h_anal, color="#FF5722", lw=1.5, ls="--", label="Analítica")
ax1.axhline(0, color="gray", lw=0.8, ls=":")
ax1.set_xlabel("Tiempo [min]")
ax1.set_ylabel("Altura del agua h [m]")
ax1.set_title("Altura vs Tiempo")
ax1.legend()
ax1.grid(True, alpha=0.3)
ax1.set_xlim(0, T_MAX / 60)
ax1.set_ylim(-0.02, H0 * 1.05)

# Marca el tiempo de vaciado
ax1.axvline(t_vacio_analitico / 60, color="green", lw=1.2, ls=":",
            label=f"t_vacío = {t_vacio_analitico/60:.1f} min")
ax1.legend()

# ─────────────────────────────────────────
# GRÁFICA 2 — Velocidad de vaciado dh/dt
# ─────────────────────────────────────────
ax2 = axes[1]
dhdt_num = -k * np.sqrt(np.maximum(h_num, 0))
ax2.plot(t_num / 60, np.abs(dhdt_num) * 100, color="#9C27B0", lw=2.5)
ax2.set_xlabel("Tiempo [min]")
ax2.set_ylabel("|dh/dt| [cm/s]")
ax2.set_title("Tasa de vaciado vs Tiempo")
ax2.grid(True, alpha=0.3)
ax2.set_xlim(0, T_MAX / 60)

plt.tight_layout()
plt.savefig("output/grafica_altura_tiempo.png", dpi=150, bbox_inches="tight")
plt.show()
plt.close()
print("\n  [OK] Guardada: output/grafica_altura_tiempo.png")


# ─────────────────────────────────────────
# EXPORTAR DATOS para otros scripts
# ─────────────────────────────────────────
np.save("output/t_sim.npy", t_num)
np.save("output/h_sim.npy", h_num)
print("  [OK] Datos guardados: output/t_sim.npy, output/h_sim.npy")
print(f"\n  Simulación completa. Tiempo de vaciado: {t_vacio_analitico/60:.2f} min")
