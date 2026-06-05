#!/usr/bin/env python3
"""
make_doc_figures.py
===================
Genera figuras para la sección de Metodología de la tesis.

Figura: fig_dominio.png
  Panel izquierdo : vista 2D cenital del dominio completo.
  Panel derecho   : vista 3D de la zona de la bahía.
"""

import glob
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.colors as mcolors
from mpl_toolkits.mplot3d import Axes3D          # noqa: F401
from netCDF4 import Dataset

# ─── rutas ────────────────────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).resolve().parent
FIGS_DIR   = SCRIPT_DIR / "figs"
FIGS_DIR.mkdir(exist_ok=True)

RUN_DIR = Path(
    "/Volumes/ESTEBAN_MIT/MITgcm/verification/BayIW_Rectan_2layer/run_expand"
)

# Geometría fija de la bahía [km]
X_BAY_W = -25.3;  X_BAY_E = 30.3
Y_BOCA  =   5.4;  Y_HEAD  = 121.4
# Límites del recorte 3D [km]
X3_MIN, X3_MAX = -175, 175
Y3_MIN          = -180


# ══════════════════════════════════════════════════════════════════════
# 1.  Ensamblar batimetría desde tiles MNC
# ══════════════════════════════════════════════════════════════════════
def load_bathymetry(run_dir):
    tiles = []
    for d in sorted(glob.glob(str(run_dir / "mnc_000*"))):
        for f in sorted(glob.glob(str(Path(d) / "grid.t*.nc"))):
            with Dataset(f) as ds:
                X = ds.variables["X"][:].data.copy()
                Y = ds.variables["Y"][:].data.copy()
                D = ds.variables["Depth"][:].data.copy()
            tiles.append({"X": X, "Y": Y, "D": D})

    X_all = np.unique(np.concatenate([t["X"] for t in tiles]))
    Y_all = np.unique(np.concatenate([t["Y"] for t in tiles]))
    Depth = np.zeros((len(Y_all), len(X_all)))
    for t in tiles:
        j0 = int(np.searchsorted(Y_all, t["Y"][0]))
        i0 = int(np.searchsorted(X_all, t["X"][0]))
        ny, nx = t["D"].shape
        Depth[j0:j0 + ny, i0:i0 + nx] = t["D"]

    return X_all / 1e3, Y_all / 1e3, Depth   # [km, km, m]


# ══════════════════════════════════════════════════════════════════════
# 2.  Panel izquierdo: mapa 2D del dominio completo
# ══════════════════════════════════════════════════════════════════════
def _panel_2d(ax, X_km, Y_km, Depth):
    Z2d = np.where(Depth > 0, -Depth, 0.0)
    norm = mcolors.Normalize(vmin=-600, vmax=0)
    cmap = plt.cm.viridis

    pcm = ax.pcolormesh(X_km, Y_km, Z2d,
                        cmap=cmap, norm=norm,
                        shading="auto", rasterized=True)

    # Rectángulo del zoom 3D
    rect = mpatches.Rectangle(
        (X3_MIN, Y3_MIN),
        X3_MAX - X3_MIN, Y_km[-1] - Y3_MIN,
        linewidth=1.8, edgecolor="white", facecolor="none",
        linestyle="--", zorder=5,
    )
    ax.add_patch(rect)
    #ax.text(X3_MAX + 30, (Y3_MIN + Y_km[-1]) / 2,
    #        "(b) →", fontsize=8, color="white",
    #        va="center", rotation=90)

    # Línea de la boca
    ax.plot([X_BAY_W, X_BAY_E], [Y_BOCA, Y_BOCA],
            color="#FFD700", lw=2.0, zorder=6)

    # Etiquetas
    ax.text(0, (Y_BOCA + Y_HEAD-170) / 2, "Bahía",
            ha="center", va="center", fontsize=8, fontweight="bold",
            color="white",
            bbox=dict(facecolor="#333", alpha=0.65,
                      edgecolor="none", boxstyle="round,pad=0.2"))
    ax.text(0, -800, "Océano abierto",
            ha="center", va="center", fontsize=9, color="white",
            bbox=dict(facecolor="#333", alpha=0.55,
                      edgecolor="none", boxstyle="round,pad=0.2"))

    # Flecha Norte
    #xN = X_km[-1] - 100;  yN_tip = Y_km[-1] - 50;  yN_tail = yN_tip - 130
    #ax.annotate("", xy=(xN, yN_tip), xytext=(xN, yN_tail),
    #            arrowprops=dict(arrowstyle="-|>", color="white", lw=1.8))
    #ax.text(xN, yN_tip + 20, "N", ha="center", va="bottom",
    #        fontsize=10, fontweight="bold", color="white")

    ax.set_xlabel("X (km)", fontsize=9)
    ax.set_ylabel("Y (km)", fontsize=9)
    ax.set_title("(a) Dominio completo", fontsize=10, fontweight="bold")
    ax.tick_params(labelsize=8)
    ax.set_aspect("equal")
    ax.set_xlim(X_km[0], X_km[-1])
    ax.set_ylim(Y_km[0], Y_km[-1])

    return pcm


