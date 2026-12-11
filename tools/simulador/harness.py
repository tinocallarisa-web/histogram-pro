# -*- coding: utf-8 -*-
"""Simulador Playwright de Histogram Pro 1.6: formato dinámico (F11), tarjeta Accesibilidad (D10), fx detectable por OKviz y
marca de agua común. Datos: Begudes Nord (ficticia), bultos por entrega, una fila por entrega.

    node build-test.js --free && rm -rf .tmp/sim_free && cp -r .tmp/drop .tmp/sim_free
    node build-test.js        && rm -rf .tmp/sim_pro  && cp -r .tmp/drop .tmp/sim_pro
    python tools/simulador/harness.py        → comprobaciones y capturas en tools/simulador/capturas/
    python tools/simulador/harness.py ficha  → imágenes de la ficha (60_* a 62_*)
"""
import asyncio, io, json, os, random, sys
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capturas")
FALLOS = []

STUB = r"""
window.__ev = [];
window.powerbi = { visuals: { plugins: {} }, extensibility: {} };
(function(){
 function mkId(k){ return { __k:k, getKey(){return k;}, getSelector(){return {k};}, equals(o){return !!o && o.__k===k;}, includes(o){ return !!o && o.__k===k; } }; }
 window.__persist = []; window.__calls = [];
 window.__host = {
  eventService: { renderingStarted(){ __ev.push('S'); }, renderingFinished(){ __ev.push('F'); }, renderingFailed(o,m){ __ev.push('X'); console.error('FAILED', m); } },
  createSelectionManager(){ return { select(ids){ __calls.push(['select', (ids||[]).length]); return Promise.resolve([]); }, clear(){ __calls.push(['clear']); return Promise.resolve(); }, getSelectionIds(){ return []; },
     hasSelection(){ return !!window.__hasSel; }, registerOnSelectCallback(){}, showContextMenu(id){ __calls.push(['menu', id ? id.getKey() : null]); return Promise.resolve(); } }; },
  applyJsonFilter(f, o, p, a){ __calls.push(['filter', a]); },
  createSelectionIdBuilder(){ const k=[]; return { withCategory(c,i){ k.push(c.source.queryName+'='+c.values[i]); return this; },
     withMeasure(m){ k.push(m); return this; }, withSeries(){ return this; }, createSelectionId(){ return mkId(k.join('|')); } }; },
  createLocalizationManager(){ return { getDisplayName(k){ return k; } }; },
  tooltipService: { enabled(){ return true; }, show(o){ window.__tip = o; }, move(){}, hide(){} },
  subSelectionService: { subSelect(){}, updateRegionOutlines(){} },
  hostCapabilities: { allowInteractions: true }, locale: 'en-US',
  colorPalette: { isHighContrast: !!window.__sysHC, foreground:{value: window.__sysHC ? '#FFFF00' : '#252423'}, background:{value: window.__sysHC ? '#000000' : '#FFFFFF'},
    foregroundNeutralSecondary:{value:'#605E5C'}, foregroundSelected:{value:'#1AEBFF'}, getColor(k){ return {value:'#118DFF'}; } },
  fetchMoreData(){ return false; }, persistProperties(p){ __persist.push(p); }, launchUrl(){}, displayWarningIcon(){}, hideWarningIcon(){},
 };
 if (window.__license) window.__host.licenseManager = {
   getAvailableServicePlans(){ return Promise.resolve({ plans: window.__plans || [], isLicenseUnsupportedEnv: false, isLicenseInfoAvailable: true }); },
   notifyFeatureBlocked(){ return Promise.resolve(true); }, notifyLicenseRequired(){ return Promise.resolve(true); }, clearLicenseNotification(){ return Promise.resolve(true); } };
})();
"""


