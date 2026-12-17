# FICHA DE DISEÑO - Campana y Transición a Chimenea — Pieza 02
Proyecto: `horno_cubilote` | Estado: borrador (incorporación fiel al prototipo original)

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/ensamblaje3/Horno Cubilote.FCStd` (`Body008 (Campana)`, `DatumPlane005`, `Sketch020`, `Sketch021`, `AdditiveLoft002`, `Spreadsheet "Tabla dimensiones"`).
- `proyectos/horno_cubilote/FICHA_cuerpo_cubilote_01.md` (interfaz superior `LCS_Brida_Superior` en `Z = 2500 mm`, `Ø970 / Ø950`).

## 2. Función y contexto
Cono truncado superior que vincula la boca superior de la virola (`Cuerpo_Cubilote_01`, `Ø970 / Ø950`) con el conducto de chimenea (`Ø200` interno), encauzando los gases de combustión y actuando como cierre superior del cuerpo del horno.
En el prototipo original estaba fusionada al cuerpo principal (`Fusion`), pero se modela como pieza modular independiente acoplada mediante `LCS_Base_Inferior` → `Cuerpo_Cubilote_01.LCS_Brida_Superior`, manteniendo idéntica geometría de conjunto.

## 3. Datos generales
- **Material:** Acero Estructural F-24 (IRAM-IAS U 500-42 / SAE 1010, chapa laminada en caliente, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Corte por plasma de desarrollo cónico + rolado cónico + soldadura de generatriz (Modo 2 = CNC/Planos).
- **Cantidad:** 1 unidad.
- **Tolerancias generales:** ISO 2768-cK (calderería / chapa rolada).
- **Acabado:** Chapa negra decapada con pintura alta temperatura exterior (mín. 400 °C).

## 4. Cotas y elementos (fieles al prototipo actual)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `d_ext_base` | Diámetro exterior inferior (acople a virola) | `970 mm` | `calculado` | Alta | Prototipo `Sketch020` (`R=485`, coincide con `Cuerpo_Cubilote_01`) |
| `d_chimenea` | Diámetro interior superior (salida chimenea) | `200 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B32` y `Sketch021` (`Ø200`) |
| `l_campana` | Altura axial de la campana cónica | `400 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B31` (`Z=2500..2900` global) |
| `e_campana` | Espesor radial horizontal de chapa en bases | `10 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B30`; produce `Ø950` int. inf. y `Ø220` ext. sup. |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO CAD GRAVE CORREGIDO — LOFT INVERTIDO EN PROTOTIPO]:** En `ensamblaje3/Horno Cubilote.FCStd`, `Sketch020` tenía el círculo interior como `G[0]` (`R=475`) y el exterior como `G[2]` (`R=485`), mientras `Sketch021` tenía invertido el orden (`G[0]=R110`, `G[2]=R100`). Eso generó en `AdditiveLoft002` un sólido auto-intersecado con volumen erróneo (`1570,8 cm³` frente al volumen geométrico real de `7351,3 cm³` = `57,7 kg`). En `Campana_Chimenea_02.FCStd` se reconstruyó con dos conos CSG coaxiales sin auto-intersección.
2. **[DEFECTO DE INGENIERÍA — ESPESOR DE CHAPA EXCESIVO]:** `e_campana = 10 mm` horizontal (`7,30 mm` normal a la pared por inclinación de `43,15°`) arroja una masa de `57,7 kg` solo en la campana, lo cual dificulta enormemente el montaje/desmontaje manual en un cubilote didáctico y encarece el rolado cónico. En calderería de gases de escape basta chapa de `3,2 mm` a `4,75 mm` (`1/8"`–`3/16"`).
3. **[DEFECTO DE INGENIERÍA — SECCIÓN DE CHIMENEA REDUCIDA]:** Para un cubilote de `Ø800 mm` interno (`5027 cm²`), una salida de `Ø200 mm` (`314 cm²`, relación `6,2 %`) estrangula el tiraje y genera sobrepresión/llamarada por la boca de carga. (En un cubilote didáctico de `Ø250–350 mm`, `Ø200 mm` sí resultaría adecuado).
4. **[DEFECTO DE FABRICABILIDAD — SIN BRIDAS NI APAGACHISPAS]:** Falta brida inferior abulonada para desmontar la campana durante la reparación del refractario, falta cuello cilíndrico superior para enchufar el caño de chimenea y falta previsión para cámara apagachispas (Capello, Cap. XII).

## 6. Supuestos y dudas (priorizadas)
1. **Unión cuerpo-campana:** ¿Se hará desmontable con brida abulonada (recomendado para rehacer el revestimiento refractario) o soldada fija?
2. **Espesor comercial definitivo:** ¿Reducir a chapa LAC F-24 de `3,2 mm (1/8")` o `4,75 mm (3/16")` en la fase de rediseño?
3. **Altura y diámetro de chimenea:** Confirmar si el conducto de chimenea superior llevará cuello cilíndrico de acople (`50–80 mm` de alto) y si se incluirá sombrerete apagachispas.

## 7. Detalles pendientes de modelar / tareas pendientes
- [x] Agregar pollera cilíndrica inferior (`h_pollera_campana = 25 mm`) y brida inferior abulonada coincidente (`Brida_Virola_12`, **soldada perimetralmente**, filete `z = 5 mm` IRAM 4536, `12× M10` coaxiales con `Cuerpo_Cubilote_01`; ver `FICHA_brida_virola_12.md`).
- [x] Agregar cuello cilíndrico superior (`h_cuello_chimenea = 60 mm`) y brida superior de chimenea (`Brida_Chimenea_13`, **soldada perimetralmente**, filete `z = 4 mm` IRAM 4536, `8× M8`; ver `FICHA_brida_chimenea_13.md`), con ambos símbolos nativos IRAM 4536 en `Plano_02_Campana_Chimenea`.
- [ ] Revisar ángulo/altura de cono (`l_campana = 350 mm`), diámetro comercial de chimenea (`Ø160 mm`) y cálculo de tiro con humedad ambiente al cerrar el dimensionamiento definitivo en Marimo.

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Masa excesiva (`57,7 kg`) y rolado cónico difícil en chapa de `10 mm` | Reducir a chapa comercial `3,2–4,75 mm` (`e_campana_normal`) reduciendo peso ~60 % | Alto (peso y costo) | Bajo | propuesta |
| 2 | Campana sin brida impide acceso cómodo al refractario | Agregar brida inferior plana soldada + bulonería M10 paso grueso | Alto (mantenimiento) | Medio | propuesta |
| 3 | Borde vivo en salida superior dificulta acoplar chimenea | Incorporar cuello cilíndrico superior de `60–80 mm` con brida o encastre macho | Medio (montaje) | Bajo | propuesta |
| 4 | Emisión de chispas en operación didáctica | Prever sombrerete apagachispas (pantalla cónica superior) según Capello | Alto (seguridad) | Medio | propuesta |
