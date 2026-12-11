---
id: 20261202-fuente-cubilote-ingenieria-quimica
tipo: fuente
titulo: "Diseño y Construcción de un Horno de Cubilote a Nivel Planta Piloto"
autor: "José Gabriel Bautista Ávila y Jesús Antonio Sandoval Frías"
institucion: "Universidad Nacional Autónoma de México (UNAM) — Facultad de Química (Ingeniero Químico Metalúrgico)"
anio: 1992
nivel_fiabilidad: "secundaria_experimental_universitaria"
estado: relevado
paginas_relevantes: "123 pp. (Cap. III Generalidades y Refractarios pp. 15–33; Cap. VI Diseño pp. 58–68; Cap. VII Construcción pp. 69–73; Cap. VIII Arranque y Operación pp. 74–86; Cap. IX Discusión y Conclusiones pp. 87–91; Bibliografía pp. 105–106)"
archivo_local_ref: "Bandeja de entrada/Trabajos similares_Proyectos finales ingeiería/Cubilote Ingeniería Química.pdf"
url_drive: ""
---

# Fuente: Tesis Ingeniería Química Metalúrgica (UNAM, 1992)

## Datos bibliográficos
- **Título:** *Diseño y Construcción de un Horno de Cubilote a Nivel Planta Piloto* (Tesis de Ingeniero Químico Metalúrgico).
- **Autores:** José Gabriel Bautista Ávila y Jesús Antonio Sandoval Frías.
- **Institución y año:** Universidad Nacional Autónoma de México (UNAM), Facultad de Química, 1992 (123 páginas).
- **Restricciones de uso:** Uso estrictamente educativo e informativo citando autores (no redistribuir el PDF en el repositorio público).
- **Archivo local (fuera de Git):** `proyectos/horno_cubilote/Bandeja de entrada/Trabajos similares_Proyectos finales ingeiería/Cubilote Ingeniería Química.pdf` (2,1 MB).

## Evaluación de fiabilidad y alcance
- **Tipo de fuente:** Tesis experimental de planta piloto con **múltiples campañas reales de fusión y correcciones iterativas documentadas** (altísimo valor práctico).
- **Bibliografía primaria de respaldo:** AFS (*El Horno de Cubilote*, CECSA), González Vargas (*Manual de Operación del Horno de Cubilote*, SMF), Fomenti (ILAFA 1976), Davies (*AFS Transactions*), Hameedullah (*Desarrollo experimental de un cubilote de 200 mm*, British Foundryman, 1986), Petrovski (*AFS Transactions*, 1979), ASTM Vol. 15.01.
- **Advertencias / errores detectados en el documento:**
  - **Caudal de aire sobredimensionado en cálculo teórico (pp. 64–65):** al aplicar $W = 6 \cdot D_i^2 = 0{,}386\text{ t/h}$ con `30 %` de coque y `60 %` de exceso de aire adicional obtienen $G = 25\text{ m}^3/\text{min}$ (`1500 m³/h`), un caudal propio de cubilotes de `Ø500–600 mm`. Para `Ø254 mm` ($F = 0{,}0506\text{ m}^2$), el criterio de [[fuente-tecnologia-fundicion-capello]] (`100–130 m³/(m²·min)`) arroja **`5,1–6,6 m³/min`** (`305–395 m³/h`). **No usar ese cálculo de caudal sin recalcularlo desde Capello/AFS.**
  - **OCR ruidoso:** el PDF es un escaneo antiguo de máquina de escribir; verificar cualquier ecuación visualmente antes de transcribirla a Marimo.

## Aportes principales extraídos

### 1. Dimensionamiento y construcción real (Cap. VI–VII, pp. 58–73)
- **Coraza comercial adoptada:** tubo sin costura de `Ø508 mm` (`20"`), espesor `12,7 mm` (`1/2"`), longitud `2,2 m` (evitó el costo de rolar chapa).
- **Revestimiento:** ladrillo refractario `114,3 mm` + cemento refractario (`26 mm` en diámetro) → **diámetro interno efectivo $D_{ci} = 253{,}6\text{ mm}$** ($F = 506{,}45\text{ cm}^2$).
- **Capacidad de colada:** `~37 kg` por picada (`~100 kg/h` de producción objetivo).
- **Altura de crisol:** diseñada a $H_{ci} = 1{,}2 \cdot D_{ci} = 305\text{ mm}$ (límite máximo empírico `1,5·Dci` = `380 mm`, validado experimentalmente tras fallar con `700 mm`).
- **Altura total hasta boca de carga:** $H_{to} = H_{co} + H_{cu} = 900 + 1141 = 2041\text{ mm}$ (con $H_{cu} = 4{,}5 \cdot D_{ci}$ y cama de coque `700–900 mm`).
- **Toberas y caja de viento:** `6` toberas equidistantes, área total $A_{tt} = F/6 = 84{,}4\text{ cm}^2$ (`16,7 %` de $F$; `14,07 cm²` por tobera ≈ `Ø42 mm`). Caja de viento **rectangular** con $A_{cv} = 2{,}14 \cdot A_{tt} = 180{,}9\text{ cm}^2$ (`85 × 213 mm`).
- **Mesa de sustentación:** `4` patas de tubo `Ø127 mm` (`5"`), `L = 700 mm`, con placas base `230 × 230 × 12,7 mm` (4 barrenos `Ø12,9 mm`) soldadas a placa superior `1000 × 1000 × 8 mm`.

### 2. Seis lecciones experimentales de falla y corrección (Cap. IX, pp. 87–91)
1. **Altura excesiva del crisol (`700 mm`):** enfriaba el metal al gotear y salía pastoso; se corrigió bajando toberas a `380 mm` (`≤1,5·Dci`).
2. **Pocas toberas (`2` toberas):** produjo plastas de metal frío adheridas al refractario en zonas opuestas; se resolvió pasando a **`6` toberas equidistantes**.
3. **Ventilador subdimensionado (`1 HP`, `1350 RPM`):** no alcanzó caudal ni presión requeridos; debió reemplazarse por un soplador acorde.
4. **Volumen de caja de viento:** redujeron el área ~`50 %` respecto al primer intento para acercarse a $A_{cv} \approx 2 \cdot A_{tt}$ y estabilizar presión.
5. **Granulometría y calidad del coque:** el tamaño del coque **no debe superar el diámetro de una tobera** (riesgo de taponamiento y zonas frías); pasar de coque de `83 %` C fijo a `95 %` C fijo mejoró drásticamente la temperatura.
6. **Chatarra de carga:** las camisas de motor (fundición aleada de mayor punto de fusión) dificultaron el arranque frente a fundición gris común (tubería de desagüe) troceada a `1"–2"`.

## Notas atómicas y enlaces en este vault
- [[comparativa-cubilotes-didacticos-construidos]]
- [[lecciones-arranque-operacion-cubilotes-pequenos]]
- [[fuente-tecnologia-fundicion-capello]]
- [[MOC_Horno_Cubilote]]
- [[MOC_Metalurgia_y_Termoquimica]]
