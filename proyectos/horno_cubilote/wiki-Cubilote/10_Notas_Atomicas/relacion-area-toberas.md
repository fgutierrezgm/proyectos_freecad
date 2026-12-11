---
id: 20261201-relacion-area-toberas
tipo: nota-atomica
temas: [cubilote, aerodinamica, toberas]
estado: borrador
fuentes:
  - referencia: "ASM Handbook Vol. 15: Casting — Cupola Melting (criterio clásico para cubilotes pequeños)"
    archivo: "pendiente_vincular_pdf_en_entradas"
    pagina: "verificar con bibliografía del grupo"
  - referencia: "Apunte Horno de cubilote (Obsidian F/Ms1) — Práctica facultad (cita corregida a Capello)"
    archivo: "wiki/00_Fuentes/fuente-apunte-horno-de-cubilote.md"
    pagina: "líneas 48-50"
  - referencia: "Edoardo Capello, Tecnología de la Fundición, Cap. XII, § 2.d"
    archivo: "wiki/00_Fuentes/fuente-tecnologia-fundicion-capello.md"
    pagina: "pp. 204–207 libro (pp. 203–206 PDF)"
  - referencia: "G. Hilly y C. Chaussin, Curso básico de metalurgia y siderurgia (1960), Cap. XI"
    archivo: "wiki/00_Fuentes/fuente-hilly-chaussin-cubilote.md"
    pagina: "p. 130 (FIG. XI, 2) y p. 132 (XI, 6.3)"
---

# Relación de área de toberas respecto al crisol

## Fundamento
En hornos de cubilote convencionales de pequeño diámetro, la sección total de salida de las toberas ($A_{tob,total}$) suele dimensionarse como una fracción del área transversal interna del horno ($A_{horno}$) a la altura de la zona de fusión:

$$r_{tob} = \frac{A_{tob,total}}{A_{horno}} \in [0.15,\ 0.25]$$

- Valores muy bajos ($< 0.12$) exigen presiones de soplador elevadas y generan chorros excesivamente penetrantes que enfrían localmente el frente de escoria/coque.
- Valores muy altos ($> 0.28$) reducen la velocidad de entrada del aire, dejando el centro del lecho de coque con deficiente aporte de oxígeno.

## Trazabilidad en fuentes locales autorizadas
- **Regla provisoria de la guía práctica (`estado: borrador`, fuente real [[fuente-tecnologia-fundicion-capello]]):** una tobera de aire cada $15\text{ cm}$ de diámetro interno a la altura de las toberas ([[fuente-apunte-horno-de-cubilote]], líneas 48–50; ver [[altura-y-distribucion-toberas]]).
- **Criterio verificado en [[fuente-tecnologia-fundicion-capello]] (Cap. XII, § 2.d, p. 207):**
  - Para **hornos más pequeños**: $s_1 = \dfrac{S_1}{4\ldots 5}\ \text{cm}^2$ ($r_{tob} \in [0.20, 0.25]$).
  - Para **hornos mayores**: $s_1 = \dfrac{S_1}{5\ldots 6}\ \text{cm}^2$ ($r_{tob} \in [0.167, 0.20]$).
  - También cita la regla $s_1 = \alpha\cdot S_1$ ($\alpha = p/P$, relación coque/metal) y exige que $s_1$ sea al menos el doble de la boca expelente del ventilador.
- **Evidencia en bibliografía transcrita:** *Hilly & Chaussin* ([[fuente-hilly-chaussin-cubilote]], pp. 130–132) ilustra en `FIG. XI, 2` dos hileras de toberas y un conducto anular periférico, menciona en p. 132 un segundo piso de «aire secundario» para quemar el $\mathrm{CO}$ e indica inyectar el aire en exceso a baja presión y gran velocidad.
- *Nota de verificación:* El intervalo $r_{tob} \in [0.15, 0.25]$ permanece como `borrador` hasta contrastarlo localmente con la bibliografía del grupo.

## Impacto en el Horno de Cubilote Didáctico
- Parámetros vinculados en [[MC_01_Demo_Integral_Cubilote]] / FreeCAD: `n_toberas`, `d_int_tobera`, `d_ext_tobera`, `d_int_crisol`.
- Notas relacionadas: [[velocidad-aire-toberas]], [[altura-y-distribucion-toberas]], [[presion-soplado-ventiladores]], [[reacciones-combustion-cubilote]], [[MOC_Horno_Cubilote]]

