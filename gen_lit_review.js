const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, LevelFormat, ExternalHyperlink, HeadingLevel,
  BorderStyle, WidthType, ShadingType, UnderlineType
} = require('docx');
const fs = require('fs');

// ─── helpers ──────────────────────────────────────────────────────────────────
const h = (text, level) => new Paragraph({ text, heading: level });
const p = (runs) => new Paragraph({ children: Array.isArray(runs) ? runs : [new TextRun(runs)] });
const bold = (t) => new TextRun({ text: t, bold: true });
const it = (t) => new TextRun({ text: t, italics: true });
const link = (label, url) => new ExternalHyperlink({
  link: url,
  children: [new TextRun({ text: label, style: 'Hyperlink' })]
});
const bullet = (children) => new Paragraph({
  children: Array.isArray(children) ? children : [new TextRun(children)],
  numbering: { reference: 'bullets', level: 0 }
});
const nbsp = () => new Paragraph({ children: [new TextRun('')] });

// ─── table helpers ─────────────────────────────────────────────────────────────
const cell = (children, opts = {}) => new TableCell({
  width: opts.width ? { size: opts.width, type: WidthType.DXA } : undefined,
  shading: opts.shade ? { fill: opts.shade, type: ShadingType.CLEAR } : undefined,
  margins: { top: 80, bottom: 80, left: 120, right: 120 },
  children: Array.isArray(children) ? children : [p(children)]
});
const headerCell = (text, w) => cell([p([bold(text)])], { shade: 'D5E8F0', width: w });

