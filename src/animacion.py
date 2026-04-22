"""
animacion.py
Animación tipo GIF del vaciado del tanque
Representación dinámica del nivel del fluido

Integrante 2: animación + análisis de escenarios
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import FancyArrowPatch
import os

os.makedirs("output", exist_ok=True)

# ─────────────────────────────────────────
# CARGAR DATOS DEL MODELO (de modelo.py)
# Si no existen, los calculamos aquí mismo
# ─────────────────────────────────────────
try:
    t_sim = np.load("output/t_sim.npy")
    h_sim = np.load("output/h_sim.npy")
    print("  [OK] Datos cargados desde modelo.py")
except FileNotFoundError:
    print("  [!] Calculando datos internamente (ejecuta modelo.py primero para mayor precisión)")
    from scipy.integrate import solve_ivp

    R_TANQUE   = 0.30
    A_TANQUE   = np.pi * R_TANQUE**2
    r_orificio = 0.01
    A_ORIFICIO = np.pi * r_orificio**2
    Cd = 0.61
    g  = 9.81
    H0 = 1.20
    k  = Cd * (A_ORIFICIO / A_TANQUE) * np.sqrt(2 * g)
    t_vacio = 2 * np.sqrt(H0) / k
    t_eval  = np.linspace(0, t_vacio * 1.05, 2000)

    sol = solve_ivp(
        fun    = lambda t, h: [-k * np.sqrt(max(h[0], 0))],
        t_span = (0, t_vacio * 1.05),
        y0     = [H0],
        t_eval = t_eval,
        method = "RK45",
    )
    t_sim = sol.t
    h_sim = np.maximum(sol.y[0], 0.0)

H0     = h_sim[0]
T_TOTAL = t_sim[-1]

# ─────────────────────────────────────────
# CONFIGURACIÓN DE LA ANIMACIÓN
# ─────────────────────────────────────────
N_FRAMES = 80    # Número de cuadros del GIF
FPS      = 12    # Velocidad de reproducción

# Índices de frames distribuidos en el tiempo
frame_indices = np.linspace(0, len(t_sim) - 1, N_FRAMES, dtype=int)

# Dimensiones visuales del tanque (en coordenadas de la figura)
TANK_X   = 0.25   # Posición x izquierda del tanque
TANK_W   = 0.50   # Ancho del tanque
TANK_BOT = 0.08   # Base del tanque
TANK_H   = 0.78   # Altura total del tanque (vacío)
ORIFICE_W = 0.04  # Ancho del orificio de salida


# ─────────────────────────────────────────
# INICIALIZACIÓN DE LA FIGURA
# ─────────────────────────────────────────
fig = plt.figure(figsize=(7, 6), facecolor="#F8F9FA")
ax  = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_aspect("equal")
ax.axis("off")

# Fondo
ax.add_patch(patches.Rectangle((0, 0), 1, 1, color="#F8F9FA", zorder=0))

# ── Título ──
titulo = ax.text(0.5, 0.96, "Vaciado de Tinaco — Ley de Torricelli",
                 ha="center", va="top", fontsize=11, fontweight="bold", color="#212121")

# ── Cuerpo del tanque (borde) ──
tank_border = patches.FancyBboxPatch(
    (TANK_X, TANK_BOT), TANK_W, TANK_H,
    boxstyle="round,pad=0.005",
    linewidth=2.5, edgecolor="#455A64", facecolor="none", zorder=5
)
ax.add_patch(tank_border)

# ── Agua (se actualiza en cada frame) ──
agua = patches.Rectangle(
    (TANK_X + 0.005, TANK_BOT + 0.005),
    TANK_W - 0.010, TANK_H - 0.010,
    color="#2196F3", alpha=0.75, zorder=3
)
ax.add_patch(agua)

# ── Reflejo del agua (efecto visual) ──
reflejo = patches.Rectangle(
    (TANK_X + 0.04, TANK_BOT + 0.005),
    0.06, 0.0,
    color="white", alpha=0.3, zorder=4
)
ax.add_patch(reflejo)

# ── Orificio de salida (parte inferior derecha) ──
orificio = patches.Rectangle(
    (TANK_X + TANK_W, TANK_BOT + 0.01),
    ORIFICE_W, 0.04,
    color="#455A64", zorder=6
)
ax.add_patch(orificio)

# ── Chorro de salida (flechas) ──
flechas_chorro = []
for i in range(3):
    f = ax.annotate(
        "", xy=(TANK_X + TANK_W + ORIFICE_W + 0.03 + i * 0.04, TANK_BOT + 0.025),
        xytext=(TANK_X + TANK_W + ORIFICE_W + i * 0.04, TANK_BOT + 0.03),
        arrowprops=dict(arrowstyle="-|>", color="#1565C0", lw=1.5),
        zorder=7
    )
    flechas_chorro.append(f)

# ── Escala de altura (regla lateral) ──
for tick_h in np.linspace(0, 1, 6):
    y_pos = TANK_BOT + tick_h * TANK_H
    ax.plot([TANK_X - 0.03, TANK_X - 0.01], [y_pos, y_pos],
            color="#607D8B", lw=0.8, zorder=6)
    ax.text(TANK_X - 0.04, y_pos, f"{tick_h * H0:.2f}m",
            ha="right", va="center", fontsize=7, color="#607D8B")

ax.text(TANK_X - 0.09, TANK_BOT + TANK_H / 2, "Altura [m]",
        ha="center", va="center", fontsize=8, color="#607D8B",
        rotation=90)

# ── Línea de nivel inicial (referencia) ──
ax.plot([TANK_X, TANK_X + TANK_W],
        [TANK_BOT + TANK_H - 0.005, TANK_BOT + TANK_H - 0.005],
        color="#FF7043", lw=0.8, ls="--", alpha=0.5, zorder=7)
ax.text(TANK_X + TANK_W + 0.02, TANK_BOT + TANK_H - 0.005,
        "Nivel\ninicial", fontsize=7, color="#FF7043", va="center")

# ── Textos de estado (se actualizan) ──
txt_tiempo = ax.text(0.5, 0.04, "", ha="center", va="bottom",
                     fontsize=9, color="#37474F",
                     bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#B0BEC5", alpha=0.8))

txt_altura = ax.text(TANK_X + TANK_W + 0.06, 0.55, "", ha="left", va="center",
                     fontsize=9, color="#1565C0", fontweight="bold")

txt_pct = ax.text(TANK_X + TANK_W / 2, 0.55, "", ha="center", va="center",
                  fontsize=13, color="white", fontweight="bold", zorder=10)

# ── Mini gráfica de progreso (barra inferior) ──
barra_bg = patches.Rectangle((0.10, 0.005), 0.80, 0.025,
                               color="#ECEFF1", ec="#B0BEC5", lw=0.8, zorder=8)
ax.add_patch(barra_bg)
barra_prog = patches.Rectangle((0.10, 0.005), 0.0, 0.025,
                                 color="#2196F3", alpha=0.7, zorder=9)
ax.add_patch(barra_prog)
ax.text(0.10, -0.01, "0 min", ha="center", fontsize=7, color="#90A4AE")
ax.text(0.90, -0.01, f"{T_TOTAL/60:.1f} min", ha="center", fontsize=7, color="#90A4AE")


# ─────────────────────────────────────────
# FUNCIÓN DE ACTUALIZACIÓN POR FRAME
# ─────────────────────────────────────────
def update(frame_num):
    idx    = frame_indices[frame_num]
    t_curr = t_sim[idx]
    h_curr = max(h_sim[idx], 0.0)
    pct    = h_curr / H0          # Fracción de llenado 0–1

    # Altura visual del agua en coordenadas de figura
    h_visual = pct * (TANK_H - 0.010)
    agua.set_height(max(h_visual, 0.0))

    # Reflejo del agua (sólo visible si hay agua suficiente)
    if pct > 0.05:
        reflejo.set_height(max(h_visual - 0.02, 0.0))
        reflejo.set_y(TANK_BOT + 0.005 + max(h_visual - 0.04, 0.0))
    else:
        reflejo.set_height(0)

    # Color del agua según nivel (azul → turquesa → gris)
    if pct > 0.5:
        color = "#2196F3"
    elif pct > 0.2:
        color = "#4FC3F7"
    else:
        color = "#B3E5FC"
    agua.set_color(color)

    # Chorro: intensidad según velocidad de salida ∝ √h
    vel_rel = np.sqrt(max(pct, 0))
    for i, flecha in enumerate(flechas_chorro):
        alpha_val = vel_rel * (1 - i * 0.25)
        flecha.set_alpha(max(alpha_val, 0))

    # Textos
    txt_tiempo.set_text(
        f"t = {t_curr/60:.2f} min  |  Vaciado: {(1-pct)*100:.1f}%"
    )
    txt_altura.set_text(f"h = {h_curr:.3f} m")

    # Porcentaje dentro del agua (solo si hay espacio)
    if pct > 0.15:
        txt_pct.set_text(f"{pct*100:.0f}%")
        txt_pct.set_y(TANK_BOT + h_visual / 2)
        txt_pct.set_alpha(min(pct * 3, 1))
    else:
        txt_pct.set_text("")

    # Barra de progreso (tiempo)
    progreso = (t_curr / T_TOTAL) * 0.80
    barra_prog.set_width(progreso)

    return [agua, reflejo, txt_tiempo, txt_altura, txt_pct, barra_prog]


# ─────────────────────────────────────────
# RENDERIZAR Y GUARDAR GIF
# ─────────────────────────────────────────
print(f"  Generando GIF ({N_FRAMES} frames a {FPS} fps)...")

anim = FuncAnimation(
    fig,
    update,
    frames=N_FRAMES,
    interval=1000 / FPS,
    blit=False,
)

writer = PillowWriter(fps=FPS)
anim.save("output/animacion_tanque.gif", writer=writer, dpi=110)
plt.close()

print("  [OK] Guardado: output/animacion_tanque.gif")
print(f"  Duración aprox.: {N_FRAMES / FPS:.1f} segundos")
