# Modos Verticales de Ondas Internas — Fundamento Teórico

Este documento describe las ecuaciones utilizadas en `modos_verticales_IW.ipynb` para calcular los modos verticales de ondas internas bajo dos enfoques: estratificación en dos capas y estratificación continua.

---

## 1. Modo baroclínico de dos capas (Cushman-Roisin 2005)

### Configuración

El océano se divide en dos capas homogéneas de densidad $\rho_1$ (capa superior, espesor $H_1$) y $\rho_2 > \rho_1$ (capa inferior, espesor $H_2$), con profundidad total $H = H_1 + H_2$.

### Gravedad reducida

La diferencia de densidad entre capas se parametriza como la **gravedad reducida**:

$$g' = g \frac{\rho_2 - \rho_1}{\rho_0}$$

donde $\rho_0 = \frac{1}{2}(\rho_1 + \rho_2)$ es la densidad de referencia y $g = 9.81\ \text{m s}^{-2}$.

### Velocidad de fase del modo baroclínico

La velocidad de fase de la onda interna baroclínica de primer modo es:

$$c = \sqrt{\frac{g' H_1 H_2}{H_1 + H_2}}$$

Esta expresión proviene de resolver la ecuación de ondas interfaciales en un sistema de dos capas con condición de fondo rígido y superficie libre (o tapa rígida), resultando en el único modo propagante no barotropo (Cushman-Roisin & Beckers, 2011, cap. 16).

### Estructura vertical $\phi(z)$

El modo baroclínico único tiene estructura vertical:

$$\phi(z) = \begin{cases} +1 & z \in [0,\ H_1] \\ -H_1/H_2 & z \in [H_1,\ H] \end{cases}$$

La constante $-H_1/H_2$ garantiza promedio vertical nulo:

$$\int_0^H \phi(z)\,\mathrm{d}z = H_1 \cdot 1 + H_2 \cdot \left(-\frac{H_1}{H_2}\right) = 0$$

---

## 2. Modos verticales en estratificación continua (problema de Sturm-Liouville)

### Ecuación de Taylor-Goldstein (forma simplificada)

Para un océano estratificado en reposo con frecuencia de flotación $N(z)$, la perturbación de velocidad vertical $W(z)$ de un modo normal satisface el **problema de Sturm-Liouville**:

$$\frac{\mathrm{d}}{\mathrm{d}z}\!\left(\frac{1}{N^2(z)}\frac{\mathrm{d}W}{\mathrm{d}z}\right) + \frac{1}{c^2}\,W = 0$$

con condiciones de contorno de **velocidad vertical nula** en superficie y fondo:

$$W(0) = 0, \qquad W(-H) = 0$$

Los autovalores $\lambda_n = 1/c_n^2$ determinan las **velocidades de fase** $c_n$ de cada modo $n$, y las autofunciones $W_n(z)$ son los **modos verticales** de velocidad vertical.

> **Nota de signo:** $z$ aumenta hacia arriba ($z=0$ en superficie, $z=-H$ en el fondo). La profundidad positiva hacia abajo se denota $z_d = -z$.

### Frecuencia de flotación $N^2$

A partir de un perfil de densidad $\rho(z_d)$ (obtenido del campo `rho.nc` en la región profunda del dominio en $t=0$):

$$N^2(z_d) = \frac{g}{\rho_0}\frac{\mathrm{d}\rho}{\mathrm{d}z_d}$$

donde $z_d$ crece hacia abajo. En una columna estable $\mathrm{d}\rho/\mathrm{d}z_d > 0$ y $N^2 > 0$.

Se aplica un **piso** $N^2_{\min} = 10^{-8}\ \mathrm{s}^{-2}$ para evitar singularidades numéricas en zonas casi homogéneas.

### Discretización numérica

Con $n$ niveles verticales $z_1 < z_2 < \cdots < z_n$ (profundidades $z_d$), definiendo $p_i = 1/N^2(z_i)$ e imponiendo $W_1 = W_n = 0$, el problema en los nodos interiores $i = 2,\ldots,n-1$ se discretiza como:

$$-\frac{p_{i-\tfrac{1}{2}}}{\Delta z_m}\,W_{i-1} + \left(\frac{p_{i-\tfrac{1}{2}}}{\Delta z_m} + \frac{p_{i+\tfrac{1}{2}}}{\Delta z_p}\right)W_i - \frac{p_{i+\tfrac{1}{2}}}{\Delta z_p}\,W_{i+1} = \lambda\,\Delta z_c\,W_i$$

donde:

| Símbolo | Definición |
|---------|-----------|
| $\Delta z_m = z_i - z_{i-1}$ | espaciado por debajo del nodo $i$ |
| $\Delta z_p = z_{i+1} - z_i$ | espaciado por arriba del nodo $i$ |
| $\Delta z_c = \frac{1}{2}(\Delta z_m + \Delta z_p)$ | semisuma (celda del nodo) |
| $p_{i\pm\tfrac{1}{2}} = \frac{1}{2}(p_i + p_{i\pm1})$ | interpolación de $p$ en las caras |

Esto se expresa como el **problema de autovalores generalizado**:

$$\mathbf{A}\,\mathbf{w} = \lambda\,\mathbf{M}\,\mathbf{w}$$

donde $\mathbf{A}$ es la matriz tridiagonal del operador diferencial, $\mathbf{M} = \mathrm{diag}(\Delta z_c)$ es la matriz de masa, y $\lambda = 1/c^2$.

El sistema se resuelve con `scipy.linalg.eigh` (autovalores de matrices simétricas reales), reteniendo únicamente los autovalores positivos. Los autovectores $W_n(z)$ se normalizan por su valor máximo absoluto.

### Velocidades de fase

Ordenando los autovalores de menor a mayor ($\lambda_1 \le \lambda_2 \le \cdots$), las velocidades de fase de los primeros modos son:

$$c_n = \frac{1}{\sqrt{\lambda_n}}, \qquad n = 1, 2, 3, \ldots$$

El **primer modo** ($n=1$) no tiene cruces de cero internos en $W_1(z)$; el modo $n$ tiene $n-1$ cruces internos.

---

## 3. Relación entre modos de $W$ y modos de presión/temperatura

Las autofunciones de velocidad vertical $W_n(z)$ se relacionan con los modos de presión (y temperatura potencial) $\Phi_n(z)$ mediante:

$$\Phi_n(z) = \frac{1}{c_n}\int_z^0 W_n(z')\,\mathrm{d}z'$$

o equivalentemente, en el problema de Sturm-Liouville para la presión $\Phi$:

$$\frac{\mathrm{d}^2\Phi}{\mathrm{d}z^2} + \frac{N^2}{c^2}\,\Phi = 0$$

con $\mathrm{d}\Phi/\mathrm{d}z = 0$ en $z=0$ (superficie libre rígida) y $z=-H$ (fondo).

---

## 4. Parámetros del notebook

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| `g` | $9.81\ \mathrm{m\,s^{-2}}$ | Aceleración gravitacional |
| `rho0_linear` | $999.8\ \mathrm{kg\,m^{-3}}$ | Densidad de referencia (escenarios continuo y lineal) |
| `H1` | $117.52\ \mathrm{m}$ | Espesor capa superior (2-layer) |
| `rho1` | $997.527\ \mathrm{kg\,m^{-3}}$ | Densidad capa superior (2-layer) |
| `rho2` | $998.377\ \mathrm{kg\,m^{-3}}$ | Densidad capa inferior (2-layer) |
| `N2_floor` | $10^{-8}\ \mathrm{s^{-2}}$ | Piso de $N^2$ para estabilidad numérica |
| `nmodes` | $3$ | Número de modos calculados (estratificación continua) |
| `deep_point_xy` | $(30, 30)$ | Punto $(x,y)$ en región profunda para extraer perfil $\rho$ |
| `time_index` | $0$ | Índice temporal para extraer perfil (tiempo $t=0$) |

---

## 5. Archivos de salida (`modes_npz/`)

| Archivo | Contenido |
|---------|-----------|
| `2layer_mode_2layer_CR2005.npz` | $c$, $\phi(z)$, $g'$, $H_1$, $H_2$, $\rho_1$, $\rho_2$ |
| `linear_modes_verticales_rho_xy30_30_t0.npz` | $c_n$, $W_n(z)$, $N^2(z)$, perfil $\rho(z)$ |
| `realistic_modes_verticales_rho_xy30_30_t0.npz` | ídem para estratificación realista |

---

## Referencias

- Cushman-Roisin, B., & Beckers, J.-M. (2011). *Introduction to Geophysical Fluid Dynamics: Physical and Numerical Aspects* (2nd ed.). Academic Press. Cap. 16: Two-layer models.
- Gill, A. E. (1982). *Atmosphere-Ocean Dynamics*. Academic Press. Cap. 6: Normal modes.
- Pedlosky, J. (2003). *Waves in the Ocean and Atmosphere*. Springer. Cap. 3: Internal gravity waves.
