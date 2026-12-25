# Tablero de Power BI (PBIP)

> Fase 6 · Estado: **cerrada** (2026-10-13). **[Ver el tablero publicado](https://app.powerbi.com/view?r=eyJrIjoiZjYzMGVmYjAtNWMwNS00Y2RkLTliM2UtZjk5ZmJkNmRmMWYzIiwidCI6IjFlYmE0NDNmLTIzZTUtNDUzNC05MGQxLTA5NzZhYWJlODZhYyIsImMiOjR9&pageName=p1_resumen)**

El informe se guarda como **Power BI Project**: el modelo en TMDL y el informe en PBIR (JSON),
todo en texto, revisable en GitHub sin abrir Power BI. **Ninguno de los dos se armó a mano.** Los
generan dos scripts, así que cada visual, medida y relación está en el historial de cambios:

```bash
python tools/build_model.py    # modelo: tablas, relaciones y 74 medidas DAX
python tools/build_report.py   # informe: 8 páginas (5 visibles), 63 visuales, tema propio
```

## Cómo abrirlo

1. Clona el repositorio. Los datos que lee el tablero (`data/curated/*.csv`) vienen incluidos: no
   hace falta ejecutar el pipeline.
2. Abre `perucompras.pbip` con **Power BI Desktop** (se construyó con la versión 2.157; necesita
   soporte para el formato de informe PBIR).
3. Si clonaste en otra carpeta: *Inicio → Transformar datos → Editar parámetros* y cambia
   **`RutaDatos`** por la ruta de tu copia de `data/curated/`, con la barra final.
4. *Inicio → Actualizar*. El repositorio no guarda la caché de datos (`.pbi/cache.abf`), así que
   el primer refresco es obligatorio. Carga 511 782 órdenes en menos de un minuto.

## Páginas

El tablero se presenta en voz alta a gerencia, así que la pantalla lleva poco texto
(rediseño del 2026-11-23):
- **título = conclusión**, en una línea y con su cifra; sin subtítulo ni recuadros de lectura;
- **a lo sumo una línea «Acción: …»** al pie;
- **el dato clave en azul y el resto en gris**, con la anotación dentro del gráfico;
- **KPI con flecha, color y comparación** (enero–setiembre de 2026 contra el mismo periodo de 2025);
- **el detalle técnico en tooltips y en páginas ocultas** a las que se llega con botones.

Los títulos toman sus cifras de [`reports/analisis/cifras_clave.csv`](../reports/analisis/cifras_clave.csv):
ninguna cifra se escribió a mano, así que el tablero no puede contradecir al análisis.

**Recorrido principal (5 páginas):**

| Página | Título (la conclusión) | Qué tiene |
|---|---|---|
| ![](../docs/img/01_resumen.png) **1. Resumen** | El Estado compra 21 % menos que en 2025, con menos proveedores | 4 KPI con su variación, monto mensual en columnas (2026 en azul), parte del monto por rubro (los dos mayores en azul) |
| ![](../docs/img/02_ordenes.png) **2. Órdenes** (P1) | Las órdenes cayeron 34 %, pero el ticket mediano subió 55 % | Órdenes y ticket mediano por año completo; los 7 catálogos con más monto en 2026 y su variación en rojo o verde |
| ![](../docs/img/03_proveedores.png) **3. Proveedores** (P2) | La competencia es amplia, pero hay 35 % menos proveedores que en 2022 | Proveedores activos enero–setiembre por año; 2022 contra 2026 en los 7 mayores catálogos, con el HHI en el tooltip |
| ![](../docs/img/04_calendario.png) **4. Calendario** (P4) | Un tercio del gasto se va en octubre–diciembre | Parte del gasto por mes con la línea del reparto parejo (8,3 %); octubre–diciembre por año contra el 25 % |
| ![](../docs/img/05_gran_compra.png) **5. Gran Compra** (P5′) | 286 compras quedaron justo debajo del umbral de Gran Compra | Histograma en tramos de S/ 1 000 con el tramo S/ 99 000–99 999 en azul y anotado; señales por año |

**Páginas ocultas** (no salen en las pestañas del informe publicado):

| Página | Se abre con | Qué tiene |
|---|---|---|
| ![](../docs/img/06_detalle_concentracion.png) **Detalle: concentración** | Botón *Detalle por catálogo* (página 3) | HHI, 3 mayores y proveedor líder de los 29 catálogos, con segmentador de año |
| ![](../docs/img/07_consulta_entidades.png) **Consulta: entidades** (P3) | Botón *Consultar entidades* (página 1) | Las 2 348 entidades por monto; al elegir una, en qué rubros compra |
| ![](../docs/img/08_sobre_los_datos.png) **Sobre los datos** | Botón *ⓘ Sobre los datos* (todas las páginas) | Fuente, fecha de corte y tres advertencias. Definiciones y validaciones, en el [README](../README.md) |

En Power BI Desktop los botones se usan con **Ctrl + clic**; en el informe publicado, con clic.

## Decisiones de diseño

- **KPI que no dependen de segmentadores.** Las medidas `KPI …` (carpeta *8. Tablero*) fijan
  enero–setiembre de 2026 y lo comparan con el mismo periodo de 2025. Antes la variación interanual
  pedía elegir un año y la columna aparecía vacía al abrir la página.
- **Comparaciones justas con 2026.** Como 2026 llega hasta setiembre, los gráficos por año usan
  enero–setiembre o solo años completos (*Órdenes*, *Calendario*).
- **Columnas en vez de una línea suavizada** para el monto mensual: la curva *spline* exageraba las
  caídas de enero.
- **Color por medida.** Una medida devuelve el color de cada barra (`Color tramo`, `Color rubro`…):
  así el dato clave queda en azul aunque cambien los datos.
- **Tablas de 7 filas.** Un filtro sobre la medida `Rango del catálogo` deja los 7 catálogos con más
  monto en 2026; la comparación de proveedores usa los 7 mayores **que existían en 2022 y en 2026**
  (*Bienes y herramientas diversos* cerró en 2025 y lo reemplazó *Accesorios domésticos y bienes
  diversos*: compararlos daría una caída falsa).
- **Montos en millones sin abreviar.** Power BI abrevia por defecto ("3,2 mil" en lugar de
  3 223,3). Se desactivó en etiquetas, ejes y tarjetas.
- **Histograma en tramos de S/ 1 000.** El tramo de S/ 99 000 tiene 286 órdenes; sus vecinos, unas
  110, y el de S/ 100 000, 20. La columna `tramo_umbral_miles` se calcula en el modelo.
- **Nombres repetidos con RUC.** Las tablas usan `entidad_unica`, así que las tres
  *Municipalidad Distrital de Miraflores* aparecen por separado.
- **Tema propio** ([`PeruCompras.json`](perucompras.Report/StaticResources/RegisteredResources/PeruCompras.json)):
  un color de acento, fondo gris claro y tarjetas blancas, sin sombras ni bordes.

## Cómo se verificó

1. **Pruebas automáticas** ([`tests/test_powerbi.py`](../tests/test_powerbi.py)), en GitHub
   Actions:
   - ningún visual se sale del lienzo de 1280 × 720 ni se encima con otro;
   - cada medida y columna que usa un visual existe en el modelo;
   - cada página tiene título y pie, y cada anotación queda dentro de su gráfico;
   - los archivos versionados son exactamente los que producen los generadores.
2. **Medidas contra Python.** Las 45 medidas de análisis: 363 comparaciones en Power BI Desktop, cero diferencias (ver la
   [Fase 4](../docs/04_modelado.md)).
3. **Revisión visual de cada página** en Power BI Desktop. Encontró y corrigió:
   - montos abreviados ("3,2 mil", "512 mil");
   - un histograma aplastado por el grupo "(En blanco)";
   - un eje mensual con barra de desplazamiento;
   - una variación interanual sin sentido sin año elegido;
   - columnas cortadas y un título encimado con un segmentador.

   En el rediseño, las 29 medidas nuevas del tablero (KPI, comparaciones, rangos y colores) se
   revisaron con consultas DAX contra las cifras de la Fase 5 (por ejemplo, −21,2 % del monto y
   1 275 proveedores en enero–setiembre de 2026), y la revisión visual corrigió tarjetas cortadas,
   un formato de miles distinto en el gráfico de rubros y la búsqueda de pestañas ocultas en las capturas.

## Capturas

`docs/img/` se genera con dos scripts. El primero cambia de página con UI Automation y captura la
ventana con `PrintWindow`, sin mover el mouse ni quitarle el foco a otras ventanas. El segundo
recorta el lienzo:

```powershell
powershell -ExecutionPolicy Bypass -File tools\capturas.ps1 -Salida <carpeta>
python tools\recortar_capturas.py <carpeta>
```

## Qué hay en cada carpeta

```
powerbi/
├── perucompras.pbip                        # lo que se abre en Power BI Desktop
├── perucompras.SemanticModel/definition/
│   ├── model.tmdl · expressions.tmdl       # cultura es-PE, parámetro RutaDatos
│   ├── relationships.tmdl                  # 5 relaciones
│   └── tables/                             # 6 tablas y _Medidas (74 medidas)
└── perucompras.Report/
    ├── definition/pages/                   # 8 páginas, un visual por carpeta
    └── StaticResources/RegisteredResources/PeruCompras.json   # tema
```
