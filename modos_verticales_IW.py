# %% [markdown]
# # Modos verticales de ondas internas
# 
# Incluye dos enfoques:
# 
# 1) **Escenario 2layer**: modo baroclínico único (modelo 2 capas, Cushman‑Roisin 2005).
# 2) **Escenarios continuous (linear, realistic)**: modos verticales resolviendo Sturm‑Liouville
#    con `N^2(z)` derivado de `rho.nc` en un **punto fijo** y **tiempo 0**.
# 

# %% [markdown]
# ## 1) Modo 2-layer (Cushman‑Roisin 2005)
# 
# Formulación:
# - `g' = g * (rho2 - rho1) / rho0`
# - `c = sqrt( g' * H1 * H2 / (H1 + H2) )`
# 
# Modo vertical (baroclínico único):
# - `phi = +1` en la capa superior
# - `phi = -H1/H2` en la capa inferior (promedio vertical cero)
# 

# %%
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import MITgcmutils as MIT
from netCDF4 import Dataset

from MIT_DatProcesW import _pick_vertical_1d

# -------------------- USER PARAMETERS --------------------
# Grid para obtener profundidad total H
grid_file = Path('../BayIW_Rectan/run_expand_nobay/mnc_0007/grid.t010.nc')

g = 9.81
rho0_linear = 999.8  # rhoNil del archivo data

# --- 2layer ---
H1 = 117.52499
rho1 = 997.527
rho2 = 998.377

# --- continuous (rho.nc) ---
continuous_scenarios = ['linear', 'realistic']
nmodes = 3
N2_floor = 1.0e-8
rho_base_dir = Path('./rho_nc/deep_region')
rho_side = 'bay'  # 'bay' o 'nobay'
deep_point_xy = (30, 30)  # (x,y) dentro de deep_region
time_index = 0  # tiempo 0

# Guardado
save_dir = Path('./modes_npz')
# ---------------------------------------------------------


# %%
def load_depth_from_grid(grid_path: Path):
    gr = MIT.mnc_files(str(grid_path))
    zc = _pick_vertical_1d(gr)  # usualmente negativo (m)
    depth = -np.array(zc, dtype=float)  # profundidad positiva hacia abajo
    return depth

def load_rho_profile(rho_path: Path, deep_point_xy, time_index=0):
    ds = Dataset(rho_path)
    Z = np.array(ds.variables['Z'][:], dtype=float)
    rho = ds.variables['rho']  # (t,z,y,x)

    x, y = deep_point_xy
    j, i = y, x
    prof = rho[time_index, :, j, i]

    ds.close()
    depth = -Z
    return depth, np.array(prof, dtype=float)

def N2_from_rho(depth, rho_profile, g=9.81, rho0=999.8, N2_floor=1.0e-8):
    drhodz = np.gradient(rho_profile, depth)
    # N^2 = (g/rho0) * d rho / dz_depth
    N2 = (g / rho0) * drhodz
    N2 = np.where(np.isfinite(N2), N2, np.nan)
    N2 = np.maximum(N2, N2_floor)
    return N2

def vertical_modes(depth, N2, nmodes=3):
    # Resuelve -d/dz( (1/N2) dW/dz ) = (1/c^2) W, con W=0 en z=0,H
    z = np.asarray(depth, dtype=float)
    n = z.size
    if n < 3:
        raise ValueError('Se requieren al menos 3 niveles verticales.')

    p = 1.0 / np.asarray(N2, dtype=float)

    n_int = n - 2
    A = np.zeros((n_int, n_int), dtype=float)
    M = np.zeros((n_int, n_int), dtype=float)

    for i in range(1, n - 1):
        dzm = z[i] - z[i - 1]
        dzp = z[i + 1] - z[i]
        dzc = 0.5 * (dzm + dzp)

        pm = 0.5 * (p[i - 1] + p[i])
        pp = 0.5 * (p[i] + p[i + 1])

        ii = i - 1
        A[ii, ii] += (pm / dzm + pp / dzp)
        if ii - 1 >= 0:
            A[ii, ii - 1] += -pm / dzm
        if ii + 1 < n_int:
            A[ii, ii + 1] += -pp / dzp
        M[ii, ii] = dzc

    from scipy.linalg import eigh
    evals, evecs = eigh(A, M)  # A v = lambda M v
    mask = evals > 0
    evals = evals[mask]
    evecs = evecs[:, mask]
    idx = np.argsort(evals)
    evals = evals[idx]
    evecs = evecs[:, idx]

    nm = min(nmodes, evecs.shape[1])
    c = 1.0 / np.sqrt(evals[:nm])

    modes = np.zeros((n, nm), dtype=float)
    for k in range(nm):
        w = evecs[:, k]
        w = w / np.max(np.abs(w))
        modes[1:-1, k] = w
    return c, modes