# ══════════════════════════════════════════════════════════════════════
# 3.  Panel derecho: vista 3D de la zona de la bahía
# ══════════════════════════════════════════════════════════════════════
def _panel_3d(ax, X_km, Y_km, Depth):
    xi0 = int(np.searchsorted(X_km, X3_MIN))
    xi1 = int(np.searchsorted(X_km, X3_MAX))
    yi0 = int(np.searchsorted(Y_km, Y3_MIN))
    yi1 = len(Y_km)

    Xc = X_km[xi0:xi1];  Yc = Y_km[yi0:yi1]
    Dc = Depth[yi0:yi1, xi0:xi1]
    ZZ = np.where(Dc > 0, -Dc, 0.0).astype(float)
    XX, YY = np.meshgrid(Xc, Yc)

    surf = ax.plot_surface(XX, YY, ZZ,
                           cmap="viridis",
                           rstride=1, cstride=1,
                           linewidth=0, antialiased=False,
                           shade=True, alpha=1.0)

    # Línea de la boca
    #boca_xs = np.linspace(X_BAY_W, X_BAY_E, 30)
    #ax.plot(boca_xs, np.full_like(boca_xs, Y_BOCA), np.zeros_like(boca_xs),
    #        color="#FFD700", lw=2.5, zorder=10)
    #ax.plot(boca_xs, np.full_like(boca_xs, Y_BOCA), np.full_like(boca_xs, -163),
    #        color="#FFD700", lw=1.2, ls="--", alpha=0.8)
    #for xb in [X_BAY_W, X_BAY_E]:
    #    ax.plot([xb]*2, [Y_BOCA]*2, [0, -163],
    #            color="#FFD700", lw=1.2, ls="--", alpha=0.8)

    # Etiquetas 2D
    lbl_kw = dict(transform=ax.transAxes, fontsize=9,
                  bbox=dict(facecolor="#333", alpha=0.68,
                            edgecolor="white", linewidth=0.5,
                            boxstyle="round,pad=0.3"))
    ax.text2D(0.60, 0.76, "Bahía\nrectangular",
              fontweight="bold", color="white", ha="center", va="bottom",
              **lbl_kw)
    ax.text2D(0.40, 0.40, "Océano\nabierto",
              color="white", ha="center", va="center", **lbl_kw)
    ax.text2D(0.51, 0.55, "Sección\nde la boca",
              color="#FFD700", ha="center", va="top",
              bbox=dict(facecolor="#222", alpha=0.58,
                        edgecolor="#FFD700", linewidth=0.5,
                        boxstyle="round,pad=0.3"),
              transform=ax.transAxes, fontsize=8)

    # Puntos cardinales
    cmp_kw = dict(transform=ax.transAxes, fontsize=8, fontweight="bold",
                  color="#111",
                  bbox=dict(facecolor="white", alpha=0.78,
                            edgecolor="gray", linewidth=0.5,
                            boxstyle="round,pad=0.2"))
    ax.text2D(0.56, 0.99, "N ↑", ha="center", va="top",    **cmp_kw)
    ax.text2D(0.26, 0.10, "S ↓", ha="center", va="bottom", **cmp_kw)
    ax.text2D(0.96, 0.68, "E →", ha="right",  va="center", **cmp_kw)
    ax.text2D(0.04, 0.68, "← O", ha="left",   va="center", **cmp_kw)

    # Paneles y grilla
    for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
        pane.fill = False
        pane.set_edgecolor("lightgray")
    ax.grid(False)

    ax.set_xlabel("X (km)", fontsize=9, labelpad=6)
    ax.set_ylabel("Y (km)", fontsize=9, labelpad=6)
    ax.set_zlabel("")
    ax.set_zticks([])
    ax.tick_params(axis="x", labelsize=8)
    ax.tick_params(axis="y", labelsize=8)

    ax.view_init(elev=28, azim=-55)
    ax.set_box_aspect([1.1, 1.0, 0.30])
    ax.set_title("(b) Zoom zona de la bahía", fontsize=10,
                 fontweight="bold", pad=10)

    return surf


