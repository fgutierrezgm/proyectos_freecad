---
id: 20261202-altura-y-distribucion-toberas
tipo: nota-atomica
temas: [cubilote, toberas, geometria, aerodinamica]
estado: borrador
fuentes:
  - referencia: "Apunte Horno de cubilote (Obsidian F/Ms1) — Práctica facultad (cita corregida a Capello)"
    archivo: "wiki/00_Fuentes/fuente-apunte-horno-de-cubilote.md"
    pagina: "líneas 43-44, 48-50"
  - referencia: "G. Hilly y C. Chaussin, Curso básico de metalurgia y siderurgia (1960), Cap. XI, § XI, 6.1 y 6.3"
    archivo: "wiki/00_Fuentes/fuente-hilly-chaussin-cubilote.md"
    pagina: "pp. 130-132 (FIG. XI, 2 y FIG. XI, 3)"
  - referencia: "Edoardo Capello, Tecnología de la Fundición, Cap. XII, § 2.d y § 2.f"
    archivo: "wiki/00_Fuentes/fuente-tecnologia-fundicion-capello.md"
    pagina: "pp. 204–208 libro (pp. 203–207 PDF)"
---

# Altura y distribución de las toberas

## Enunciado / Fundamento físico
Las toberas introducen el aire comburente desde el conducto de suministro periférico hacia el horno. Su elevación define el volumen útil del crisol inferior y su número/disposición determina la uniformidad radial del soplado y la combustión secundaria del óxido de carbono.

## Criterios y configuraciones documentadas
- **Reglas provisorias de la guía práctica ([[fuente-apunte-horno-de-cubilote]], líneas 48–50 — fuente real [[fuente-tecnologia-fundicion-capello]]):**
  - **Altura de las toberas:** a **unos $90\text{ cm}$ del fondo** (escala de guía práctica universitaria).
  - **Distribución perimetral:** **una tobera de aire cada $15\text{ cm}$ de diámetro interno a la altura de las toberas**:
    $$n_{tob} \approx \frac{D_{int,\text{cm}}}{15\text{ cm}}$$
- **Configuración de doble fila en [[fuente-hilly-chaussin-cubilote]] (`estado: verificado`, pp. 130–132):**
  - Por inspección visual de `FIG. XI, 2` (p. 130) y `FIG. XI, 3` (p. 131), se observan **dos hileras de toberas** y un conducto anular periférico con bajantes verticales hacia las toberas.
  - En la sección `XI, 6.3` (p. 132), se explica que se dispone de **«aire secundario»**, introducido por un **segundo piso de toberas**, para quemar el $\mathrm{CO}$ formado en el lecho de coque ($\mathrm{CO} + \frac{1}{2}\mathrm{O}_2 \rightarrow \mathrm{CO}_2$).

## Impacto en el Horno de Cubilote Didáctico
- En la memoria [[MC_01_Demo_Integral_Cubilote]] ($D_{int} = 243\text{ mm}$), el prototipo didáctico adopta `h_crisol = 280.00 mm` y `n_toberas = 4` (caño 2" Sch 40, `d_int_tobera = 52.50 mm`, `d_ext_tobera = 60.30 mm`), valores reducidos respecto a la cota industrial provisoria de $90\text{ cm}$ del apunte.
- Notas relacionadas: [[relacion-area-toberas]], [[velocidad-aire-toberas]], [[presion-soplado-ventiladores]], [[reacciones-combustion-cubilote]], [[escoriadero-nivel-y-operacion]], [[cama-coque-relleno-altura]], [[MOC_Horno_Cubilote]]