# %%
# ---- Profundidad total ----
depth = load_depth_from_grid(grid_file)
H = float(np.nanmax(depth))

# ---- 2layer ----
H2 = H - H1
if H2 <= 0:
    raise ValueError(f'H2 <= 0. Revisa H={H:.3f} y H1={H1:.3f}')

rho0 = 0.5 * (rho1 + rho2)
gprime = g * (rho2 - rho1) / rho0
c_2layer = np.sqrt(gprime * H1 * H2 / (H1 + H2))

phi_2layer = np.ones_like(depth, dtype=float)
phi_2layer[depth > H1] = -H1 / H2

print(f'[2layer] H total = {H:.3f} m')
print(f'[2layer] H1 = {H1:.3f} m, H2 = {H2:.3f} m')
print(f'[2layer] rho1 = {rho1:.3f}, rho2 = {rho2:.3f}, rho0 = {rho0:.3f}')
print(f"[2layer] g' = {gprime:.6f} m/s^2")
print(f'[2layer] c = {c_2layer:.4f} m/s')

# ---- Plot 2layer ----
fig2, ax2 = plt.subplots(1, 1, figsize=(4, 6))
ax2.plot(phi_2layer, depth, label=f'2layer (c={c_2layer:.3f} m/s)')
ax2.axhline(H1, color='k', linestyle='--', linewidth=1, label='interfase')
ax2.set_xlabel('Phi (modo 2-layer, normalizado)')
ax2.set_ylabel('Profundidad [m]')
ax2.set_ylim(depth.max(), depth.min())
ax2.grid(True, alpha=0.3)
ax2.legend()
fig2.tight_layout()

# ---- Guardar npz 2layer ----
save_dir.mkdir(exist_ok=True)
out_npz_2 = save_dir / '2layer_mode_2layer_CR2005.npz'
np.savez(
    out_npz_2,
    scenario='2layer',
    depth=depth,
    H=H, H1=H1, H2=H2,
    rho1=rho1, rho2=rho2, rho0=rho0,
    g=g, gprime=gprime,
    c=c_2layer,
    phi=phi_2layer,
    note='Modo baroclinico 2-layer; phi=+1 en capa superior, -H1/H2 en inferior (promedio vertical cero).',
)
print(f'[OK] Guardado {out_npz_2}')

# ---- Continuous scenarios (linear, realistic) using rho.nc ----
figN, axN = plt.subplots(1, 1, figsize=(4, 6))
figM, axes = plt.subplots(1, len(continuous_scenarios), figsize=(4.5 * len(continuous_scenarios), 6), sharey=True)
if len(continuous_scenarios) == 1:
    axes = [axes]

for ax, scen in zip(axes, continuous_scenarios):
    rho_path = rho_base_dir / scen / f'{scen}_rho_{rho_side}.nc'
    if not rho_path.exists():
        raise FileNotFoundError(rho_path)

    depth_rho, rho_prof = load_rho_profile(rho_path, deep_point_xy=deep_point_xy, time_index=time_index)
    N2 = N2_from_rho(depth_rho, rho_prof, g=g, rho0=rho0_linear, N2_floor=N2_floor)
    c, modes = vertical_modes(depth_rho, N2, nmodes=nmodes)

    axN.plot(N2, depth_rho, label=scen)

    for m in range(modes.shape[1]):
        ax.plot(modes[:, m], depth_rho, label=f'modo {m+1} (c={c[m]:.2f} m/s)')

    ax.set_title(scen)
    ax.set_xlabel('Modo W (normalizado)')
    ax.grid(True, alpha=0.3)

    out_npz = save_dir / f'{scen}_modes_verticales_rho_xy30_30_t0.npz'
    np.savez(
        out_npz,
        scenario=scen,
        source='rho.nc',
        depth=depth_rho,
        N2=N2,
        c=c,
        modes=modes,
        profile=rho_prof,
        rho0=rho0_linear,
        rho_side=rho_side,
        deep_point_xy=deep_point_xy,
        time_index=time_index,
        note='Modos por Sturm-Liouville usando N2 derivado de rho.nc en deep_region (x,y) y tiempo 0; rho0=999.8.',
    )
    print(f'[OK] Guardado {out_npz}')

axN.set_title('N^2(z) por escenario (rho.nc, t=0)')
axN.set_xlabel('N^2 [s^-2]')
axN.set_ylabel('Profundidad [m]')
axN.grid(True, alpha=0.3)
axN.legend()
axN.set_ylim(depth_rho.max(), depth_rho.min())

for ax in axes:
    ax.set_ylabel('Profundidad [m]')
    ax.set_ylim(depth_rho.max(), depth_rho.min())
    ax.legend(fontsize=8)

figN.tight_layout()
figM.tight_layout()


# %%