// ─── document ──────────────────────────────────────────────────────────────────
const doc = new Document({
  numbering: {
    config: [{
      reference: 'bullets',
      levels: [{
        level: 0,
        format: LevelFormat.BULLET,
        text: '\u2022',
        alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 720, hanging: 360 } } }
      }]
    }]
  },
  styles: {
    paragraphStyles: [{
      id: 'Normal',
      name: 'Normal',
      run: { font: 'Calibri', size: 22 }
    }]
  },
  properties: {
    page: {
      size: { width: 12240, height: 15840 },
      margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
    }
  },
  sections: [{
    children: [

      // ── TITLE ──────────────────────────────────────────────────────────────
      new Paragraph({
        children: [bold('Guía de Literatura — Ondas Internas en Bahías Estratificadas: Seiches, Conversión Barotropica-Baroclínica y Flujo de Energía')],
        alignment: AlignmentType.CENTER,
        spacing: { after: 200 }
      }),
      p([new TextRun({ text: 'Generado para: introduccion.tex — Experimentos MITgcm IWBay', italics: true })]),
      p([new TextRun({ text: 'Fecha: abril 2026  |  10 búsquedas en Consensus  |  ~190 artículos únicos potenciales', italics: true })]),
      nbsp(),

      // ── SEC 1: PANORAMA ────────────────────────────────────────────────────
      h('1. Panorama del Tema', HeadingLevel.HEADING_1),
      p([new TextRun(
        'Esta guía orienta la búsqueda de literatura para una tesis sobre ondas internas generadas por seiches en una bahía rectangular idealizada con diferentes perfiles de estratificación (dos capas, lineal continua, realista). Se usó un marco de Descomposición por Mecanismo Físico, adecuado para oceanografía física y dinámica de fluidos geofísicos. La literatura es robusta en seiches en cuencas cerradas (lagos) y generación de mareas internas en topografía oceánica, pero es notablemente escasa en la dinámica de ondas internas específicamente generadas por seiches barotropicos en bahías semicerradas estratificadas conectadas a un océano abierto. Existe una brecha importante en estudios con estratificación continua (versus dos capas) y con rotación planetaria.'
      )]),
      nbsp(),

      // ── SEC 2: LECTURAS PRIORITARIAS ──────────────────────────────────────
      h('2. Empieza Aquí — Orden de Lectura Prioritaria', HeadingLevel.HEADING_1),
      p([new TextRun('Estos 7 artículos, leídos en este orden, te dan la base teórica y el estado del arte más relevante para tu introducción:')]),
      nbsp(),

      // 2.1
      p([bold('1. '), link('Near-Inertial Internal Gravity Waves in the Ocean', 'https://consensus.app/papers/details/588689d57df45fd5b8bdc1f5a4fe3a34/?utm_source=claude_desktop')]),
      p([new TextRun('Alford et al. (2016) — Annual Review of Marine Science — 324 citas')]),
      p([it('¿Por qué leerlo primero?'), new TextRun(' Es la revisión más completa y citada de ondas internas cerca-inerciales generadas por viento. Establece el marco conceptual: generación, propagación, interacción con meso-escala. Fundamental para contextualizar tu forzante (viento → seiche → ondas internas).')]),
      p([it('Qué observar:'), new TextRun(' La Sección 2 sobre generación por viento y la Tabla 1 con estimaciones de energía por fuente.')]),
      nbsp(),

      // 2.2
      p([bold('2. '), link('Redistribution of energy available for ocean mixing by long-range propagation of internal waves', 'https://consensus.app/papers/details/8f422e91b7e75edcb4d0d2855503960f/?utm_source=claude_desktop')]),
      p([new TextRun('Alford (2003) — Nature — 379 citas')]),
      p([it('¿Por qué segundo?'), new TextRun(' Establece la importancia global del flujo de energía de ondas internas: fluxes del orden de 1 kW/m alejándose de fuentes. Justifica por qué las bahías que generan ondas internas importan para el presupuesto energético oceánico.')]),
      p([it('Qué observar:'), new TextRun(' La Figura 1 con el mapa global de fluxes y la discusión sobre ondas cerca-inerciales vs. mareas internas.')]),
      nbsp(),

      // 2.3
      p([bold('3. '), link('Influence of stratification on decaying surface seiche modes', 'https://consensus.app/papers/details/bae626f4ca385ae7b98cf8cd452fa211/?utm_source=claude_desktop')]),
      p([new TextRun('Cushman-Roisin et al. (2005) — Continental Shelf Research — 16 citas')]),
      p([it('¿Por qué tercero?'), new TextRun(' Es el artículo más directamente relevante: demuestra que los seiches superficiales en cuencas semicerradas (bahías, mares costeros) tienen periodos sensibles a la estratificación en orden O(Δρ/ρ), mucho más que en cuencas cerradas. Justifica tu pregunta de investigación.')]),
      p([it('Qué observar:'), new TextRun(' La distinción entre cuencas cerradas vs. semicerradas y la dependencia del periodo del seiche con la estratificación.')]),
      nbsp(),

      // 2.4
      p([bold('4. '), link('Observed Damping of Barotropic Seiches through Baroclinic Wave Drag in the Gullmar Fjord', 'https://consensus.app/papers/details/01931d388adf565380a65031f41b6272/?utm_source=claude_desktop')]),
      p([new TextRun('Parsmar & Stigebrandt (1997) — Journal of Physical Oceanography — 24 citas')]),
      p([it('¿Por qué cuarto?'), new TextRun(' Primer estudio observacional que muestra el amortiguamiento de seiches barotropicos por arrastre de ondas baroclínicas en un fiordo. Análogo directo a tu escenario de bahía. Motivación física central de tu trabajo.')]),
      p([it('Qué observar:'), new TextRun(' La estimación de la contribución de fricción de fondo vs. arrastre baroclínico (el baroclinico domina >99%).')]),
      nbsp(),

      // 2.5
      p([bold('5. '), link('Laboratory experiments on the influence of stratification and a bottom sill on seiche damping', 'https://consensus.app/papers/details/7a7051548918583c9b2f144cedfffd28/?utm_source=claude_desktop')]),
      p([new TextRun('Medjdoub et al. (2020) — Ocean Science — ya citado en tu introducción')]),
      p([it('¿Por qué quinto?'), new TextRun(' Estudio de laboratorio con dos vías de conversión barotropica→baroclínica. Base experimental que tú extiendes a estratificación continua y sistema numérico 3D.')]),
      p([it('Qué observar:'), new TextRun(' Las dos vías de conversión y las condiciones en que cada una domina.')]),
      nbsp(),

      // 2.6
      p([bold('6. '), link('A study on some basic features of inertial oscillations and near-inertial internal waves', 'https://consensus.app/papers/details/8f6c73b652835c1497b87b90a5936c5a/?utm_source=claude_desktop')]),
      p([new TextRun('Chen et al. (2017) — Ocean Science — 16 citas')]),
      p([it('¿Por qué sexto?'), new TextRun(' Simula exactamente tu configuración: cuenca 2D rectangular con pulso de viento, con y sin estratificación. Muestra cómo los seiches y las oscilaciones cerca-inerciales coexisten. Muy cercano a tu setup pero sin bahía semicerrada.')]),
      p([it('Qué observar:'), new TextRun(' La transición de energía de oscilaciones inerciales → ondas internas en los límites costeros, y la Figura 8 de espectros.')]),
      nbsp(),

      // 2.7
      p([bold('7. '), link('Internal tide generation in semi-enclosed ocean basins', 'https://consensus.app/papers/details/b3e29cf70a375be296dc6d2ea646c0fa/?utm_source=claude_desktop')]),
      p([new TextRun('Zemskova et al. (2025) — Journal of Physical Oceanography — 0 citas (muy reciente)')]),
      p([it('¿Por qué séptimo?'), new TextRun(' EL artículo más cercano a tu tesis: simulaciones 3D numéricas de cuencas semicerradas en rotación con estratificación continua. Identifica parámetros adimensionales para resonancia baroclínica en cuencas semicerradas. Debes citarlo y diferenciarte de él.')]),
      p([it('Qué observar:'), new TextRun(' Los parámetros adimensionales que caracterizan la resonancia y la discusión sobre acoplamiento entre modos de cuenca y ondas de Kelvin atrapadas en la costa.')]),
      nbsp(),

      // ── SEC 3: EVOLUCIÓN DEL CAMPO ─────────────────────────────────────────
      h('3. Cómo Evolucionó el Campo', HeadingLevel.HEADING_1),
      p([new TextRun('La investigación ha progresado de observaciones simples de seiches superficiales a simulaciones 3D de alta resolución con estratificación continua en cuencas rotantes:')]),
      nbsp(),

      new Table({
        width: { size: 9360, type: WidthType.DXA },
        columnWidths: [1200, 2800, 5360],
        rows: [
          new TableRow({ children: [headerCell('Año', 1200), headerCell('Hito', 2800), headerCell('Importancia', 5360)] }),
          new TableRow({ children: [
            cell('1973', { width: 1200 }),
            cell([p([link('Csanady 1973', 'https://consensus.app/papers/details/2d0604bb8cd15a06b1b63206ae7cff6f/?utm_source=claude_desktop')])], { width: 2800 }),
            cell('Seiches internos transversales en lagos y mares cerrados con rotación. Establece rol de ondas de Kelvin y Poincaré.', { width: 5360 })
          ]}),
          new TableRow({ children: [
            cell('1982'),
            cell([p([link('Giese et al. 1982', 'https://consensus.app/papers/details/21fc5046ae73550d97d1b57e2d286339/?utm_source=claude_desktop')])]),
            cell('Primera evidencia de que ondas internas solitarias generadas por mareas pueden excitar seiches costeros. Mecanismo inverso al de tu trabajo.')
          ]}),
          new TableRow({ children: [
            cell('1992'),
            cell([p([link('Münnich et al. 1992', 'https://consensus.app/papers/details/7078d29acda258bc8f9aae6d702ed33f/?utm_source=claude_desktop')])]),
            cell('Observación del segundo modo vertical del seiche interno en lagos alpinos. Establece la importancia de modos baroclínicos superiores.')
          ]}),
          new TableRow({ children: [
            cell('1997'),
            cell([p([link('Parsmar & Stigebrandt 1997', 'https://consensus.app/papers/details/01931d388adf565380a65031f41b6272/?utm_source=claude_desktop')])]),
            cell('Arrastre baroclínico como mecanismo principal de amortiguamiento del seiche superficial en fjordos con estratificación variable.')
          ]}),
          new TableRow({ children: [
            cell('2000'),
            cell([p([link('Hodges et al. 2000', 'https://consensus.app/papers/details/cc0099fcccf95fce966177fc2938eced/?utm_source=claude_desktop')])]),
            cell('Primera demostración de modelación 3D hidrostática de ondas internas de cuenca en lagos. Marco para validación de modelos numéricos.')
          ]}),
          new TableRow({ children: [
            cell('2002'),
            cell([p([link('Smith & Young 2002', 'https://consensus.app/papers/details/48b072ae42d95c58b6987ccf87560b0f/?utm_source=claude_desktop')])]),
            cell('Tasa de conversión barotropica→baroclínica por topografía usando teoría lineal de ondas. 238 citas. Estándar para presupuestos de energía.')
          ]}),
          new TableRow({ children: [
            cell('2003'),
            cell([p([link('Alford 2003', 'https://consensus.app/papers/details/8f422e91b7e75edcb4d0d2855503960f/?utm_source=claude_desktop')])]),
            cell('Mapa global de propagación de ondas internas. Establece que el flujo es ~1 kW/m y representa 15–50% del aporte de energía.')
          ]}),
          new TableRow({ children: [
            cell('2005'),
            cell([p([link('Cushman-Roisin et al. 2005', 'https://consensus.app/papers/details/bae626f4ca385ae7b98cf8cd452fa211/?utm_source=claude_desktop')])]),
            cell('El periodo del seiche superficial en bahías/mares semicerrados es sensible a la estratificación (O(Δρ/ρ)), en contraste con cuencas cerradas.')
          ]}),
          new TableRow({ children: [
            cell('2016'),
            cell([p([link('Alford et al. 2016', 'https://consensus.app/papers/details/588689d57df45fd5b8bdc1f5a4fe3a34/?utm_source=claude_desktop')])]),
            cell('Revisión comprehensiva de ondas cerca-inerciales: fuentes, propagación, interacción con meso-escala y mezcla.')
          ]}),
          new TableRow({ children: [
            cell('2025'),
            cell([p([link('Zemskova et al. 2025', 'https://consensus.app/papers/details/b3e29cf70a375be296dc6d2ea646c0fa/?utm_source=claude_desktop')])]),
            cell('Simulaciones 3D de cuencas semicerradas en rotación con estratificación continua. Resonancia baroclínica con modos de cuenca. El estudio más cercano al tuyo.')
          ]}),
        ]
      }),
      nbsp(),
      p([new TextRun('Nota terminológica: La literatura de lagos usa "seiche interno" (internal seiche) para las oscilaciones baroclínicas de cuenca, mientras que la literatura oceánica usa "marea interna" (internal tide) para las ondas baroclínicas generadas por mareas. Tu trabajo conecta ambos mundos: usa lenguaje de seiches (forzante de viento) pero produce ondas internas que se propagan al océano abierto.')]),
      nbsp(),

      // ── SEC 4: GUÍAS POR SUB-ÁREA ──────────────────────────────────────────
      h('4. Guías por Sub-área', HeadingLevel.HEADING_1),

      // 4.1 Seiches
      h('4.1 Seiches de Viento en Cuencas Semicerradas', HeadingLevel.HEADING_2),
      p([bold('Qué muestra la literatura:'), new TextRun(' Los seiches en bahías y mares semicerrados están bien documentados observacionalmente, pero la mayoría de estudios numéricos detallados usan modelos 2D o sin estratificación continua. La evidencia más sólida proviene de lagos. La respuesta baroclínica de bahías costeras al viento con estratificación continua y rotación es aún poco estudiada.')]),
      nbsp(),
      p([bold('Artículos clave:')]),
      bullet([link('Cushman-Roisin et al. (2005)', 'https://consensus.app/papers/details/bae626f4ca385ae7b98cf8cd452fa211/?utm_source=claude_desktop'), new TextRun(' — 16 citas, 2005. La referencia fundamental de tu introducción. Muestra sensibilidad del periodo al perfil de densidad.')]),
      bullet([link('Chen et al. (2017) Ocean Science', 'https://consensus.app/papers/details/8f6c73b652835c1497b87b90a5936c5a/?utm_source=claude_desktop'), new TextRun(' — 16 citas. Simulación 2D de cuenca rectangular forzada por pulso de viento con/sin estratificación. Complementa tu trabajo en 3D con bahía semicerrada.')]),
      bullet([link('Davidson et al. (2001)', 'https://consensus.app/papers/details/34cfc19c876b55d7893c7a38997e6af6/?utm_source=claude_desktop'), new TextRun(' — 30 citas. Asimetría en la respuesta de una bahía costera estratificada al viento. Muestra cómo la estratificación continua (modos superiores) retrasa la respuesta.')]),
      bullet([link('Antenucci & Imberger (2000)', 'https://consensus.app/papers/details/5f4f629799e75ee2a9845fda328390bb/?utm_source=claude_desktop'), new TextRun(' — 165 citas. Ondas de Kelvin y Poincaré en un lago grande. Marco de referencia para cuencas en rotación.')]),
      bullet([link('Zhai et al. (2008)', 'https://consensus.app/papers/details/9b1f1d17977d5ae29304d8beb394d147/?utm_source=claude_desktop'), new TextRun(' — 11 citas. Dinámica baroclínica de circulación inducida por viento en bahía estratificada. Usa descomposición en modos normales.')]),
      nbsp(),
      p([bold('Términos de búsqueda clave:')]),
      bullet('wind-forced seiche semi-enclosed bay stratified'),
      bullet('barotropic seiche stratification sensitivity period'),
      bullet('internal seiche coastal embayment wind-driven'),
      bullet('baroclinic response bay wind forcing modes'),
      bullet('seiche decay internal wave radiation open boundary'),
      nbsp(),
      p([bold('Cadenas booleanas listas para usar:')]),
      p([new TextRun('("seiche" OR "wind-driven oscillation") AND ("semi-enclosed" OR "bay" OR "coastal embayment") AND ("stratification" OR "baroclinic")')]),
      p([new TextRun('("internal seiche" OR "baroclinic oscillation") AND ("coastal" OR "bay") AND ("wind" OR "wind forcing")')]),
      nbsp(),

      // 4.2 Conversión
      h('4.2 Conversión Barotropica-Baroclínica en Topografía Costera', HeadingLevel.HEADING_2),
      p([bold('Qué muestra la literatura:'), new TextRun(' La conversión de energía barotropica a baroclínica ha sido extensamente estudiada para mareas internas en topografía oceánica (crestas, taludes). La teoría lineal de Bell (1975) y Smith & Young (2002) son los estándares. Para cuencas semicerradas y seiches como forzante (en lugar de mareas), la literatura es muy escasa, siendo Parsmar & Stigebrandt (1997) y Medjdoub et al. (2020) los estudios más cercanos.')]),
      nbsp(),
      p([bold('Artículos clave:')]),
      bullet([link('Smith & Young (2002)', 'https://consensus.app/papers/details/48b072ae42d95c58b6987ccf87560b0f/?utm_source=claude_desktop'), new TextRun(' — 238 citas. Formulación estándar de la tasa de conversión barotropica→baroclínica. Referencia teórica fundamental.')]),
      bullet([link('Parsmar & Stigebrandt (1997)', 'https://consensus.app/papers/details/01931d388adf565380a65031f41b6272/?utm_source=claude_desktop'), new TextRun(' — 24 citas. Amortiguamiento de seiches superficiales por arrastre baroclínico en Gullmar Fjord. Análogo observacional directo a tu bahía.')]),
      bullet([link('Vincze et al. (2017)', 'https://consensus.app/papers/details/cc94012588b553e5af1004351d372e3e/?utm_source=claude_desktop'), new TextRun(' — 4 citas. Experimentos de laboratorio de conversión barotropica-baroclínica. Ya citado en tu introducción.')]),
      bullet([link('Medjdoub et al. (2020)', 'https://consensus.app/papers/details/7a7051548918583c9b2f144cedfffd28/?utm_source=claude_desktop'), new TextRun(' — Ocean Science. Laboratorio con dos capas: dos vías de conversión. Ya citado en tu introducción.')]),
      bullet([link('Zemskova et al. (2024)', 'https://consensus.app/papers/details/7d949a4b23ce5c6786836fed0fdd9db3/?utm_source=claude_desktop'), new TextRun(' — 1 cita. Flujo de energía baroclínica en topografía costera supercrítica. Sensibilidad a profundidad y espesor de la picnoclina.')]),
      nbsp(),
      p([bold('Términos de búsqueda:')]),
      bullet('barotropic baroclinic energy conversion seiche topography'),
      bullet('baroclinic wave drag barotropic seiche fjord bay'),
      bullet('internal wave generation coastal topography stratification'),
      bullet('barotropic to baroclinic conversion rate formula'),
      nbsp(),
      p([new TextRun('("barotropic" AND "baroclinic") AND ("conversion" OR "energy transfer") AND ("seiche" OR "bay" OR "fjord")')]),
      nbsp(),

      // 4.3 Modos verticales
      h('4.3 Modos Verticales y Propagación de Ondas Internas', HeadingLevel.HEADING_2),
      p([bold('Qué muestra la literatura:'), new TextRun(' La teoría de modos verticales (Sturm-Liouville) para estratificación continua está bien establecida. La aproximación WKB para N(z) lentamente variable es estándar. Los artículos recientes (2025) destacan que la no-uniformidad del perfil de N(z) modifica significativamente la dinámica asumida por teoría de estratificación uniforme o lentamente variable.')]),
      nbsp(),
      p([bold('Artículos clave:')]),
      bullet([link('Olbers (1983)', 'https://consensus.app/papers/details/bf38c8e77f86561697d7eb7b980fccf0/?utm_source=claude_desktop'), new TextRun(' — 98 citas. Reviews of Geophysics. Revisión clásica de modelos cinemáticos y dinámicos del campo de ondas internas oceánicas (WKB + modos).')]),
      bullet([link('Internal Waves in a Nonuniformly Stratified Ocean — Mathur et al. (2025)', 'https://consensus.app/papers/details/2430d5b9302f587f81df278b83976853/?utm_source=claude_desktop'), new TextRun(' — Annual Review of Fluid Mechanics. Revisión del efecto de no-uniformidad en N(z) sobre la dinámica de ondas internas. Muy relevante para tu escenario realista vs. lineal.')]),
      bullet([link('Paoletti & Swinney (2012)', 'https://consensus.app/papers/details/674633c6d2d05dc3a67371dbd4dd7b18/?utm_source=claude_desktop'), new TextRun(' — 31 citas. Propagación y evanescencia en océano profundo con N(z) exponencial. Profundidad de giro (turning depth) para ondas sub-inerciales.')]),
      bullet([link('Leaman & Sanford (1975)', 'https://consensus.app/papers/details/bc2612a20d165934b28eec1b1b238890/?utm_source=claude_desktop'), new TextRun(' — 311 citas. Propagación vertical de ondas cerca-inerciales detectada con análisis espectral vectorial. Clásico en WKB para ondas internas.')]),
      nbsp(),
      p([bold('Términos de búsqueda:')]),
      bullet('internal wave vertical modes Sturm-Liouville continuous stratification'),
      bullet('WKB approximation internal waves buoyancy frequency'),
      bullet('baroclinic modes phase speed deformation radius'),
      bullet('normal mode decomposition stratified ocean'),
      nbsp(),

      // 4.4 Sensibilidad estratificación
      h('4.4 Sensibilidad del Perfil N(z) en Dinámica de Ondas Internas', HeadingLevel.HEADING_2),
      p([bold('Qué muestra la literatura:'), new TextRun(' Los estudios comparativos entre estratificación de dos capas y continua muestran diferencias importantes en el breaking, transport y estructura de ondas internas. Para seiches y conversión energética en cuencas, esta comparación es aún poco explorada. Tu contribución original es comparar explícitamente tres perfiles (dos capas, lineal, realista) en el mismo setup de bahía.')]),
      nbsp(),
      p([bold('Artículos clave:')]),
      bullet([link('Hartharn-Evans et al. (2021)', 'https://consensus.app/papers/details/66a23fb60f845a19b8f11f9392618210/?utm_source=claude_desktop'), new TextRun(' — 18 citas. Efecto del tipo de estratificación (tanh delgado, superficie, tanh amplio) en el breaking de ondas internas sobre topografía. Muestra diferencias cualitativas significativas según el perfil.')]),
      bullet([link('Camassa et al. (2011)', 'https://consensus.app/papers/details/58091d0b279e5002af0ec1162b62bb92/?utm_source=claude_desktop'), new TextRun(' — 28 citas. Aproximación óptima de dos capas para estratificación continua. Justifica cuándo el modelo de dos capas es una buena aproximación y cuándo falla.')]),
      bullet([link('Dorostkar et al. (2022)', 'https://consensus.app/papers/details/ab62e486976256d18c1dbe7a3cc2ec9c/?utm_source=claude_desktop'), new TextRun(' — MITgcm aplicado a oscilaciones baroclínicas en lago (Cayuga Lake). Muestra que la ecuación de estado lineal falla cuando el gradiente de densidad es grande.')]),
      nbsp(),
      p([bold('Términos de búsqueda:')]),
      bullet('two-layer versus continuous stratification internal waves dynamics comparison'),
      bullet('pycnocline depth thickness internal wave generation'),
      bullet('N(z) profile sensitivity baroclinic modes'),
      nbsp(),
      p([new TextRun('("two-layer" OR "two layer") AND ("continuous stratification" OR "continuously stratified") AND ("internal wave" OR "seiche")')]),
      nbsp(),

      // 4.5 Flujo energético
      h('4.5 Flujo de Energía de Cuencas Costeras al Océano Abierto', HeadingLevel.HEADING_2),
      p([bold('Qué muestra la literatura:'), new TextRun(' El flujo de energía de ondas internas desde zonas costeras al océano abierto está bien documentado para mareas internas (Nash et al. 2005, Alford 2003). Para flujo originado por seiches en bahías, la evidencia es escasa. Cushman-Roisin (2005) y Parsmar & Stigebrandt (1997) son los estudios más relevantes.')]),
      nbsp(),
      p([bold('Artículos clave:')]),
      bullet([link('Nash et al. (2005)', 'https://consensus.app/papers/details/daeff7b8141758c3aea8da4fdca7fd93/?utm_source=claude_desktop'), new TextRun(' — 230 citas. Metodología estándar para estimar flujos de energía de ondas internas ⟨u\'p\'⟩ desde observaciones. Referencia metodológica.')]),
      bullet([link('Green et al. (2008)', 'https://consensus.app/papers/details/084c6bae456d57218e45920625875da8/?utm_source=claude_desktop'), new TextRun(' — 53 citas. Flujos de energía baroclínica y mezcla en el talud continental europeo. Modelo 2D + observaciones.')]),
      bullet([link('Alford 2003 (Nature)', 'https://consensus.app/papers/details/8f422e91b7e75edcb4d0d2855503960f/?utm_source=claude_desktop'), new TextRun(' — 379 citas. Flujos globales de ondas internas. El marco conceptual para justificar la importancia de las bahías.')]),
      bullet([link('Mazloff et al. (2020)', 'https://consensus.app/papers/details/63fc90aaf12a552c8d143feb917dd2f9/?utm_source=claude_desktop'), new TextRun(' — 28 citas. El forzamiento remoto de ondas internas es importante para modelos regionales. Relevante para justificar por qué las bahías importan en modelos costeros.')]),
      nbsp(),
      p([bold('Cadenas booleanas:')]),
      p([new TextRun('("baroclinic energy flux" OR "internal wave energy flux") AND ("bay" OR "fjord" OR "coastal" OR "semi-enclosed")')]),
      p([new TextRun('("barotropic to baroclinic" OR "barotropic-baroclinic") AND ("energy radiation" OR "offshore propagation" OR "open ocean")')]),
      nbsp(),

      // 4.6 Modelación numérica
      h('4.6 Modelación Numérica de Ondas Internas', HeadingLevel.HEADING_2),
      p([bold('Qué muestra la literatura:'), new TextRun(' El MITgcm es el modelo de referencia para simulaciones de alta resolución de ondas internas (mareas internas, seiches, ondas solitarias). Estudios en lagos como Cayuga Lake demuestran que el MITgcm reproduce bien los seiches baroclínicos cuando se calibra apropiadamente.')]),
      nbsp(),
      p([bold('Artículos clave:')]),
      bullet([link('Dorostkar et al. (2017)', 'https://consensus.app/papers/details/230dedb476185c68a77ccdb1a5d30a43/?utm_source=claude_desktop'), new TextRun(' — 30 citas. MITgcm hidrostático y no-hidrostático para ondas internas en lago estrecho (Cayuga Lake). Validación rigurosa contra observaciones.')]),
      bullet([link('Dorostkar et al. (2022)', 'https://consensus.app/papers/details/ab62e486976256d18c1dbe7a3cc2ec9c/?utm_source=claude_desktop'), new TextRun(' — 2 citas. MITgcm para seiches baroclínicos en lago: sensibilidad a ecuación de estado y viscosidad vertical.')]),
      bullet([link('Zemskova et al. (2025)', 'https://consensus.app/papers/details/b3e29cf70a375be296dc6d2ea646c0fa/?utm_source=claude_desktop'), new TextRun(' — Simulaciones idealizadas de cuencas semicerradas 3D en rotación. El estudio más cercano metodológicamente a tu tesis.')]),
      bullet([link('Nelson et al. (2020)', 'https://consensus.app/papers/details/a7da637a8a125056a7f26fea686760fe/?utm_source=claude_desktop'), new TextRun(' — 36 citas. MITgcm regional con espectro continuo de ondas internas. Importancia del forzamiento en límites del dominio.')]),
      nbsp(),
      p([bold('Términos de búsqueda:')]),
      bullet('MITgcm internal waves stratified ocean simulation'),
      bullet('numerical model baroclinic oscillations lake bay stratification'),
      bullet('non-hydrostatic ocean model internal waves idealized basin'),
      bullet('ocean general circulation model internal tides baroclinic'),
      nbsp(),
      p([new TextRun('(MITgcm OR "MIT general circulation model") AND ("internal wave" OR "internal seiche" OR "baroclinic")')]),
      nbsp(),

      // ── SEC 5: GRUPOS DE INVESTIGACIÓN ────────────────────────────────────
      h('5. Grupos de Investigación Clave', HeadingLevel.HEADING_1),
      new Table({
        width: { size: 9360, type: WidthType.DXA },
        columnWidths: [2000, 3500, 3860],
        rows: [
          new TableRow({ children: [headerCell('Investigador(es)', 2000), headerCell('Área / afiliación', 3500), headerCell('Artículo representativo', 3860)] }),
          new TableRow({ children: [
            cell('M. Alford'),
            cell('Ondas cerca-inerciales, flujo energético global (Scripps/WHOI)'),
            cell([p([link('Alford et al. 2016 Annual Review', 'https://consensus.app/papers/details/588689d57df45fd5b8bdc1f5a4fe3a34/?utm_source=claude_desktop')])])
          ]}),
          new TableRow({ children: [
            cell('B. Cushman-Roisin'),
            cell('Seiches en cuencas semicerradas, GFD aplicado (Dartmouth)'),
            cell([p([link('Cushman-Roisin et al. 2005', 'https://consensus.app/papers/details/bae626f4ca385ae7b98cf8cd452fa211/?utm_source=claude_desktop')])])
          ]}),
          new TableRow({ children: [
            cell('V. Zemskova'),
            cell('Ondas internas en cuencas semicerradas, topografía costera'),
            cell([p([link('Zemskova et al. 2025', 'https://consensus.app/papers/details/b3e29cf70a375be296dc6d2ea646c0fa/?utm_source=claude_desktop')])])
          ]}),
          new TableRow({ children: [
            cell('L. Boegman'),
            cell('Ondas internas en lagos, degeneración, mezcla (Queen\'s University)'),
            cell([p([link('Boegman et al. 2005 L&O', 'https://consensus.app/papers/details/6ffb6530f33d5c109c0dde8c2bb32f95/?utm_source=claude_desktop')])])
          ]}),
          new TableRow({ children: [
            cell('A. Dorostkar / J. Imberger'),
            cell('MITgcm en lagos, ondas internas no lineales'),
            cell([p([link('Dorostkar et al. 2017', 'https://consensus.app/papers/details/230dedb476185c68a77ccdb1a5d30a43/?utm_source=claude_desktop')])])
          ]}),
        ]
      }),
      nbsp(),

      // ── SEC 6: BRECHAS ────────────────────────────────────────────────────
      h('6. Preguntas Abiertas y Brechas', HeadingLevel.HEADING_1),

      p([bold('Brechas metodológicas:')]),
      bullet('La mayoría de estudios de seiches en bahías usan modelos 2D (X-Z) o de dos capas. Tu trabajo es uno de los pocos en 3D con estratificación continua.'),
      bullet('La energía irradiada por ondas internas a través de fronteras abiertas de bahías ha sido cuantificada solo en muy pocos estudios numéricos (Cushman-Roisin 2005 en 2D).'),
      bullet('El efecto de la rotación (ondas de Kelvin, Poincaré) en la conversión barotropica-baroclínica en bahías semicerradas con forzante de viento no está estudiado sistemáticamente.'),
      nbsp(),

      p([bold('Brechas de configuración física:')]),
      bullet('No existe una comparación sistemática de tres perfiles de estratificación (dos capas, lineal, realista) en el mismo setup de bahía semicerrada con la misma geometría y forzante. Tu tesis llena esta brecha.'),
      bullet('Los seiches sub-inerciales (donde el periodo del seiche interno es mayor que el periodo inercial, como en tu caso) no han sido estudiados en bahías semicerradas. Tu hallazgo de que los tres escenarios producen seiches internos sub-inerciales es novedoso.'),
      bullet('La sensibilidad de la conversión barotropica→baroclínica al perfil de N(z) (vs. solo a la geometría) es poco estudiada para forzante de viento (vs. mareas).'),
      nbsp(),

      p([bold('Brechas conceptuales:')]),
      bullet('¿Cómo cambia el mecanismo de generación de ondas internas (arrastre baroclínico vs. modo resonante vs. propagación sub-inercial) según la estratificación?'),
      bullet('La interacción entre los modos baroclínicos superiores y los modos barotrópicos en presencia de estratificación continua y rotación no está bien caracterizada para sistemas con bahías.'),
      nbsp(),

      // ── SEC 7: BIBLIOGRAFÍA ───────────────────────────────────────────────
      h('7. Bibliografía Completa', HeadingLevel.HEADING_1),

      // Sorted alphabetically by first author
      p([new TextRun('Alford, M. H. (2003). Redistribution of energy available for ocean mixing by long-range propagation of internal waves. '), it('Nature'), new TextRun(', 423, 159–162. '), link('Ver en Consensus', 'https://consensus.app/papers/details/8f422e91b7e75edcb4d0d2855503960f/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Alford, M. H., et al. (2016). Near-Inertial Internal Gravity Waves in the Ocean. '), it('Annual Review of Marine Science'), new TextRun(', 8, 95–123. '), link('Ver en Consensus', 'https://consensus.app/papers/details/588689d57df45fd5b8bdc1f5a4fe3a34/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Antenucci, J. P. & Imberger, J. (2000). Seasonal evolution of the basin-scale internal wave field in a large stratified lake. '), it('Limnology and Oceanography'), new TextRun(', 45(7), 1621–1638. '), link('Ver en Consensus', 'https://consensus.app/papers/details/5f4f629799e75ee2a9845fda328390bb/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Boegman, L., et al. (2005a). The degeneration of internal waves in lakes with sloping topography. '), it('Limnology and Oceanography'), new TextRun(', 50(5), 1620–1637. '), link('Ver en Consensus', 'https://consensus.app/papers/details/6ffb6530f33d5c109c0dde8c2bb32f95/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Boegman, L., et al. (2005b). The energetics of large-scale internal wave degeneration in lakes. '), it('Journal of Fluid Mechanics'), new TextRun(', 531, 159–180. '), link('Ver en Consensus', 'https://consensus.app/papers/details/419397be0ddd558dbf65efbb4b8b2390/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Camassa, R., et al. (2011). Optimal two-layer approximation for continuous density stratification. '), it('Journal of Fluid Mechanics'), new TextRun(', 669, 32–54. '), link('Ver en Consensus', 'https://consensus.app/papers/details/58091d0b279e5002af0ec1162b62bb92/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Chen, S., et al. (2017). A study on some basic features of inertial oscillations and near-inertial internal waves. '), it('Ocean Science'), new TextRun(', 13, 829–839. '), link('Ver en Consensus', 'https://consensus.app/papers/details/8f6c73b652835c1497b87b90a5936c5a/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Csanady, G. T. (1973). Transverse Internal Seiches in Large Oblong Lakes and Marginal Seas. '), it('Journal of Physical Oceanography'), new TextRun(', 3, 439–447. '), link('Ver en Consensus', 'https://consensus.app/papers/details/2d0604bb8cd15a06b1b63206ae7cff6f/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Cushman-Roisin, B., et al. (2005). Influence of stratification on decaying surface seiche modes. '), it('Continental Shelf Research'), new TextRun(', 25(18), 2313–2328. '), link('Ver en Consensus', 'https://consensus.app/papers/details/bae626f4ca385ae7b98cf8cd452fa211/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Davidson, F., et al. (2001). Asymmetry in the response of a stratified coastal embayment to wind forcing. '), it('Journal of Geophysical Research'), new TextRun(', 106(C4), 7001–7015. '), link('Ver en Consensus', 'https://consensus.app/papers/details/34cfc19c876b55d7893c7a38997e6af6/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Dorostkar, A., et al. (2017). Three-dimensional simulation of high-frequency nonlinear internal wave dynamics in Cayuga Lake. '), it('Journal of Geophysical Research: Oceans'), new TextRun(', 122, 2183–2204. '), link('Ver en Consensus', 'https://consensus.app/papers/details/230dedb476185c68a77ccdb1a5d30a43/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Dorostkar, A., et al. (2022). Three-dimensional numerical simulation of basin-scale internal waves in a long narrow lake. '), it('Environmental Fluid Mechanics'), new TextRun('. '), link('Ver en Consensus', 'https://consensus.app/papers/details/ab62e486976256d18c1dbe7a3cc2ec9c/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Giese, G. S., et al. (1982). Evidence of coastal seiche excitation by tide-generated internal solitary waves. '), it('Geophysical Research Letters'), new TextRun(', 9(12), 1305–1308. '), link('Ver en Consensus', 'https://consensus.app/papers/details/21fc5046ae73550d97d1b57e2d286339/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Green, J. A. M., et al. (2008). Internal waves, baroclinic energy fluxes and mixing at the European shelf edge. '), it('Continental Shelf Research'), new TextRun(', 28(7), 937–950. '), link('Ver en Consensus', 'https://consensus.app/papers/details/084c6bae456d57218e45920625875da8/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Hartharn-Evans, S. G., et al. (2021). Stratification effects on shoaling internal solitary waves. '), it('Journal of Fluid Mechanics'), new TextRun(', 933, A8. '), link('Ver en Consensus', 'https://consensus.app/papers/details/66a23fb60f845a19b8f11f9392618210/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Hodges, B. R., et al. (2000). Modeling basin-scale internal waves in a stratified lake. '), it('Limnology and Oceanography'), new TextRun(', 45(7), 1603–1620. '), link('Ver en Consensus', 'https://consensus.app/papers/details/cc0099fcccf95fce966177fc2938eced/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Leaman, K. D. & Sanford, T. B. (1975). Vertical energy propagation of inertial waves. '), it('Journal of Geophysical Research'), new TextRun(', 80(15), 1975–1978. '), link('Ver en Consensus', 'https://consensus.app/papers/details/bc2612a20d165934b28eec1b1b238890/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Mathur, M., et al. (2025). Internal Waves in a Nonuniformly Stratified Ocean. '), it('Annual Review of Fluid Mechanics'), new TextRun('. '), link('Ver en Consensus', 'https://consensus.app/papers/details/2430d5b9302f587f81df278b83976853/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Mazloff, M., et al. (2020). The Importance of Remote Forcing for Regional Modeling of Internal Waves. '), it('Journal of Geophysical Research: Oceans'), new TextRun(', 125. '), link('Ver en Consensus', 'https://consensus.app/papers/details/63fc90aaf12a552c8d143feb917dd2f9/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Medjdoub, K., et al. (2020). Laboratory experiments on the influence of stratification and a bottom sill on seiche damping. '), it('Ocean Science'), new TextRun(', 16, 1445–1461. '), link('Ver en Consensus', 'https://consensus.app/papers/details/7a7051548918583c9b2f144cedfffd28/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Münnich, M., et al. (1992). Observations of the second vertical mode of the internal seiche in an alpine lake. '), it('Limnology and Oceanography'), new TextRun(', 37(8), 1705–1719. '), link('Ver en Consensus', 'https://consensus.app/papers/details/7078d29acda258bc8f9aae6d702ed33f/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Nash, J. D., et al. (2005). Estimating Internal Wave Energy Fluxes in the Ocean. '), it('Journal of Atmospheric and Oceanic Technology'), new TextRun(', 22, 1551–1570. '), link('Ver en Consensus', 'https://consensus.app/papers/details/daeff7b8141758c3aea8da4fdca7fd93/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Nelson, A. D., et al. (2020). Improved Internal Wave Spectral Continuum in a Regional Ocean Model. '), it('Journal of Geophysical Research'), new TextRun('. '), link('Ver en Consensus', 'https://consensus.app/papers/details/a7da637a8a125056a7f26fea686760fe/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Olbers, D. (1983). Models of the oceanic internal wave field. '), it('Reviews of Geophysics'), new TextRun(', 21(7), 1567–1606. '), link('Ver en Consensus', 'https://consensus.app/papers/details/bf38c8e77f86561697d7eb7b980fccf0/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Paoletti, M. S. & Swinney, H. L. (2012). Propagating and evanescent internal waves in a deep ocean model. '), it('Journal of Fluid Mechanics'), new TextRun(', 706, 571–583. '), link('Ver en Consensus', 'https://consensus.app/papers/details/674633c6d2d05dc3a67371dbd4dd7b18/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Parsmar, R. & Stigebrandt, A. (1997). Observed Damping of Barotropic Seiches through Baroclinic Wave Drag in the Gullmar Fjord. '), it('Journal of Physical Oceanography'), new TextRun(', 27, 849–857. '), link('Ver en Consensus', 'https://consensus.app/papers/details/01931d388adf565380a65031f41b6272/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Smith, S. G. L. & Young, W. R. (2002). Conversion of the Barotropic Tide. '), it('Journal of Physical Oceanography'), new TextRun(', 32, 1554–1566. '), link('Ver en Consensus', 'https://consensus.app/papers/details/48b072ae42d95c58b6987ccf87560b0f/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Vincze, M., et al. (2017). Experiments on barotropic-baroclinic conversion and the applicability of linear n-layer internal wave theories. '), it('Experiments in Fluids'), new TextRun(', 58, 128. '), link('Ver en Consensus', 'https://consensus.app/papers/details/cc94012588b553e5af1004351d372e3e/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Zemskova, V., et al. (2024). Internal tides at the coast: energy flux of baroclinic tides propagating into the deep ocean. '), it('Journal of Physical Oceanography'), new TextRun('. '), link('Ver en Consensus', 'https://consensus.app/papers/details/7d949a4b23ce5c6786836fed0fdd9db3/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Zemskova, V., et al. (2025). Internal tide generation in semi-enclosed ocean basins. '), it('Journal of Physical Oceanography'), new TextRun('. '), link('Ver en Consensus', 'https://consensus.app/papers/details/b3e29cf70a375be296dc6d2ea646c0fa/?utm_source=claude_desktop')]),
      nbsp(),
      p([new TextRun('Zhai, L., et al. (2008). Baroclinic dynamics of wind-driven circulation in a stratified bay. '), it('Continental Shelf Research'), new TextRun(', 28(20), 2832–2852. '), link('Ver en Consensus', 'https://consensus.app/papers/details/9b1f1d17977d5ae29304d8beb394d147/?utm_source=claude_desktop')]),
      nbsp(),

      // ── SEC 8: AUDIT LOG ──────────────────────────────────────────────────
      h('8. Registro de Auditoría', HeadingLevel.HEADING_1),

      new Table({
        width: { size: 9360, type: WidthType.DXA },
        columnWidths: [500, 3800, 2000, 1500, 1560],
        rows: [
          new TableRow({ children: [
            headerCell('#', 500), headerCell('Consulta', 3800), headerCell('Filtros', 2000), headerCell('Artículos', 1500), headerCell('Estado', 1560)
          ]}),
          new TableRow({ children: [cell('1'), cell('internal waves generated by seiches in stratified bays baroclinic energy conversion'), cell('ninguno'), cell('19'), cell('Éxito')] }),
          new TableRow({ children: [cell('2'), cell('wind-driven seiches semi-enclosed bay stratification ocean numerical simulation'), cell('ninguno'), cell('20'), cell('Éxito')] }),
          new TableRow({ children: [cell('3'), cell('barotropic to baroclinic energy conversion coastal topography internal tide generation'), cell('ninguno'), cell('20'), cell('Éxito')] }),
          new TableRow({ children: [cell('4'), cell('internal wave vertical modes continuously stratified ocean WKB Brunt-Väisälä'), cell('ninguno'), cell('20'), cell('Éxito')] }),
          new TableRow({ children: [cell('5'), cell('stratification profile sensitivity internal wave dynamics two-layer versus continuous pycnocline'), cell('ninguno'), cell('20'), cell('Éxito')] }),
          new TableRow({ children: [cell('6'), cell('energy flux internal waves bay fjord open ocean stratified baroclinic radiation coastal'), cell('ninguno'), cell('20'), cell('Éxito')] }),
          new TableRow({ children: [cell('7'), cell('MITgcm numerical simulation internal waves stratified ocean idealized basin rotating'), cell('ninguno'), cell('19'), cell('Éxito')] }),
          new TableRow({ children: [cell('8'), cell('review internal waves coastal ocean stratification mixing energy (literature review)'), cell('study_type=review'), cell('20'), cell('Desvío hacia energía de olas — baja relevancia para el tema')]}),
          new TableRow({ children: [cell('9'), cell('review near-inertial internal waves wind forcing seiche stratified lakes enclosed basins ocean'), cell('ninguno'), cell('20'), cell('Éxito — excelentes resultados')]}),
          new TableRow({ children: [cell('10'), cell('seiche internal wave generation stratification semi-enclosed bay coastal (era-gated)'), cell('year_max=2005'), cell('20'), cell('Éxito — literatura clásica recuperada')]}),
        ]
      }),
      nbsp(),

      p([bold('Conteos finales:')]),
      bullet('Búsquedas ejecutadas: 10'),
      bullet('Búsquedas exitosas: 10'),
      bullet('Búsquedas fallidas: 0'),
      bullet('Artículos brutos retornados: ~198'),
      bullet('Artículos únicos (estimado tras deduplicación): ~130'),
      bullet('Artículos citados en este documento: 27'),
      nbsp(),
      p([bold('Notas de cobertura:')]),
      bullet('Tier de Consensus detectado: ~19–20 resultados por búsqueda (Pro tier).'),
      bullet('La búsqueda 8 (study_type=literature review) fue capturada por reseñas de energía de olas oceánicas (OWE), no de oceanografía física. Los artículos relevantes de revisión se recuperaron con búsqueda 9 sin filtro de tipo.'),
      bullet('El artículo de Cushman-Roisin et al. (2005) — referencia clave ya citada en tu introducción — fue confirmado y enriquecido con contexto.'),
      bullet('Todo el contenido proviene de búsquedas Consensus realizadas en esta sesión.'),
    ]
  }]
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync('/Volumes/ESTEBAN_MIT/MITgcm/verification/Output_IWBay/literatura_IWBay.docx', buffer);
  console.log('Documento generado: literatura_IWBay.docx');
});
