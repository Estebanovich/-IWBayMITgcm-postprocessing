# %%
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib.pyplot as plt
# Rutas base: ajusta a tu sistema
base_linear = Path("/Volumes/Esteban_SSD/Maestría/MITgcm/verification")
base_ivan = Path("/Volumes/KINGSTON/Esteban/MITgcm/verification")

scenarios = {
    'realistic': base_ivan / 'BayIW_Rectan',
    'linear'   : base_linear / 'BayIW_Rectan_linear',
    '2layer'   : base_ivan / 'BayIW_Rectan_2layer',
    # añade más aquí si quieres
}

# %%
print(scenarios['linear'])

# %% [markdown]
# ## Eta Superficie libre

# %%
from MIT_2DProcessing import procesar_varios_escenarios

bay_dir =   'run_expand/mnc_00*'
nobay_dir =  'run_expand_nobay/mnc_00*'

procesar_varios_escenarios(
    scenarios,
    subdir_bay=bay_dir,
    subdir_nobay=nobay_dir,
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    j_centro=315,
    radio=50,
    stage_patterns=("state.0000000000.t*.nc", "state.0000007200.t*.nc")
)


# %%
from pathlib import Path
from MIT_DatProcesW import procesar_varios_escenarios_W

base_linear = Path("/Volumes/Esteban_SSD/Maestría/MITgcm/verification")
base_ivan   = Path("/Volumes/KINGSTON/Esteban/MITgcm/verification")

scenarios = {
    'realistic': base_ivan / 'BayIW_Rectan',
    'linear'   : base_linear / 'BayIW_Rectan_linear',
    '2layer'   : base_ivan / 'BayIW_Rectan_2layer',
}

procesar_varios_escenarios_W(
    scenarios,
    subdir_bay="run_expand/mnc_00*",
    subdir_nobay="run_expand_nobay/mnc_00*",
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    j_centro=315,
    radio=50,
    depths_m=(110.0, 250.0),     # ← aquí eliges 110 y 250 m
    stage_patterns=("state.0000000000.t*.nc", "state.0000007200.t*.nc"),
    prefer_RF=False              # True si quieres buscar el k en RF (caras)
)


# %%
from pathlib import Path
from MIT_DatProcesW import guardar_zoom_2d_npz, animar_zoom_desde_npz

bay_dir   = 'run_expand/mnc_00*'
nobay_dir = 'run_expand_nobay/mnc_00*'

# Guardar el bundle de zoom para W a 110 m (bahía − sin bahía)
npz_zoom_110 = guardar_zoom_2d_npz(
    scenario_label="linear",
    outdir_bay=Path(scenarios['linear']) / bay_dir,
    outdir_nobay=Path(scenarios['linear']) / nobay_dir,
    varname='W',
    depth_m=110.0,
    subtract=True,
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    X_sym=150, Y_cut=420
)

# Animar desde el npz guardado
animar_zoom_desde_npz(
    npz_zoom_110,
    outname="linear_W110m_zoom.mp4",
    fps=3
)

# También puedes guardar 250 m:
npz_zoom_250 = guardar_zoom_2d_npz(
    scenario_label="linear",
    outdir_bay=Path(scenarios['linear']) / bay_dir,
    outdir_nobay=Path(scenarios['linear']) / nobay_dir,
    varname='W',
    depth_m=250.0,
    subtract=True,
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc", "state.0000007200.t*.nc"),
    X_sym=150,
    Y_cut=420
)
animar_zoom_desde_npz(npz_zoom_250, outname="linear_W250m_zoom.mp4", fps=3)



# %%
# Guardar el bundle de zoom para W a 110 m (bahía − sin bahía)
# Escenario "realistic"
npz_zoom_110_realistic = guardar_zoom_2d_npz(
    scenario_label="realistic",
    outdir_bay=Path(scenarios['realistic']) / bay_dir,
    outdir_nobay=Path(scenarios['realistic']) / nobay_dir,
    varname='W',
    depth_m=110.0,
    subtract=True,
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    X_sym=150, Y_cut=420
)
animar_zoom_desde_npz(npz_zoom_110_realistic, outname="realistic_W110m_zoom.mp4", fps=3)


# %%
#realistic
from MIT_DatProcesW import guardar_zoom_2d_npz, animar_zoom_desde_npz
bay_dir =   'run_expand/mnc_00*'
nobay_dir =  'run_expand_nobay/mnc_00*'

npz_zoom_250_realistic = guardar_zoom_2d_npz(
    scenario_label="realistic",
    outdir_bay=Path(scenarios['realistic']) / bay_dir,
    outdir_nobay=Path(scenarios['realistic']) / nobay_dir,
    varname='W',
    depth_m=250.0,
    subtract=True,
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    X_sym=150, Y_cut=420
)
animar_zoom_desde_npz(npz_zoom_250_realistic, outname="realistic_W250m_zoom.mp4", fps=3)

# 2layer
npz_zoom_110_2layer = guardar_zoom_2d_npz(
    scenario_label="2layer",
    outdir_bay=Path(scenarios['2layer']) / bay_dir,
    outdir_nobay=Path(scenarios['2layer']) / nobay_dir,
    varname='W',
    depth_m=110.0,
    subtract=True,
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    X_sym=150, Y_cut=420
)
animar_zoom_desde_npz(npz_zoom_110_2layer, outname="2layer_W110m_zoom.mp4", fps=3)
npz_zoom_250_2layer = guardar_zoom_2d_npz(
    scenario_label="2layer",
    outdir_bay=Path(scenarios['2layer']) / bay_dir,
    outdir_nobay=Path(scenarios['2layer']) / nobay_dir,
    varname='W',
    depth_m=250.0,
    subtract=True,
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    X_sym=150, Y_cut=420
)
animar_zoom_desde_npz(npz_zoom_250_2layer, outname="2layer_W250m_zoom.mp4", fps=3)


# %%
from pathlib import Path
from MIT_DatProcesW import guardar_zoom_eta_npz, animar_zoom_eta_desde_npz

bay_dir   = 'run_expand/mnc_00*'
nobay_dir = 'run_expand_nobay/mnc_00*'

# 1) Guardar bundle ETA (diferencia) para el escenario 'linear'
npz_eta_zoom = guardar_zoom_eta_npz(
    scenario_label="linear",
    outdir_bay=Path(scenarios['linear']) / bay_dir,
    outdir_nobay=Path(scenarios['linear']) / nobay_dir,
    subtract=True,           # ΔEta = bay - nobay
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    X_sym=150,
    Y_cut=420
)

# 2) Animar desde el NPZ guardado
animar_zoom_eta_desde_npz(
    npz_eta_zoom,
    outname="linear_Eta_zoom.mp4",
    fps=3
)


# %%
# Escenario 'realistic'
npz_eta_zoom_realistic = guardar_zoom_eta_npz(
    scenario_label="realistic",
    outdir_bay=Path(scenarios['realistic']) / bay_dir,
    outdir_nobay=Path(scenarios['realistic']) / nobay_dir,
    subtract=True,           # ΔEta = bay - nobay
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    X_sym=150,
    Y_cut=420
)
animar_zoom_eta_desde_npz(npz_eta_zoom_realistic, outname="realistic_Eta_zoom.mp4", fps=3)
# Escenario '2layer'
npz_eta_zoom_2layer = guardar_zoom_eta_npz(
    scenario_label="2layer",
    outdir_bay=Path(scenarios['2layer']) / bay_dir,
    outdir_nobay=Path(scenarios['2layer']) / nobay_dir,
    subtract=True,           # ΔEta = bay - nobay
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    X_sym=150,
    Y_cut=420
)
animar_zoom_eta_desde_npz(npz_eta_zoom_2layer, outname="2layer_Eta_zoom.mp4", fps=3)

# %%
from pathlib import Path
from MIT_DatProcesW import guardar_hovmoller_npz_escenario_unico , plot_hovmoller_from_bundle

bay_dir =   'run_expand/mnc_00*'
nobay_dir =  'run_expand_nobay/mnc_00*'


# 1) Guardar bundle (todo el escenario)
bundle_path = guardar_hovmoller_npz_escenario_unico(
    scenario_label="linear",
    outdir_bay=Path(scenarios['linear']) / bay_dir,
    outdir_nobay=Path(scenarios['linear']) / nobay_dir,
    varname='W',
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    j_centro=315,
    radio=50,
    stage_patterns=("state.0000000000.t*.nc", "state.0000007200.t*.nc")
)

# 2) Graficar desde el bundle (elige estación por nombre o índice)
plot_hovmoller_from_bundle(bundle_path, station="A")     # o station=1


# %%


# %%
from pathlib import Path
from MIT_DatProcesW import guardar_hovmoller_npz_escenario_unico , plot_hovmoller_from_bundle
ndle_path= "npz_out/linear_hov_ALL_W.npz"
plot_hovmoller_from_bundle(bundle_path, station="B")     # o station=1

# %%
plot_hovmoller_from_bundle(bundle_path, station="C")

# %%
# 1) Guardar bundle (realistic)
bundle_path_realistic = guardar_hovmoller_npz_escenario_unico(
    scenario_label="realistic",
    outdir_bay=Path(scenarios['realistic']) / bay_dir,
    outdir_nobay=Path(scenarios['realistic']) / nobay_dir,
    varname='W',
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    j_centro=315,
    radio=50,
    stage_patterns=("state.0000000000.t*.nc", "state.0000007200.t*.nc")
)

# Guardar bundle (2layer)
bundle_path_2layer = guardar_hovmoller_npz_escenario_unico(
    scenario_label="2layer",
    outdir_bay=Path(scenarios['2layer']) / bay_dir,
    outdir_nobay=Path(scenarios['2layer']) / nobay_dir,
    varname='W',
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    j_centro=315,
    radio=50,
    stage_patterns=("state.0000000000.t*.nc", "state.0000007200.t*.nc")
)


# %%
# Graficar desde el bundle (elige estación por nombre o índice)
plot_hovmoller_from_bundle(bundle_path_realistic, station="C")   
plot_hovmoller_from_bundle(bundle_path_2layer, station="C")


# %%
from MIT_DatProcesW import guardar_zoom_2d_npz
#Variables U and V at 110m
npz_u_zoom_110=guardar_zoom_2d_npz(
    scenario_label="linear",
    outdir_bay=Path(scenarios['linear']) / bay_dir,
    outdir_nobay=Path(scenarios['linear']) / nobay_dir,
    varname='U',
    depth_m=110.0,
    subtract=True,
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    X_sym=150, Y_cut=420
)
npz_v_zoom_110=guardar_zoom_2d_npz(
    scenario_label="linear",
    outdir_bay=Path(scenarios['linear']) / bay_dir,
    outdir_nobay=Path(scenarios['linear']) / nobay_dir,
    varname='V',
    depth_m=110.0,
    subtract=True,
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    X_sym=150, Y_cut=420
)


# %% [markdown]
# ## Cargar datos y batimetría

# %%

"""
Script para analizar y comparar salidas de MITgcm
con bahía y sin bahía, empleando netCDF vía MITgcmutils / xarray.
 
Incluye:
1. Lectura de archivos netCDF con MITgcmutils.
2. Funciones para graficar:
   - Batimetría (vista completa y zoom).
   - Velocidades superficiales y verticales.
   - Diferencias entre "con bahía" y "sin bahía".
   - Corte vertical (perfil) de la velocidad vertical.
3. Funciones para generar animaciones de variables (Eta, W, etc.).

Requerimientos:
- numpy, matplotlib, cmocean, MITgcmutils, xarray, seaborn
"""

import numpy as np
import matplotlib.pyplot as plt
import cmocean as cmo
import seaborn as sns
import xarray as xr
import MITgcmutils as MIT
import gsw 

from matplotlib.animation import FuncAnimation

# Ajustar el estilo general de seaborn (opcional)
sns.set_context('notebook')

# --------------------------------------------------------------------
# 1. Lectura de archivos netCDF (con y sin bahía) y carga de variables
# --------------------------------------------------------------------

