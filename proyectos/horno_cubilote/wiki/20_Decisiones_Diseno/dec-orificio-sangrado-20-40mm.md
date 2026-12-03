---
id: 20261202-dec-orificio-sangrado-20-40mm
tipo: decision-diseno
estado: cerrada
fuentes:
  - referencia: "Apunte de cátedra Horno de cubilote.md ([[fuente-apunte-horno-de-cubilote]])"
    archivo: "/home/fgutierrez/obsidian/F/Ms1/Horno de cubilote.md"
    pagina: "líneas 45, 62, 81–82"
---

# Decisión Cerrada: Orificio de Sangrado (Boca de Colada) de 20 a 40 mm

## 1. Enunciado de la decisión

En la sección `# Pasos a futuro` de `Horno de cubilote.md` (línea 82), figura marcada como resuelta (`[x]`) la siguiente decisión de diseño:

> **`- [x] Cambiar orificio de sangrado (boca de colada) a 20 - 40 mm`**

## 2. Contexto geométrico y funcional en el cubilote

- **Ubicación funcional:** en la parte más baja del crisol, hacia donde converge la pendiente de **$10^\circ$** de la solera y de la cama de arena de $\approx 15\text{ cm}$ (`Horno de cubilote.md:45,62`; ver [[geometria-solera-cama-arena]]).
- **Función:** permitir la extracción controlada del metal líquido ([[fundicion-gris-metalurgia]]) acumulado en el crisol, separado de la escoria que sobrenada y sale por el escoriadero superior ([[escoriadero-nivel-y-operacion]]).
- **Rango dimensional adoptado:** diámetro interior efectivo del canal/orificio de sangrado entre **$20\text{ mm}$ y $40\text{ mm}$**.

## 3. Impacto para el modelado CAD y detalles a definir en etapa ejecutiva

- El modelo paramétrico FreeCAD deberá exponer el diámetro del orificio de sangrado en la hoja `Parametros` restringido al intervalo $[20,\ 40]\text{ mm}$, reflejando tanto el pasaje en la virola metálica como el canal en el revestimiento refractario/cama de arena.
- **Definición de detalle pendiente (no invalida la decisión cerrada):** seleccionar el valor nominal exacto dentro del rango $20\text{–}40\text{ mm}$ (y el diseño de canaleta/piquera y tapón de arcilla) en función del diámetro definitivo del crisol y del ritmo de fusión real (ver [[dudas-abiertas-diseno-mecanico-y-proceso]] y [[ritmo-fusion-seccion-crisol]]).

## 4. Vínculos

- Geometría de solera asociada: [[geometria-solera-cama-arena]]
- Separación de escoria: [[escoriadero-nivel-y-operacion]]
- Decisiones y dudas abiertas: [[dudas-abiertas-diseno-mecanico-y-proceso]]
- Índice principal: [[MOC_Horno_Cubilote]]