def dv(objects=None, dyn=None, panel=False, n=900, notes=None):
    """dyn: None, 'uniform' (todas '#,0.0 "cases"') o 'mixed' (dos cadenas)."""
    rnd = random.Random(11)
    ids, val, vobj, pan = [], [], [], []
    for k in range(n):
        canal = "Horeca" if k % 3 else "Retail"
        base = 14 if canal == "Horeca" else 31
        ids.append(f"D-{k:05d}"); pan.append(canal)
        val.append(round(max(1, rnd.lognormvariate(0, 0.45) * base), 1))
        if dyn == "uniform": vobj.append({"general": {"formatString": '#,0.0 "cases"'}})
        elif dyn == "mixed": vobj.append({"general": {"formatString": '#,0.0 "cases"' if k % 2 else '#,0 "boxes"'}})
    cats = [{"source": {"displayName": "Delivery", "queryName": "D.Delivery", "roles": {"category": True}}, "values": ids}]
    if panel: cats.append({"source": {"displayName": "Channel", "queryName": "D.Channel", "roles": {"panel": True}}, "values": pan})
    v = {"source": {"displayName": "Cases per delivery", "queryName": "Sum(D.Cases)", "roles": {"measure": True}, "isMeasure": True, "format": "#,0.0"}, "values": val}
    if dyn: v["objects"] = vobj
    vals = [v]
    if notes:   # {índice de fila: texto}
        vals.append({"source": {"displayName": "Note", "queryName": "Note", "roles": {"annotation": True}, "isMeasure": True},
                     "values": [notes.get(k) for k in range(n)]})
    return {"metadata": {"columns": [c["source"] for c in cats] + [x["source"] for x in vals], "objects": objects or {}},
            "categorical": {"categories": cats, "values": vals}}


def check(name, ok, detail=""):
    print(f"  {'OK   ' if ok else 'FALLO'} {name}{'  — ' + detail if detail else ''}")
    if not ok: FALLOS.append(name)


async def page(browser, build, data, W=900, H=520, view=0, sys_hc=False, license=False, name=None, bg="#FFFFFF", plans=None):
    drop = os.path.join(ROOT, ".tmp", build)
    guid = json.load(io.open(os.path.join(drop, "pbiviz.json"), encoding="utf-8"))["visual"]["guid"]
    pg = await browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.set_content(f"<html><body style='margin:0;background:{bg}'><div id='host' style='position:relative;width:{W}px;height:{H}px;overflow:hidden'></div></body></html>")
    await pg.add_style_tag(path=os.path.join(drop, "visual.css"))
    await pg.add_script_tag(content=f"window.__sysHC = {json.dumps(sys_hc)}; window.__license = {json.dumps(license)}; window.__plans = {json.dumps(plans)};")
    await pg.add_script_tag(content=STUB)
    await pg.add_script_tag(path=os.path.join(drop, "visual.js"))
    await pg.evaluate("(g) => { window.__v = powerbi.visuals.plugins[g].create({ element: document.getElementById('host'), host: __host }); }", guid)
    await pg.evaluate("([dv, W, H, vm]) => __v.update({ dataViews: dv ? [dv] : [], viewport: {width: W, height: H}, type: 2, operationKind: 0, viewMode: vm })",
                      [data, W, H, view])
    await pg.wait_for_timeout(500)
    if name:
        await pg.screenshot(path=os.path.join(OUT, name + ".png"))
    ev = await pg.evaluate("() => __ev.join('')")
    check(f"{name or 'página'}: sin errores y eventos de render 1:1", not errs and ev.count("S") == ev.count("F") and "X" not in ev, f"eventos {ev} {errs[:2]}")
    return pg



TICKS = "() => Array.from(document.querySelectorAll('svg text')).map(t => t.textContent)"


