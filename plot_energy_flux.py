#!/usr/bin/env python
"""
plot_energy_flux.py
===================
Visualiza la evolución temporal del flujo de energía baroclínico integrado
a través de la boca de la bahía para los 3 escenarios IWBay (0–120 h).

Figuras generadas (en figs/):
  flux_total_comparativo.png   — F_total [kW] bay vs nobay, 3 escenarios
  flux_diff_comparativo.png    — F_bay − F_nobay [kW], 3 escenarios apilados
  flux_hovmoller.png           — Hovmöller Fy(x, t) por escenario (bay)

Uso:
  /opt/anaconda3/bin/python plot_energy_flux.py
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.lines import Line2D

# ─── paths ────────────────────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from energy_flux_IWBay import integrar_flujo_bahia, DX

FIGS_DIR = SCRIPT_DIR / "figs"
FIGS_DIR.mkdir(exist_ok=True)

# ─── paleta consistente con el resto del proyecto ─────────────────────
COLORS = {
    "2layer"   : "#1f77b4",   # azul
    "realistic": "#2ca02c",   # verde
    "linear"   : "#ff7f0e",   # naranja
}
LABELS = {
    "2layer"   : "Dos capas",
    "realistic": "Realista",
    "linear"   : "Lineal",
}
SCENARIOS = ["2layer", "realistic", "linear"]

# ─── utilidad: concatenar etapas 1+2 ──────────────────────────────────
def concat_etapas(scenario, run):
    """Retorna t [h] y F_total [W] concatenando etapa 1 y 2."""
    r1 = integrar_flujo_bahia(scenario, run, 1)
    r2 = integrar_flujo_bahia(scenario, run, 2)
    t = np.concatenate([r1["t_horas"],  r2["t_horas"]])
    F = np.concatenate([r1["F_total"],  r2["F_total"]])
    # Concatenar también Fy_sec para el Hovmöller
    Fy = np.concatenate([r1["Fy_sec"], r2["Fy_sec"]], axis=0)
    idx = np.argsort(t)
    return t[idx], F[idx], Fy[idx]


def set_style():
    plt.rcParams.update({
        "figure.dpi"       : 110,
        "savefig.dpi"      : 300,
        "font.size"        : 10,
        "axes.titlesize"   : 11,
        "axes.labelsize"   : 10,
        "legend.fontsize"  : 9,
        "xtick.labelsize"  : 9,
        "ytick.labelsize"  : 9,
        "grid.linestyle"   : ":",
        "grid.alpha"       : 0.5,
    })


# ══════════════════════════════════════════════════════════════════════
# Figura 1 — F_total bay y nobay, un panel por escenario
# ══════════════════════════════════════════════════════════════════════
def fig_bay_vs_nobay():
    fig, axes = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
    fig.subplots_adjust(hspace=0.08, left=0.10, right=0.97, top=0.93, bottom=0.08)

    for ax, sc in zip(axes, SCENARIOS):
        t_bay,   F_bay,   _ = concat_etapas(sc, "bay")
        t_nob,   F_nob,   _ = concat_etapas(sc, "nobay")

        col = COLORS[sc]
        ax.plot(t_bay, F_bay   / 1e3, color=col,    lw=1.5,  label="Con bahía")
        ax.plot(t_nob, F_nob   / 1e3, color=col,    lw=1.0,
                ls="--", alpha=0.6,                            label="Sin bahía")

        ax.axhline(0,  color="k",    lw=0.6, zorder=0)
        ax.axvline(60, color="gray", lw=0.8, ls=":", zorder=0)  # cambio de etapa

        ax.set_ylabel("F$_{\\mathrm{boca}}$ [kW]", fontsize=9)
        ax.text(0.01, 0.92, LABELS[sc], transform=ax.transAxes,
                fontsize=10, fontweight="bold", va="top",
                color=col)

        # anotar el cambio de etapa en el primer panel
        if ax is axes[0]:
            ax.text(60.5, ax.get_ylim()[1] * 0.9, "Etapa libre →",
                    fontsize=8, color="gray", va="top")

        ax.grid(True)

    # leyenda en el panel superior
    handles = [
        Line2D([0], [0], color="k", lw=1.5,               label="Con bahía"),
        Line2D([0], [0], color="k", lw=1.0, ls="--", alpha=0.6, label="Sin bahía"),
    ]
    axes[0].legend(handles=handles, loc="upper right", framealpha=0.8)

    axes[-1].set_xlabel("Tiempo [h]")
    axes[-1].set_xlim(0, 120)

    fig.suptitle(
        "Flujo de energía baroclínico integrado en la boca de la bahía\n"
        r"$F_{\rm boca}(t) = \int_{\rm boca} p'_{\rm bc}\,u'_{\rm bc}\,\mathrm{d}z\,\mathrm{d}x$",
        fontsize=11,
    )

    out = FIGS_DIR / "flux_total_comparativo.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] {out.name}")


# ══════════════════════════════════════════════════════════════════════
# Figura 2 — Diferencia bay − nobay, los 3 escenarios en un mismo panel
# ══════════════════════════════════════════════════════════════════════
def fig_diferencia():
    fig, ax = plt.subplots(figsize=(9, 4))
    fig.subplots_adjust(left=0.10, right=0.97, top=0.88, bottom=0.13)

    for sc in SCENARIOS:
        t_bay, F_bay, _ = concat_etapas(sc, "bay")
        _,     F_nob, _ = concat_etapas(sc, "nobay")

        dF = F_bay - F_nob
        ax.plot(t_bay, dF / 1e3, color=COLORS[sc], lw=1.8, label=LABELS[sc])

    ax.axhline(0,  color="k",    lw=0.6, zorder=0)
    ax.axvline(60, color="gray", lw=0.8, ls=":", zorder=0)
    ax.text(60.5, ax.get_ylim()[1] if ax.get_ylim()[1] > 0 else 1,
            "Etapa libre →", fontsize=8, color="gray", va="bottom")

    ax.set_xlabel("Tiempo [h]")
    ax.set_ylabel(r"$\Delta F_{\rm boca}$ = $F_{\rm bay} - F_{\rm nobay}$  [kW]")
    ax.set_xlim(0, 120)
    ax.grid(True)
    ax.legend(loc="upper right", framealpha=0.8)
    ax.set_title(
        "Efecto de la bahía sobre el flujo de energía baroclínico\n"
        r"($\Delta F > 0$: la bahía incrementa la entrada de energía)",
        fontsize=10,
    )

    out = FIGS_DIR / "flux_diff_comparativo.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] {out.name}")


# ══════════════════════════════════════════════════════════════════════
# Figura 3 — Hovmöller ΔFy(x, t) = bay − nobay, 3 escenarios
# ══════════════════════════════════════════════════════════════════════
def fig_hovmoller():
    fig = plt.figure(figsize=(11, 8))
    gs  = gridspec.GridSpec(3, 2, figure=fig,
                            width_ratios=[20, 1],
                            hspace=0.12, wspace=0.05,
                            left=0.09, right=0.96, top=0.93, bottom=0.08)

    # x-axis: posición de los 12 puntos en la boca [km desde el borde oeste]
    x_km = np.arange(12) * DX / 1e3   # 0, 5, 10, … 55 km

    # Calcular diferencias y límite de color por escenario
    data_cache = {}
    for sc in SCENARIOS:
        t,  _, Fy_bay = concat_etapas(sc, "bay")
        _,  _, Fy_nob = concat_etapas(sc, "nobay")
        data_cache[sc] = (t, Fy_bay - Fy_nob)   # diferencia

    # vlim simétrico calculado por escenario para no aplastar lineal con realista
    for row, sc in enumerate(SCENARIOS):
        ax  = fig.add_subplot(gs[row, 0])
        cax = fig.add_subplot(gs[row, 1])

        t, dFy = data_cache[sc]
        # Escalar automáticamente: W/m si |max| < 1, kW/m si no
        amax = np.nanmax(np.abs(dFy))
        if amax < 1.0:
            dFy_plot = dFy
            cbar_label = "W/m"
        else:
            dFy_plot = dFy / 1e3
            cbar_label = "kW/m"

        vlim = np.nanpercentile(np.abs(dFy_plot), 98)
        vlim = max(vlim, 1e-6)   # evitar vlim=0

        im = ax.pcolormesh(x_km, t, dFy_plot,
                           cmap="RdBu_r", vmin=-vlim, vmax=vlim,
                           shading="auto")
        cb = fig.colorbar(im, cax=cax)
        cb.set_label(cbar_label, fontsize=8)
        cb.ax.tick_params(labelsize=8)

        ax.axhline(60, color="k", lw=0.8, ls="--")   # división etapas
        ax.set_ylabel("Tiempo [h]", fontsize=9)
        ax.set_ylim(0, 120)
        ax.text(0.01, 0.96, LABELS[sc], transform=ax.transAxes,
                fontsize=10, fontweight="bold", va="top",
                color="k",
                bbox=dict(facecolor="white", alpha=0.7, edgecolor="none", pad=1))
        ax.grid(False)

        if row < 2:
            ax.set_xticklabels([])
        else:
            ax.set_xlabel("Posición en la boca de la bahía [km]", fontsize=9)

    fig.suptitle(
        r"Hovmöller: $\Delta F_y = F_y^{\rm bay} - F_y^{\rm nobay}$  "
        r"(efecto de la bahía en cada punto de la boca)",
        fontsize=11,
    )

    out = FIGS_DIR / "flux_hovmoller.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] {out.name}")


# ══════════════════════════════════════════════════════════════════════
# main
# ══════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    set_style()
    print("Generando figuras de flujo de energía ...\n")
    fig_bay_vs_nobay()
    fig_diferencia()
    fig_hovmoller()
    print("\nListo. Figuras guardadas en:", FIGS_DIR)
