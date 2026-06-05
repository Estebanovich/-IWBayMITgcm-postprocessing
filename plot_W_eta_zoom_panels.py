"""Genera figuras 3x3 (norm. en estación C, contourf) para ΔW y Δη
por cada escenario de estratificación (linear, realistic, 2layer)."""

from MIT_DatProcesW import (
    graficar_zoom_npz_comparativo_escenarios,
    graficar_zoom_npz_norm_estacion_c,
)

COMMON = dict(
    step_frames=60,
    max_cols=3,
    station_label_norm="C",
    xlim=(-300e3, 300e3),
    ylim=(-400e3, 125e3),
    save_fig=True,
    show_fig=False,
)

# ΔW @ z = 110 m  (1 figura por escenario)
graficar_zoom_npz_norm_estacion_c(
    pattern_npz="./npz_out/*_W_zoom_z110m.npz",
    var_tag="W",
    var_label="ΔW",
    var_units="m/s",
    depth_tag="z110m",
    **COMMON,
)

# Δη en superficie (1 figura por escenario)
graficar_zoom_npz_norm_estacion_c(
    pattern_npz="./npz_out/*_Eta_zoom_sfc.npz",
    var_tag="Eta",
    var_label="Δη",
    var_units="m",
    depth_tag="sfc",
    **COMMON,
)

# Δη superficie, ventana 2.5–10 h, mayor frecuencia (cada 1 paso = 15 min)
graficar_zoom_npz_norm_estacion_c(
    pattern_npz="./npz_out/*_Eta_zoom_sfc.npz",
    var_tag="Eta",
    var_label="Δη",
    var_units="m",
    depth_tag="sfc",
    tmin_h=2.5,
    tmax_h=10.0,
    step_frames=3,
    max_cols=3,
    station_label_norm="C",
    xlim=(-300e3, 300e3),
    ylim=(-400e3, 125e3),
    save_fig=True,
    show_fig=False,
)

# Δη superficie, ventana 0–10 h cada 1.25 h → 9 paneles 3x3
# (para visualizar la propagación del seiche barotrópico T≈3.9 h)
graficar_zoom_npz_norm_estacion_c(
    pattern_npz="./npz_out/*_Eta_zoom_sfc.npz",
    var_tag="Eta",
    var_label="Δη",
    var_units="m",
    depth_tag="sfc",
    tmin_h=0.0,
    tmax_h=10.0,
    step_frames=5,           # dt=0.25 h → 5 pasos = 1.25 h
    max_cols=3,
    station_label_norm="C",
    xlim=(-300e3, 300e3),
    ylim=(-400e3, 125e3),
    save_fig=True,
    show_fig=False,
)

# Comparativa unificada: 3 escenarios (filas) × 9 tiempos (cols) en una sola figura
graficar_zoom_npz_comparativo_escenarios(
    pattern_npz="./npz_out/*_Eta_zoom_sfc.npz",
    var_tag="Eta",
    var_label="Δη",
    var_units="m",
    depth_tag="sfc",
    tmin_h=0.0,
    tmax_h=5.0,
    step_frames=5,
    scenario_order=("2layer", "linear", "realistic"),
    station_label_norm="C",
    xlim=(-300e3, 300e3),
    ylim=(-400e3, 125e3),
    transpose=True,
    save_fig=True,
    show_fig=False,
)

# Comparativa Eta ventana 2.5–120 h, paso 60 (Δt=15 h) → 8 cols × 3 filas
graficar_zoom_npz_comparativo_escenarios(
    pattern_npz="./npz_out/*_Eta_zoom_sfc.npz",
    var_tag="Eta",
    var_label="Δη",
    var_units="m",
    depth_tag="sfc",
    tmin_h=2.5,
    tmax_h=120.0,
    step_frames=94,          # dt=0.25 h → 94 pasos ≈ 23.5 h → 6 filas (2.5 → 120 h)
    scenario_order=("2layer", "linear", "realistic"),
    station_label_norm="C",
    xlim=(-300e3, 300e3),
    ylim=(-400e3, 125e3),
    transpose=True,
    save_fig=True,
    show_fig=False,
)
