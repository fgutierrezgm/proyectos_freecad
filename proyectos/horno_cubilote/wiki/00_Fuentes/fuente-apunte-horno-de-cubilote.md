---
id: 20261202-fuente-apunte-horno-de-cubilote
tipo: fuente
titulo: "Horno de cubilote (Apunte central de Obsidian)"
autor: "Apunte de cursado — Ciencia y Tecnología de los Materiales / Tecnología Mecánica"
estado: transcrito
paginas_relevantes: "Líneas 1–85 (nota completa)"
archivo_local_ref: "/home/fgutierrez/obsidian/F/Ms1/Horno de cubilote.md"
url_drive: ""
---

# Fuente: Apunte central `Horno de cubilote.md`

## Datos de registro
- **Archivo origen en Obsidian:** `/home/fgutierrez/obsidian/F/Ms1/Horno de cubilote.md` (85 líneas, 4 648 bytes).
- **Rol en el proyecto:** Nota maestra de partida del proyecto **Horno de Cubilote Didáctico**. Reúne requisitos del Prof. Bayona, proveedores locales, datos de proceso, dimensiones provisorias de práctica universitaria (norma `D.I.N. 6920`), especificaciones de coque, decisiones cerradas (`- [x]`), tareas pendientes (`- [ ]`), referencias bibliográficas y enlaces a capturas de libros.
- **Observaciones sobre adjuntos y grafías originales:**
  - En la línea 76 figura el adjunto incrustado `IMG_20260806_175201 1.jpg`, que es un duplicado exacto en bytes (1 927 878 bytes) de `IMG_20260806_175201.jpg` (línea 75) y se descarta en la transcripción de [[fuente-hilly-chaussin-cubilote]].
  - En el apunte original aparecen grafías literales del cursado que se conservan fielmente en la transcripción y se aclaran en las fichas correspondientes: `Chaussim` (portada real: `C. CHAUSSIN`), `Sturla. Praice Barreiro`, `desvantajas`, `Chicago lower tienda` (marca comercial por confirmar), `Chacarita guillén calle Salas`.

## Transcripción literal e íntegra (líneas 1–85)