def cargar_datos_mitgcm(outdir_bay: Path, outdir_nobay: Path,
                        use_wildcard: bool = False):
    """Carga archivos netCDF (bay / nobay) y devuelve un diccionario."""
    pattern = 'state.*.t*.nc' if use_wildcard else 'state.0000007200.t*.nc'

    nc_bay   = MIT.mnc_files(str(outdir_bay   / pattern))
    gr_bay   = MIT.mnc_files(str(outdir_bay   / 'grid.t*.nc'))
    nc_nobay = MIT.mnc_files(str(outdir_nobay / pattern))

    time = nc_bay.variables['T'][:]          # segundos
    return {
        'nc_bay': nc_bay,
        'nc_nobay': nc_nobay,
        'gr_bay': gr_bay,
        'time': time
    }

# --------------------------------------------------------------------
# 2. Helper: interpolate velocity components to cell centres
# --------------------------------------------------------------------

def unstagger_uv(ugrid, vgrid):
    """
    Interpolate U (on x-faces) and V (on y-faces) to cell centres.

      ugrid : (t, z, y , xp1)
      vgrid : (t, z, yp1, x)

    Returns
    -------
    u, v : (t, z, y, x)   # same shape, centred fields
    """
    u = 0.5 * (ugrid[..., :-1] + ugrid[..., 1:])        # (t,z,y,x)
    v = 0.5 * (vgrid[..., :-1, :] + vgrid[..., 1:, :])  # (t,z,y,x)
    return u, v


def unstagger_w(wgrid):
    """
    Interpolate W (on z-faces) to the vertical centre of each cell.

      wgrid : (t, zp1, y, x)

    Returns
    -------
    w : (t, z, y, x)   # z = zp1-1
    """
    return 0.5 * (wgrid[:, :-1, ...] + wgrid[:, 1:, ...])

# --------------------------------------------------------------------
# 2. Función para graficar la batimetría en vista completa y zoom
# --------------------------------------------------------------------
def plot_bathy_full_zoom_with_sts(gr, X_sym=150, Y_cut=420, 
                                           i_sta=179, j_sta=466):
    """
    Dibuja la batimetría (depth) en 2 subplots:
    1) Vista completa
    2) Zoom en la región de interés
    
    y superpone un marcador en (j_st, i_st).
    """
    # Extraer variables de gr
    depth = gr.variables['Depth'][:]
    mask = np.ma.getmask(np.ma.masked_values(depth, 0))  # mascara donde depth=0
    XC = gr.variables['XC'][:]
    YC = gr.variables['YC'][:]

    # Definir límites para la escala de color
    vmin = np.nanmin(-depth)
    vmax = np.nanmax(-depth)

    # Figura con 2 subplots
    fig, (ax1, ax2) = plt.subplots(nrows=1, ncols=2, figsize=(12, 5))

    # Subplot 1 (vista completa)
    pc1 = ax1.contourf(
        XC[0, :]/1000,
        YC[:, 0]/1000,
        np.ma.masked_array(-depth, mask=mask),
        cmap=cmo.cm.deep_r,
        vmin=vmin, vmax=vmax
    )
    ax1.set_aspect('equal')
    ax1.set_facecolor('tan')
    ax1.set_title('Bathymetry (whole domain)')
    ax1.set_xlabel('X (km)')
    ax1.set_ylabel('Y (km)')
    
    # Marcar la estación también en la vista completa (opcional)
    x_sta = XC[j_sta, i_sta]
    y_sta = YC[j_sta, i_sta]
    x_sta /= 1000  # Convertir a km
    y_sta /= 1000  # Convertir a km
    #Estacion b
    x_stb = XC[245, 30]
    y_stb = YC[245, 30]
    x_stb /= 1000  # Convertir a km
    y_stb /= 1000  # Convertir a km
    ax1.plot(x_stb, y_stb, 'bo', markersize=6, label='Station b')
    ax1.plot(x_sta, y_sta, 'ro', markersize=6, label='Station a')
    ax1.legend()

    # Subplot 2 (zoom)
    X_axis_idx = len(XC[0, :]) // 2  # Centro aproximado en X
    pc2 = ax2.contourf(
        XC[0, X_axis_idx - X_sym : X_axis_idx + X_sym]/1000,
        YC[-Y_cut:, 0]/1000,
        np.ma.masked_array(
            -depth[-Y_cut:, X_axis_idx - X_sym : X_axis_idx + X_sym],
            mask=mask[-Y_cut:, X_axis_idx - X_sym : X_axis_idx + X_sym]
        ),
        cmap=cmo.cm.deep_r,
        vmin=vmin, vmax=vmax
    )
    ax2.set_aspect('equal')
    ax2.set_facecolor('tan')
    ax2.set_title('Bathymetry (zoom)')

    # Marcar la estación en el zoom (solo se verá si cae dentro de esos recortes)
    ax2.plot(x_sta, y_sta, 'ro', markersize=8)
    ax2.text(x_sta, y_sta, "Estación", color="white", fontsize=8,
             ha='left', va='bottom')

    # Barra de color global
    cbar = fig.colorbar(pc1, ax=[ax1, ax2], label='depth (m)')
    #plt.tight_layout()
    plt.show()



