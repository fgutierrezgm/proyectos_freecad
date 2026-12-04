---
id: 20261202-moc-horno-cubilote
tipo: moc
temas: [cubilote, zettelkasten, metalurgia, diseno-mecanico, tablero]
estado: verificado
fuentes:
  - referencia: "Apunte central Horno de cubilote.md ([[fuente-apunte-horno-de-cubilote]])"
    pagina: "líneas 1–85 (estructura integral)"
  - referencia: "Memoria de cálculo MC_01_Demo_Integral_Cubilote ([[MC_01_Demo_Integral_Cubilote]])"
    pagina: "espejo en 25_Memorias_Calculo/"
---

# Tablero Principal — Horno de Cubilote Didáctico

Centro de control del proyecto **Horno de Cubilote Didáctico** (Ingeniería Mecánica — *Ciencia y Tecnología de los Materiales* / *Proyecto Mecánico*).  
**Repositorio GitHub:** [proyectos_freecad / horno_cubilote](https://github.com/fgutierrezgm/proyectos_freecad/tree/horno_cubilote/proyectos/horno_cubilote)

---

## Acciones Rápidas (1 clic — Linux y Windows)

```dataviewjs
const path = require("path");
const fs = require("fs");
const cp = require("child_process");
const { shell } = require("electron");

const vaultDir = app.vault.adapter.basePath;
const proyDir = path.resolve(vaultDir, "..");
const repoDir = path.resolve(proyDir, "..", "..");
const isWin = process.platform === "win32";

const wrap = dv.el("div", "", {
  attr: {
    style: "display:flex; flex-wrap:wrap; gap:10px; margin:8px 0 12px 0; align-items:center;"
  }
});

const outBox = dv.el("pre", "", {
  attr: {
    style: "display:none; padding:12px; border-radius:8px; background:var(--background-secondary); border:1px solid var(--background-modifier-border); font-size:12px; white-space:pre-wrap; max-height:280px; overflow:auto;"
  }
});

function crearBoton(texto, colorBorde, onClick) {
  const btn = document.createElement("button");
  btn.textContent = texto;
  btn.style.cssText = `cursor:pointer; padding:8px 14px; border-radius:8px; font-weight:600; font-size:13px; border:1.5px solid ${colorBorde}; background:var(--background-secondary); color:var(--text-normal);`;
  btn.addEventListener("mouseenter", () => { btn.style.background = "var(--background-modifier-hover)"; });
  btn.addEventListener("mouseleave", () => { btn.style.background = "var(--background-secondary)"; });
  btn.addEventListener("click", onClick);
  wrap.appendChild(btn);
}

// 1. Abrir Marimo local editable
crearBoton("🧮 Abrir Memoria en Marimo (Local)", "#2ea043", () => {
  new Notice("🧮 Iniciando Marimo local... se abrirá en tu navegador en unos segundos.");
  if (isWin) {
    const bat = path.join(proyDir, "abrir_calculos.bat");
    const child = cp.spawn("cmd.exe", ["/c", "start", "", bat], { cwd: proyDir, detached: true, stdio: "ignore" });
    child.unref();
  } else {
    const sh = path.join(proyDir, "abrir_calculos.sh");
    const child = cp.spawn("bash", [sh], { cwd: proyDir, detached: true, stdio: "ignore" });
    child.unref();
  }
});

// 2. Abrir HTML estático instantáneo en GitHub Pages
crearBoton("🌐 Memoria Online Rápida", "#388bfd", () => {
  shell.openExternal("https://fgutierrezgm.github.io/proyectos_freecad/horno_cubilote/01_demo_integral_cubilote_estado.html");
});

// 3. Abrir HTML interactivo WASM (sliders en navegador)
crearBoton("🎛️ Memoria Online Interactiva (WASM)", "#8957e5", () => {
  new Notice("🎛️ Abriendo versión WebAssembly (tarda ~10-15 s en iniciar Python en el navegador)...");
  shell.openExternal("https://fgutierrezgm.github.io/proyectos_freecad/horno_cubilote/01_demo_integral_cubilote_interactivo_wasm.html");
});

// 4. Abrir Ensamblaje en FreeCAD
crearBoton("⚙️ Abrir Ensamblaje en FreeCAD", "#d29922", () => {
  const fcstd = path.join(proyDir, "ensamblajes", "Ensamblaje_Horno_Cubilote.FCStd");
  if (!fs.existsSync(fcstd)) {
    new Notice("❌ No se encontró: " + fcstd);
    return;
  }
  new Notice("⚙️ Abriendo Ensamblaje_Horno_Cubilote.FCStd en FreeCAD...");
  if (isWin) {
    shell.openPath(fcstd);
  } else {
    const bin = fs.existsSync("/snap/bin/freecad") ? "/snap/bin/freecad" : "freecad";
    const child = cp.spawn(bin, [fcstd], { cwd: proyDir, detached: true, stdio: "ignore" });
    child.unref();
  }
});

// 5. Ver diferencias Marimo -> FreeCAD (Paso 1)
crearBoton("🔄 Ver Diferencias Marimo → FreeCAD", "#3fb950", () => {
  const scriptSync = fs.existsSync(path.join(proyDir, "_herramientas", "sincronizar_calculos.py"))
    ? path.join(proyDir, "_herramientas", "sincronizar_calculos.py")
    : path.join(repoDir, "_herramientas", "sincronizar_calculos.py");
  const candsPy = isWin
    ? [
        path.join(proyDir, ".venv_calculos", "Scripts", "python.exe"),
        path.join(repoDir, ".venv_calculos", "Scripts", "python.exe"),
        "python"
      ]
    : [
        path.join(proyDir, ".venv_calculos", "bin", "python"),
        path.join(repoDir, ".venv_calculos", "bin", "python"),
        "python3"
      ];
  const pyBin = candsPy.find(p => p === "python" || p === "python3" || fs.existsSync(p));
  outBox.style.display = "block";
  outBox.textContent = "⏳ Comparando parámetros de Marimo contra FreeCAD...";
  cp.execFile(pyBin, [scriptSync], { cwd: repoDir, env: { ...process.env, PROYECTO: "horno_cubilote" } }, (err, stdout, stderr) => {
    outBox.textContent = (stdout || "") + (stderr ? "\n" + stderr : "") + (err ? "\nError: " + err.message : "");
  });
});

// 6. Abrir carpeta del proyecto
crearBoton("📁 Abrir Carpeta del Proyecto", "#8b949e", () => {
  shell.openPath(proyDir);
});
```

> [!note]- Respaldo por terminal (si usás Obsidian sin plugins comunitarios o desde GitHub web)
> - **Linux/macOS (Marimo):** `./proyectos/horno_cubilote/abrir_calculos.sh`
> - **Windows (Marimo):** doble clic en `proyectos\horno_cubilote\abrir_calculos.bat`
> - **Nota espejo de la memoria:** [[MC_01_Demo_Integral_Cubilote]]

---

## Empieza Aquí (Guía Rápida para Colaboradores en 3 Pasos)

> [!info] Flujo de trabajo del proyecto: **Wiki (por qué) → Marimo (cuánto) → FreeCAD (cómo)**
> 1. **Entendé las decisiones y el estado:** recorré este tablero y los dos Sub-MOCs: [[MOC_Metalurgia_y_Termoquimica]] (proceso, coque, gases, fundición gris) y [[MOC_Diseno_Mecanico_y_Proyecto]] (requisitos, proveedores, geometría).
> 2. **Explorá y verificá parámetros en Marimo:** abrí la memoria arriba; cada deslizador tiene semáforos y cita su nota atómica en esta wiki.
> 3. **Trabajá en FreeCAD sin romper nada:** cada una de las 11 piezas vive en `piezas/generar_<pieza>.py` + `FICHA_<pieza>.md` (donde se registran defectos y mejoras pendientes). Nunca sobrescribas el CAD sin revisar antes el Paso 1 de sincronización.

---

## Estado del Proyecto por Fase

| Fase / Entregable | Estado | Avance actual | Referencia clave |
|---|---|---|---|
| **1. Wiki Zettelkasten y Bibliografía** | 🟢 Activo | 17 fuentes (Capello OCR, Chicago Blower, EPN 2009, UNAM 1992) + 27 notas atómicas | [[MOC_Metalurgia_y_Termoquimica]] · [[MOC_Diseno_Mecanico_y_Proyecto]] |
| **2. Memoria de Cálculo (Marimo)** | 🟢 Operativa | Predimensionamiento + benchmark EPN/UNAM + soplador `≤ 2 HP` + checklist operativo | [[MC_01_Demo_Integral_Cubilote]] |
| **3. Piezas CAD Base (fiel al prototipo)** | 🟢 Completa | **11/11 piezas** 100 % paramétricas CSG + planos IRAM embebidos (`VALIDACION: OK`) | `ESTADO_PARAMETRICO_PIEZAS.md` · `FICHA_*.md` |
| **4. Ensamblaje Modular Nativo** | 🟢 Completo | **19 instancias** (`App::Link` + `LCS_*` + juntas móviles `Revolute`/`Slider`) | `ensamblajes/Ensamblaje_Horno_Cubilote.FCStd` |
| **5. Rediseño Definitivo (`2 HP`)** | 🟡 Pendiente | Escala `Ø230–300` vs `Ø800`, `Subensamblaje_Boca_Carga` c/polea, caja viento rectangular | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| **6. Repo Colaborativo (Fase 2)** | 🟡 Pendiente | `README.md`, `CONTRIBUTING.md`, `pyproject.toml`, exportador headless PDF/SVG | Pendiente tras revisión del tablero |

---

## Panel Vivo de Administración (`Dataview`)

> [!warning] Divergencia de escala abierta (`Ø230–300 mm` didáctico vs `Ø800 mm` prototipo/Bayona)
> El prototipo CAD actual (`Ø800 mm`, `20×Ø20 mm`) exige ~`12–15 CV`, incompatible con el variador de **`2 HP`**. Las tesis probadas en caliente ([[comparativa-cubilotes-didacticos-construidos]]) validan la franja **`Ø230–254 mm`** (`4–6` toberas, `16–25 %·F`). Definir escala final antes de fabricar.

### Pendientes y Tareas Abiertas (automático desde todo el vault)
```dataview
TASK
FROM ""
WHERE !completed
GROUP BY file.link
```

> [!success]- Tareas Completadas (clic para desplegar)
> ```dataview
> TASK
> FROM ""
> WHERE completed
> GROUP BY file.link
> ```

### Consultas Pendientes a Cátedra / Profesores (`#Consulta/Cubilote`)
> Para agregar una consulta desde cualquier nota del vault, escribí `- [ ] Tu pregunta #Consulta/Cubilote` y aparecerá automáticamente aquí.
```dataview
TASK
FROM #Consulta/Cubilote
WHERE !completed
GROUP BY file.link
```

### Decisiones Abiertas y En Evaluación (`20_Decisiones_Diseno/`)
```dataview
TABLE estado AS "Estado", temas AS "Temas"
FROM "20_Decisiones_Diseno"
WHERE estado != "cerrada"
SORT file.name ASC
```

### Fuentes Pendientes de Lectura o por Conseguir (`00_Fuentes/`)
```dataview
TABLE autor AS "Autor", estado AS "Estado", paginas_relevantes AS "Alcance"
FROM "00_Fuentes"
WHERE estado = "pendiente_lectura" OR estado = "pendiente_conseguir"
SORT estado ASC, file.name ASC
```

### Memorias de Cálculo Espejadas (`25_Memorias_Calculo/`)
```dataview
TABLE estado AS "Estado", file.mtime AS "Última actualización"
FROM "25_Memorias_Calculo"
SORT file.name ASC
```

---

## Catálogo Completo del Vault (Índices Colapsables — Respaldo Estático)

> [!abstract]- Capa 1 — Catálogo de Fuentes y Bibliografía (`00_Fuentes/` — 17 fichas)
> **Fuentes transcritas o relevadas (`9`):**
> - [[fuente-apunte-horno-de-cubilote]] — Transcripción literal de `Horno de cubilote.md`.
> - [[fuente-nota-fundicion]] — Transcripción literal de `Fundición.md` (foco en fundición gris).
> - [[fuente-nota-alto-horno]] — Transcripción literal de `Alto horno.md`.
> - [[fuente-hilly-chaussin-cubilote]] — *Curso básico de metalurgia y siderurgia*, Hilly & Chaussin (1960, UNCUYO, pp. 130–133).
> - [[transcripcion-abril-pag-118-gases-salida]] — *Metalurgia técnica y fundición*, E. R. Abril (p. 118).
> - [[fuente-tecnologia-fundicion-capello]] — *Tecnología de la Fundición*, E. Capello (Cap. XII + Tabla XIX + Cap. XVII; corrige cita `D.I.N. 6920`).
> - [[fuente-catalogo-chicago-blower]] — Catálogos oficiales **Chicago Blower Argentina S.A.** (`D53`, `D99 SW`, `D2300B SW`, `D16A SW`).
> - [[fuente-cubilote-ingenieria-mecanica]] — Tesis Ing. Mecánica EPN Quito (Medina & Taco, 2009, 250 pp., `Ø230 mm`, aire `300 °C`, cuba desmontable).
> - [[fuente-cubilote-ingenieria-quimica]] — Tesis Ing. Química Metalúrgica UNAM (Bautista & Sandoval, 1992, 123 pp., `Ø254 mm`, 6 lecciones de arranque).
>
> **Pendientes de lectura (`5`):**
> - [[fuente-procesos-fundicion-hornos]] · [[fuente-abril-metalurgia]] · [[fuente-siderurgia-pezzano]] · [[fuente-tp-integrador-horno-cubilote]] · [[fuente-procesos-fundicion]]
>
> **Pendientes de conseguir (`2`) + Obsoleta corregida (`1`):**
> - [[fuente-hierro-aceros-fundiciones]] · [[fuente-sturla-apraiz-barreiro]] · [[fuente-norma-din-6920]] *(corregida → Capello)*

> [!abstract]- Capa 2 — Notas Atómicas (`10_Notas_Atomicas/` — 27 notas)
> **Metalurgia, Fundición y Gases (4):**
> - [[fundicion-gris-metalurgia]] · [[segunda-fusion-fundicion]] · [[oxidacion-silicio-manganeso-ferroaleaciones]] · [[composicion-gases-salida-cubilote]]
>
> **Termoquímica, Coque y Balance Térmico (5):**
> - [[reacciones-combustion-cubilote]] · [[balance-termico-consumo-coque]] · [[especificacion-coque-metalurgico]] · [[cama-coque-relleno-altura]] · [[carga-por-capas-y-fundente]]
>
> **Geometría, Toberas y Aerodinámica (12 — incluye 3 semillas Marimo):**
> - [[relacion-area-toberas]] *(Marimo)* · [[velocidad-aire-toberas]] *(Marimo)* · [[esbeltez-altura-util-cubilote]] *(Marimo)*
> - [[partes-funcionales-cubilote]] · [[altura-y-distribucion-toberas]] · [[ritmo-fusion-seccion-crisol]] · [[geometria-solera-cama-arena]] · [[escoriadero-nivel-y-operacion]] · [[altura-puerta-carga-cubilote]] · [[chimenea-y-arrestallamas]] · [[presion-soplado-ventiladores]] · [[ladrillos-refractarios-cuna-silicosos]]
>
> **Comparativas, Operación Didáctica y Moldeo (6):**
> - [[ventajas-desventajas-cubilote]] · [[comparativa-alto-horno-vs-cubilote]] · [[comparativa-cubilotes-didacticos-construidos]] · [[lecciones-arranque-operacion-cubilotes-pequenos]] · [[precalentamiento-aire-y-cuba-desmontable-didactico]] · [[principios-moldeo-y-defectos-fundicion]]

> [!abstract]- Capa 3 — Decisiones de Diseño y Gestión (`20_Decisiones_Diseno/` — 6 notas)
> - **Cerradas:** [[dec-orificio-sangrado-20-40mm]] · [[dec-tapa-carga-guillotina]]
> - **Requisitos / En evaluación / Abiertas:** [[requisitos-prof-bayona]] · [[proveedores-y-presupuesto]] · [[comparativa-tipos-hornos]] · [[dudas-abiertas-diseno-mecanico-y-proceso]]

> [!abstract]- Capa 4 — Sub-MOCs y Memorias de Cálculo (`30_MOC/` y `25_Memorias_Calculo/`)
> - [[MOC_Metalurgia_y_Termoquimica]] — Sub-MOC *Ciencia y Tecnología de los Materiales*
> - [[MOC_Diseno_Mecanico_y_Proyecto]] — Sub-MOC *Diseño Mecánico y Proyecto*
> - [[MC_01_Demo_Integral_Cubilote]] — Espejo de la memoria reactiva Marimo + croquis SVG
