---
id: 20261202-fuente-cubilote-ingenieria-mecanica
tipo: fuente
titulo: "Diseño y Construcción de un Horno Cubilote con Aire Precalentado para Fines Didácticos"
autor: "Julio César Medina López y Jorge Humberto Taco Tercero (Dir.: Ing. Fausto Oviedo)"
institucion: "Escuela Politécnica Nacional (EPN) — Facultad de Ingeniería Mecánica, Quito, Ecuador"
anio: 2009
nivel_fiabilidad: "secundaria_experimental_universitaria"
estado: relevado
paginas_relevantes: "250 pp. (Cap. II Marco Teórico pp. 7–40; Cap. IV Diseño pp. 47–135; Cap. VIII Conclusiones y Recomendaciones pp. 178–180; Bibliografía pp. 181–182; Anexo A Refractarios p. 183)"
archivo_local_ref: "Bandeja de entrada/Trabajos similares_Proyectos finales ingeiería/Cubilote Ingeniería Mecánica .pdf"
url_drive: ""
---

# Fuente: Tesis Ingeniería Mecánica (EPN, Quito, 2009)

## Datos bibliográficos
- **Título:** *Diseño y Construcción de un Horno Cubilote con Aire Precalentado para Fines Didácticos* (Proyecto previo a la obtención del título de Ingeniero Mecánico).
- **Autores:** Julio César Medina López y Jorge Humberto Taco Tercero. Director: Ing. Fausto Oviedo.
- **Institución y año:** Escuela Politécnica Nacional (EPN), Facultad de Ingeniería Mecánica, Quito, Ecuador, octubre de 2009 (250 páginas).
- **Archivo local (fuera de Git):** `proyectos/horno_cubilote/Bandeja de entrada/Trabajos similares_Proyectos finales ingeiería/Cubilote Ingeniería Mecánica .pdf` (5,3 MB).

## Evaluación de fiabilidad y alcance
- **Tipo de fuente:** Tesis de grado con **construcción física y pruebas reales en caliente** (fuente secundaria experimental).
- **Bibliografía primaria de respaldo:** AFS (*El Horno de Cubilote y su Operación*, 1974), **Capello** (*Tecnología de la Fundición*, 3.ª ed., 1974 — misma fuente que [[fuente-tecnologia-fundicion-capello]]), Incropera & DeWitt (*Transferencia de Calor*), Shigley (*Diseño en Ingeniería Mecánica*), Marks, Trinks & Mawhinney.
- **Advertencias / matices críticos:**
  - Mezcla libros de referencia sólidos con algunas citas web no académicas (`monografias.com`, `editum.org`): adoptar únicamente fórmulas verificadas contra Capello, AFS, Incropera o Shigley.
  - Diseñado para la altitud de **Quito (`2850 m s.n.m.`)**, donde la densidad del aire es menor que en Mendoza/San Rafael (`~750 m s.n.m.`): recalcular caudales volumétricos y pérdidas de carga para la densidad local.
  - El sistema de precalentamiento de aire a `300 °C` usa un quemador de GLP + intercambiador a contraflujo: valioso como referencia modular opcional, pero agrega complejidad y riesgos de gas combustible.

## Aportes principales extraídos

### 1. Dimensionamiento mecánico adoptado (Cap. IV, pp. 47–86)
- **Diámetro interno:** $D_i = 230\text{ mm}$ ($F = 420\text{ cm}^2$).
- **Altura total hasta puerta de carga:** $H = 6 \cdot D_i = 1380\text{ mm}$ (rango recomendado `5–7·Di`).
- **Altura efectiva (toberas a boca de carga):** $H_e = 5 \cdot D_i = 1150\text{ mm}$ (rango `4–6·Di`).
- **Altura del crisol:** $h_{crisol} = 0{,}8 \cdot D_i = 180\text{ mm}$ (rango `0,8–1,0·Di`, estimando `46 %` de volumen ocupado por metal líquido).
- **Toberas:** `4` toberas equidistantes en un mismo plano; área total $S_1 = F/5 = 84\text{ cm}^2$ (`20 %` de $F$; `21 cm²` por tobera). Regla citada: `F/(4..5)` para cubilotes pequeños, `F/(5..6)` para grandes.
- **Conducto de aire:** $A_c = 1{,}15 \cdot S_1 = 97\text{ cm}^2$, circular y recto, con ingreso **tangencial** a la caja de viento y válvula reguladora alejada de los instrumentos de medición (tubo Pitot / placa orificio).
- **Revestimiento y carcasa (pp. 62–71):** mortero/ladrillo refractario `97 mm` + capa aislante de **diatomita `25 mm`** + chapa exterior de **`3 mm`** (rango recomendado para hornos pequeños: `3–5 mm`) → $D_e = 480\text{ mm}$.
- **Columnas de apoyo (p. 83–84):** `4` columnas en tubo redondo `Ø50,8 mm` (`L = 500 mm`), verificadas a pandeo.
- **Cuba desmontable (pp. 87–100):** horno dividido en dos secciones de `700 mm` con **sistema de elevación por tornillo de potencia** de rosca cuadrada para separar la sección superior y facilitar la reparación del refractario.

### 2. Resultados experimentales y operación (Cap. VIII, pp. 178–180)
- **Precalentamiento de aire (`~300 °C`):** demostró un **ahorro de coque del `30 %`** y mejora en fluidez/calidad del hierro gris obtenido en un cubilote de `Ø230 mm`.
- **Dotación mínima de operación:** comprobaron que se requieren **al menos 4 personas** (3 en piquera de sangrado para picado y colado + 1 en escoriadero y carga).
- **Arranque y solidificación en piquera:** dejar fluir libremente el primer metal fundido para calentar el crisol y evitar anillos sólidos en la solera; en operación con aire frío o precalentamiento corto, prever **lanza de oxígeno** por riesgo de solidificación en la piquera.
- **Seguridad y mantenimiento:** cubrir la cimentación bajo el horno con capa de arena seca antes de operar y reparar refractario de cámara y piqueras tras cada campaña.

## Notas atómicas y enlaces en este vault
- [[comparativa-cubilotes-didacticos-construidos]]
- [[lecciones-arranque-operacion-cubilotes-pequenos]]
- [[precalentamiento-aire-y-cuba-desmontable-didactico]]
- [[fuente-tecnologia-fundicion-capello]]
- [[MOC_Horno_Cubilote]]
- [[MOC_Diseno_Mecanico_y_Proyecto]]