```markdown
- **Rama del proyecto:** [tree/horno_cubilote](https://github.com/fgutierrezgm/proyectos_freecad/tree/horno_cubilote)
- **Carpeta del horno de cubilote:** [proyectos/horno_cubilote](https://github.com/fgutierrezgm/proyectos_freecad/tree/horno_cubilote/proyectos/horno_cubilote)
# Bayona (profesor a cargo en el proyecto):

Ladrillos refractarios de cuña silicosos (el número es el ángulo)
Diámetro +-800mm y 10-12mm pared (Chacarita guillén calle Salas)
Mortero refractario (cemento)
Ventilador radial (determinar) (Chicago lower tienda)
Variador de velocidad (2HP)
Analizador de gases (CO2, CO y NOX)
Fundente y coque, leña, fundición gris, silicio, vidrio pyrex (insumos de calderas)
Presupuesto (tanto en pesos y dólares como su equivalencia en litros de diesel)

# Datos
- Llenado: Coque metalúrgico, chatarra y fundente por capas y ferroaleaciones (averiguar cuales, donde conseguirlas y como) para eliminar azufre y desoxidar
- Sirve solo para fundiciones (también se la puede aprovechar para fundir otros metales como cobre o aluminio, dejar previsto)
- También se puede usar hornos de gas natural o aceite quemado (rotativos, sirve solo para fundiciones), inducción y de arco eléctrico. Comparar opciones
- Se carga por capas (averiguar procedimiento)
- Se precalienta
- El aire ingresa precalentado o sin precalentamiento (comparar opciones)
- Produce [[Fundición#Gris]]

# Ventajas - desvantajas
[Fuente::[[Procesos de Fundición Hornos.pdf#page=2]]]
- Ventajas:
	- Alta eficiencia térmica (contacto directo con el combustible) y posibilidad de trabajo continuo
- Desventajas: 
	- Contaminación con las impurezas del carbón (principalmente azufre)
	- Poca posibilidad de control de las condiciones químicas por la presencia de carbón en forma de [[Coque]] (atmósfera fuertemente reductora). Solo es adecuado para fundir un número reducido de aleaciones

# El cubilote de fundición 
Otra fuente posible: [[Abril.pdf#page=116]]
	Composición gases a la salida: [[Abril pdf page 118.png|Abril pdf page 118]]
	Tiene más cuestiones químicas, de rendimiento, fundentes y demás
Otra fuente: [[Siderurgia Pezzano.pdf#page=183]]
183-195
Para la parte de coque: `Libro biblioteca: Hierro,aceros y fundiciones`
[Fuente::[[Procesos de Fundición Hornos.pdf#page=4]]]
- [ ] ==Tarea:== Continuar leyendo el pdf de arriba, desde la página 13 (23-04-2025) #Tarea/Tec_materiales 
- Es como un [[Alto horno]] más pequeño, la diferencia es que este solo funde el metal y casi no cambia la composición del metal

---
# Práctica facultad (dimensiones provisorias, verificar)
- Medidas norma D.I.N. 6920
- Las soleras tienen 10° de inclinación 
- Fondo (Solera) abierto, una puerta con bisagra en la placa de la base (ver opciones de diseños para el cierre y la bisagra)
- Ventanas para ver el interior **Averiguar, Pyrex**
- Toberas
	- A unos 90 cm del fondo
	- Una tobera de aire cada 15 cm de diámetro interno a la altura de las toberas
- Escoriadero
	- 15 cm abajo de las toberas, siempre está abierto así salen las escorias que sobrenadan apenas llegan a ese nivel
- Puerta de carga
	- 3,6 m arriba de las toberas
- Chimenea
	- Sombrero y tela metálica en la punta, para que no escapen chispas y no se meta agua [[Siderurgia Pezzano.pdf#page=183]]
- **¿Va a ser de aire frío o caliente?**
- **¿Secciones desmontables?**
- Ritmo de fusión, en toneladas hora: 0.75 Kg de hierro por hora por centímetro cuadrado de área  transversal a la altura de las toberas

- Uso horno:
	- Antes de cargar el cubilote, se construye una cama de arena de unos 15 cm en el fondo, con una pendiente de 10° hacia la salida del metal
	- [[Coque]] utilizado: 
		- Duro y denso
		- <10% de ceniza
		- <1% azufre
		- Se coloca una cama de coque en la solera del cubilote (debe tener la altura suficiente para que el aire que entre por las toberas reaccione con este y produzca $CO$ y $CO_2$. De otra manera se favorece la oxidación del silicio y manganeso y la absorción de azufre, obteniéndose un hierro más blanco)
			- La capa de coque ocupa hasta 90 cm encima de la tobera en el fondo del cubilote
	- Carga metálica: una décima parte de el ritmo de fusión
- Otras fuentes: 
	- Sturla. Praice Barreiro 
	- Siderurgia Pezzano
	- Curso básico de metalurgia y siderurgia, G. Hilly y C. Chaussim
		- ![[IMG_20260806_175149.jpg]]
		- ![[IMG_20260806_175201.jpg]]
		- ![[IMG_20260806_175201 1.jpg]]
		- ![[IMG_20260806_175213.jpg]]
		- ![[IMG_20260806_175223.jpg]]
		- ![[IMG_20260806_175232.jpg]]

# Pasos a futuro
- [x] Cambiar orificio de sangrado (boca de colada) a 20 - 40 mm 
- [x] La tapa de carga debe ser tipo guillotina
```

## Fuentes y notas enlazadas en este vault
- Fuentes transcritas: [[fuente-hilly-chaussin-cubilote]], [[transcripcion-abril-pag-118-gases-salida]], [[fuente-nota-fundicion]], [[fuente-nota-alto-horno]]
- Fuentes PDF pendientes de lectura: [[fuente-procesos-fundicion-hornos]], [[fuente-abril-metalurgia]], [[fuente-siderurgia-pezzano]]
- Fuentes pendientes de conseguir: [[fuente-norma-din-6920]], [[fuente-hierro-aceros-fundiciones]], [[fuente-sturla-apraiz-barreiro]]
- Decisiones y mapa principal: [[requisitos-prof-bayona]], [[proveedores-y-presupuesto]], [[MOC_Horno_Cubilote]]
