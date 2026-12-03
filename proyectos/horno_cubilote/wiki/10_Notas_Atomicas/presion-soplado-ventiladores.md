---
id: 20261202-presion-soplado-ventiladores
tipo: nota-atomica
temas: [cubilote, soplador, aerodinamica, equipamiento]
estado: borrador
fuentes:
  - referencia: "G. Hilly y C. Chaussin, Curso básico de metalurgia y siderurgia (1960), Cap. XI, § XI, 6.1 y 6.3"
    archivo: "wiki/00_Fuentes/fuente-hilly-chaussin-cubilote.md"
    pagina: "pp. 130 y 132 (IMG_20260806_175201.jpg y IMG_20260806_175223.jpg)"
  - referencia: "Apunte Horno de cubilote (Obsidian F/Ms1)"
    archivo: "wiki/00_Fuentes/fuente-apunte-horno-de-cubilote.md"
    pagina: "líneas 8-9, 20, 57"
  - referencia: "Catálogos Chicago Blower Argentina S.A. (Series D53 y D99 SW)"
    archivo: "wiki/00_Fuentes/fuente-catalogo-chicago-blower.md"
    pagina: "CATALOGO-D53.pdf / FT-D99-SW-S-ALT-101.pdf"
---

# Presión de soplado y selección de ventiladores

## Enunciado / Fundamento físico
El aire comburente se suministra al cubilote mediante ventiladores hacia el conducto anular periférico y las toberas. El régimen de soplado busca vencer la pérdida de carga del lecho de coque y carga metálica mientras mantiene alta velocidad en las toberas para limitar la reducción secundaria de $\mathrm{CO}_2$ a $\mathrm{CO}$.

## Datos verificados y requisitos del proyecto
- **Sobrepresión de referencia ([[fuente-hilly-chaussin-cubilote]], p. 130, `estado: verificado`):**
  > *"El aire se insufla mediante ventiladores bajo una sobrepresión de $50\text{ centímetros de agua}$."*
- **Régimen de inyección ([[fuente-hilly-chaussin-cubilote]], p. 132, `estado: verificado`):**
  - Se impide que se produzca una nueva reducción ($\mathrm{CO}_2 + \mathrm{C} \rightarrow 2\,\mathrm{CO}$) **inyectando el aire en exceso a baja presión, pero a gran velocidad** (junto con el empleo de coque compacto y aire frío; ver [[reacciones-combustion-cubilote]]).
- **Equipamiento requerido en el proyecto ([[fuente-apunte-horno-de-cubilote]], líneas 8–9, 20 y 57 — `estado: borrador` por estar pendiente de dimensionamiento):**
  - **Ventilador radial** (a determinar; proveedor confirmado: **Chicago Blower Argentina S.A.**, series candidatas **D53** y **D99 SW** — ver [[fuente-catalogo-chicago-blower]], [[proveedores-y-presupuesto]]).
  - **Variador de velocidad de $2\text{ HP}$** para regular caudal/presión según la marcha.
  - Queda abierto si el aire ingresa **frío o precalentado** (ver [[dudas-abiertas-diseno-mecanico-y-proceso]]).

> **Nota derivada (conversión de unidades, no literal en la fuente):**
> Una columna de $50\text{ cm}$ de agua ($500\text{ mm H}_2\text{O}$) equivale aproximadamente a $\Delta P \approx 4{,}9\text{ kPa}$ ($\approx 0{,}049\text{ bar}$).

## Impacto en el Horno de Cubilote Didáctico
- Condiciona la curva caudal–presión del ventilador radial de $2\text{ HP}$ con variador y se acopla al cálculo de velocidad en boca de toberas ([[velocidad-aire-toberas]], [[relacion-area-toberas]]).
- Notas relacionadas: [[velocidad-aire-toberas]], [[relacion-area-toberas]], [[reacciones-combustion-cubilote]], [[requisitos-prof-bayona]], [[proveedores-y-presupuesto]], [[dudas-abiertas-diseno-mecanico-y-proceso]], [[MOC_Horno_Cubilote]]