async def ficha(b):
    """Imágenes de la ficha (1.7): build de prueba con Pro forzado (sin marca de agua)."""
    async def shot(name, data, W, H):
        pg = await page(b, "sim_pro", data, W, H, name=name)
        await pg.close()
    free = {"statistics": {"showStats": False}, "rangeBar": {"show": False}}
    await shot("60_central", dv(free), 852, 354)
    await shot("60_free", dv(free), 760, 500)
    await shot("60_pro", dv({"histogram": {"bins": 24}, "statistics": {"showNormal": True, "showStats": True}, "rangeBar": {"show": False},
                             "smallMultiples": {"columns": 1}}, panel=True), 760, 500)
    # 1.7: la captura principal enseña también la tira de puntos y una anotación (las dos funciones nuevas, Pro).
    base = dv()["categorical"]["values"][0]["values"]
    larga = max(range(len(base)), key=lambda k: base[k])
    await shot("60_hero", dv({"histogram": {"bins": 30}, "statistics": {"showStats": True},
                              "benchmark": {"show": True, "value": 25, "label": "Truck-efficient drop"},
                              "zones": {"show": True, "cut1": 10, "cut2": 25, "showLabels": True, "showValueShare": True},
                              "stripPlot": {"show": True}},
                             notes={larga: "Trade fair order, one-off"}), 900, 600)
    for k, (w, hh) in {"l": (900, 520), "m": (520, 330), "s": (340, 190)}.items():
        await shot("61_size_" + k, dv(free), w, hh)
    for k in ("boardroom", "ledger", "editorial", "signal", "aurora", "terrace"):
        await shot("62_style_" + k, dv({"style": {"template": k}, "statistics": {"showStats": False}, "rangeBar": {"show": False}}), 760, 480)
    # 1.7: capturas a casi 1:1 con su hueco en la imagen y texto mínimo de 9 pt (12 px), para que se lean (rechazo 100.3.2.2).
    leer = {"accessibility": {"minTextSize": 9}}
    for k in ("boardroom", "editorial", "aurora"):
        await shot("63_style_" + k, dv({**leer, "style": {"template": k}, "statistics": {"showStats": False, "showP25": True, "showP75": True, "showIQR": True},
                                        "rangeBar": {"show": False}, "legend": {"show": True}}), 420, 540)
    notas = {k: t for k, t in zip(sorted(range(len(base)), key=lambda k: -base[k])[:1] + [i for i in range(len(base)) if 13.9 < base[i] < 14.1][:1],
                                   ["Trade fair order, one-off", "Pilot route, new van"])}
    await shot("64_strip", dv({**leer, "histogram": {"bins": 20}, "stripPlot": {"show": True, "dotSize": 3}, "rangeBar": {"show": False},
                               "statistics": {"showStats": False}}, notes=notas), 900, 560)
    await shot("65_channels", dv({**leer, "histogram": {"bins": 20}, "stripPlot": {"show": True}, "statistics": {"showStats": True},
                                  "rangeBar": {"show": False}, "smallMultiples": {"columns": 2}}, panel=True), 900, 560)


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        if "ficha" in sys.argv:
            await ficha(b); await b.close(); print(f"{len(FALLOS)} fallos"); return
        print("F11 · formato dinámico")
        pg = await page(b, "sim_pro", dv(dyn="uniform"), name="01_formato_dinamico_comun")
        t = await pg.evaluate(TICKS)
        check("cadena dinámica común: el eje la usa", any("cases" in x for x in t), " ".join(t[:12]))
        await pg.close()
        pg = await page(b, "sim_pro", dv(dyn="mixed"), name="02_formato_dinamico_mixto")
        t = await pg.evaluate(TICKS)
        check("cadenas distintas: formato de la columna", not any("cases" in x or "boxes" in x for x in t), " ".join(t[:12]))
        await pg.close()
        pg = await page(b, "sim_pro", dv(), name="03_sin_formato_dinamico")
        await pg.close()

        print("D10 · Accesibilidad")
        pg = await page(b, "sim_pro", dv({"accessibility": {"highContrast": "on"}}), name="04_alto_contraste_forzado")
        fills = await pg.evaluate("() => Array.from(new Set(Array.from(document.querySelectorAll('rect[tabindex]')).map(r => r.getAttribute('fill'))))")
        check("alto contraste 'On': barras con los colores del alto contraste (negro sobre blanco)", fills and all(f in ("#000000", "none", "#FFFFFF") for f in fills), str(fills))
        await pg.close()
        pg = await page(b, "sim_pro", dv(), sys_hc=True, name="05_alto_contraste_windows")
        fills = await pg.evaluate("() => Array.from(new Set(Array.from(document.querySelectorAll('rect[tabindex]')).map(r => r.getAttribute('fill'))))")
        check("alto contraste de Windows: colores del tema", fills and all(f.upper() in ("#FFFF00", "NONE", "#000000", "#1AEBFF") for f in fills), str(fills))
        await pg.close()
        pg = await page(b, "sim_pro", dv(), name="06_normal")
        fills = await pg.evaluate("() => Array.from(new Set(Array.from(document.querySelectorAll('rect[tabindex]')).map(r => r.getAttribute('fill'))))")
        check("'Automático' sin tema de Windows: colores normales", fills and not any(f in ("#000000",) for f in fills), str(fills))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"accessibility": {"minTextSize": 14}, "statistics": {"showStats": True}}), name="07_texto_minimo_14")
        sizes = await pg.evaluate("() => Array.from(document.querySelectorAll('svg text')).filter(t => t.textContent.trim()).map(t => parseFloat(getComputedStyle(t).fontSize))")   # las marcas vacías de d3 no se ven
        check("tamaño mínimo 14: ningún texto por debajo", sizes and min(sizes) >= 14, f"mín {min(sizes) if sizes else '-'}")
        await pg.close()
        pg = await page(b, "sim_pro", dv({"accessibility": {"focusColor": {"solid": {"color": "#D00000"}}, "focusWidth": 5}}))
        st = await pg.evaluate("() => { const c = document.querySelector('.histogram-pro-container'); return c.style.getPropertyValue('--hp-focus') + ' ' + c.style.getPropertyValue('--hp-focus-w'); }")
        check("foco: color y grosor de la tarjeta", st.strip() == "#D00000 5px", st)
        await pg.close()

        print("Panel de estadísticas según el tamaño")
        for nm, (W, H, esperado) in {"mosaico": (340, 130, 0), "pequeno": (360, 170, 0), "grande": (900, 520, 6)}.items():   # 1.7: encoge entero; la nota de recorte tiene franja propia y en 360x170 manda la barra de rango
            pg = await page(b, "sim_pro", dv({"statistics": {"showStats": True}}), W, H, name=f"11_stats_{nm}")
            nl = await pg.evaluate("() => document.querySelectorAll('.hp-stats text').length")
            check(f"panel de estadísticas en {W}x{H}: {esperado} líneas (no tapa el gráfico)", nl == esperado, str(nl))
            await pg.close()

        print("Panel de formato y fx")
        pg = await page(b, "sim_pro", dv())
        fm = await pg.evaluate("""() => { const m = __v.getFormattingModel(); const acc = m.cards.find(c => c.uid === 'accessibility_card');
            const bar = m.cards.find(c => c.uid === 'histogram_card').groups[0].slices.find(s => s.uid === 'barColor').control.properties.descriptor;
            return { acc: acc ? acc.groups[0].slices.map(s => s.control.properties.descriptor.propertyName) : null,
                     accNames: acc ? acc.groups[0].slices.map(s => s.displayName) : null,
                     sel: JSON.stringify(bar.selector), alt: bar.altConstantValueSelector, kind: bar.instanceKind,
                     revert: m.cards.every(c => c.revertToDefaultDescriptors && c.revertToDefaultDescriptors.length) }; }""")
        check("tarjeta Accesibilidad con sus 4 opciones", fm["acc"] == ["highContrast", "focusColor", "focusWidth", "minTextSize"], str(fm["acc"]))
        check("Accesibilidad sin '(Pro)' en los nombres", fm["accNames"] and not any("Pro" in n for n in fm["accNames"]), str(fm["accNames"]))
        check("barColor: ConstantOrRule, comodín y altConstantValueSelector null", fm["kind"] is not None and "dataViewWildcard" in fm["sel"] and fm["alt"] is None, str(fm))
        check("Reset to default en todas las tarjetas", fm["revert"])
        await pg.close()

        print("Marca de agua común")
        pg = await page(b, "sim_free", dv({"histogram": {"bins": 25}}), view=1, license=True, name="08_marca_vista_previa")
        await pg.wait_for_timeout(300)
        await pg.evaluate("([dv, W, H]) => __v.update({ dataViews: [dv], viewport: {width: W, height: H}, type: 2, viewMode: 1 })", [dv({"histogram": {"bins": 25}}), 900, 520])
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(OUT, "08_marca_vista_previa.png"))
        wm = await pg.evaluate("() => { const w = document.querySelector('.tcviz-wm'); return w ? { d: getComputedStyle(w).display, t: w.textContent } : null; }")
        old = await pg.evaluate("() => !!document.querySelector('.pro-watermark')")
        check("vista previa sin licencia: marca común con las funciones", wm and wm["d"] == "flex" and "Pro preview" in wm["t"], str(wm))
        check("marca de agua: dice cómo se consigue (prueba de 1 mes, Buy now)", wm and wm["t"].endswith("1-month free trial: Buy now"), str(wm))
        check("la marca propia antigua ya no existe", not old)
        await pg.close()
        pg = await page(b, "sim_free", dv({"histogram": {"bins": 25}}), view=0, license=True, name="09_lectura_sin_marca")
        wm = await pg.evaluate("() => { const w = document.querySelector('.tcviz-wm'); return w ? getComputedStyle(w).display : null; }")
        check("vista de lectura: sin marca", wm == "none", str(wm))
        await pg.close()
        print("Licencia: plan nuevo y plan viejo (1.7)")
        for sp, pro in [("tino_callarisa.histogram-pro-tcviz.histogram-pro", True), ("tino_callarisa.histogram-pro-tcviz.histogram-pro-tcviz", True),
                        ("histogram-pro", True), ("tino_callarisa.histogram-pro-tcviz.otro-plan", False)]:
            pg = await page(b, "sim_free", dv({"histogram": {"bins": 25}}), view=1, license=True, plans=[{"spIdentifier": sp, "state": 1}])
            await pg.wait_for_timeout(300)
            await pg.evaluate("([dv, W, H]) => __v.update({ dataViews: [dv], viewport: {width: W, height: H}, type: 2, viewMode: 1 })", [dv({"histogram": {"bins": 25}}), 900, 520])
            await pg.wait_for_timeout(300)
            wm = await pg.evaluate("() => { const w = document.querySelector('.tcviz-wm'); return w ? getComputedStyle(w).display : 'none'; }")
            check(f"plan {sp}: {'Pro, sin marca' if pro else 'Free, con marca'}", (wm == "none") == pro, wm)
            await pg.close()
        pg = await page(b, "sim_pro", None, 640, 400, name="10_landing")
        await pg.close()

        print("1.7 · tipografía, encoger entero y plantillas de formato")
        pg = await page(b, "sim_pro", dv(), 900, 520, name="20_pt_por_defecto")
        fs = await pg.evaluate("() => { const t = document.querySelector('.hp-axis text'); return [parseFloat(getComputedStyle(t).fontSize), getComputedStyle(t).fontFamily]; }")
        check("eje: 9 pt por defecto (12 px) y fuente de la cartera", abs(fs[0] - 12) < 0.1 and "wf_segoe-ui_normal" in fs[1], str(fs))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"axes": {"fontFamily": "Georgia", "fontSize": 12}, "legend": {"show": True, "fontFamily": "Courier New"}}), 900, 520, name="21_fuentes_panel")
        ff = await pg.evaluate("() => [getComputedStyle(document.querySelector('.hp-axis text')).fontFamily, getComputedStyle(document.querySelector('.hp-legend text')).fontFamily, parseFloat(getComputedStyle(document.querySelector('.hp-axis text')).fontSize)]")
        check("fuente del panel: eje Georgia, leyenda Courier New, 12 pt = 16 px", "Georgia" in ff[0] and "Courier" in ff[1] and abs(ff[2] - 16) < 0.1, str(ff))
        await pg.close()
        for W, H, k in ((900, 520, 1), (456, 264, 0.6), (380, 300, 0.6)):
            pg = await page(b, "sim_pro", dv(), W, H, name=f"22_encoge_{W}x{H}")
            tr = await pg.evaluate("() => { const l = document.querySelector('.hp-lienzo'); return [l.style.transform, l.getBoundingClientRect().width, l.getBoundingClientRect().height, Math.min(...Array.from(document.querySelectorAll('svg text')).filter(t => t.textContent.trim() && t.getBoundingClientRect().height).map(t => t.getBoundingClientRect().height))]; }")
            check(f"{W}x{H}: lienzo a escala {k} y del tamaño del visual", (tr[0] == "" if k == 1 else f"scale({k})" in tr[0]) and abs(tr[1] - W) < 1 and abs(tr[2] - H) < 1, str(tr))
            check(f"{W}x{H}: ningún texto visible por debajo de 7 pt (~9,3 px de caja)", tr[3] >= 9, str(tr[3]))
            await pg.close()
        pg = await page(b, "sim_pro", dv(), 900, 520)
        sp = await pg.evaluate("() => __v.formatSpec()")
        check("plantilla: viajan colores, fuentes y tamaños", "fontFamily" in sp.get("axes", {}) and "barOpacity" in sp.get("histogram", {}) and sp["axes"]["fontSize"]["max"] == 40, str(sp.get("axes")))
        check("plantilla: no viajan intervalos, recortes, cortes, referencia, fx ni accesibilidad",
              not any(k in sp.get("histogram", {}) for k in ("bins", "trimLower", "trimUpper", "barColor")) and "cut1" not in sp.get("zones", {})
              and "value" not in sp.get("benchmark", {}) and "accessibility" not in sp and "label" not in sp.get("benchmark", {}), str(sp.get("histogram")))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"style": {"copyFormat": True}}), 900, 520, view=1, name="23_panel_formato")
        on = await pg.evaluate("() => !!document.querySelector('.tcviz-fmt, .tcviz-plantilla, [class*=formato]')")
        check("copyFormat editando: el panel aparece", on)
        await pg.close()
        notas = {5: "Our flagship store", 17: "Campaign week: double orders", 40: "New route"}
        pg = await page(b, "sim_pro", dv(notes=notas), 900, 520, name="24_anotaciones")
        nn = await pg.evaluate("() => [document.querySelectorAll('.hp-note rect').length, document.querySelectorAll('.hp-note circle').length]")
        check("anotaciones: un punto por barra con nota y su nota escrita", nn[1] >= 2 and nn[0] >= 1, str(nn))
        await pg.close()
        pg = await page(b, "sim_free", dv(notes=notas), 900, 520, view=0)
        nn = await pg.evaluate("() => document.querySelectorAll('.hp-note').length")
        check("anotaciones sin licencia en lectura: no se dibujan", nn == 0, str(nn))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"stripPlot": {"show": True}}), 900, 520, name="25_tira_puntos")
        st = await pg.evaluate("() => [document.querySelectorAll('.hp-strip circle').length, document.querySelector('.hp-axis').getAttribute('transform')]")
        check("tira de puntos: un punto por fila (900) y el eje bajo la franja", st[0] == 900, str(st))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"stripPlot": {"show": True}}, n=12000), 900, 520)
        st = await pg.evaluate("() => document.querySelectorAll('.hp-strip circle').length")
        check("tira con 12.000 filas: tope de 5.000 puntos", st == 5000, str(st))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"stripPlot": {"show": True}}), 456, 264, name="26_tira_pequeno")
        await pg.close()
        objs = {"statistics": {"showP25": True, "labelFontSize": 14, "labelFontFamily": "Georgia", "statsFontSize": 12, "statsFontFamily": "Arial"},
                "axes": {"titleFontSize": 14, "titleFontFamily": "Verdana"}, "rangeBar": {"fontSize": 12, "fontFamily": "Tahoma"}}
        pg = await page(b, "sim_pro", dv(objs), 900, 600, name="27_tamanos_y_fuentes")
        r = await pg.evaluate("""() => { const cs = s => { const e = document.querySelector(s); return e ? [parseFloat(getComputedStyle(e).fontSize), getComputedStyle(e).fontFamily] : null; };
            const box = document.querySelector('.hp-stats rect'), txt = Array.from(document.querySelectorAll('.hp-stats text'));
            const maxW = Math.max(...txt.map(t => t.getComputedTextLength()));
            return { ref: cs('.hp-ref'), stats: cs('.hp-stats text'), title: cs('.hp-axis-title'), chip: cs('.hp-chips text'),
                     chipH: +document.querySelector('.hp-chips rect').getAttribute('height'), boxW: +box.getAttribute('width'), maxW,
                     input: getComputedStyle(document.querySelector('.hp-range-input')).fontSize + ' ' + getComputedStyle(document.querySelector('.hp-range-input')).fontFamily }; }""")
        check("etiquetas de línea: 14 pt Georgia", r["ref"] and abs(r["ref"][0] - 18.67) < 0.1 and "Georgia" in r["ref"][1], str(r["ref"]))
        check("panel de estadísticas: 12 pt Arial y la caja abarca el texto", r["stats"] and abs(r["stats"][0] - 16) < 0.1 and "Arial" in r["stats"][1] and r["boxW"] >= r["maxW"], str(r))
        check("título de eje: 14 pt Verdana", r["title"] and abs(r["title"][0] - 18.67) < 0.1 and "Verdana" in r["title"][1], str(r["title"]))
        check("barra de rango: 12 pt Tahoma en atajos y mínimo/máximo; atajo más alto", r["chip"] and abs(r["chip"][0] - 16) < 0.1 and "Tahoma" in r["chip"][1] and r["chipH"] == 22 and "16px" in r["input"] and "Tahoma" in r["input"], str(r))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"statistics": {"showNormal": True, "showCumulative": True, "normalWidth": 4, "cumulativeWidth": 3.5, "meanWidth": 3, "showP25": True, "quartileWidth": 2}}), 900, 520, name="30_grosor_lineas")
        r = await pg.evaluate("() => Array.from(document.querySelectorAll('path[fill=\"none\"], line')).map(e => e.getAttribute('stroke-width')).filter(Boolean)")
        check("grosor de curvas y líneas desde el panel (4, 3.5, 3, 2)", all(w in r for w in ["4", "3.5", "3", "2"]), str(sorted(set(r))))
        await pg.close()
        informe = {"statistics": {"showMedian": False, "showP25": True, "showP75": True, "showIQR": True, "showNormal": True, "showCumulative": True},
                   "valueLabels": {"show": True, "showPercent": True}, "stripPlot": {"show": True}, "histogram": {"bins": 30}}
        pg = await page(b, "sim_pro", dv(informe, n=5000), 570, 360, name="31_tamano_informe")
        r = await pg.evaluate("""() => { const bx = s => Array.from(document.querySelectorAll(s)).map(e => e.getBoundingClientRect());
            const vl = bx('.hp-vl'), ref = bx('.hp-ref');
            const choca = a => a.some((p, i) => a.some((q, j) => j > i && Math.min(p.right, q.right) - Math.max(p.left, q.left) > 1 && Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top) > 1));
            return { nvl: vl.length, vl: choca(vl), ref: choca(ref), filas: new Set(ref.map(r => Math.round(r.top))).size }; }""")
        check("tamaño de informe: etiquetas de valor sin pisarse", r["nvl"] > 3 and not r["vl"], str(r))
        check("tamaño de informe: μ, Q1 y Q3 sin pisarse y en menos de tres filas", not r["ref"] and r["filas"] < 3, str(r))
        await pg.close()
        pg = await page(b, "sim_pro", dv(), 456, 264)
        mt = await pg.evaluate("() => __v.getFormattingModel().cards.find(c => c.uid === 'accessibility_card').groups[0].slices.find(s => s.uid === 'acc_mt').control.properties.value")
        check("Accesibilidad: el panel enseña el texto mínimo en pt (7), también al encoger", mt == 7, str(mt))
        await pg.close()
        # Nota en la barra más alta, con la franja de arriba llena (μ, M, Q1, Q3, IQR, curvas, etiquetas): antes solo iba al tooltip.
        vals = dv()["categorical"]["values"][0]["values"]
        alta = {k: "Promo week" for k in [i for i in range(len(vals)) if 10.5 < vals[i] < 11.5][:1]}
        alta.update({k: "Supplier strike" for k in [i for i in range(len(vals)) if 15.5 < vals[i] < 16.5][:1]})
        pg = await page(b, "sim_pro", dv({"statistics": {"showP25": True, "showP75": True, "showIQR": True, "showNormal": True, "showCumulative": True},
                                          "valueLabels": {"show": True, "showPercent": True}, "histogram": {"bins": 20}, "stripPlot": {"show": True}}, notes=alta), 900, 520, name="33_nota_barra_alta")
        n = await pg.evaluate("() => document.querySelectorAll('.hp-note rect').length")
        check("nota en una barra alta: se escribe en el gráfico (al lado si encima no cabe)", n == 2, str(n))
        await pg.close()
        print("Selección: tope de select(), un mecanismo a la vez, menú contextual")
        clic = """(ev) => { const bars = Array.from(document.querySelectorAll('.hp-bar')); const big = bars.reduce((m, b) => +b.getAttribute('height') > +m.getAttribute('height') ? b : m);
            __calls.length = 0; big.dispatchEvent(new MouseEvent(ev, { bubbles: true, clientX: 10, clientY: 10 })); return { calls: __calls.slice(), aviso: !!document.querySelector('.oversized-notice') }; }"""
        sin_destino = dv({"histogram": {"bins": 3}}, n=5000); sin_destino["categorical"]["categories"][0]["source"]["queryName"] = "Delivery"
        pg = await page(b, "sim_pro", sin_destino, 900, 520)
        r = await pg.evaluate(clic, "click")
        check("respaldo con más de 1.000 filas: no llama a select() y avisa", not any(c[0] == "select" for c in r["calls"]) and r["aviso"], str(r))
        r = await pg.evaluate(clic, "contextmenu")
        check("menú contextual de una barra con muchas filas: sin identidad", ["menu", None] in r["calls"], str(r))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"histogram": {"bins": 30}}), 900, 520)
        await pg.evaluate("() => { window.__hasSel = true; }")
        r = await pg.evaluate(clic, "click")
        orden = [c[0] for c in r["calls"]]
        check("filtro exacto: limpia antes la selección por identidades (nunca los dos a la vez)", "clear" in orden and "filter" in orden and orden.index("clear") < orden.index("filter") and "select" not in orden, str(orden))
        await pg.close()
        sin_destino = dv({"histogram": {"bins": 30}}); sin_destino["categorical"]["categories"][0]["source"]["queryName"] = "Delivery"
        pg = await page(b, "sim_pro", sin_destino, 900, 520)
        r = await pg.evaluate(clic, "click")
        check("respaldo por debajo de 1.000: select() con todas las filas de la barra", any(c[0] == "select" and c[1] > 1 for c in r["calls"]) and not r["aviso"], str(r))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"style": {"template": "ledger"}, "smallMultiples": {"columns": 2}}, panel=True), 900, 520, name="28_fondo_tarjetas_estilo")
        f = await pg.evaluate("() => [Array.from(document.querySelectorAll('.hp-sm-panel')).map(r => r.getAttribute('fill')), !!document.querySelector('svg > rect[width=\"900\"]')]")
        check("small multiples sin elegir fondo: el del estilo en cada tarjeta, el visual sin fondo", f[0] and all(x == "#FBF8EF" for x in f[0]) and not f[1], str(f))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"style": {"template": "ledger"}, "background": {"color": {"solid": {"color": "#E6E6E6"}}},
                                         "smallMultiples": {"background": {"solid": {"color": "#FFFFFF"}}}}, panel=True), 900, 520, name="29_fondo_independiente")
        f = await pg.evaluate("() => [document.querySelector('.hp-bg') && document.querySelector('.hp-bg').getAttribute('fill'), Array.from(document.querySelectorAll('.hp-sm-panel')).map(r => r.getAttribute('fill'))]")
        check("fondo del visual y de las tarjetas independientes", f[0] == "#E6E6E6" and f[1] and all(x == "#FFFFFF" for x in f[1]), str(f))
        await pg.close()
        pg = await page(b, "sim_pro", dv({"style": {"template": "ledger"}, "background": {"transparent": True}}), 900, 520)
        f = await pg.evaluate("() => !!document.querySelector('.hp-bg') || !!document.querySelector('svg > rect[width=\"900\"]')")
        check("Transparente: sin fondo aunque el estilo tenga", not f)
        await pg.close()
        pg = await page(b, "sim_pro", dv({"style": {"copyFormat": True}}), 900, 520, view=0)
        on = await pg.evaluate("() => !!document.querySelector('.tcviz-fmt, .tcviz-plantilla, [class*=formato]')")
        check("copyFormat en lectura: sin panel", not on)
        await pg.close()
        await b.close()
    print(f"\n{len(FALLOS)} fallos" + (": " + ", ".join(FALLOS) if FALLOS else ""))
    sys.exit(1 if FALLOS else 0)


if __name__ == "__main__":
    asyncio.run(main())
