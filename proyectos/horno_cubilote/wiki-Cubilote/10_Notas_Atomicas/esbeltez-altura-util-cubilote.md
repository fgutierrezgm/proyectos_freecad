---
id: 20261201-esbeltez-altura-util-cubilote
tipo: nota-atomica
temas: [cubilote, geometria, transferencia-calor]
estado: borrador
fuentes:
  - referencia: "Relación geométrica de cuba (altura útil desde plano de toberas hasta boca de carga)"
    archivo: "pendiente_vincular_pdf_en_entradas"
    pagina: "verificar con investigación del grupo"
  - referencia: "G. Hilly y C. Chaussin, Curso básico de metalurgia y siderurgia (1960), Cap. XI, § XI, 6.1"
    archivo: "wiki/00_Fuentes/fuente-hilly-chaussin-cubilote.md"
    pagina: "p. 130 (IMG_20260806_175201.jpg)"
  - referencia: "Apunte Horno de cubilote (Obsidian F/Ms1) — Práctica facultad (cita corregida a Capello)"
    archivo: "wiki/00_Fuentes/fuente-apunte-horno-de-cubilote.md"
    pagina: "líneas 44 y 53-54"
  - referencia: "Edoardo Capello, Tecnología de la Fundición, Cap. XII, § 2.c y Tabla XIX"
    archivo: "wiki/00_Fuentes/fuente-tecnologia-fundicion-capello.md"
    pagina: "pp. 204–206 libro (pp. 203–205 PDF)"
---

# Esbeltez y altura útil de precalentamiento ($H_{util}/D_{int}$)

## Fundamento
La altura útil $H_{util}$ (medida desde el eje de las toberas hasta el umbral de la puerta de carga) determina el tiempo de residencia de la carga sólida durante su precalentamiento con los gases ascendentes:

$$\lambda_{util} = \frac{H_{util}}{D_{int}} \in [3.5,\ 6.0]$$

- En un **cubilote de uso didáctico**, suele adoptarse el extremo inferior ($3.5$ a $4.5\,D_{int}$) para facilitar la carga manual segura en laboratorio, reducir la pérdida de carga del soplador y acortar el tiempo de puesta en régimen durante una clase práctica.

## Trazabilidad en fuentes locales autorizadas
- **Escala industrial en bibliografía transcrita:** *Hilly & Chaussin* ([[fuente-hilly-chaussin-cubilote]], p. 130) indica que la abertura de carga se ubica a **$2{,}50\text{ a }4{,}50\text{ metros}$** por encima de las toberas más bajas, y en su `FIG. XI, 2` acota un diámetro interior de referencia de `500` (sin unidad impresa en el esquema).
- **Cota provisoria de la guía práctica (`estado: borrador`):** El apunte ([[fuente-apunte-horno-de-cubilote]], línea 54) consigna una puerta de carga a **$3{,}6\text{ m}$ arriba de las toberas** (ver [[altura-puerta-carga-cubilote]]).
- **Criterio verificado en [[fuente-tecnologia-fundicion-capello]] (Cap. XII, § 2.c y Tabla XIX, pp. 204–206):** $H = (7\ldots 5)\cdot d_i$ (de los hornos más pequeños a los más grandes; p. ej., $C = H/d_i = 7{,}0$ para $d_i = 400\text{–}450\text{ mm}$ y $6{,}0$ para $d_i = 800\text{ mm}$), debiendo alojar de $4$ a $6$ cargas.
- *Nota de verificación:* El rango $\lambda_{util} \in [3.5, 6.0]$ para el prototipo didáctico se contrastará frente a la escala definitiva del proyecto y [[fuente-siderurgia-pezzano]].

## Impacto en el Horno de Cubilote Didáctico
- Parámetros exportados en [[MC_01_Demo_Integral_Cubilote]] / FreeCAD: `d_int_crisol`, `esp_refractario`, `esp_chapa_virola`, `d_ext_virola`, `h_crisol`, `h_util_cuba`.
- Notas relacionadas: [[altura-puerta-carga-cubilote]], [[partes-funcionales-cubilote]], [[ritmo-fusion-seccion-crisol]], [[MOC_Horno_Cubilote]]