# ══════════════════════════════════════════════════════════════════════
# 4.  Figura combinada
# ══════════════════════════════════════════════════════════════════════
def fig_dominio(X_km, Y_km, Depth):
    fig = plt.figure(figsize=(9, 14))
    fig.patch.set_facecolor("white")

    ax2d = fig.add_subplot(2, 1, 1)
    ax3d = fig.add_subplot(2, 1, 2, projection="3d")

    _panel_2d(ax2d, X_km, Y_km, Depth)
    surf = _panel_3d(ax3d, X_km, Y_km, Depth)

    # Colorbar compartida (derecha, vertical)
    cbar_ax = fig.add_axes([0.92, 0.08, 0.025, 0.38])
    cbar = fig.colorbar(surf, cax=cbar_ax, orientation="vertical")
    cbar.set_label("Profundidad (m)", fontsize=9)
    cbar.set_ticks([0, -100, -200, -300, -400, -500])
    cbar.set_ticklabels(["0", "100", "200", "300", "400", "500"])
    cbar.ax.tick_params(labelsize=8)

    fig.suptitle(
        "Dominio de simulación — batimetría y\ngeometría de la bahía rectangular",
        fontsize=12, fontweight="bold", y=1.01,
    )

    fig.subplots_adjust(hspace=0.15, right=0.88)

    out = FIGS_DIR / "fig_dominio.png"
    fig.savefig(out, dpi=200, bbox_inches="tight",
                facecolor="white", edgecolor="none")
    plt.close(fig)
    print(f"[OK] {out}")


# ══════════════════════════════════════════════════════════════════════
# 5.  Figura de estaciones (2D, dominio completo + zoom)
# ══════════════════════════════════════════════════════════════════════
def fig_estaciones(X_km, Y_km, Depth):
    ny, nx = Depth.shape

    # ---- definición de estaciones (sin Gamma ni Seiche2) ----
    i_centro = nx // 2   # 280
    j_centro = 315
    radio    = 50

    stations = [
        (i_centro,         j_centro + 30, "Seiche1", "#9d02d7"),
        (i_centro - radio, j_centro,      "A",       "#ea5f94"),
        (i_centro + radio, j_centro,      "B",       "#0000ff"),
        (i_centro,         j_centro - radio, "C",    "#fa8775"),
        (i_centro,         j_centro,      "Omega",   "cyan"),
    ]

    Z2d     = np.where(Depth > 0, -Depth, 0.0)
    vmin    = Z2d[Depth > 0].min()
    vmax    = 0.0
    XX, YY  = np.meshgrid(X_km, Y_km)
    Z_masked = np.ma.masked_where(Depth == 0, Z2d)

    # zoom: X_sym=120 cols, Y_cut=180 rows desde el tope
    X_sym = 120;  Y_cut = 180
    x_min = max(0, i_centro - X_sym)
    x_max = min(nx, i_centro + X_sym)
    y_min = max(0, ny - Y_cut)
    y_max = ny

    cmap   = plt.cm.Blues_r
    levels = 20

    fig, ax = plt.subplots(figsize=(6, 5))
    fig.patch.set_facecolor("white")

    import matplotlib.patheffects as pe

    def _marker(ax, x, y, color, size):
        ax.plot(x, y, "o", color=color, markersize=size,
                markeredgecolor="black", markeredgewidth=0.7)

    def _label(ax, x, y, txt):
        ax.text(x + 2, y, txt, fontsize=8, fontweight="bold", color="white",
                path_effects=[pe.withStroke(linewidth=2, foreground="black")])

    # --- panel zoom ---
    Xz = XX[y_min:y_max, x_min:x_max]
    Yz = YY[y_min:y_max, x_min:x_max]
    Zz = Z_masked[y_min:y_max, x_min:x_max]
    pc2 = ax.contourf(Xz, Yz, Zz, levels=levels, cmap=cmap, vmin=vmin, vmax=vmax)
    ax.set_facecolor("tan")
    ax.set_aspect("equal")
    ax.set_xlabel("X (km)", fontsize=9)
    ax.set_ylabel("Y (km)", fontsize=9)
    ax.set_title("Ubicación de las estaciones de análisis", fontsize=10, fontweight="bold")
    ax.tick_params(labelsize=8)
    for (i_st, j_st, label, color) in stations:
        if x_min <= i_st < x_max and y_min <= j_st < y_max:
            xp, yp = X_km[i_st], Y_km[j_st]
            _marker(ax, xp, yp, color, 9)
            dist = np.sqrt(xp**2 + yp**2)
            if label.startswith("Seiche"):
                txt = label
            else:
                txt = f"{label}\n({dist:.0f} km)"
            _label(ax, xp, yp, txt)

    fig.colorbar(pc2, ax=ax, label="Profundidad (m)", shrink=0.8)
    fig.tight_layout()

    out = FIGS_DIR / "fig_estaciones.png"
    fig.savefig(out, dpi=200, bbox_inches="tight",
                facecolor="white", edgecolor="none")
    plt.close(fig)
    print(f"[OK] {out}")


# ══════════════════════════════════════════════════════════════════════
# main
# ══════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("Cargando batimetría ...")
    X_km, Y_km, Depth = load_bathymetry(RUN_DIR)
    print(f"  Dominio: {len(X_km)}x{len(Y_km)} pts, "
          f"X=[{X_km[0]:.0f},{X_km[-1]:.0f}] km, "
          f"Y=[{Y_km[0]:.0f},{Y_km[-1]:.0f}] km")
    fig_dominio(X_km, Y_km, Depth)
    fig_estaciones(X_km, Y_km, Depth)
    print("Listo.")
