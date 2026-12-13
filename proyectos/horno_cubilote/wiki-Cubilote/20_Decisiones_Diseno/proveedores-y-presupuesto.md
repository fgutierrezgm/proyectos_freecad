---
id: 20261202-proveedores-y-presupuesto
tipo: decision-diseno
estado: abierta
fuentes:
  - referencia: "Apunte de cátedra Horno de cubilote.md ([[fuente-apunte-horno-de-cubilote]])"
    archivo: "/home/fgutierrez/obsidian/F/Ms1/Horno de cubilote.md"
    pagina: "líneas 6, 8, 11–12"
  - referencia: "Catálogos Chicago Blower Argentina S.A. ([[fuente-catalogo-chicago-blower]])"
    archivo: "wiki/00_Fuentes/fuente-catalogo-chicago-blower.md"
    pagina: "https://www.chicagoblower.com.ar/ar/"
---

# Proveedores Locales y Estructura de Presupuesto

Consolidación de los proveedores locales mencionados por el Prof. Bayona y de los criterios de presentación presupuestaria exigidos en `Horno de cubilote.md` (líneas 6, 8, 11–12; ver [[fuente-apunte-horno-de-cubilote]]).

## 1. Proveedores y rubros de abastecimiento registrados

> [!NOTE] Alcance estricto de fuentes
> Se registran únicamente los nombres y referencias presentes en `Horno de cubilote.md`. No se agregan teléfonos, domicilios completos ni precios estimados fuera de fuente.

| Ítem asociado | Proveedor / rubro en apunte | Línea fuente | Estado de gestión |
|---|---|---|---|
| Virola / carcasa (`Diámetro +-800mm y 10-12mm pared`) | **Chacarita guillén calle Salas** | l. 6 | **Pendiente**: confirmar alcance (chapa/caño/cilindrado) y solicitar cotización tras cerrar diámetro definitivo |
| `Ventilador radial (determinar)` | **Chicago Blower Argentina S.A.** (`Chicago lower tienda` en apunte) — Fragata Heroína 5435, Grand Bourg, Bs. As. · `+54 (3327) 44-4800` / `info@chicagoblower.com.ar` ([[fuente-catalogo-chicago-blower]]) | l. 8 | **Catálogos descargados** (Series **D53** y **D99 SW**); pendiente seleccionar tamaño exacto (~2 HP) y pedir cotización |
| `vidrio pyrex` (ventanas de inspección) | **Insumos de calderas** *(rubro comercial)* | l. 11 | **Pendiente**: identificar proveedor de mirillas/vidrio templado Pyrex para calderas y definir geometría del visor |
| `Ladrillos refractarios de cuña silicosos` y `Mortero refractario (cemento)` | *Sin proveedor anotado en apunte* | l. 5, 7 | **Pendiente**: relevar proveedores locales de refractarios ácidos silicosos |
| `Variador de velocidad (2HP)` | *Sin proveedor anotado en apunte* | l. 9 | **Pendiente**: verificar compatibilidad con motor del ventilador radial y alimentación disponible |
| `Analizador de gases (CO2, CO y NOX)` | *Sin proveedor anotado en apunte* | l. 10 | **Pendiente**: relevar disponibilidad/alquiler o equipamiento existente en laboratorio |
| `Fundente y coque, leña, fundición gris, silicio` y ferroaleaciones | *Sin proveedor anotado en apunte* | l. 11, 15 | **Pendiente**: relevar proveedores de insumos de fundición y ferroaleaciones |

## 2. Estructura obligatoria del presupuesto (TP Oficial + 3 referencias)

Conforme al **TP Experimental Oficial** (§2 y §4.6, [[fuente-tp-integrador-horno-cubilote]]) y `Horno de cubilote.md` (línea 12), el estudio de costos debe cubrir:
- **Rubros obligatorios:** **materiales**, **mano de obra**, **costos indirectos** de construcción y **costo estimado de mantenimiento**, acompañados de la **justificación de rentabilidad didáctica** (alta rentabilidad educativa pese a no tener rentabilidad económica directa).
- **Tres expresiones equivalentes** para todo el presupuesto:

1. **Pesos argentinos (ARS)** — moneda local de compra.
2. **Dólares estadounidenses (USD)** — referencia cambiaria para insumos importados o indexados.
3. **Equivalencia en litros de diésel (`litros de diesel`)** — unidad física/energética de referencia para comparar costos a lo largo del tiempo.

### Campos mínimos requeridos al momento de cargar cotizaciones
- Ítem / especificación técnica y cantidad.
- Proveedor y fecha de vigencia de la cotización.
- Precio unitario y subtotal en **ARS**.
- Conversión a **USD** (consignando tipo de cambio y fecha de referencia).
- Conversión a **litros de diésel** (consignando precio por litro de referencia y fecha).

## 3. Dependencias abiertas para poder presupuestar

1. Resolver la definición de escala (`+-800mm` vs prototipo piloto `243 mm` de [[MC_01_Demo_Integral_Cubilote]]; ver [[dudas-abiertas-diseno-mecanico-y-proceso]]).
2. Dimensionar el ventilador radial (`determinar`, línea 8) para verificar compatibilidad con el variador de `2HP` (línea 9).
3. Definir número y ángulo de los ladrillos refractarios de cuña silicosos según el diámetro interno adoptado ([[ladrillos-refractarios-cuna-silicosos]]).

## 4. Vínculos

- Requisitos de partida: [[requisitos-prof-bayona]]
- Dudas que bloquean cotizaciones: [[dudas-abiertas-diseno-mecanico-y-proceso]]
- Índice principal: [[MOC_Horno_Cubilote]]
