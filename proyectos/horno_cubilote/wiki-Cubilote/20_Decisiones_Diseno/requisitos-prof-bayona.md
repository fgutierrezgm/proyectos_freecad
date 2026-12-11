---
id: 20261202-requisitos-prof-bayona
tipo: decision-diseno
estado: requisito
fuentes:
  - referencia: "Apunte de cátedra Horno de cubilote.md ([[fuente-apunte-horno-de-cubilote]])"
    archivo: "/home/fgutierrez/obsidian/F/Ms1/Horno de cubilote.md"
    pagina: "líneas 3, 5–12"
  - referencia: "Memoria de cálculo demo MC_01_Demo_Integral_Cubilote (contraste de escala)"
    archivo: "proyectos/horno_cubilote/wiki/25_Memorias_Calculo/MC_01_Demo_Integral_Cubilote.md"
    pagina: "líneas 20–25"
---

# Requisitos del Prof. Bayona — Horno de Cubilote Didáctico

Registro íntegro de los requerimientos de materiales, geometría preliminar, equipamiento, instrumentación, consumibles y formato de presupuesto solicitados por el **Prof. Bayona** (profesor a cargo del proyecto), según `Horno de cubilote.md` (líneas 3 y 5–12; ver [[fuente-apunte-horno-de-cubilote]]).

## 1. Requisitos constructivos y materiales refractarios

| Ítem en apunte | Especificación literal / anotada | Línea fuente | Estado y observaciones | Nota vinculada |
|---|---|---|---|---|
| Ladrillos refractarios | **Ladrillos refractarios de cuña silicosos** (*"el número es el ángulo"*) | l. 5 | Requisito de partida; verificar serie/ángulo comercial según diámetro adoptado | [[ladrillos-refractarios-cuna-silicosos]] |
| Diámetro y espesor de pared | **Diámetro `+-800mm` y `10-12mm` pared** | l. 6 | Cota preliminar; pendiente confirmar si `+-800mm` es diámetro interno de crisol o externo de carcasa, y contrastar espesor `10-12mm` | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| Mortero refractario | **Mortero refractario (cemento)** | l. 7 | Para asiento y sellado entre ladrillos refractarios | [[ladrillos-refractarios-cuna-silicosos]] |

> [!WARNING] Divergencia de escala respecto a la memoria demo `MC_01`
> El apunte del Prof. Bayona consigna `Diámetro +-800mm y 10-12mm pared`, mientras que la memoria demostrativa [[MC_01_Demo_Integral_Cubilote]] (`calculos/01_demo_integral_cubilote.py`) utiliza provisoriamente `d_int_crisol = 243.00 mm`, `esp_refractario = 64.00 mm`, `esp_chapa_virola = 3.20 mm` y `d_ext_virola = 377.40 mm`. Definir la escala final del equipo es un punto abierto prioritario antes de emitir especificaciones de compra (ver [[dudas-abiertas-diseno-mecanico-y-proceso]]).

## 2. Equipamiento e instrumentación solicitada

| Ítem en apunte | Especificación literal / anotada | Línea fuente | Estado y observaciones | Nota vinculada |
|---|---|---|---|---|
| Soplador | **Ventilador radial (determinar)** | l. 8 | Caudal y presión a dimensionar; proveedor anotado: `Chicago lower tienda` (marca comercial por confirmar) | [[presion-soplado-ventiladores]], [[proveedores-y-presupuesto]] |
| Accionamiento eléctrico | **Variador de velocidad (`2HP`)** | l. 9 | Potencia nominal especificada en $2\text{ HP}$ | [[proveedores-y-presupuesto]] |
| Instrumentación de combustión | **Analizador de gases (`CO2, CO y NOX`)** | l. 10 | Medición de $CO_2$, $CO$ y $NO_X$ en gases de salida | [[composicion-gases-salida-cubilote]], [[transcripcion-abril-pag-118-gases-salida]] |

## 3. Insumos y consumibles de operación

Según la línea 11 de `Horno de cubilote.md`, se requieren los siguientes insumos:

1. **Fundente** — para escorificación de cenizas e impurezas (ver [[carga-por-capas-y-fundente]]).
2. **Coque** — combustible metalúrgico y cama de reacción (ver [[especificacion-coque-metalurgico]], [[cama-coque-relleno-altura]]).
3. **Leña** — para encendido inicial y precalentamiento.
4. **Fundición gris** — carga metálica base / material objetivo a producir (ver [[fundicion-gris-metalurgia]]).
5. **Silicio** — adición para ajuste composicional / control de grafitización y desoxidación (ver [[oxidacion-silicio-manganeso-ferroaleaciones]]).
6. **Vidrio pyrex (`insumos de calderas`)** — destinado a ventanas/mirillas de inspección interior (ver [[dudas-abiertas-diseno-mecanico-y-proceso]] y [[proveedores-y-presupuesto]]).

## 4. Requisito de formato presupuestario

De acuerdo con la línea 12 de `Horno de cubilote.md`, el **presupuesto** debe entregarse expresado en:

- **Pesos argentinos (`pesos` / ARS)**
- **Dólares estadounidenses (`dólares` / USD)**
- **Equivalencia en litros de diésel (`litros de diesel`)**

Detalle de proveedores locales y estructura presupuestaria en [[proveedores-y-presupuesto]].

## 5. Vínculos

- Índice principal: [[MOC_Horno_Cubilote]]
- Decisiones y gestión vinculadas: [[proveedores-y-presupuesto]], [[dudas-abiertas-diseno-mecanico-y-proceso]]
- Fuente primaria: [[fuente-apunte-horno-de-cubilote]]