# --------------------------------------------------------------------
# 3. Funciones para graficar variables instantáneas (U, V, W, Eta, etc.)
# --------------------------------------------------------------------
def plot_variable_2d(var2d, X, Y, mask, time_val, varname="Var", units="", 
                     cmap=cmo.cm.balance, vmin=None, vmax=None):
    """
    Grafica una variable 2D (ej. W, Eta) en un pcolormesh, con contorno de la máscara.
    Parámetros
    ----------
    var2d    : np.ndarray 2D con la variable a graficar
    X, Y     : coordenadas (2D o 1D) del dominio
    mask     : máscara para contornear la región de tierra (u otras)
    time_val : valor de tiempo (s, o lo que sea) para el título
    varname  : nombre de la variable (para el título)
    units    : unidades (ej. m/s)
    cmap     : colormap
    vmin,vmax: límites de color
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    mesh = ax.pcolormesh(X, Y, var2d, cmap=cmap, vmin=vmin, vmax=vmax)
    fig.colorbar(mesh, ax=ax, label=f"{varname} ({units})")

    # Contorno de la máscara
    ax.contour(X, Y, mask, colors='black', linewidths=2, linestyles='--')

    # Etiquetas y título
    ax.set_title(f"{varname} a {time_val / 3600:.2f} h")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_aspect('equal')
    plt.tight_layout()
    plt.show()



# %%
def process_mnc_scenario(name: str, base_dir: Path, color: str):
    """Lee los .mnc de bay/nobay y devuelve un diccionario con los handlers."""
    print(f'► Procesando mnc de escenario: {name}')

    bay_dir   = base_dir / 'run_expand'         / 'mnc_00*'
    nobay_dir = base_dir / 'run_expand_nobay'   / 'mnc_00*'

    data = cargar_datos_mitgcm(bay_dir, nobay_dir, use_wildcard=True)
    nc_bay = data['nc_bay']
    nc_nobay = data['nc_nobay']
    gr_bay = data['gr_bay']
    time = data['time']

    return nc_bay, nc_nobay, gr_bay, time

# %%
name= 'linear' # Cambia a 'realistic', '2layer', etc. según necesites
base_dir = scenarios[name]

bay_dir   = base_dir / 'run_expand'         / 'mnc_00*'
nobay_dir = base_dir / 'run_expand_nobay'   / 'mnc_00*'


data = cargar_datos_mitgcm(bay_dir, nobay_dir, use_wildcard=False)
nc_bay = data['nc_bay']
nc_nobay = data['nc_nobay']
gr_bay = data['gr_bay']
time = data['time']

# %%
from MIT_DatProcesW import cargar_datos_mitgcm_etapas

data = cargar_datos_mitgcm_etapas(outdir_bay, outdir_nobay,
                                      stage_patterns=stage_patterns,
                                      grid_pattern=grid_pattern)

# %%
XC = gr_bay.variables['XC'][0,:]
YC = gr_bay.variables['YC'][:,0]
print (f"XC shape: {XC.shape}, YC shape: {YC.shape}")

# %%
eje_bay = len(XC[:]) // 2 
radio = eje_bay-30 
print(f"eje_bay: {eje_bay}, radio: {radio}")

# %%
## Definimos las tres estaciones de interés: Con un radio 100 celdas
# --------------------------------------------------------------------
# Estación a
eje_bay = 280 # len(XC[:]) // 2  # Centro aproximado en X
radio = 50  # Radio de la estación en celdas
eje_y_ocean = 245
#

#Estación seiche
i_st_s, j_st_s = eje_bay, eje_y_ocean
# Estación a
i_st_b, j_st_b = eje_bay-radio, eje_y_ocean
# Estación b
i_st_c, j_st_c = eje_bay-radio, eje_y_ocean
# Estación c
i_st_c, j_st_c = eje_bay, eje_y_ocean -radio

# %% [markdown]
# ## Dominio con estaciones

# %%
def plot_bathy_full_zoom_with_stations(
    gr,
    stations: list,
    X_sym: int = 150,
    Y_cut: int = 420,
):
    """
    Dibuja la batimetría (depth) en 2 subplots:
      1) Vista completa
      2) Zoom en la región de interés
    
    Y superpone un marcador para cada estación definida en `stations`.
    Cada estación se define como (i, j, 'label', 'color').
    """
    import numpy as np
    import cmocean as cmo
    import matplotlib.pyplot as plt
    import matplotlib.patheffects as pe

    # --- 1) Extraer variables de la grilla ---
    depth = gr.variables['Depth'][:]            # shape (ny, nx)
    mask2d = np.ma.getmask(np.ma.masked_values(depth, 0))
    XC2d  = gr.variables['XC'][:, :]            # shape (ny, nx)
    YC2d  = gr.variables['YC'][:, :]            # shape (ny, nx)

    vmin = np.nanmin(-depth)
    vmax = np.nanmax(-depth)

    # --- 2) Crear figura y ejes ---
    fig, (ax1, ax2) = plt.subplots(nrows=1, ncols=2, figsize=(12, 5))

    # ==== Subplot 1: vista completa ====
    pc1 = ax1.contourf(
        XC2d / 1000.0,
        YC2d / 1000.0,
        np.ma.masked_array(-depth, mask2d),
        cmap=cmo.cm.deep_r,
        vmin=vmin, vmax=vmax,
    )
    ax1.set_aspect('equal')
    ax1.set_facecolor('tan')
    ax1.set_title('Bathymetry (whole domain)')
    ax1.set_xlabel('X (km)')
    ax1.set_ylabel('Y (km)')

    # Marcar todas las estaciones en la vista completa
    for (i_st, j_st, label, color) in stations:
        x_st = XC2d[j_st, i_st] / 1000.0
        y_st = YC2d[j_st, i_st] / 1000.0
        ax1.plot(x_st, y_st,
                 marker='o',
                 markersize=6,
                 color=color,
                 label=f'Estación {label}'
        )
    ax1.legend(loc='upper right', fontsize='small')

    # ==== Subplot 2: zoom ====
    ny, nx = depth.shape
    centro_x = nx // 2

    x_min = max(0, centro_x - X_sym)
    x_max = min(nx, centro_x + X_sym)
    y_min = max(0, ny - Y_cut)
    y_max = ny

    pc2 = ax2.contourf(
        XC2d[y_min:y_max, x_min:x_max] / 1000.0,
        YC2d[y_min:y_max, x_min:x_max] / 1000.0,
        np.ma.masked_array(
            -depth[y_min:y_max, x_min:x_max],
            mask2d[y_min:y_max, x_min:x_max]
        ),
        cmap=cmo.cm.deep_r,
        vmin=vmin, vmax=vmax,
    )
    ax2.set_aspect('equal')
    ax2.set_facecolor('tan')
    ax2.set_title('Bathymetry (zoom)')

    # Marcar todas las estaciones en el zoom (solo si caen dentro del recorte)
    for (i_st, j_st, label, color) in stations:
        # Checar si está dentro de [x_min, x_max) × [y_min, y_max)
        if (x_min <= i_st < x_max) and (y_min <= j_st < y_max):
            x_st = XC2d[j_st, i_st] / 1000.0
            y_st = YC2d[j_st, i_st] / 1000.0
            ax2.plot(
                x_st, y_st,
                marker='o',
                markersize=8,
                color=color,
                markeredgecolor='black'
            )
            ax2.text(
                x_st, y_st,
                f"{label}",
                color="white",
                fontsize=8,
                ha='left',
                va='bottom',
                path_effects=[
                    pe.Stroke(linewidth=1, foreground='black'),
                    pe.Normal()
                ]
            )

    # Colorbar compartida
    fig.colorbar(pc1, ax=[ax1, ax2], label='depth (m)')
    #plt.tight_layout()
    plt.show()


# %%
def plot_bathy_full_zoom_with_stations_and_coriolis(
    gr,
    stations: list,
    X_sym: int = 150,
    Y_cut: int = 420,
    omega_label: str = 'Omega',
    R_sfc_km: float = 3481.0,   # Rossby superficial (km)
    R_int_km: float = 278.0     # Rossby interno (km)
):
    """
    Dibuja batimetría (vista completa y zoom), marca estaciones y traza
    dos círculos centrados en la estación `omega_label` con radios R_sfc_km y R_int_km.
    Además imprime qué estaciones están dentro de cada radio.

    Cada estación debe ser (i, j, 'label', 'color').
    """
    import numpy as np
    import cmocean as cmo
    import matplotlib.pyplot as plt
    import matplotlib.patheffects as pe
    from matplotlib.patches import Circle

    # --- 1) Extraer variables de la grilla ---
    depth = gr.variables['Depth'][:]            # (ny, nx)
    mask2d = np.ma.getmask(np.ma.masked_values(depth, 0))
    XC2d  = gr.variables['XC'][:, :]            # (ny, nx) en metros
    YC2d  = gr.variables['YC'][:, :]            # (ny, nx) en metros

    # Conversión a km para graficado
    XCkm = XC2d / 1000.0
    YCkm = YC2d / 1000.0

    # --- Localiza la estación Omega ---
    # Busca por label para no depender del orden
    candidates = [s for s in stations if s[2] == omega_label]
    if not candidates:
        raise ValueError(f"No encontré estación con label '{omega_label}' en stations.")
    iO, jO, _, _ = candidates[0]
    xO_km = XCkm[jO, iO]
    yO_km = YCkm[jO, iO]

    # --- 2) Prepara figura y ejes ---
    vmin = np.nanmin(-depth)
    vmax = np.nanmax(-depth)
    fig, (ax1, ax2) = plt.subplots(nrows=1, ncols=2, figsize=(12, 5))

    # ==== Subplot 1: vista completa ====
    pc1 = ax1.contourf(XCkm, YCkm,
                       np.ma.masked_array(-depth, mask2d),
                       cmap=cmo.cm.deep_r, vmin=vmin, vmax=vmax)
    ax1.set_aspect('equal')
    ax1.set_facecolor('tan')
    ax1.set_title('Bathymetry (whole domain)')
    ax1.set_xlabel('X (km)')
    ax1.set_ylabel('Y (km)')

    # ==== Subplot 2: zoom ====
    ny, nx = depth.shape
    centro_x = nx // 2
    x_min = max(0, centro_x - X_sym)
    x_max = min(nx, centro_x + X_sym)
    y_min = max(0, ny - Y_cut)
    y_max = ny

    pc2 = ax2.contourf(XCkm[y_min:y_max, x_min:x_max],
                       YCkm[y_min:y_max, x_min:x_max],
                       np.ma.masked_array(-depth[y_min:y_max, x_min:x_max],
                                          mask2d[y_min:y_max, x_min:x_max]),
                       cmap=cmo.cm.deep_r, vmin=vmin, vmax=vmax)
    ax2.set_aspect('equal')
    ax2.set_facecolor('tan')
    ax2.set_title('Bathymetry (zoom)')
    ax2.set_xlabel('X (km)')
    ax2.set_ylabel('Y (km)')

    # --- 3) Marcar estaciones y recolectar sus coords en km ---
    def plot_station(ax, i_st, j_st, label, color, with_text=False):
        x_st = XCkm[j_st, i_st]
        y_st = YCkm[j_st, i_st]
        ax.plot(x_st, y_st, marker='o', markersize=7, color=color,
                markeredgecolor='black', label=f'Estación {label}')
        if with_text:
            ax.text(x_st, y_st, f"{label}", color="white", fontsize=8, ha='left', va='bottom',
                    path_effects=[pe.Stroke(linewidth=1, foreground='black'), pe.Normal()])
        return x_st, y_st

    # Vista completa
    for (i_st, j_st, label, color) in stations:
        plot_station(ax1, i_st, j_st, label, color, with_text=False)
    ax1.legend(loc='upper right', fontsize='small')

    # Zoom (solo si caen dentro del recorte)
    for (i_st, j_st, label, color) in stations:
        if (x_min <= i_st < x_max) and (y_min <= j_st < y_max):
            plot_station(ax2, i_st, j_st, label, color, with_text=True)

    # --- 4) Círculos de influencia (centrados en Omega) ---
    # Radios en km (ya estamos graficando en km)
    R_sfc = R_sfc_km
    R_int = R_int_km

    circ_sfc_1 = Circle((xO_km, yO_km), R_sfc, fill=False, ls='--', lw=1.3)
    circ_int_1 = Circle((xO_km, yO_km), R_int, fill=False, ls='-.', lw=1.3)
    ax1.add_patch(circ_sfc_1)
    ax1.add_patch(circ_int_1)

    # En el zoom también (se verán recortados si el radio excede el recorte)
    circ_sfc_2 = Circle((xO_km, yO_km), R_sfc, fill=False, ls='--', lw=1.3)
    circ_int_2 = Circle((xO_km, yO_km), R_int, fill=False, ls='-.', lw=1.3)
    ax2.add_patch(circ_sfc_2)
    ax2.add_patch(circ_int_2)

    # Etiquetas cerca de Omega
    ax1.plot(xO_km, yO_km, marker='*', markersize=11, color='cyan', markeredgecolor='black', zorder=5)
    ax2.plot(xO_km, yO_km, marker='*', markersize=11, color='cyan', markeredgecolor='black', zorder=5)
    #ax1.text(xO_km, yO_km, f" {omega_label}\n$R_d^{{sfc}}={R_sfc:.0f}$ km\n$R_d^{{int}}={R_int:.0f}$ km",
    #         fontsize=8, color='white',
    #         path_effects=[pe.Stroke(linewidth=1, foreground='black'), pe.Normal()])
    #ax2.text(xO_km, yO_km, f" {omega_label}\n$R_d^{{sfc}}={R_sfc:.0f}$ km\n$R_d^{{int}}={R_int:.0f}$ km",
    #         fontsize=8, color='white',
    #         path_effects=[pe.Stroke(linewidth=1, foreground='black'), pe.Normal()])

    # --- 5) ¿Qué estaciones caen dentro de cada círculo? ---
    inside_sfc = []
    inside_int = []

    for (i_st, j_st, label, color) in stations:
        x_st = XCkm[j_st, i_st]
        y_st = YCkm[j_st, i_st]
        dist_km = float(np.hypot(x_st - xO_km, y_st - yO_km))
        if dist_km <= R_sfc:
            inside_sfc.append((label, dist_km))
        if dist_km <= R_int:
            inside_int.append((label, dist_km))

    # Ordena por distancia creciente para imprimir bonito
    inside_sfc.sort(key=lambda t: t[1])
    inside_int.sort(key=lambda t: t[1])

    # --- 6) Colorbar y mostrar ---
    fig.colorbar(pc1, ax=[ax1, ax2], label='depth (m)')
    plt.show()

    # --- 7) Reporte en consola ---
    print("== Influencia de Coriolis (centrado en estación Omega) ==")
    print(f"Radio superficial R_d^sfc = {R_sfc_km:.0f} km")
    if inside_sfc:
        for lab, d in inside_sfc:
            print(f"  - {lab:>8s}: dentro (dist = {d:.2f} km)")
    else:
        print("  (ninguna estación dentro del radio superficial)")

    print(f"\nRadio interno R_d^int = {R_int_km:.0f} km")
    if inside_int:
        for lab, d in inside_int:
            print(f"  - {lab:>8s}: dentro (dist = {d:.2f} km)")
    else:
        print("  (ninguna estación dentro del radio interno)")


# %%
ny, nx = gr_bay.variables['XC'].shape  # dimensiones de la grilla
i_centro = nx // 2      # índice central en X
j_centro = 315          # por ejemplo, eje Y “central”

radio = 50             # cuántas celdas desplazar para estaciones A/B/C

# Estación seiche1:
iS1, jS1 = i_centro, j_centro+30
# Estación seiche2:
iS2, jS2 = i_centro, j_centro+10

# Estación A: 100 celdas a la izquierda del centro, color rojo
iA, jA = i_centro - radio, j_centro

# Estación B: 100 celdas a la derecha del centro, color azul
iB, jB = i_centro + radio, j_centro

# Estación C: misma X central, pero 100 celdas más al norte, color verde lima
iC, jC = i_centro, j_centro - radio

# Estacion Gamma
iG, jG = i_centro, j_centro - 2*radio
# Estacion Omega
iO, jO = i_centro , j_centro 



stations = [
    (iS1, jS1, 'Seiche1', '#9d02d7'),
    (iS2, jS2, 'Seiche2', '#ffd700'),
    (iA, jA, 'A', '#ea5f94'),
    (iB, jB, 'B', '#0000ff'),
    (iC, jC, 'C', '#fa8775'),
    (iG, jG, 'Gamma', 'limegreen'),
    (iO, jO, 'Omega', 'cyan'),

]

plot_bathy_full_zoom_with_stations(
    gr       = gr_bay,
    stations = stations,
    X_sym    = 120,
    Y_cut    = 180,
)

plot_bathy_full_zoom_with_stations_and_coriolis(
    gr       = gr_bay,
    stations = stations,
    X_sym    = 120,
    Y_cut    = 180,
    omega_label = 'Omega',
    R_sfc_km    = 0,
    R_int_km    = 278.0,
)

# %% [markdown]
# ### Pruebas anomalia temp linear

# %%
theta_diff= nc_bay.variables['Temp'][:]-nc_nobay.variables['Temp'][:]

# %%
#Perfil theta referencia caso linear
tRef = [
            33.6, 33.5, 33.5, 33.4, 33.3, 33.2, 33.2, 33.1, 33.0,
            32.9, 32.8, 32.7, 32.5, 32.4, 32.2, 32.1, 31.9,
            31.7, 31.5, 31.3, 31.0, 30.8, 30.5, 30.2, 29.9,
            29.5, 29.1, 28.7, 28.3, 27.8, 27.3, 26.7, 26.1,
            25.4, 24.7, 23.9, 23.1, 22.2, 21.2, 20.2, 19.0,
            17.8, 16.4, 15.0, 13.4, 11.7, 9.9, 7.9, 5.8,
            3.5,
        ]
# Estacion Omega
theta_diff_Omega = theta_diff[:, :, jO, iO] 
# Obterner anomalía de temperatura en la estación Omega
theta_diff_Omega_anom = theta_diff_Omega - theta_diff_Omega[0, :]

# %%
time=data['time']  # en segundos
time_horas = time / 3600.0  # convertir a horas

# %%
fig, ax = plt.subplots(figsize=(9,5))
pcm = ax.pcolormesh(time_horas, RC, theta_diff_Omega_anom.T, vmin=-0.033, vmax=0.033, shading='auto')
cbar = fig.colorbar(pcm, ax=ax, label=f"Anomalía {meta.get('var','Temp')} (°C)")
ax.set_xlabel("Tiempo (h)")
ax.set_ylabel("Profundidad (m)")
ax.set_title(f"{title_prefix} Anomalía {meta.get('var','Temp')} — {meta.get('scenario','')} • est. {label} • fuente={meta.get('source','')}")
plt.tight_layout()
plt.show()

# %%
#Observar valores de referencia
print(theta_diff_Omega[0, :])
T_ref_bay = nc_bay.variables['Temp'][0, :, jO, iO]
T_ref_nobay = nc_nobay.variables['Temp'][0, :, jO, iO]
print("T_ref_bay:", T_ref_bay)
print("T_ref_nobay:", T_ref_nobay)
print("Diferencia Bay - NoBay:", T_ref_bay - T_ref_nobay)
#Calcular la diferencia entre el perfil de temperatura en la estación Omega y el perfil de referencia
diff_bay = T_ref_bay - np.array(tRef)
diff_nobay = T_ref_nobay - np.array(tRef)
print("Diferencia Bay - Ref:", diff_bay)
print("Diferencia NoBay - Ref:", diff_nobay)


# %%
Temp_Omega_bay = nc_bay.variables['Temp'][:, :, jO, iO]
Temp_Omega_nobay = nc_nobay.variables['Temp'][:, :, jO, iO]
# Obterner anomalía de temperatura en la estación Omega con T_ref
Temp_Omega_bay_anom = Temp_Omega_bay - tRef
Temp_Omega_nobay_anom = Temp_Omega_nobay - tRef
Temp_Omega_diff_anom = Temp_Omega_bay_anom - Temp_Omega_nobay_anom
# Graficar la anomalía de temperatura en la estación Omega
fig, ax = plt.subplots(figsize=(9,5))
pcm = ax.pcolormesh(time_horas, RC, Temp_Omega_diff_anom.T, vmin=-0.033, vmax=0.033, shading='auto')
cbar = fig.colorbar(pcm, ax=ax, label=f"Anomalía {meta.get('var','Temp')} (°C)")
ax.set_xlabel("Tiempo (h)")
ax.set_ylabel("Profundidad (m)")
ax.set_title(f"{title_prefix} Anomalía {meta.get('var','Temp')} — {meta.get('scenario','')} • est. {label} • fuente={meta.get('source','')}")
plt.tight_layout()
plt.show()

#Graficar diferencia de temperatura en la estación Omega
fig, ax = plt.subplots(figsize=(9,5))
pcm = ax.pcolormesh(time_horas, RC, theta_diff_Omega.T, vmin=-0.033, vmax=0.033, shading='auto')
cbar = fig.colorbar(pcm, ax=ax, label=f"Anomalía {meta.get('var','Temp')} (°C)")
ax.set_xlabel("Tiempo (h)")
ax.set_ylabel("Profundidad (m)")
ax.set_title(f"{title_prefix} Anomalía {meta.get('var','Temp')} — {meta.get('scenario','')} • est. {label} • fuente={meta.get('source','')}")
plt.tight_layout()
plt.show()


# %% [markdown]
# # Analisis de estaciones

# %%
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import detrend, get_window

def analizar_ssh_y_espectro_multistation(
    nc_bay,
    nc_nobay,
    time,
    stations: list,
    tmin_horas: float = 27.0
):
    """
    Calcula y grafica la diferencia de altura superficial (Eta)
    entre configuraciones 'con bahía' y 'sin bahía' en varias estaciones,
    sobre la misma figura para la serie temporal y otra para la FFT.

    Ahora espera `stations` como lista de tuplas (i_st, j_st, etiqueta, color),
    por ejemplo: [(iA, jA, 'A', 'red'), (iB, jB, 'B', 'blue'), (iC, jC, 'C', 'lime')]

    Parámetros
    ----------
    nc_bay : objeto netCDF (MITgcmutils)
        Contiene la variable 'Eta' para el caso con bahía.
    nc_nobay : objeto netCDF (MITgcmutils)
        Contiene la variable 'Eta' para el caso sin bahía.
    time : array-like
        Vector de tiempo, en segundos.
    stations : list of tuples
        Lista de estaciones, cada una dada como (i_st, j_st, etiqueta, color).
    tmin_horas : float
        Tiempo mínimo (en horas) a partir del cual se recorta la señal.
    """

    # 1) Convertimos el vector de tiempo a numpy y calculamos índice de corte
    t = np.array(time, dtype=float)
    tmin_seg = tmin_horas * 3600.0
    idx_start = np.where(t >= tmin_seg)[0][0] if np.any(t >= tmin_seg) else 0

    # 2) Recortamos el tiempo y convertimos a horas para graficar
    t_cut = t[idx_start:]
    t_cut_horas = t_cut / 3600.0

    # 3) Figura 1: Serie temporal
    plt.figure(figsize=(7, 5))

    # 4) Diccionarios para almacenar resultados de FFT
    espectros = {}
    frec_cphs = None

    # 5) Bucle principal: ahora desempacamos (i_st, j_st, label, color)
    for (i_st, j_st, label, color) in stations:
        # 5.1) Extraer valores de 'Eta' en la estación (toda la serie)
        eta_bay   = np.array(nc_bay.variables['Eta'][:, j_st, i_st], dtype=float)
        eta_nobay = np.array(nc_nobay.variables['Eta'][:, j_st, i_st], dtype=float)

        # 5.2) Recortar cada señal a partir de idx_start
        eta_b_cut = eta_bay[idx_start:]
        eta_n_cut = eta_nobay[idx_start:]

        # 5.3) Diferencia de altura superficial
        eta_diff_cut = eta_b_cut - eta_n_cut

        # 5.4) Graficar la serie temporal (t_cut_horas vs. eta_diff_cut)
        plt.plot(
            t_cut_horas,
            eta_diff_cut,
            label=f'Estación {label}',
            color=color
        )

        # 5.5) Preparar señal para FFT
        dt = t_cut[1] - t_cut[0] if len(t_cut) > 1 else 1.0   # segundos
        N  = len(eta_diff_cut)

        # 5.6) Ventana Hann + detrend
        win = get_window('hann', N, fftbins=True)
        U_w = float((win**2).sum())
        eta_detrend = detrend(eta_diff_cut) * win

        # 5.7) PSD Welch/Parseval [m² cph⁻¹]
        Y       = np.fft.rfft(eta_detrend)
        freqs   = np.fft.rfftfreq(N, d=dt)
        PSD     = (np.abs(Y)**2) / (U_w * (1.0 / dt)) * 3600.0

        # 5.8) Convertir frecuencia a ciclos/hora
        freq_cph = freqs * 3600.0

        # 5.9) Almacenar espectro para graficar más tarde
        espectros[label] = (freq_cph, PSD)

        # 5.10) Guardar eje de frecuencias si aún no existe
        if frec_cphs is None:
            frec_cphs = freq_cph

    # --- Terminamos la figura de la serie temporal ---
    plt.xlabel(f'Tiempo (horas) desde {tmin_horas} h')
    plt.ylabel('Δ Eta (m)')
    plt.title(f'Diferencia Eta (bahía - sin bahía)\nDesde {tmin_horas} h')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # --- Figura 2: Espectros en la misma figura ---
    plt.figure(figsize=(7, 5))
    plt.yscale("log", base=10)

    for (i_st, j_st, label, color) in stations:
        freq_cph, PSD = espectros[label]
        plt.plot(
            freq_cph,
            PSD,
            label=f'Estación {label}',
            color=color
        )

    plt.xlim(0, 0.8)  # ajusta según necesites
    plt.ylim(1e-13, 1e-7)  # ajusta según necesites
    plt.xlabel('Frecuencia (ciclos/hora)')
    plt.axvline(0.303356, color='k', linestyle='--', linewidth=0.5, label='Frecuencia de seiche')
    plt.ylabel('PSD [m²/cph]')
    plt.title(f'Espectro ΔEta (Varias estaciones, desde {tmin_horas} h)')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()


# %% [markdown]
# ### Reload

# %%
import importlib, MIT_Data_Processig
importlib.reload(MIT_Data_Processig)
import MIT_2DProcessing
importlib.reload(MIT_2DProcessing)  
import MIT_DatProcesW
importlib.reload(MIT_DatProcesW)
import MITgcm_Hovmuller
importlib.reload(MITgcm_Hovmuller)



# %%
import MIT_Data_Processig, inspect, importlib
print("Ruta:", MIT_Data_Processig.__file__)
print("Tiene graficar_estaciones_en_escenario?",
      hasattr(MIT_Data_Processig, "graficar_estaciones_en_escenario"))
print("Funciones:", [n for n in dir(MIT_Data_Processig) if not n.startswith("_")])


# %%


# %% [markdown]
# ## angulo por estaciones

# %%
from MIT_DatProcesW import calcular_y_guardar_theta_perfil_escenario, plot_theta_hov_from_npz
from pathlib import Path
base_linear = Path("/Volumes/Esteban_SSD/Maestría/MITgcm/verification")
base_ivan   = Path("/Volumes/KINGSTON/Esteban/MITgcm/verification")

scenarios = {
    'realistic': base_ivan / 'BayIW_Rectan',
    'linear'   : base_linear / 'BayIW_Rectan_linear',
    '2layer'   : base_ivan / 'BayIW_Rectan_2layer',
}
bay_dir   = 'run_expand/mnc_00*'
nobay_dir = 'run_expand_nobay/mnc_00*'

# 1) Guardar θ(t,z) para todas las estaciones (Δ = bay−nobay), respecto a vertical
npz_theta_prof = calcular_y_guardar_theta_perfil_escenario(
    scenario_label="linear",
    outdir_bay=Path(scenarios['linear']) / bay_dir,
    outdir_nobay=Path(scenarios['linear']) / nobay_dir,
    source="diff",
    angle_from="vertical",
    collocate_to_tracer=True,
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    j_centro=315, radio=50,
    incluir_gamma_omega=True
)

# 2) Hovmöller para la estación A (o índice)
plot_theta_hov_from_npz(npz_theta_prof, station="A")


# %%
from MIT_DatProcesW import calcular_y_guardar_theta_perfil_escenario, plot_theta_hov_from_npz
from pathlib import Path
npz_tetha_prof= 'npz_out/linear_thetaProfile_diff_vertical.npz'

plot_theta_hov_from_npz(npz_tetha_prof, station='C')

# %%
from MIT_DatProcesW import plot_quiver_from_theta_npz
plot_quiver_from_theta_npz(
    "npz_out/linear_thetaProfile_diff_vertical.npz",
    station="A",
    t_stride=6, z_stride=2,
    arrow_len=0.1,
    background="angle"  # pon "none" si no quieres fondo
)



# %%
#Estimar la frecuncia de acuerdo a la teoría lineal de ondas internas
# omega= f2 sin2(theta) + N2 cos2(theta)

# %% [markdown]
# ## Visualizacion espectros SSH

# %%
# Llamada a la función con el escenario 'linear'
from MIT_Data_Processig import graficar_estaciones_en_escenario

graficar_estaciones_en_escenario(
    "npz_out/linear_series.npz",
    "npz_out/linear_espectros.npz",
    estaciones_orden=["Seiche","Seiche2","A","B","C", "Gamma","Omega"]
)

# --------------------------------------------------------------
# Escenario 2: Realista
# --------------------------------------------------------------
graficar_estaciones_en_escenario(
    "npz_out/realistic_series.npz",
    "npz_out/realistic_espectros.npz",
    estaciones_orden=["Seiche","A","B","C"]
)
# --------------------------------------------------------------
# Escenario 3: 2 capas
# --------------------------------------------------------------
graficar_estaciones_en_escenario(
    "npz_out/2layer_series.npz",
    "npz_out/2layer_espectros.npz",
    estaciones_orden=["Seiche","Seiche2","A","B","C", "Gamma","Omega"]
)


# %%
from MIT_Data_Processig import comparar_escenarios_en_estacion

esc_npz = {
    "realistic": {"series": "npz_out/realistic_series.npz", "espectros": "npz_out/realistic_espectros.npz"},
    "linear"   : {"series": "npz_out/linear_series.npz",    "espectros": "npz_out/linear_espectros.npz"},
    "2layer"   : {"series": "npz_out/2layer_series.npz",    "espectros": "npz_out/2layer_espectros.npz"},
}

scenario_colors = {
    "realistic": "tab:green",
    "linear"   : "tab:orange",
    "2layer"   : "tab:purple",
}

comparar_escenarios_en_estacion(
    esc_npz,
    estacion_label="A",
    scenario_colors=scenario_colors
)

comparar_escenarios_en_estacion(
    esc_npz,
    estacion_label="B",
    scenario_colors=scenario_colors
)

comparar_escenarios_en_estacion(
    esc_npz,
    estacion_label="C",
    scenario_colors=scenario_colors
)   

comparar_escenarios_en_estacion(
    esc_npz,
    estacion_label="Seiche",
    scenario_colors=scenario_colors
)


# %%
# Llamada a la función con el escenario 'linear'
from MIT_DatProcesW import graficar_W_estaciones_en_escenario
#Graficar 110m linear W
graficar_W_estaciones_en_escenario(
    "npz_out/linear_W_W110m_series.npz",
    "npz_out/linear_W_W110m_espectros.npz",
    estaciones_orden=["Seiche", "Seiche2","A","B","C", "Gamma","Omega"]
    , ylim_psd= (1e-20, 1e-10)
)

#Graficar 250 m linear W
graficar_W_estaciones_en_escenario(
    "npz_out/linear_W_W250m_series.npz",
    "npz_out/linear_W_W250m_espectros.npz",
    estaciones_orden=["Seiche", "Seiche2","A","B","C", "Gamma","Omega"]
    , ylim_psd= (1e-20, 1e-10)
)

# Llamada a la función con el escenario 'realistic'
graficar_W_estaciones_en_escenario(
    "npz_out/realistic_W_W110m_series.npz",
    "npz_out/realistic_W_W110m_espectros.npz",
    estaciones_orden=["Seiche","A","B","C"]
    , ylim_psd= (1e-20, 1e-10)
)
# Graficar 250 m realistic W
graficar_W_estaciones_en_escenario(
    "npz_out/realistic_W_W250m_series.npz",
    "npz_out/realistic_W_W250m_espectros.npz",
    estaciones_orden=["A","B","C"]
    , ylim_psd= (1e-20, 1e-10)
)
# Llamada a la función con el escenario '2layer'
graficar_W_estaciones_en_escenario(
    "npz_out/2layer_W_W110m_series.npz",
    "npz_out/2layer_W_W110m_espectros.npz",
    estaciones_orden=["Seiche", "Seiche2","A","B","C", "Gamma","Omega"]
    , ylim_psd= (1e-20, 1e-10)
)
# Graficar 250 m 2layer W
graficar_W_estaciones_en_escenario(
    "npz_out/2layer_W_W250m_series.npz",
    "npz_out/2layer_W_W250m_espectros.npz",
    estaciones_orden=["Seiche", "Seiche2","A","B","C", "Gamma","Omega"]
    , ylim_psd= (1e-20, 1e-10)
)




# %%
from pathlib import Path
from baro_tools import procesar_varios_escenarios_baro_fullcol
from export_pdf_escenario import export_pdf_por_escenario

base_linear = Path("/Volumes/Esteban_SSD/Maestría/MITgcm/verification")
base_ivan   = Path("/Volumes/KINGSTON/Esteban/MITgcm/verification")

scenarios = {
    'realistic': base_ivan / 'BayIW_Rectan',
    'linear'   : base_linear / 'BayIW_Rectan_linear',
    '2layer'   : base_ivan / 'BayIW_Rectan_2layer',
}

# 1) Generar NPZ por estación con TODA la columna (U y W; puedes agregar "V")
procesar_varios_escenarios_baro_fullcol(
    scenarios,
    subdir_bay="run_expand/mnc_00*",
    subdir_nobay="run_expand_nobay/mnc_00*",
    save_dir=Path("./npz_baro_full"),
    varnames=("U","W"),
    j_centro=315,
    radio=50,
    stage_patterns=("state.0000000000.t*.nc", "state.0000007200.t*.nc")
)

# 2) Exportar un PDF por escenario comparando estaciones a 110 y 250 m
for scen in scenarios.keys():
    export_pdf_por_escenario(
        root_npz=Path("./npz_baro_full"),
        scenario=scen,
        stations=("Seiche","A","B","C","Gamma","Omega"),
        depths=(110, 250),      # cambia/añade profundidades a comparar
        varnames=("U","W"),
        outdir=Path("./figs"),
        title_prefix="Comparativo estaciones"
    )


# %%
import numpy as np
a= np.array([1,2,3])
b = np.copy(a)
c= b*2
print(a)
print(type(b))
print(c)

# %%
from MIT_DatProcesW import comparar_escenarios_W_en_estacion
esc_W250 = {
    "realistic": {"series": "npz_out/realistic_W_W250m_series.npz",
                  "espectros": "npz_out/realistic_W_W250m_espectros.npz"},
    "linear":    {"series": "npz_out/linear_W_W250m_series.npz",
                  "espectros": "npz_out/linear_W_W250m_espectros.npz"},
    "2layer":    {"series": "npz_out/2layer_W_W250m_series.npz",
                  "espectros": "npz_out/2layer_W_W250m_espectros.npz"},
}

scenario_colors = {
    "realistic": "tab:green",
    "linear":    "tab:orange",
    "2layer":    "tab:purple",
}

comparar_escenarios_W_en_estacion(
    esc_W250,
    estacion_label="A",
    scenario_colors=scenario_colors,
    ylim_psd= (1e-20, 1e-10)
    
)

# Comparar estación B
comparar_escenarios_W_en_estacion(
    esc_W250,
    estacion_label="B",
    scenario_colors=scenario_colors,
    ylim_psd= (1e-20, 1e-10)
)
# Comparar estación C
comparar_escenarios_W_en_estacion(
    esc_W250,
    estacion_label="C",
    scenario_colors=scenario_colors,
    ylim_psd= (1e-20, 1e-10)
)




# %%
# Llamada a la función con el escenario 'linear'
from MIT_DatProcesW import graficar_W_estaciones_en_escenario
#Graficar 110m linear W
graficar_W_estaciones_en_escenario(
    
)

#Graficar 250 m linear W
graficar_W_estaciones_en_escenario(
    "npz_out/linear_W_W250m_series.npz",
    "npz_out/linear_W_W250m_espectros.npz",
    estaciones_orden=["A","B","C"]
    , ylim_psd= (1e-20, 1e-10)
)

# Llamada a la función con el escenario 'realistic'
graficar_W_estaciones_en_escenario(
    "npz_out/realistic_W_W110m_series.npz",
    "npz_out/realistic_W_W110m_espectros.npz",
    estaciones_orden=["Seiche","A","B","C"]
    , ylim_psd= (1e-20, 1e-10)
)
# Graficar 250 m realistic W
graficar_W_estaciones_en_escenario(
    "npz_out/realistic_W_W250m_series.npz",
    "npz_out/realistic_W_W250m_espectros.npz",
    estaciones_orden=["A","B","C"]
    , ylim_psd= (1e-20, 1e-10)
)
# Llamada a la función con el escenario '2layer'
graficar_W_estaciones_en_escenario(
    "npz_out/2layer_W_W110m_series.npz",
    "npz_out/2layer_W_W110m_espectros.npz",
    estaciones_orden=["Seiche","A","B","C"]
    , ylim_psd= (1e-20, 1e-10)
)
# Graficar 250 m 2layer W
graficar_W_estaciones_en_escenario(
    "npz_out/2layer_W_W250m_series.npz",
    "npz_out/2layer_W_W250m_espectros.npz",
    estaciones_orden=["A","B","C"]
    , ylim_psd= (1e-20, 1e-10)
)



# %%
esc_W110 = {
    "realistic": {"series": "npz_out/realistic_W_W110m_series.npz",
                  "espectros": "npz_out/realistic_W_W110m_espectros.npz"},
    "linear":    {"series": "npz_out/linear_W_W110m_series.npz",
                  "espectros": "npz_out/linear_W_W110m_espectros.npz"},
    "2layer":    {"series": "npz_out/2layer_W_W110m_series.npz",
                  "espectros": "npz_out/2layer_W_W110m_espectros.npz"},
}
scenario_colors = {
    "realistic": "tab:green",
    "linear":    "tab:orange",
    "2layer":    "tab:purple",
}
# Comparar estación A
comparar_escenarios_W_en_estacion(
    esc_W110,
    estacion_label="A",
    scenario_colors=scenario_colors,
    ylim_psd= (1e-20, 1e-10)
)
# Comparar estación B
comparar_escenarios_W_en_estacion(
    esc_W110,
    estacion_label="B",
    scenario_colors=scenario_colors,
    ylim_psd= (1e-20, 1e-10)
)
# Comparar estación C
comparar_escenarios_W_en_estacion(
    esc_W110,
    estacion_label="C",
    scenario_colors=scenario_colors,
    ylim_psd= (1e-20, 1e-10)
)
# Comparar estación Seiche
comparar_escenarios_W_en_estacion(
    esc_W110,
    estacion_label="Seiche",
    scenario_colors=scenario_colors,
    ylim_psd= (1e-20, 1e-10)
)

# %%
analizar_ssh_y_espectro_multistation(
    nc_bay=nc_bay,
    nc_nobay=nc_nobay,
    time=time,
    stations=stations,
    tmin_horas=60
)

# %%

stations = [
    (iA, jA, 'A', 'red'),
    (iB, jB, 'B', 'blue'),
    (iC, jC, 'C', 'orange'),
]


# %%
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import detrend, get_window
import os

def analizar_w_y_espectro_multistation_dosprof(
    nc_bay,
    nc_nobay,
    time,
    stations: list,
    depth_levels: list,
    *,
    tmin_horas: float = 0.0,
    save_dir: str = None,
    escenario_tag: str = "escenario",
    formato: str = "npz",
    var_name: str = "W",
    depth_coord_name: str = "Z"
):
    """
    Diferencia de velocidad vertical (W_bay - W_nobay) en DOS profundidades
    para VARIAS estaciones, y su FFT.

    Ahora `stations` debe ser lista de tuplas (i_st, j_st, etiqueta, color).
    Ejemplo: [(iA, jA, 'A', 'red'), (iB, jB, 'B', 'blue'), (iC, jC, 'C', 'lime')].

    depth_levels: lista con EXACTAMENTE dos profundidades deseadas;
                  pueden ser valores en metros (negativos o positivos)
                  o índices enteros directos.

    El plot de series temporales muestra, para cada estación:
      - Línea sólida  = profundidad más superficial
      - Línea punteada = profundidad más profunda
      Ambas con el color que se indicó en `stations`.

    Parámetros
    ----------
    nc_bay / nc_nobay : handlers netCDF de MITgcm (MITgcmutils u xarray),
                        que contienen la variable var_name en dimensiones 
                        (time, z, y, x).
    time              : vector de tiempo en segundos (1D).
    stations          : lista de tuplas (i_st, j_st, etiqueta, color).
    depth_levels      : lista de dos profundidades, p.ej. [100, 400] (m) 
                        o índices verticales [k0, k1].
    tmin_horas        : hora mínima para comenzar el recorte (en horas).
    save_dir          : carpeta donde se guardan archivos .npz o .npy.
    escenario_tag     : prefijo para el nombre de los archivos.
    formato           : "npz" o "npy".
    var_name          : nombre de la variable vertical en el netCDF (p.ej. "W").
    depth_coord_name  : nombre de la coordenada vertical en el netCDF (p.ej. "Z").
    """

    # ——————————— 1) Tiempo y recorte ————————————
    t = np.asarray(time, dtype=float)
    tmin_seg = tmin_horas * 3600.0
    idx0 = np.where(t >= tmin_seg)[0][0] if np.any(t >= tmin_seg) else 0
    t_cut = t[idx0:]
    t_h = t_cut / 3600.0  # en horas

    # —————————— 2) Niveles de profundidad (índices) ——————————
    # Obtenemos el arreglo de profundidades (Z) en metros (suele ser negativo hacia abajo).
    z_vals = np.asarray(nc_bay.variables[depth_coord_name][:], dtype=float)
    z_dim = len(z_vals)

    dep_idx = []
    dep_lbl = []
    # Convertir cada valor de depth_levels a índice de capa
    for d in depth_levels:
        if isinstance(d, int) and 0 <= d < z_dim:
            k = d
        else:
            # Buscamos el nivel cuya profundidad (valor de zi) esté más cerca de |d|
            # (z_vals son negativos para profundidades positivas).
            # Por ejemplo, si d=100, buscamos zi ≈ -100.
            k = int(np.argmin(np.abs(z_vals + abs(d))))
        dep_idx.append(k)
        dep_lbl.append(f"{abs(z_vals[k]):.0f} m")

    if len(dep_idx) != 2:
        raise ValueError("depth_levels debe contener exactamente dos niveles")

    # Ordenamos para saber cuál es más superficial vs. cuál más profundo:
    # Profundidad “menor en |z|” (menos negativa) = más superficial.
    # Profundidad “mayor en |z|” (más negativa)  = más profunda.
    # Creamos una lista de tuplas (k, etiqueta, estilo), ordenada de superficial->profundo.
    niveles_ordenados = []
    # emparejamos cada índice con su etiqueta correspondiente
    for k, lbl in zip(dep_idx, dep_lbl):
        niveles_ordenados.append((k, lbl))
    # ordenamos según |z_vals[k]| (menor primero)
    niveles_ordenados.sort(key=lambda item: abs(z_vals[item[0]]))

    # Después de ordenar, asignamos estilos:
    #   niveles_ordenados[0] -> superficial  -> línea sólida ("-")
    #   niveles_ordenados[1] -> profundo     -> línea punteada (":")
    estilo_por_nivel = {
        niveles_ordenados[0][0]: "-",  # índice superficial
        niveles_ordenados[1][0]: ":",  # índice profundo
    }

    espectros = {}  # dict[(est_label, k)] = (freq_cph, PSD)

    # —————————— 3) Figura: serie temporal (todas las estaciones juntas) ——————————
    plt.figure(figsize=(8, 5))
    for (i_st, j_st, label, color) in stations:
        for k in dep_idx:
            # extraer W en (t, k, j, i)
            w_b = np.array(nc_bay.variables[var_name][:, k, j_st, i_st], dtype=float)
            w_n = np.array(nc_nobay.variables[var_name][:, k, j_st, i_st], dtype=float)
            w_diff = w_b[idx0:] - w_n[idx0:]

            # estilo según nivel
            ls = estilo_por_nivel[k]
            # etiqueta de leyenda: "A @ 100 m" o similar
            leyenda = f"{label} @ {abs(z_vals[k]):.0f} m"

            plt.plot(
                t_h,
                w_diff,
                color=color,
                linestyle=ls,
                linewidth=1.2,
                label=leyenda
            )

            # Calcular FFT y guardar en dict para la 2ª figura
            dt  = t_cut[1] - t_cut[0] if len(t_cut) > 1 else 1.0   # segundos
            N   = len(w_diff)
            win = get_window('hann', N, fftbins=True)
            U_w = float((win**2).sum())
            w_dt = detrend(w_diff) * win
            Y    = np.fft.rfft(w_dt)
            PSD  = (np.abs(Y)**2) / (U_w * (1.0 / dt)) * 3600.0
            espectros[(label, k)] = (np.fft.rfftfreq(N, d=dt) * 3600.0, PSD)

            # Si se pide guardar en disco, lo hacemos aquí
            if save_dir:
                os.makedirs(save_dir, exist_ok=True)
                prof = int(abs(z_vals[k]))
                fn = os.path.join(
                    save_dir,
                    f"{escenario_tag}_Wdiff_{label}_{prof}m.{formato}"
                )
                if formato == "npz":
                    np.savez_compressed(
                        fn,
                        t_h=t_h,
                        Wdiff=w_diff,
                        freq_cph=espectros[(label, k)][0],
                        PSD=espectros[(label, k)][1]
                    )
                elif formato == "npy":
                    np.save(fn, {
                        "t_h": t_h,
                        "Wdiff": w_diff,
                        "freq_cph": espectros[(label, k)][0],
                        "PSD": espectros[(label, k)][1]
                    })
                else:
                    raise ValueError("formato debe ser 'npz' o 'npy'")

    plt.xlabel("Tiempo (h)")
    plt.ylabel("ΔW (m s⁻¹)")
    plt.title("ΔW (bahía – sin-bahía) en varias estaciones\n" +
              f"Desde {tmin_horas} h, profundidades: {dep_lbl[0]} & {dep_lbl[1]}")
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize="small")
    plt.tight_layout()
    plt.show()

    # ————————— Figura 2: espectros (todas las estaciones juntas) —————————
    plt.figure(figsize=(8, 5))
    plt.yscale("log", base=10)
    for (i_st, j_st, label, color) in stations:
        for k in dep_idx:
            f_cph, Psd = espectros[(label, k)]
            prof = abs(z_vals[k])
            ls = estilo_por_nivel[k]
            plt.plot(
                f_cph,
                Psd,
                color=color,
                linestyle=ls,
                linewidth=1.3,
                label=f"{label} @ {prof:.0f} m"
            )

    plt.xlim(0, 0.8)
    plt.ylim(1e-21, 1e-10)  # ajustar según necesites
    plt.axvline(0.303356, ls="--", lw=0.8, color="k", label="Seiche")
    plt.axvline(0.04, ls="--", lw=0.8, color="gray", label="Coriolis")
    plt.axvline(5.8, ls="--", lw=0.8, color="gray", label="N Brunt-Vaisala")
    plt.xlabel("Frecuencia (ciclos/hora)")
    plt.ylabel("PSD [(m s⁻¹)² / cph]")
    plt.title("Espectro de ΔW en varias estaciones")
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize="small", ncol=2)
    plt.tight_layout()
    #plt.xlim(0.1, 0.8)
    #plt.ylim(min(10e-10, np.min([Psd for _, Psd in espectros.values()])), 1e-2)
    plt.show()

    return {"t_h": t_h, "espectros": espectros}


# %%
depth_levels = [100, 400]  # en metros (interpretará como |z|=100 y |z|=400)
resultados = analizar_w_y_espectro_multistation_dosprof(
    nc_bay        = nc_bay,
    nc_nobay      = nc_nobay,
    time          = time,
    stations      = stations,
    depth_levels  = depth_levels,
    tmin_horas    = 60.0,             # o el valor que quieras
    save_dir      = "salidas_Wdiff", # carpeta donde guardar `.npz`, si la deseas
    escenario_tag = "miEscenario",
    formato       = "npy"
)

# %%
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import detrend, get_window
import os

def analizar_w_y_espectro_multistation_dosprof(
    nc_bay,
    nc_nobay,
    time,
    stations: list,
    depth_levels: list,
    *,
    tmin_horas: float = 0.0,
    save_dir: str = None,
    escenario_tag: str = "escenario",
    formato: str = "npz",
    var_name: str = "W",
    depth_coord_name: str = "Z"
):
    # 1) Tiempo y recorte
    t = np.asarray(time, float)
    tmin_seg = tmin_horas * 3600.0
    idx0 = np.where(t >= tmin_seg)[0][0] if np.any(t >= tmin_seg) else 0
    t_cut = t[idx0:]
    t_h = t_cut / 3600.0

    # 2) Profundidades -> índices
    z_vals = np.asarray(nc_bay.variables[depth_coord_name][:], float)
    z_dim = len(z_vals)
    dep_idx, dep_lbl = [], []
    for d in depth_levels:
        if isinstance(d, int) and 0 <= d < z_dim:
            k = d
        else:
            k = int(np.argmin(np.abs(z_vals + abs(d))))
        dep_idx.append(k)
        dep_lbl.append(f"{abs(z_vals[k]):.0f} m")
    if len(dep_idx) != 2:
        raise ValueError("depth_levels debe tener exactamente dos niveles")

    niveles_ordenados = sorted(
        [(k, lbl) for k, lbl in zip(dep_idx, dep_lbl)],
        key=lambda x: abs(z_vals[x[0]])
    )
    estilo_por_nivel = {
        niveles_ordenados[0][0]: "-",  # superficial
        niveles_ordenados[1][0]: ":"   # profundo
    }

    espectros_dB = {}

    # 3) Serie temporal (igual que antes)
    plt.figure(figsize=(8, 5))
    for (i_st, j_st, label, color) in stations:
        for k in dep_idx:
            w_b = np.array(nc_bay.variables[var_name][:, k, j_st, i_st], float)
            w_n = np.array(nc_nobay.variables[var_name][:, k, j_st, i_st], float)
            w_diff = w_b[idx0:] - w_n[idx0:]

            ls = estilo_por_nivel[k]
            leyenda = f"{label} @ {abs(z_vals[k]):.0f} m"
            plt.plot(
                t_h,
                w_diff,
                color=color,
                linestyle=ls,
                linewidth=1.2,
                label=leyenda
            )

            # FFT y conversión a dB
            dt  = t_cut[1] - t_cut[0] if len(t_cut) > 1 else 1.0   # segundos
            N   = len(w_diff)
            win = get_window('hann', N, fftbins=True)
            U_w = float((win**2).sum())
            w_dt = detrend(w_diff) * win
            Y    = np.fft.rfft(w_dt)
            PSD  = (np.abs(Y)**2) / (U_w * (1.0 / dt)) * 3600.0
            PSD_dB = 10.0 * np.log10(PSD + 1e-30)
            espectros_dB[(label, k)] = (np.fft.rfftfreq(N, d=dt) * 3600.0, PSD_dB)

            # Guardado en disco (si se pide), en dB:
            if save_dir:
                os.makedirs(save_dir, exist_ok=True)
                prof = int(abs(z_vals[k]))
                fn = os.path.join(
                    save_dir,
                    f"{escenario_tag}_Wdiff_{label}_{prof}m.{formato}"
                )
                if formato == "npz":
                    np.savez_compressed(
                        fn,
                        t_h=t_h,
                        Wdiff=w_diff,
                        freq_cph=espectros_dB[(label, k)][0],
                        PSD_dB=espectros_dB[(label, k)][1]
                    )
                elif formato == "npy":
                    np.save(fn, {
                        "t_h": t_h,
                        "Wdiff": w_diff,
                        "freq_cph": espectros_dB[(label, k)][0],
                        "PSD_dB": espectros_dB[(label, k)][1]
                    })
                else:
                    raise ValueError("formato debe ser 'npz' o 'npy'")

    plt.xlabel("Tiempo (h)")
    plt.ylabel("ΔW (m s⁻¹)")
    plt.title(
        "ΔW (bahía – sin-bahía) en varias estaciones\n" +
        f"Desde {tmin_horas} h, profundidades: {dep_lbl[0]} & {dep_lbl[1]}"
    )
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize="small")
    plt.tight_layout()
    plt.show()

    # 4) Espectros en decibelios (eje Y en dB)
    plt.figure(figsize=(8, 5))
    for (i_st, j_st, label, color) in stations:
        for k in dep_idx:
            freq_cph, PSD_dB = espectros_dB[(label, k)]
            prof = abs(z_vals[k])
            ls = estilo_por_nivel[k]
            plt.plot(
                freq_cph,
                PSD_dB,
                color=color,
                linestyle=ls,
                linewidth=1.3,
                label=f"{label} @ {prof:.0f} m"
            )

    plt.xlim(0, 0.8)

    plt.axvline(0.303356, ls="--", lw=0.8, color="k", label="Seiche")
    plt.axvline()
    plt.xlabel("Frecuencia (ciclos/hora)")
    plt.ylabel("PSD (dB re 1)")
    plt.title("Espectro de ΔW en varias estaciones (escala dB)")
    plt.grid(True, alpha=0.3, which="both", linestyle="--", linewidth=0.5)
    plt.legend(fontsize="small", ncol=2)
    plt.tight_layout()
    plt.show()

    return {"t_h": t_h, "espectros_dB": espectros_dB}


# %%
depth_levels = [100, 400]  # en metros (interpretará como |z|=100 y |z|=400)
resultados = analizar_w_y_espectro_multistation_dosprof(
    nc_bay        = nc_bay,
    nc_nobay      = nc_nobay,
    time          = time,
    stations      = stations,
    depth_levels  = depth_levels,
    tmin_horas    = 0.0,                     # comienzan desde t=0 h
    save_dir      = "salidas_Wdb",           # carpeta donde se guardan los .npz
    escenario_tag = "2layer",           # prefijo para los archivos de salida
    formato       = "npy",                   # “npz” o “npy”
    var_name      = "W",                     # si tu variable vertical fuera distinta
    depth_coord_name = "Z"                   # nombre de la coordenada vertical en tu netCDF
)

# %%
import numpy as np
import matplotlib.pyplot as plt
import cmocean as cmo

def hovmoller_diff_multistation(
    nc_bay,
    nc_nobay,
    gr,
    stations: list,
    varname: str = 'W',
    hours_offset: float = 0.0,
    cmap = cmo.cm.balance,
    vmin: float = None,
    vmax: float = None,
    title_prefix: str = ''
):
    """
    Dibuja diagramas de Hovmöller de la diferencia (bahía – sin bahía)
    para múltiples estaciones (en paralelo).

    Parameters
    ----------
    nc_bay      : handler NetCDF (MITgcm) de la simulación con bahía.
    nc_nobay    : handler NetCDF (MITgcm) de la simulación sin bahía.
    gr          : handler NetCDF de la malla (solo se usa para extraer 'RC').
    stations    : lista de tuplas (i_st, j_st, etiqueta, color). Ejemplo:
                  [(iA, jA, 'A', 'red'), (iB, jB, 'B', 'blue'), ...]
    varname     : nombre de la variable 3-D (por defecto 'W').
    hours_offset: horas a descartar al inicio (spin-up).
    cmap        : colormap a usar en todos los subplots.
    vmin, vmax  : límites de la escala de colores. Si ambos son None,
                  se calculan automáticamente (se simetriza vmin = -vmax).
    title_prefix: texto adicional que aparecerá antes de “Hovmöller” en cada título.
    
    Returns
    -------
    fig, axes : Matplotlib figure y lista de axes, uno por estación.
    """

    # 1) Convertir vector de tiempo a horas y determinar el índice de recorte
    t_all = nc_bay.variables['T'][:] / 3600.0   # ya en horas
    if hours_offset > 0:
        idx0 = np.where(t_all >= hours_offset)[0]
        idx0 = idx0[0] if idx0.size > 0 else 0
    else:
        idx0 = 0
    t = t_all[idx0:]                            # tiempo recortado, en horas

    # 2) Extraer coordenada vertical (profundidades) una sola vez
    RC = gr.variables['RC'][:]                  # array 1D de profundidades (negativas)
    # invertimos RC abajo luego, pero por ahora lo guardamos completo

    # 3) Si vmin/vmax no fueron dados, los calculamos sobre todas las estaciones
    if (vmin is None) or (vmax is None):
        max_abs = 0.0
        for (i_st, j_st, label, color) in stations:
            # extraemos W en (time, z, j, i) para ambas corridas
            data_bay   = nc_bay.variables[varname][:, :, j_st, i_st]
            data_nobay = nc_nobay.variables[varname][:, :, j_st, i_st]
            diff_full  = data_bay - data_nobay      # (time, z)
            diff_cut   = diff_full[idx0:, :]        # recorte temporal
            m = np.nanmax(np.abs(diff_cut))
            if m > max_abs:
                max_abs = m
        vmax = max_abs
        vmin = -max_abs

    # 4) Preparamos la figura con n subplots horizontales
    n = len(stations)
    fig, axes = plt.subplots(
        nrows=1,
        ncols=n,
        figsize=(4*n, 5),
        sharey=True
    )

    # Si hay una sola estación, axes podría no ser array. Forzamos lista:
    if n == 1:
        axes = [axes]

    # 5) Loop sobre estaciones para calcular y graficar cada Hovmöller
    for ax, (i_st, j_st, label, color) in zip(axes, stations):
        # 5.1) Extraer la serie 2D (tiempo, profundo) de W para bahía y sin bahía
        data_bay   = nc_bay.variables[varname][:, :, j_st, i_st].astype(float)
        data_nobay = nc_nobay.variables[varname][:, :, j_st, i_st].astype(float)
        diff_full  = data_bay - data_nobay          # shape: (nt, nz)
        diff_cut   = diff_full[idx0:, :]            # recorte a partir de idx0

        # 5.2) Graficar pcolormesh: eje X = t, eje Y = RC, datos = diff_cut.T
        mesh = ax.pcolormesh(
            t,                     # eje X en horas
            RC,                    # eje Y en metros (negativos)
            diff_cut.T,            # (z, t) → transpuesta
            cmap=cmap,
            vmin=vmin, vmax=vmax,
            shading='auto'
        )

        # 5.3) Anotaciones y formato del subplot
        ax.set_title(f"{title_prefix} Hovmöller @ Est. {label} (i={i_st}, j={j_st})", 
                     color=color)
        ax.set_xlabel("Tiempo (h)")
        ax.invert_yaxis()  # para que la “profundidad” aumente hacia abajo

        # Si es el primer subplot, añadimos etiqueta de profundidad (eje Y)
        if ax is axes[0]:
            ax.set_ylabel("Profundidad (m)")

        # Dibujar una línea horizontal punteada en RC=0 (nivel superficial), opcional:
        ax.axhline(0.0, color='k', linestyle='--', linewidth=0.5)

    # 6) Ajustar la colorbar una sola para toda la figura
    cbar = fig.colorbar(mesh, ax=axes, orientation='vertical', fraction=0.015, pad=0.02)
    cbar.set_label(f"{varname} (bahía – sin bahía)")

    plt.tight_layout()
    plt.show()

    return fig, axes


# %%
# Llamada a la función:
fig, axes = hovmoller_diff_multistation(
    nc_bay       = nc_bay,
    nc_nobay     = nc_nobay,
    gr           = gr_bay,
    stations     = stations,
    varname      = 'W',
    hours_offset = 2.5,             # descartar primeras 2.5 horas de spin-up
    cmap         = cmo.cm.balance,   # o cualquier otro cmap
    title_prefix = "2layer"    # texto opcional antes de “Hovmöller”
)

# %%
import numpy as np
import matplotlib.pyplot as plt
import cmocean as cmo

def hovmoller_diff(
        nc_bay,
        nc_nobay,
        gr,
        station,
        varname='W',
        hours_offset=0.0,
        cmap=cmo.cm.balance,
        vmin=None,
        vmax=None,
        title_prefix=''
):
    """
    Diagrama de Hovmöller de la diferencia (bahía – sin bahía)
    en una estación puntual, con líneas punteadas
    cerca de 100 m y 400 m.

    Parámetros
    ----------
    nc_bay      : dataset MITgcm con la simulación con bahía.
    nc_nobay    : dataset MITgcm con la simulación sin bahía.
    gr          : dataset de malla (para RC).
    station     : tuple (j, i) índices de la estación.
    varname     : str   nombre de la variable 3-D (default 'W').
    hours_offset: float horas a descartar al inicio (spin-up).
    cmap        : matplotlib colormap.
    vmin, vmax  : límites de la escala; si uno es None se calcula automático
                 y se hace simétrico alrededor de 0.
    title_prefix: str   texto adicional para el título.
    """

    # 1) Índices y recorte en tiempo
    j, i = station
    t_all = nc_bay.variables['T'][:] / 3600.0   # convertir a horas
    if hours_offset > 0:
        idxs = np.where(t_all >= hours_offset)[0]
        idx0 = idxs[0] if idxs.size > 0 else 0
    else:
        idx0 = 0
    t = t_all[idx0:]  # tiempo recortado

    # 2) Serie de la variable en la estación
    data_bay   = nc_bay.variables[varname][:, :, j, i]     # shape (nt, nz)
    data_nobay = nc_nobay.variables[varname][:, :, j, i]   # shape (nt, nz)
    data_diff  = data_bay - data_nobay                      # (nt, nz)
    data_diff  = data_diff[idx0:, :]                        # recorte temporal

    # 3) Límites de color
    if (vmin is None) or (vmax is None):
        m = np.nanmax(np.abs(data_diff))
        vmax = m
        vmin = -m

    # 4) Coordenada vertical (profundidades) y búsqueda de niveles próximos a 100 m y 400 m
    RC = gr.variables['RC'][:]  # array 1D de profundidades (negativas)
    # Hallar índice cuya profundidad esté más cerca de –100 m, y de –400 m:
    idx_100 = int(np.argmin(np.abs(RC + 100.0)))
    idx_400 = int(np.argmin(np.abs(RC + 400.0)))
    z_100 = RC[idx_100]
    z_400 = RC[idx_400]

    # 5) Figura y Hovmöller
    fig, ax = plt.subplots(figsize=(9, 5))

    pcm = ax.pcolormesh(
        t,                     # eje X (tiempo en horas)
        RC,                    # eje Y (profundidad en metros negativos)
        data_diff.T,           # (nz, nt)
        cmap=cmap,
        vmin=vmin, vmax=vmax,
        shading='auto'
    )

    # 6) Dibujar líneas punteadas en los niveles hallados
    ax.hlines(
        z_100,
        xmin=t.min(),
        xmax=t.max(),
        colors='white',
        linestyles='--',
        linewidth=1.0,
        label=f"≈ 100 m (z={z_100:.1f} m)"
    )
    ax.hlines(
        z_400,
        xmin=t.min(),
        xmax=t.max(),
        colors='white',
        linestyles='--',
        linewidth=1.0,
        label=f"≈ 400 m (z={z_400:.1f} m)"
    )

    # 7) Formato adicional
    cbar = fig.colorbar(pcm, ax=ax, label=f'{varname} (bahía – sin bahía)')
    ax.set_xlabel('Tiempo (h)')
    ax.set_ylabel('Profundidad (m)')
    ax.set_title(f'{title_prefix} Hovmöller {varname}_diff — estación (j={j}, i={i})')
    #ax.invert_yaxis()  # para que profundidades “crezcan hacia abajo”

    # 8) Solo agregamos la leyenda de las líneas punteadas
    ax.legend(loc='upper right', fontsize='small')

    plt.tight_layout()
    plt.show()

    return fig, ax


# %%
# Iteramos y generamos una figura independiente para cada estación
for (i_st, j_st, label, color) in stations:
    prefijo = f"Estación {label} — "

    fig, ax = hovmoller_diff(
        nc_bay       = nc_bay,
        nc_nobay     = nc_nobay,
        gr           = gr_bay,
        station      = (j_st, i_st),
        varname      = 'W',
        hours_offset = 2.5,           # por ejemplo
        cmap         = cmo.cm.balance,
        vmin         = -1e-6,
        vmax         = 1e-6,
        title_prefix = prefijo
    )

    # Reescribimos el color del título para que destaque
    ax.set_title(prefijo + f"Hovmöller W_diff", color=color)

    # Guardamos cada figura en disco
    nombre_png = f"hovmoller_{label}.png"
    fig.savefig(nombre_png, dpi=200, bbox_inches='tight')
    plt.close(fig)

# %%
# Estación C: índices (iC, jC) y color/label
# Estación C: misma X central, pero 100 celdas más al norte, color verde lima
iC, jC = i_centro, j_centro - radio    # Reemplaza con los índices correctos para tu malla
station_C = (jC, iC)  # hovmoller_diff espera (j, i)
label_C = 'C'
color_C = 'lime'
# -------------------------------------------------------------------
# 3. Recorrer cada escenario y dibujar Hovmöller en estación C
# -------------------------------------------------------------------
for esc_name, esc_path in scenarios.items():
    print(f"\nProcesando Escenario: {esc_name}")

    # 3.a) Cargar archivo NetCDF correspondiente
    bay_dir   = esc_path / 'run_expand'       / 'mnc_00*'
    nobay_dir = esc_path / 'run_expand_nobay' / 'mnc_00*'
    datos = cargar_datos_mitgcm(bay_dir, nobay_dir, use_wildcard=True)

    nc_bay   = datos['nc_bay']
    nc_nobay = datos['nc_nobay']
    gr       = datos['gr_bay']

    # 3.b) Llamar a hovmoller_diff para estación C
    hovmoller_diff(
        nc_bay       = nc_bay,
        nc_nobay     = nc_nobay,
        gr           = gr,
        station      = station_C,
        varname      = 'W',
        hours_offset = 0.0,
        cmap         = cmo.cm.balance,
        vmin         = -3e-7,
        vmax         = 3e-7,
        title_prefix = f"{esc_name} – "
    )

    # 3.c) Cerrar y eliminar para no agotar descriptores
    try:
        nc_bay.close()
    except:
        pass
    try:
        nc_nobay.close()
    except:
        pass
    try:
        gr.close()
    except:
        pass

    del nc_bay, nc_nobay, gr, datos
    gc.collect()

# %%
# Estación C: índices (iC, jC) y color/label
# Estación C: misma X central, pero 100 celdas más al norte, color verde lima
iC, jC = i_centro, j_centro - radio    # Reemplaza con los índices correctos para tu malla
station_C = (jC, iC)  # hovmoller_diff espera (j, i)
label_C = 'C'
color_C = 'lime'
# -------------------------------------------------------------------
# 3. Recorrer cada escenario y dibujar Hovmöller en estación C
# -------------------------------------------------------------------
for esc_name, esc_path in scenarios.items():
    print(f"\nProcesando Escenario: {esc_name}")

    # 3.a) Cargar archivo NetCDF correspondiente
    bay_dir   = esc_path / 'run_expand'       / 'mnc_00*'
    nobay_dir = esc_path / 'run_expand_nobay' / 'mnc_00*'
    datos = cargar_datos_mitgcm(bay_dir, nobay_dir, use_wildcard=True)

    nc_bay   = datos['nc_bay']
    nc_nobay = datos['nc_nobay']
    gr       = datos['gr_bay']

    # 3.b) Llamar a hovmoller_diff para estación C
    hovmoller_diff(
        nc_bay       = nc_bay,
        nc_nobay     = nc_nobay,
        gr           = gr,
        station      = station_C,
        varname      = 'W',
        hours_offset = 0.0,
        cmap         = cmo.cm.balance,
        vmin         = -3e-7,
        vmax         = 3e-7,
        title_prefix = f"{esc_name} – "
    )

    # 3.c) Cerrar y eliminar para no agotar descriptores
    try:
        nc_bay.close()
    except:
        pass
    try:
        nc_nobay.close()
    except:
        pass
    try:
        gr.close()
    except:
        pass

    del nc_bay, nc_nobay, gr, datos
    gc.collect()

# %% [markdown]
# ## Anomalias de temperatura potencial

# %%
from MIT_DatProcesW import guardar_theta_anoma_npz_escenario_unico, plot_theta_anom_hov_from_npz
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib.pyplot as plt
# Rutas base: ajusta a tu sistema
base_linear = Path("/Volumes/Esteban_SSD/Maestría/MITgcm/verification")
base_ivan = Path("/Volumes/KINGSTON/Esteban/MITgcm/verification")

scenarios = {
    'realistic': base_ivan / 'BayIW_Rectan',
    'linear'   : base_linear / 'BayIW_Rectan_linear',
    '2layer'   : base_ivan / 'BayIW_Rectan_2layer',
    # añade más aquí si quieres
}
bay_dir   = 'run_expand/mnc_00*'
nobay_dir = 'run_expand_nobay/mnc_00*'

# Guardar anomalías para 'linear', usando Δ(bay−nobay) antes de restar tRef:
npz_anom = guardar_theta_anoma_npz_escenario_unico(
    scenario_label="linear",
    outdir_bay=Path(scenarios['linear']) / bay_dir,
    outdir_nobay=Path(scenarios['linear']) / nobay_dir,
    varname='Temp',
    source="diff",                # o "bay" / "nobay"
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    j_centro=315,
    radio=50,
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc")
)

# Escenario '2layer':
npz_anom_2layer = guardar_theta_anoma_npz_escenario_unico(
    scenario_label="2layer",
    outdir_bay=Path(scenarios['2layer']) / bay_dir,
    outdir_nobay=Path(scenarios['2layer']) / nobay_dir,
    varname='Temp',
    source="diff",                # o "bay" / "nobay"
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    j_centro=315,
    radio=50,
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc")
)

# Visualizar estación A
plot_theta_anom_hov_from_npz(npz_anom, station="A")


# %%
plot_theta_anom_hov_from_npz(npz_anom, station="B")
plot_theta_anom_hov_from_npz(npz_anom, station="C")
plot_theta_anom_hov_from_npz(npz_anom, station="Seiche")
plot_theta_anom_hov_from_npz(npz_anom, station="Seiche2")
plot_theta_anom_hov_from_npz(npz_anom, station="Omega")
plot_theta_anom_hov_from_npz(npz_anom, station="Gamma")

# %%
# 1) Hovmöller ajustando vmin/vmax
plot_theta_anom_hov_from_npz(
    "npz_out/linear_hovThetaAnom_diff_Temp.npz",
    station="A",
    vmin=-0.001, vmax=0.001,     # límites fijos
    #symmetric=True           # fuerza simetría; opcional
)

# Estacion B 
plot_theta_anom_hov_from_npz(
    "npz_out/linear_hovThetaAnom_diff_Temp.npz",
    station="B",
    vmin=-0.001, vmax=0.001,
)

# 2) Hovmöller para escenario 'lineal', estación omega
plot_theta_anom_hov_from_npz(
    "npz_out/linear_hovThetaAnom_diff_Temp.npz",
    station="Omega",
    vmin=-0.001, vmax=0.001,
)

# 3) Hovmöller para escenario 'lineal', estación gamma
plot_theta_anom_hov_from_npz(
    "npz_out/linear_hovThetaAnom_diff_Temp.npz",
    station="Gamma",
    vmin=-0.001, vmax=0.001,
)

# 4) Hovmöller para escenario 'lineal', estación C
plot_theta_anom_hov_from_npz(
    "npz_out/linear_hovThetaAnom_diff_Temp.npz",
    station="C",
    vmin=-0.001, vmax=0.001,
)




# %%


# %%
# 2) Evolución + espectros comparando escenarios a 110 m
scenario_npz_map = {
    "linear":    "npz_out/linear_hovThetaAnom_diff_Temp.npz",
    "realistic": "npz_out/realistic_hovThetaAnom_diff_Temp.npz",
    "2layer":    "npz_out/2layer_hovThetaAnom_diff_Temp.npz",
}

plot_anom_timeseries_and_spectrum_across_scenarios(
    scenario_npz_map,
    station="A",
    depth_m=110.0,
    detrend_series=True,
    apply_hann=True,
    freq_cph_max=0.8,
    seiche_freq_cph=0.303356
)

# %%
npz_anom_2laye = guardar_theta_anoma_npz_escenario_unico(
    scenario_label="2layer",
    outdir_bay=Path(scenarios['2layer']) / bay_dir,
    outdir_nobay=Path(scenarios['2layer']) / nobay_dir,
    varname='Temp',
    source="diff",                # o "bay" / "nobay"
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    j_centro=315,
    radio=50,
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc")
)

npz_anom_realistic = guardar_theta_anoma_npz_escenario_unico(
    scenario_label="realistic",
    outdir_bay=Path(scenarios['realistic']) / bay_dir,
    outdir_nobay=Path(scenarios['realistic']) / nobay_dir,
    varname='Temp',
    source="diff",                # o "bay" / "nobay"
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    j_centro=315,
    radio=50,
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc")
)


# %%
from MIT_DatProcesW import plot_anom_timeseries_and_spectrum_all_stations
# Comparar todas las estaciones del escenario 'linear' a 110 m
fig, (ax_ts, ax_sp) = plot_anom_timeseries_and_spectrum_all_stations(
    npz_path="npz_out/linear_hovThetaAnom_diff_Temp.npz",
    depth_m=110.0,
    detrend_series=True,
    apply_hann=True,
    symmetric_ylim=True,
    freq_cph_max=0.8,
    seiche_freq_cph=0.303356,
    vspan=None,                       # p.ej. (100, 150) para sombrear esa ventana
    savepath=None                     # p.ej. "fig_linear_110m.png"
)

# Y para otro escenario:
plot_anom_timeseries_and_spectrum_all_stations(
    npz_path="npz_out/realistic_hovThetaAnom_diff_Temp.npz",
    depth_m=110.0
)

#2layer
plot_anom_timeseries_and_spectrum_all_stations(
    npz_path="npz_out/2layer_hovThetaAnom_diff_Temp.npz",
    depth_m=110.0
)


# %%
from MIT_DatProcesW import guardar_theta_anoma_npz_escenario_unico, plot_theta_anom_hov_from_npz
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib.pyplot as plt
import json
import numpy as np
from scipy.signal import detrend
import matplotlib.pyplot as plt


# %%
npz_path="npz_out/linear_hovThetaAnom_diff_Temp.npz"
d = np.load(npz_path, allow_pickle=True)
t = d['t_horas']      # tiempo en horas
RC  = d["RC"]            # (nz,)
A3  = d["anom"] # (nt, nz, nstations)
labs= [str(x) for x in d["labels"]]
meta= json.loads(str(d["meta_json"]))
k = labs.index("Omega")  # estación C
label = labs[k]

# %%
#Z=A3[:, :, "Omega"]  # Estación C (índice 2)
#Estacion Omega
Z = A3[:, :, k]  # Estación C (índice 2)
title_prefix= "linear – Estación C – "

# %%
# Aplica detrend a lo largo del eje 0 (tiempo)
theta_detr = detrend(Z, axis=0, type="linear")  # mismo shape (nt, nz)


# %%
fig, ax = plt.subplots(figsize=(9,5))
pcm = ax.pcolormesh(t, RC, theta_detr.T, vmin=-0.033, vmax=0.033, shading='auto')
cbar = fig.colorbar(pcm, ax=ax, label=f"Anomalía {meta.get('var','Temp')} (°C)")
ax.set_xlabel("Tiempo (h)")
ax.set_ylabel("Profundidad (m)")
ax.set_title(f"{title_prefix} Anomalía {meta.get('var','Temp')} — {meta.get('scenario','')} • est. {label} • fuente={meta.get('source','')}")
plt.tight_layout()
plt.show()

# %%
#Maximo y minimo
Z_max = np.nanmax(Z)
Z_min = np.nanmin(Z)
print(f"Maximo: {Z_max}, Minimo: {Z_min}")


# %%
Z.shape

# %%
for i in range(Z.shape[1]):
    plt.figure(figsize=(8,4))    
    plt.plot(t, Z[:, i])  # Ejemplo: perfil a la profundidad del índice 10
    plt.xlabel("Tiempo (h)")
    plt.ylabel(f"Anomalía {meta.get('var','Temp')} (°C) a {RC[10]:.1f} m")
    plt.title(f"{title_prefix} Anomalía {meta.get('var','Temp')} a {RC[i]:.1f} m — est. {label}")
    plt.grid()
    plt.show()

# %% [markdown]
# ## Animacion corte vertical Temp anoma

# %%
Z.shape

# %%
from pathlib import Path
from MIT_DatProcesW import guardar_seccion_temp_anom_npz, animar_seccion_temp_anom_desde_npz

bay_dir   = 'run_expand/mnc_00*'
nobay_dir = 'run_expand_nobay/mnc_00*'

# 1) Guardar sección (y,z) a i = i_Gamma, desde j_Gamma hacia el borde
npz_sec = guardar_seccion_temp_anom_npz(
    scenario_label="linear",
    outdir_bay=Path(scenarios['linear']) / bay_dir,
    outdir_nobay=Path(scenarios['linear']) / nobay_dir,
    varname="Temp",
    orient="yz",
    start_station_label="Gamma",
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    RC_cut=-500.0,          # opcional
    lateral_len=None        # o por ejemplo 400
)

# 2) Animar con tus límites de color
animar_seccion_temp_anom_desde_npz(
    npz_sec,
    outname="anim_linear_secYZ_gamma.mp4",
    vmin=-0.01, vmax=0.01,
    fps=2
)


# %%
from MIT_DatProcesW import animar_anomalia_section_simple
animar_anomalia_section_simple(
    "npz_out/linear_secThetaAnom_yz_Gamma.npz",
    outname="anim_linear_simple.mp4",
    vmin=-0.01, vmax=0.01, fps=2
)

# %%
# 1) Guardar sección (y,z) a i = i_Gamma, desde j_Gamma hacia el borde
npz_sec = guardar_seccion_temp_anom_npz(
    scenario_label="2layer",
    outdir_bay=Path(scenarios['2layer']) / bay_dir,
    outdir_nobay=Path(scenarios['2layer']) / nobay_dir,
    varname="Temp",
    orient="yz",
    start_station_label="Gamma",
    tmin_horas=0.0,
    save_dir=Path("./npz_out"),
    stage_patterns=("state.0000000000.t*.nc","state.0000007200.t*.nc"),
    RC_cut=-500.0,          # opcional
    lateral_len=None        # o por ejemplo 400
)

# 2) Animar con tus límites de color
animar_seccion_temp_anom_desde_npz(
    npz_sec,
    outname="anim_2layer_secYZ_gamma.mp4",
    vmin=-0.01, vmax=0.01,
    fps=2
)

# %%



