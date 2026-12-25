"""Páginas y visuales del informe de Power BI (PBIR), escritos por tools/build_report.py.

Estándar para gerencia (el tablero se presenta en voz alta):
- el título de cada página es la conclusión, en una línea; sin subtítulo ni recuadros de lectura;
- a lo sumo una línea «Acción: …» al pie;
- el dato clave en azul y el resto en gris, con la anotación dentro del gráfico;
- KPI con flecha, color y comparación; el detalle técnico en tooltips y en páginas ocultas;
- recorrido de 5 páginas; «Sobre los datos», el detalle de concentración y la consulta de entidades
  quedan ocultas y se abren con botones.

Lienzo de 1280 × 720. Las cifras de los textos salen de reports/analisis/cifras_clave.csv (Fase 5).
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = {r["cifra"]: r["valor"] for r in csv.DictReader(
    (ROOT / "reports" / "analisis" / "cifras_clave.csv").open(encoding="utf-8"))}
FIRST_YEAR, LAST_YEAR, PREV_YEAR, LAST_FULL_YEAR = 2022, 2026, 2025, 2025
PERIOD = "ene–set"

INK, MUTED, PANEL = "#1b1f24", "#4a5058", "#ffffff"
ACCENT, GRAY, DARK = "#1f5f99", "#c3c8cf", "#6c757d"


# ---------------------------------------------------------------------------------------------
# Formato de cifras en español del Perú
# ---------------------------------------------------------------------------------------------

def num(value, decimals: int = 0) -> str:
    """1234567.8 -> '1 234 568' ; con decimales usa coma: 2,5."""
    text = f"{float(value):,.{decimals}f}"
    return text.replace(",", " ").replace(".", ",")


def pct(value, decimals: int = 1) -> str:
    return f"{num(float(value) * 100, decimals)} %"


def k(name: str) -> str:
    return KEY[name]


def kf(name: str) -> float:
    return float(KEY[name])


# ---------------------------------------------------------------------------------------------
# Piezas PBIR
# ---------------------------------------------------------------------------------------------

def lit(value: str) -> dict:
    return {"expr": {"Literal": {"Value": value}}}


def text(value: str) -> dict:
    return lit("'" + value.replace("'", "''") + "'")


def color(hex_code: str) -> dict:
    return {"solid": {"color": lit(f"'{hex_code}'")}}


def measure_ref(name: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": name}}


def color_by(measure_name: str) -> dict:
    """Color que sale de una medida que devuelve el código hexadecimal (formato condicional)."""
    return {"solid": {"color": {"expr": measure_ref(measure_name)}}}


def measure(name: str, display: str | None = None) -> dict:
    p = {"field": measure_ref(name), "queryRef": f"_Medidas.{name}", "nativeQueryRef": name}
    if display:
        p["displayName"] = display
    return p


def column(entity: str, prop: str, display: str | None = None, active: bool = False) -> dict:
    p = {"field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
         "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}
    if display:
        p["displayName"] = display
    if active:
        p["active"] = True
    return p


def sort_by(projection: dict, direction: str = "Descending") -> dict:
    return {"sort": [{"field": projection["field"], "direction": direction}]}


def container(title: str | None = None, background: bool = True) -> dict:
    objects = {
        "background": [{"properties": {"show": lit("true" if background else "false"),
                                       **({"color": color(PANEL), "transparency": lit("0D")} if background else {})}}],
        "border": [{"properties": {"show": lit("false")}}],
        "dropShadow": [{"properties": {"show": lit("false")}}],
        "subTitle": [{"properties": {"show": lit("false")}}],
        "title": [{"properties": {"show": lit("false")}}],
    }
    if title:
        objects["title"] = [{"properties": {
            "show": lit("true"), "text": text(title), "fontSize": lit("11D"),
            "fontColor": color(INK), "bold": lit("false"), "fontFamily": text("Segoe UI Semibold")}}]
    return objects


def position(x, y, w, h) -> dict:
    return {"x": x, "y": y, "z": 0, "height": h, "width": w, "tabOrder": 0}


def visual(name: str, pos: dict, body: dict) -> dict:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.12.0/schema.json",
        "name": name, "position": pos, "visual": body,
    }


def run(content: str, size: int, hex_code: str, bold: bool = False) -> dict:
    return {"value": content, "textStyle": {
        "fontFamily": "Segoe UI Semibold" if bold else "Segoe UI", "fontSize": f"{size}pt", "color": hex_code}}


def textbox(name, x, y, w, h, paragraphs, background=False) -> dict:
    """paragraphs: lista de párrafos; cada uno es (texto, pt, color, negrita) o una lista de esas tuplas."""
    paras = []
    for paragraph in paragraphs:
        runs = paragraph if isinstance(paragraph, list) else [paragraph]
        paras.append({"textRuns": [run(*r) for r in runs]})
    return visual(name, position(x, y, w, h), {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": paras}}]},
        "visualContainerObjects": container(background=background),
    })


def title(conclusion: str, width: int = 1060) -> dict:
    """El título es la conclusión de la página, en una sola línea."""
    return textbox("titulo", 24, 14, width, 48, [(conclusion, 20, INK, True)])


def action(content: str) -> dict:
    return textbox("accion", 24, 646, 1232, 34, [[("Acción: ", 12, ACCENT, True), (content, 12, INK, False)]])


def footer() -> dict:
    return textbox("fuente", 24, 688, 1232, 24, [(
        "Fuente: Perú Compras, órdenes de compra de bienes de los Catálogos Electrónicos (datosabiertos.gob.pe), "
        "enero 2022 – setiembre 2026. Montos con IGV. Elaboración propia.", 8, MUTED, False)])


def button(name, x, y, w, h, label, target: str | None = None, primary: bool = False) -> dict:
    """Botón de navegación: a una página (target) o «Volver» (target None)."""
    link = ({"show": lit("true"), "type": text("PageNavigation"), "navigationSection": text(target)} if target
            else {"show": lit("true"), "type": text("Back")})
    fg, bg = ("#ffffff", ACCENT) if primary else (ACCENT, "#ffffff")
    return visual(name, position(x, y, w, h), {
        "visualType": "actionButton",
        "objects": {
            "icon": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
            "text": [{"properties": {"show": lit("true")}},
                     {"properties": {"text": text(label), "fontColor": color(fg), "fontSize": lit("10D"),
                                     "fontFamily": text("Segoe UI Semibold"), "horizontalAlignment": text("center")},
                      "selector": {"id": "default"}}],
            "fill": [{"properties": {"show": lit("true"), "fillColor": color(bg), "transparency": lit("0D")},
                      "selector": {"id": "default"}}],
            "outline": [{"properties": {"show": lit("true"), "lineColor": color(ACCENT), "weight": lit("1D"),
                                        "roundEdge": lit("4D")}, "selector": {"id": "default"}}],
        },
        "visualContainerObjects": {**container(background=False), "visualLink": [{"properties": link}]},
        "drillFilterOtherVisuals": True,
    })


def info_button() -> dict:
    return button("boton_info", 1104, 20, 152, 32, "ⓘ  Sobre los datos", target="p8_notas")


def back_button() -> dict:
    return button("boton_volver", 1104, 20, 152, 32, "←  Volver", primary=True)


def card(name, x, y, w, h, measure_name, label, value_color=ACCENT, size=22) -> dict:
    return visual(name, position(x, y, w, h), {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [measure(measure_name)]}}},
        "objects": {
            "labels": [{"properties": {"fontSize": lit(f"{size}D"), "color": color(value_color),
                                       "fontFamily": text("Segoe UI Semibold"), "labelDisplayUnits": lit("1D")}}],
            "categoryLabels": [{"properties": {"show": lit("false")}}],
        },
        "visualContainerObjects": {**container(), "title": [{"properties": {
            "show": lit("true"), "text": text(label), "fontSize": lit("10D"), "fontColor": color(MUTED),
            "bold": lit("false"), "fontFamily": text("Segoe UI")}}]},
    })


def kpi(name, x, y, w, short, label) -> list[dict]:
    """Tarjeta de KPI: el valor (sin importar segmentadores) y, debajo, la comparación con flecha y color."""
    value = card(f"kpi_{name}", x, y, w, 92, f"KPI {short}", label, value_color=INK, size=24)
    change = visual(f"kpi_{name}_cambio", position(x, y + 92, w, 44), {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [measure(f"KPI {short} comparación")]}}},
        "objects": {
            "labels": [{"properties": {"fontSize": lit("11D"), "color": color_by(f"KPI {short} color"),
                                       "fontFamily": text("Segoe UI Semibold")}}],
            "categoryLabels": [{"properties": {"show": lit("false")}}],
        },
        "visualContainerObjects": container(),
    })
    return [value, change]


def axis_objects(categorical: bool = False, labels: bool = False, legend: bool = False,
                 value_axis: bool = True) -> dict:
    objects = {
        "categoryAxis": [{"properties": {"showAxisTitle": lit("false"), "gridlineShow": lit("false"),
                                         "labelColor": color(MUTED), "fontSize": lit("9D"),
                                         **({"axisType": text("Categorical")} if categorical else {})}}],
        # labelDisplayUnits 1 = sin abreviar: "3 135,8" y no "3,1 mil" (los montos ya están en millones)
        "valueAxis": [{"properties": {"show": lit("true" if value_axis else "false"), "showAxisTitle": lit("false"),
                                      "gridlineColor": color("#eef0f2"), "labelColor": color(MUTED),
                                      "fontSize": lit("9D"), "labelDisplayUnits": lit("1D")}}],
        "legend": [{"properties": {"show": lit("true" if legend else "false"), "position": text("Top"),
                                   "fontSize": lit("9D"), "labelColor": color(MUTED)}}],
    }
    if labels:
        objects["labels"] = [{"properties": {"show": lit("true"), "fontSize": lit("9D"), "color": color(INK),
                                             "labelDisplayUnits": lit("1D")}}]
    return objects


def chart(name, kind, x, y, w, h, chart_title, category, values, sort=None, categorical=False,
          labels=False, legend=False, fill_by=None, series_colors=None, tooltips=None, ref_line=None,
          value_axis=True) -> dict:
    """fill_by: medida que da el color de cada barra (dato clave en azul, el resto en gris).
    series_colors: color fijo por medida cuando hay varias series. ref_line: (valor, texto)."""
    state = {"Category": {"projections": [category]}, "Y": {"projections": values}}
    if tooltips:
        state["Tooltips"] = {"projections": tooltips}
    query = {"queryState": state}
    if sort:
        query["sortDefinition"] = sort
    objects = axis_objects(categorical, labels, legend, value_axis)
    if fill_by:
        objects["dataPoint"] = [{"properties": {"fill": color_by(fill_by)},
                                 "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]
    if series_colors:
        objects["dataPoint"] = [{"properties": {"fill": color(hex_code)}, "selector": {"metadata": p["queryRef"]}}
                                for p, hex_code in zip(values, series_colors)]
    if ref_line:
        value, label, show_label = ref_line
        objects["y1AxisReferenceLine"] = [{"properties": {
            "show": lit("true"), "displayName": text(label), "value": lit(f"{value}D"),
            "lineColor": color(INK), "transparency": lit("0D"), "style": text("dashed"), "width": lit("2D"),
            "position": text("front"), "dataLabelShow": lit("true" if show_label else "false"),
            "dataLabelText": text("Name"), "dataLabelColor": color(INK), "dataLabelHorizontalPosition": text("left"),
            "dataLabelVerticalPosition": text("above")}, "selector": {"id": "1"}}]
    return visual(name, position(x, y, w, h), {
        "visualType": kind, "query": query, "objects": objects,
        "visualContainerObjects": container(chart_title),
    })


def table(name, x, y, w, h, table_title, projections, sort=None, widths=None, font_colors=None,
          max_rank=None) -> dict:
    """widths: ancho en píxeles de cada columna. font_colors: {queryRef: medida de color}.
    max_rank: (medida de rango, n) deja solo las n primeras filas."""
    query = {"queryState": {"Values": {"projections": projections}}}
    if sort:
        query["sortDefinition"] = sort
    objects = {
        "columnHeaders": [{"properties": {"fontSize": lit("10D"), "fontColor": color(INK), "wordWrap": lit("true")}}],
        "values": [{"properties": {"fontSize": lit("10D"), "wordWrap": lit("false")}}],
        "total": [{"properties": {"totals": lit("false")}}],
        "grid": [{"properties": {"rowPadding": lit("4D")}}],
    }
    for query_ref, color_measure in (font_colors or {}).items():
        objects["values"].append({"properties": {"fontColor": color_by(color_measure)},
                                  "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}],
                                               "metadata": query_ref}})
    if widths:
        assert len(widths) == len(projections) and sum(widths) <= w - 40, name
        objects["columnWidth"] = [{"properties": {"value": lit(f"{width}D")}, "selector": {"metadata": p["queryRef"]}}
                                  for p, width in zip(projections, widths)]
    body = {"visualType": "tableEx", "query": query, "objects": objects,
            "visualContainerObjects": container(table_title)}
    result = visual(name, position(x, y, w, h), body)
    if max_rank:
        rank_measure, n = max_rank
        result["filterConfig"] = {"filters": [{
            "name": f"{name}_rango", "field": measure_ref(rank_measure), "type": "Advanced",
            "filter": {"Version": 2, "From": [{"Name": "m", "Entity": "_Medidas", "Type": 0}],
                       "Where": [{"Condition": {"Comparison": {
                           "ComparisonKind": 4,  # menor o igual
                           "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": rank_measure}},
                           "Right": {"Literal": {"Value": f"{n}L"}}}}}]},
            "howCreated": "User"}]}
    return result


def slicer(name, x, y, w, h, entity, prop, header) -> dict:
    return visual(name, position(x, y, w, h), {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [column(entity, prop, active=True)]}}},
        "objects": {
            "data": [{"properties": {"mode": text("Dropdown")}}],
            "selection": [{"properties": {"strictSingleSelect": lit("false"), "singleSelect": lit("false")}}],
            "header": [{"properties": {"show": lit("true"), "text": text(header)}}],
        },
        "visualContainerObjects": container(background=False),
    })


# ---------------------------------------------------------------------------------------------
# Recorrido principal (5 páginas)
# ---------------------------------------------------------------------------------------------

MONTO_M = measure("Monto (S/ millones)", "Monto (S/ millones)")
ANIO = column("dim_fecha", "anio", "Año", active=True)

p1 = {"name": "p1_resumen", "displayName": "1. Resumen", "visuals": [
    title(f"El Estado compra {pct(-kf('var_ene_set_2026'), 0)} menos que en {PREV_YEAR}, con menos proveedores",
          width=900),
    button("boton_entidades", 944, 20, 148, 32, "Consultar entidades", target="p7_entidades"),
    info_button(),
    *kpi("monto", 24, 72, 296, "monto (S/ millones)", f"Monto {PERIOD} {LAST_YEAR} (S/ millones)"),
    *kpi("ordenes", 336, 72, 296, "órdenes", f"Órdenes {PERIOD} {LAST_YEAR}"),
    *kpi("proveedores", 648, 72, 296, "proveedores", f"Proveedores que vendieron, {PERIOD} {LAST_YEAR}"),
    *kpi("gran_compra", 960, 72, 296, "% Gran Compra", f"Monto por Gran Compra, {PERIOD} {LAST_YEAR}"),
    chart("columnas_mensual", "clusteredColumnChart", 24, 224, 808, 410,
          f"Monto mensual (S/ millones) · {LAST_YEAR} en azul",
          column("dim_fecha", "mes_inicio", "Mes", active=True), [MONTO_M], fill_by="Color último año",
          tooltips=[measure("Órdenes"), measure("Ticket mediano", "Ticket mediano (S/)")]),
    chart("barras_rubro", "clusteredBarChart", 848, 224, 408, 410, "Parte del monto por rubro, 2022–2026",
          column("dim_catalogo", "rubro", "Rubro", active=True), [measure("Participación en el monto", "% del monto")],
          sort=sort_by(measure("Participación en el monto")), labels=True, fill_by="Color rubro", value_axis=False,
          tooltips=[MONTO_M]),
    action("averiguar si las entidades compran por otra vía o si de verdad compran menos."),
    footer(),
]}

ticket_up = float(k("ticket_mediano_2025")) / float(k("ticket_mediano_2022")) - 1
p2 = {"name": "p2_ordenes", "displayName": "2. Órdenes", "visuals": [
    title(f"Las órdenes cayeron {pct(-kf('var_ordenes_2022_2025'), 0)}, pero el ticket mediano subió "
          f"{pct(ticket_up, 0)}"),
    info_button(),
    chart("columnas_ordenes", "clusteredColumnChart", 24, 72, 608, 250, "Órdenes de compra por año",
          ANIO, [measure("Órdenes (años completos)", "Órdenes")], categorical=True, labels=True,
          fill_by="Color último año completo", value_axis=False),
    chart("columnas_ticket", "clusteredColumnChart", 648, 72, 608, 250, "Ticket mediano por orden (S/)",
          ANIO, [measure("Ticket mediano (años completos)", "Ticket mediano (S/)")], categorical=True, labels=True,
          fill_by="Color último año completo", value_axis=False),
    table("tabla_catalogos", 24, 336, 1232, 300, f"Los 7 catálogos con más monto en {PERIOD} {LAST_YEAR}", [
        column("dim_catalogo", "catalogo", "Catálogo"),
        column("dim_catalogo", "rubro", "Rubro"),
        measure(f"Monto {PERIOD} {LAST_YEAR} (S/ millones)", f"Monto {PERIOD} {LAST_YEAR} (S/ millones)"),
        measure(f"Var. {PERIOD} {LAST_YEAR} vs {PREV_YEAR}", f"Var. vs {PERIOD} {PREV_YEAR}"),
        measure(f"Proveedores {PERIOD} {LAST_YEAR}", f"Proveedores {PERIOD} {LAST_YEAR}"),
    ], sort=sort_by(measure(f"Monto {PERIOD} {LAST_YEAR} (S/ millones)")), widths=[330, 250, 230, 180, 200],
        font_colors={f"_Medidas.Var. {PERIOD} {LAST_YEAR} vs {PREV_YEAR}": "Color variación"},
        max_rank=("Rango del catálogo", 7)),
    action("vigilar que la consolidación de compras no deje fuera a los proveedores pequeños."),
    footer(),
]}

p3 = {"name": "p3_proveedores", "displayName": "3. Proveedores", "visuals": [
    title(f"Competencia amplia, pero {pct(-kf('var_proveedores_ene_set_2022_2026'), 0)} menos proveedores "
          f"que en {FIRST_YEAR}", width=900),
    button("boton_concentracion", 944, 20, 148, 32, "Detalle por catálogo", target="p6_concentracion"),
    info_button(),
    chart("columnas_proveedores", "clusteredColumnChart", 24, 72, 520, 566,
          f"Proveedores que vendieron, {PERIOD} de cada año",
          ANIO, [measure("Proveedores con ventas ene–set", "Proveedores")], categorical=True, labels=True,
          fill_by="Color primer y último año", value_axis=False),
    chart("barras_catalogos", "clusteredBarChart", 560, 72, 696, 566,
          f"Proveedores en los 7 mayores catálogos ({PERIOD}) · concentración baja en todos",
          column("dim_catalogo", "catalogo", "Catálogo", active=True),
          [measure(f"Proveedores {FIRST_YEAR} (7 mayores catálogos)", f"{PERIOD} {FIRST_YEAR}"),
           measure(f"Proveedores {LAST_YEAR} (7 mayores catálogos)", f"{PERIOD} {LAST_YEAR}")],
          sort=sort_by(measure(f"Proveedores {FIRST_YEAR} (7 mayores catálogos)")), labels=True, legend=True,
          series_colors=[DARK, ACCENT], value_axis=False,
          tooltips=[measure("HHI", "HHI (0 a 10 000)"), measure("Nivel de concentración", "Concentración")]),
    action("seguir cuántos proveedores siguen vendiendo en cada catálogo, no solo su concentración."),
    footer(),
]}

p4 = {"name": "p4_calendario", "displayName": "4. Calendario", "visuals": [
    title("Un tercio del gasto se va en octubre–diciembre"),
    info_button(),
    chart("columnas_mes", "clusteredColumnChart", 24, 72, 808, 566,
          f"Parte del gasto anual por mes (promedio {FIRST_YEAR}–{LAST_FULL_YEAR})",
          column("dim_fecha", "mes_nombre", "Mes", active=True), [measure("Participación promedio del mes", "% del año")],
          labels=True, fill_by="Color cierre de año", value_axis=False, ref_line=(1 / 12, "Reparto parejo: 8,3 %", True)),
    chart("columnas_cierre", "clusteredColumnChart", 848, 72, 408, 566,
          "Octubre–diciembre por año (línea: 25 %)",
          ANIO, [measure("Participación del último trimestre", "Octubre–diciembre")], categorical=True, labels=True,
          fill_by="Color cierre de año", value_axis=False, ref_line=(0.25, "Parejo: 25 %", False)),
    action("planificar inventario y capacidad de los proveedores para el último trimestre."),
    footer(),
]}

p5 = {"name": "p5_gran_compra", "displayName": "5. Gran Compra", "visuals": [
    title(f"{num(k('ordinarias_99_100k'))} compras quedaron justo debajo del umbral de Gran Compra"),
    info_button(),
    chart("histograma_umbral", "clusteredColumnChart", 24, 72, 808, 566,
          "Compras ordinarias por monto, en tramos de S/ 1 000 (eje en miles de S/)",
          column("fact_orden", "tramo_umbral_miles", "Tramo (miles de S/)", active=True),
          [measure("Órdenes en el tramo", "Órdenes")], fill_by="Color tramo"),
    textbox("nota_umbral", 452, 112, 300, 64, [
        (f"◄ {num(k('ordinarias_99_100k'))} compras justo bajo el umbral", 12, ACCENT, True),
        (f"S/ 99 000–99 999 · en los tramos vecinos, unas {num(k('promedio_tramos_vecinos_90_99k'))}", 9, MUTED, False),
    ]),
    chart("columnas_senales", "clusteredColumnChart", 848, 72, 408, 566, "Señales por año (2026: enero–setiembre)",
          ANIO, [measure("Órdenes ordinarias sobre el umbral", "Ordinarias de S/ 100 000 o más"),
                 measure("Órdenes en posibles compras partidas", "En posibles compras partidas")],
          categorical=True, labels=True, legend=True, series_colors=[DARK, ACCENT], value_axis=False),
    action("priorizar estos casos para revisión; son señales, no pruebas de irregularidad."),
    footer(),
]}

# ---------------------------------------------------------------------------------------------
# Páginas ocultas: se llega con botones
# ---------------------------------------------------------------------------------------------

p6 = {"name": "p6_concentracion", "displayName": "Detalle: concentración", "hidden": True, "visuals": [
    title(f"Concentración baja en los {k('catalogos_grandes')} catálogos grandes; alta solo en "
          f"{k('catalogos_concentrados')} chicos", width=840),
    slicer("segmentador_anio", 880, 8, 200, 56, "dim_fecha", "anio", "Año (vacío = todos)"),
    back_button(),
    table("tabla_concentracion", 24, 80, 1232, 600, "Concentración por catálogo (HHI: 0 a 10 000; baja bajo 1 500)", [
        column("dim_catalogo", "catalogo", "Catálogo"),
        MONTO_M,
        measure("Proveedores con ventas", "Proveedores"),
        measure("HHI"),
        measure("Nivel de concentración", "Concentración"),
        measure("Participación top 3 proveedores", "3 mayores"),
        measure("Proveedor líder"),
    ], sort=sort_by(MONTO_M), widths=[300, 140, 110, 90, 120, 100, 320]),
    footer(),
]}

p7 = {"name": "p7_entidades", "displayName": "Consulta: entidades", "hidden": True, "visuals": [
    title(f"{num(k('entidades_para_50'))} de {num(k('entidades'))} entidades hacen la mitad del gasto", width=640),
    slicer("segmentador_catalogo", 680, 8, 200, 56, "dim_catalogo", "catalogo", "Catálogo (vacío = todos)"),
    slicer("segmentador_anio", 888, 8, 200, 56, "dim_fecha", "anio", "Año (vacío = todos)"),
    back_button(),
    card("kpi_entidades", 24, 80, 264, 96, "Entidades compradoras", "Entidades que compraron"),
    card("kpi_top10", 304, 80, 264, 96, "Participación top 10 entidades", "Parte de las 10 mayores"),
    card("kpi_monto", 584, 80, 260, 96, "Monto (S/ millones)", "Monto (S/ millones)"),
    table("tabla_entidades", 24, 192, 820, 488, "Entidades por monto (elija una fila para ver en qué compra)", [
        column("dim_entidad", "entidad_unica", "Entidad"),
        column("dim_entidad", "ruc_entidad", "RUC"),
        MONTO_M,
        measure("Participación de la entidad", "% del monto"),
        measure("Órdenes"),
    ], sort=sort_by(MONTO_M), widths=[340, 110, 120, 95, 85]),
    chart("barras_rubro", "clusteredBarChart", 860, 80, 396, 600, "En qué compra la selección (S/ millones)",
          column("dim_catalogo", "rubro", "Rubro", active=True), [MONTO_M], sort=sort_by(MONTO_M), labels=True,
          series_colors=[ACCENT], value_axis=False),
    footer(),
]}

p8 = {"name": "p8_notas", "displayName": "Sobre los datos", "hidden": True, "visuals": [
    title("Sobre los datos"),
    back_button(),
    card("corte", 24, 80, 1232, 96, "Corte de datos", "Fecha de corte", value_color=INK, size=16),
    textbox("fuente_datos", 24, 192, 400, 240, [
        ("Fuente", 12, INK, True),
        ("57 archivos mensuales de órdenes de compra de bienes de los Catálogos Electrónicos de Perú Compras, "
         "en la Plataforma Nacional de Datos Abiertos (datosabiertos.gob.pe).", 10, INK, False),
        ("Montos con IGV, en soles, de todos los estados de la orden, como la cifra oficial.", 10, INK, False),
        ("El monto anual coincide con los boletines oficiales de Perú Compras de 2022 a 2025, con una diferencia "
         "máxima de 0,87 %.", 10, INK, False),
    ], background=True),
    textbox("advertencias", 440, 192, 816, 240, [
        ("Tres advertencias", 12, INK, True),
        ("1. Solo bienes: el catálogo de servicios ya no se publica en abierto.", 10, INK, False),
        ("2. Las señales de Gran Compra no prueban irregularidades: son reglas sobre datos públicos que ordenan qué "
         "revisar primero; puede haber compras distintas el mismo día.", 10, INK, False),
        (f"3. {LAST_YEAR} llega a setiembre: se compara enero–setiembre con enero–setiembre del año anterior.",
         10, INK, False),
        ("Definiciones, validaciones y código: github.com/MartinZapanaBerrospi/perucompras-procurement-analytics",
         10, ACCENT, False),
    ], background=True),
    footer(),
]}

PAGES = [p1, p2, p3, p4, p5, p6, p7, p8]
