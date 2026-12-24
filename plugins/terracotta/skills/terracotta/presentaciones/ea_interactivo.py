#!/usr/bin/env python3
"""ea_interactivo: capa interactiva de Terracotta, para slides que se rellenan en directo durante una sesión.

Va aparte de ea_elementos a propósito: los elementos de ea_elementos no llevan JavaScript y el PDF sale igual que la
pantalla. Las piezas de esta capa dibujan con JavaScript a partir de unos datos embebidos en el HTML; al exportar a PDF,
Chrome ejecuta ese código y la página sale con el estado de los datos, sin animación ni controles. Se proyectan desde
el navegador con ea_deck.documento(..., presentar=True).

Piezas:
  - brain_departamentos(): el «brain» de una compañía (departamentos en círculo alrededor de la información de la
    compañía) en el que cada participante marca los departamentos que cubre, más un panel de autodiagnóstico por
    dimensiones.
  - flujo_centralizacion(): de las fuentes de cada departamento a una base única, un dashboard y quien lo consulta,
    con la automatización que lo mantiene; se construye por pasos con clic o con las flechas.
  - dashboard_interactivo(): un dashboard de ejemplo, como lo ve un inversor, con pestañas, selector de mes y la nota del
    equipo de cada mes.
  - pipeline_interactivo(): el pipeline comercial de un CRM, con el criterio de salida de cada etapa como casillas que se
    marcan en directo y oportunidades que avanzan, se pierden o se atascan.
  - ficha_cliente_ideal(): la ficha del cliente ideal que se rellena en directo y escribe sola las instrucciones para la
    IA, con un resultado preparado de antemano.
  - alternar(): variantes ya generadas de una misma pieza con un control segmentado («¿Cómo vendéis?»).
  - pasos_ia(): una secuencia de pasos con la IA (qué le dais, qué le pedís, qué os devuelve) que llena un documento.
  - funnel_fases(): el embudo canónico con lo que pasa en cada fase, que se descubre fase a fase.
  - crm_interactivo(): un CRM de ejemplo (objetos, pipeline, ficha, tareas, dashboard, workflows y preguntas a la IA).
  - mercado_dos_caminos(): la plantilla de mercado (top-down y bottom-up) con supuestos que se mueven y su revisión.
  - hoja_fuentes(): una hoja de supuestos con su fuente; cada fila enseña cómo la buscó la IA y qué se valida.
  - cascada_mercado(): del «antes» de un pitch a una cifra de mercado defendible, filtro a filtro, en varios formatos.
  - bottomup_construccion(): el bottom-up que se construye desde las cuentas, escalón a escalón, con el cruce final.

Reglas que aplican igual que en el resto de Terracotta: rojo para lo que nombra el título (aquí, dónde hay cobertura),
gama uniforme (por defecto los participantes se distinguen por sus siglas; con `colores`, cada uno lleva el suyo, una
excepción a B1 que se decide en cada deck), iconos solo del catálogo Material Symbols.
Código y datos van en base64 dentro del HTML: ea_deck marca como dato pendiente cualquier texto entre «==».
"""
import base64
import html
import json

from ea_elementos import base as _base

E = html.escape


def _icono_ok(nombre):
    if nombre not in _base._ICONOS:
        raise ValueError(f"Icono «{nombre}» fuera del catálogo de Terracotta: búscalo con ea_elementos.buscar_icono().")
    return nombre


def brain_departamentos(departamentos, dimensiones, actores, cobertura=None, niveles=None, notas=None,
                        centro="Información de la compañía", interactivo=False, clave="brain", W=1152, H=520, ancho_mapa=690,
                        colores=None, estilo_centro="gris"):
    """Brain de la compañía: departamentos en círculo alrededor de un centro. Cada participante marca los que cubre
    con un clic (círculo rojo e icono en blanco; sin marcar, círculo blanco con borde e icono en rojo), sin formularios:
    está pensada para una evaluación rápida en directo. En la vista de todos, los departamentos cubiertos van en rojo con
    una insignia con cuántos participantes los cubren y, alrededor, sus siglas. Cada círculo tiene un solo trazo
    continuo; el anillo exterior va discontinuo. Los nombres largos van en dos líneas. En el centro, la información de la
    compañía como una esfera de notas en 3D que gira, con bolitas rojas que recorren las conexiones y propagan la señal
    (más bolitas cuanta más cobertura). A la derecha, un panel de autodiagnóstico de 0 a 3, sin rótulos en la escala.

    departamentos: [(id, nombre, icono)], de 4 a 8, en el orden del círculo empezando arriba.
    dimensiones: [(id, nombre, icono, pregunta, [nivel 0, nivel 1, nivel 2, nivel 3])], de 3 a 6.
    actores: [(id, nombre, siglas)], hasta 9; las siglas (1 a 3 letras) los identifican en el mapa.
    cobertura: {actor: [departamento, ...]}. niveles: {actor: {dimension: 0..3}}.
    notas: {actor: {departamento: dict(texto, herramienta)}}, opcional: para qué y con qué se usa en ese departamento;
        se ve al pasar por encima de las siglas (en directo no se escribe: se anota aparte).
    interactivo: True para rellenarla en directo (clic en un departamento para marcarlo o desmarcarlo, clic en los puntos
        del panel, teclas 1 a 9 y 0, E editar, H barra con ejemplo, imagen PNG, exportar e importar JSON y vaciar).
        Guarda en el navegador con `clave`. False: solo se ve (también en PDF).
    W, H: tamaño fijo de la pieza (por defecto, el cuerpo de una slide con título de una línea y sin subtítulo).
    ancho_mapa: ancho del círculo; el resto, menos 24 px de separación, es el panel.
    centro: nombre de la esfera central (título accesible; no se rotula).
    estilo_centro: 'gris' (red en gris claro que se enciende en rojo) o 'rojo' (red en rosas con disparos en rojo).
    colores: opcional, {actor: "#RRGGBB"} o lista en el orden de `actores`. Colorea las siglas de cada participante
        (alrededor del mapa, en las fichas y en el panel). Sin colores, todas en rojo (B1). Tonos oscuros y apagados:
        las siglas van en blanco encima. El de un actor nuevo (ejemplo, importación) sale de esta misma lista.

    Cuándo usarla: un diagnóstico en sesión de en qué áreas y con qué madurez usa cada participante algo (IA, datos,
    una práctica). Cuándo no: si no hay sesión en directo ni comparación entre participantes (usa radial o mapa_calor).
    """
    if not 4 <= len(departamentos) <= 8:
        raise ValueError("brain_departamentos: de 4 a 8 departamentos")
    if not 3 <= len(dimensiones) <= 6:
        raise ValueError("brain_departamentos: de 3 a 6 dimensiones")
    if estilo_centro not in ("gris", "rojo"):
        raise ValueError("brain_departamentos: estilo_centro es 'gris' o 'rojo'")
    if not 1 <= len(actores) <= 9:
        raise ValueError("brain_departamentos: de 1 a 9 actores")
    deps = [dict(id=i, nombre=n, icono=_icono_ok(ic)) for i, n, ic in departamentos]
    dims = []
    for i, n, ic, preg, nivs in dimensiones:
        if len(nivs) != 4:
            raise ValueError(f"Dimensión «{n}»: hacen falta 4 niveles (0 a 3)")
        dims.append(dict(id=i, nombre=n, icono=_icono_ok(ic), pregunta=preg, niveles=list(nivs)))
    ids_d, ids_a, ids_m = {d["id"] for d in deps}, {a[0] for a in actores}, {d["id"] for d in dims}
    cob = {}
    for a, ds in (cobertura or {}).items():
        if a not in ids_a or not set(ds) <= ids_d:
            raise ValueError(f"Cobertura no válida para «{a}»")
        cob[a] = list(dict.fromkeys(ds))
    nv = {}
    for a, d in (niveles or {}).items():
        for m, v in d.items():
            if a not in ids_a or m not in ids_m or v not in (0, 1, 2, 3):
                raise ValueError(f"Nivel no válido: {a} · {m} · {v}")
        nv[a] = dict(d)
    nt = {}
    for a, d in (notas or {}).items():
        if a not in ids_a or not set(d) <= ids_d:
            raise ValueError(f"Notas no válidas para «{a}»")
        nt[a] = {k: dict(texto=v.get("texto", ""), herramienta=v.get("herramienta", "")) for k, v in d.items()}
    if isinstance(colores, (list, tuple)):
        colores = {a[0]: c for a, c in zip(actores, colores)}
    colores = dict(colores or {})
    for a, c in colores.items():
        if a not in ids_a or not (isinstance(c, str) and len(c) == 7 and c[0] == "#" and all(x in "0123456789abcdefABCDEF" for x in c[1:])):
            raise ValueError(f"Color no válido para «{a}»: {c}")
    datos = dict(departamentos=deps, dimensiones=dims, centro=centro, paleta=[colores[a[0]] for a in actores if a[0] in colores],
                 estado=dict(actores=[dict(id=i, nombre=n, siglas=s[:3], **({"color": colores[i]} if i in colores else {}))
                                      for i, n, s in actores], cobertura=cob, niveles=nv, notas=nt))
    b64 = lambda s: base64.b64encode(s.encode("utf-8")).decode()
    return (f'<style>{CSS_BRAIN}</style>'
            f'<div class="be" data-clave="{E(clave, quote=True)}" data-interactivo="{1 if interactivo else 0}" data-estilo="{estilo_centro}" '
            f'data-w="{W}" data-h="{H}" data-wm="{ancho_mapa}" data-datos="{b64(json.dumps(datos, ensure_ascii=False))}" '
            f'style="width:{W}px;height:{H}px"></div>'
            f'<script src="data:text/javascript;base64,{b64(JS_BRAIN)}"></script>')


CSS_BRAIN = """
.be{position:relative;flex:none;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E}
.be .be-mapa{position:absolute;left:0;top:0;overflow:visible}
.be .orb{fill:none;stroke:#E6D3D1;stroke-width:1;stroke-dasharray:2 6}
.be .rad{stroke:#EBCFCD;stroke-width:1.3}
.be .rad.vivo{stroke:#D98A86;stroke-width:1.6}
.be .dep .an{fill:none;stroke:#E3B3B0;stroke-width:1.2;stroke-dasharray:3 4;transition:all .3s}
.be .dep .nu{stroke-width:1.6;transition:fill .35s}
.be .dep .ic{transition:fill .35s}
.be.int .dep{cursor:pointer}
.be.int .dep:hover .an{stroke:#BC2D29}
.be .dtx{font:600 12.5px Rubik,sans-serif;fill:#1E1E1E}
.be .ins circle{fill:#FFFFFF;stroke:#BC2D29;stroke-width:1.5}
.be .ins text{font:700 12.5px Rubik,sans-serif;fill:#BC2D29}
.be .sinap{fill:none;stroke:#BC2D29;stroke-width:.9;stroke-linecap:round}
.be .dbg{fill:#FFFFFF}
.be .sat{transform-box:fill-box;transform-origin:center}
.be .sat circle{stroke:#FFFFFF;stroke-width:1.5}
.be .sat text{font:700 9.5px Rubik,sans-serif;letter-spacing:.02em;fill:#FFFFFF}
.be .ram{fill:none;stroke:#E3B3B0;stroke-width:1.1}
.be .nuevo{animation:be-pop .5s cubic-bezier(.2,1.4,.4,1) both}
@keyframes be-pop{from{transform:scale(0);opacity:0}to{transform:scale(1);opacity:1}}
.be .cb{fill:#FFFFFF;stroke:#EFEAE4;stroke-width:1}
.be .be-panel{position:absolute;top:0;background:#FFFFFF;border:1px solid #ECE7E1;border-radius:16px;box-shadow:0 8px 28px rgba(30,30,30,.06);
  padding:16px 20px 14px;display:flex;flex-direction:column}
.be .chips{display:flex;flex-wrap:nowrap;gap:5px;margin-bottom:10px}
.be .chip{display:inline-flex;align-items:center;gap:6px;padding:3px 9px 3px 4px;border-radius:999px;border:1px solid #E3DED8;background:#FFFFFF;
  font:500 11.5px Rubik,sans-serif;color:#574E48;white-space:nowrap}
.be .chip.corto{padding:3px 4px}
.be.int .chip{cursor:pointer}
.be .chip .sg{display:inline-flex;align-items:center;justify-content:center;min-width:20px;height:18px;padding:0 4px;border-radius:9px;
  color:#FFFFFF;font:700 10px Rubik,sans-serif}
.be .chip.on{background:#1E1E1E;border-color:#1E1E1E;color:#FFFFFF}
.be .chip.on .sg{box-shadow:0 0 0 1.5px #FFFFFF}
.be .chip .ms{font-size:15px;margin-left:4px}
.be .pce{font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:#857B72;font-weight:500}
.be .pti{font-size:19px;font-weight:700;margin:3px 0 2px;line-height:1.2}
.be .psb{font-size:12px;color:#574E48}
.be .psb b{color:#1E1E1E;font-weight:600}
.be .dims{flex:1;display:flex;flex-direction:column;margin-top:6px;min-height:0}
.be .dim{flex:1;display:grid;grid-template-columns:1fr auto;column-gap:12px;align-items:center;border-top:1px solid #EFEBE6;padding:5px 0}
.be .dim:first-child{border-top:none}
.be .dn{font-size:13.5px;font-weight:600;display:flex;align-items:center;gap:6px}
.be .dn .ms{font-size:16px;color:#BC2D29}
.be .dp{font-size:11px;color:#857B72;margin-top:1px}
.be .dv{font-size:11.5px;color:#574E48;margin-top:3px}
.be .dv b{color:#1E1E1E;font-weight:600}
.be .pts{display:flex;gap:7px;align-items:center}
.be .pt{width:16px;height:16px;border-radius:50%;border:1.5px solid #E3B3B0;background:transparent;padding:0}
.be .pt.on{border:1.5px solid #BC2D29;background:#BC2D29}
.be.int .pt{cursor:pointer}
.be .pn{font-size:11px;color:#ABA197;width:26px;text-align:right}
.be .med{font-size:11px;color:#574E48;text-align:right;min-width:46px}
.be .med b{display:block;font-size:16px;color:#1E1E1E;font-weight:600}
.be .be-tip{position:absolute;pointer-events:none;background:#1E1E1E;color:#FFFFFF;border-radius:9px;padding:8px 10px;font-size:12px;max-width:250px;
  line-height:1.35;opacity:0;transition:opacity .15s;z-index:9}
.be .be-tip .ts{font-size:10.5px;color:#CFC8C0;margin-top:2px}
.be .be-barra{position:absolute;left:0;bottom:-2px;display:none;gap:5px;z-index:7}
.be .be-barra.vis{display:flex}
.be .be-barra button{display:inline-flex;align-items:center;gap:4px;border:1px solid #DCD6CC;background:rgba(255,255,255,.92);font:500 11px Rubik,sans-serif;
  color:#574E48;padding:5px 8px;border-radius:7px;cursor:pointer}
.be .be-barra button:hover{color:#1E1E1E;background:#FFFFFF}
.be .be-barra button.on{background:#1E1E1E;color:#FFFFFF;border-color:#1E1E1E}
.be .be-barra .ms{font-size:14px}
.be .be-aviso{position:absolute;left:50%;bottom:8px;transform:translateX(-50%);background:#1E1E1E;color:#FFFFFF;font-size:12px;padding:6px 12px;
  border-radius:8px;opacity:0;transition:opacity .3s;pointer-events:none;z-index:10}
@media (prefers-reduced-motion:reduce){.be .nuevo{animation:none}}
@media print{.be .be-barra,.be .be-tip,.be .be-aviso{display:none!important}.be .nuevo{animation:none}}
"""

JS_BRAIN = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
if (window.BrainEA) { window.BrainEA(raiz); return; }
var NS = 'http://www.w3.org/2000/svg', RED = '#BC2D29', INK = '#1E1E1E', FG3 = '#857B72', FG4 = '#ABA197';
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function num(x){ return x.toFixed(1).replace('.', ','); }
function mezcla(a, b, t){
  var p = function(h){ return [1,3,5].map(function(i){ return parseInt(h.slice(i, i+2), 16); }); };
  var A = p(a), B = p(b);
  return '#' + A.map(function(v, i){ return Math.round(v + (B[i]-v)*t).toString(16).padStart(2, '0'); }).join('');
}
function plural(n, s){ return n + ' ' + (n === 1 ? s : s + 's'); }
function hoy(){ var f = new Date(); return String(f.getDate()).padStart(2,'0') + '-' + String(f.getMonth()+1).padStart(2,'0') + '-' + f.getFullYear(); }
function descargar(nombre, blob){
  var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = nombre;
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(function(){ URL.revokeObjectURL(a.href); }, 2000);
}

function iniciar(root){
  if (!root || root.dataset.listo) return; root.dataset.listo = '1';
  var bin = atob(root.dataset.datos), by = new Uint8Array(bin.length);
  for (var q = 0; q < bin.length; q++) by[q] = bin.charCodeAt(q);
  var datos = JSON.parse(new TextDecoder('utf-8').decode(by));
  var W = +root.dataset.w, H = +root.dataset.h, WM = +root.dataset.wm, INT = root.dataset.interactivo === '1';
  var CLAVE = 'ea-brain2-' + (root.dataset.clave || 'brain');
  var DEPTS = datos.departamentos, DIMS = datos.dimensiones;
  function inicial(){ return JSON.parse(JSON.stringify(datos.estado)); }
  function valido(o){ return o && Array.isArray(o.actores) && o.cobertura && typeof o.cobertura === 'object' && o.niveles && typeof o.niveles === 'object'; }
  var S = inicial();
  if (INT) { try { var r = localStorage.getItem(CLAVE); if (r) { var o = JSON.parse(r); if (valido(o)) S = o; } } catch (_) {} }
  S.notas = S.notas || {};
  // color de cada participante: el suyo de partida y, si es nuevo, el de la paleta por orden; sin paleta, rojo
  var PAL = datos.paleta || [], BASE = {};
  datos.estado.actores.forEach(function(a){ if (a.color) BASE[a.id] = a.color; });
  function pintar(){ S.actores.forEach(function(a, i){ a.color = BASE[a.id] || a.color || PAL[i % (PAL.length || 1)] || RED; }); }
  pintar();
  var UI = {activo:'todos', editar:true, vistos:{}};
  if (INT) root.classList.add('int');

  // geometría: círculo
  var cx = WM/2, cy = H/2, RD = H*0.06, R = Math.min(H*0.36, WM*0.36), RC = H*0.175, SR = H*0.024, D0 = RD + 5 + SR + 5, n = DEPTS.length;
  DEPTS.forEach(function(d, i){
    var a = -Math.PI/2 + i*2*Math.PI/n;
    d.x = cx + R*Math.cos(a); d.y = cy + R*Math.sin(a); d.s = Math.sin(a); d.c = Math.cos(a); d.dir = a;
  });
  function posSat(d, k){
    // las siglas abrazan el departamento por fuera, en un arco centrado en la dirección hacia fuera del círculo
    var out = [], paso = Math.min(30, 150/Math.max(k, 1)) * Math.PI/180;
    for (var i = 0; i < k; i++){ var a = d.dir + (i - (k-1)/2)*paso; out.push({x: d.x + D0*Math.cos(a), y: d.y + D0*Math.sin(a)}); }
    return out;
  }

  root.insertAdjacentHTML('beforeend',
    '<svg class="be-mapa" width="' + WM + '" height="' + H + '" viewBox="0 0 ' + WM + ' ' + H + '" xmlns="' + NS + '">' +
    '<circle class="orb" cx="' + cx + '" cy="' + cy + '" r="' + R + '"/><circle class="orb" cx="' + cx + '" cy="' + cy + '" r="' + (RC + (R - RC)/2) + '"/>' +
    '<g class="g-esf"></g><g class="g-dyn"></g></svg>' +
    '<div class="be-panel" style="left:' + (WM + 24) + 'px;width:' + (W - WM - 24) + 'px;height:' + H + 'px"></div>' +
    '<div class="be-tip"></div><div class="be-aviso"></div>' +
    (INT ? '<div class="be-barra"><button data-b="editar"><span class="ms">ads_click</span>Editar</button>' +
      '<button data-b="ejemplo"><span class="ms">visibility</span>Ejemplo</button><button data-b="imagen"><span class="ms">download</span>Imagen</button>' +
      '<button data-b="exportar"><span class="ms">description</span>Exportar</button><button data-b="importar"><span class="ms">upload</span>Importar</button>' +
      '<button data-b="vaciar"><span class="ms">close</span>Vaciar</button><input type="file" accept=".json,application/json" hidden></div>' : ''));
  var $ = function(s){ return root.querySelector(s); };
  var gDyn = $('.g-dyn'), gEsf = $('.g-esf'), panelEl = $('.be-panel'), tip = $('.be-tip'), barra = $('.be-barra');

  function actor(id){ for (var i = 0; i < S.actores.length; i++) if (S.actores[i].id === id) return S.actores[i]; return null; }
  function nivel(a, d){ var v = S.niveles[a] && S.niveles[a][d]; return (v === 0 || v === 1 || v === 2 || v === 3) ? v : null; }
  function cubre(a, d){ return (S.cobertura[a] || []).indexOf(d) >= 0; }
  function quien(d){ return S.actores.filter(function(a){ return cubre(a.id, d); }); }
  function nota(a, d){ return (S.notas[a] && S.notas[a][d]) || null; }
  function aviso(t){ var a = $('.be-aviso'); a.textContent = t; a.style.opacity = 1; clearTimeout(aviso.t); aviso.t = setTimeout(function(){ a.style.opacity = 0; }, 1800); }
  function guardar(){ if (INT) { try { localStorage.setItem(CLAVE, JSON.stringify(S)); } catch (_) {} } }

  // centro: la información de la compañía como una esfera de notas en 3D que gira (zonas densas y zonas sueltas, más
  // oscura delante). Las conexiones tienen todas el mismo grosor (si variara, la red parecería menos conectada de lo
  // que está); la señal son bolitas rojas que las recorren y, al llegar, encienden la neurona y a menudo siguen por una
  // conexión vecina, así que se propaga. Cuantos más departamentos cubiertos, más bolitas a la vez. Estilo 'gris' (base
  // gris claro) o 'rojo' (base en rosas).
  var esfera = (function(){
    var rr = RC*.8, sem = 20261117, P = [], ar = [], t = .6;   // aire hasta el perímetro del círculo
    function rnd(){ sem = (sem*16807) % 2147483647; return sem/2147483647; }
    function gau(){ return (rnd() + rnd() + rnd() - 1.5)/1.5; }
    function norm(v){ var l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0]/l, v[1]/l, v[2]/l]; }
    function unidad(){ var z = 2*rnd() - 1, f = rnd()*6.2832, r = Math.sqrt(1 - z*z); return [r*Math.cos(f), z, r*Math.sin(f)]; }
    function fibo(i, n){ var y = 1 - 2*(i + .5)/n, r = Math.sqrt(1 - y*y), f = i*2.39996; return [Math.cos(f)*r, y, Math.sin(f)*r]; }
    var ROJO = root.dataset.estilo === 'rojo';
    var C = ROJO ? {lin: '#E9A7A2', nod: '#E59893', hub: '#D4706A', lo: .22, hi: .62} : {lin: '#CCC5BD', nod: '#B5ACA2', hub: '#9C9389', lo: .12, hi: .42};
    var b = document.createElementNS(NS, 'circle'); b.setAttribute('class', 'cb'); b.setAttribute('cx', cx); b.setAttribute('cy', cy); b.setAttribute('r', RC); gEsf.appendChild(b);
    var tt = document.createElementNS(NS, 'title'); tt.textContent = datos.centro || ''; b.appendChild(tt);
    var TAM = [20, 16, 15, 13, 12, 10, 9, 7, 6], Z = TAM.length;
    for (var i = 0; i < Z; i++){ var c = fibo(i, Z); P.push({p: norm([c[0] + gau()*.25, c[1] + gau()*.25, c[2] + gau()*.25]), r: 3.2, z: i, hub: true}); }
    TAM.forEach(function(n, zi){ var c = P[zi].p;
      for (var k = 0; k < n; k++){ var q = norm([c[0] + gau()*.45, c[1] + gau()*.45, c[2] + gau()*.45]), rad = rnd() < .75 ? 1 : .55 + .4*rnd();
        P.push({p: [q[0]*rad, q[1]*rad, q[2]*rad], r: 1 + rnd()*1.2, z: zi}); } });
    for (var i = 0; i < 120; i++){ var q = norm(fibo(i, 120).map(function(v){ return v + gau()*.06; })); P.push({p: q, r: .8 + rnd()*.6, z: -1}); }
    for (var i = 0; i < 28; i++){ var q = unidad(), rad = .25 + .7*rnd(); P.push({p: [q[0]*rad, q[1]*rad, q[2]*rad], r: .8 + rnd()*.5, z: -1}); }
    function d3(a, c){ return Math.hypot(a.p[0] - c.p[0], a.p[1] - c.p[1], a.p[2] - c.p[2]); }
    function cerca(i, filtro, k){ return P.map(function(m, j){ return [j, d3(P[i], m)]; }).filter(function(x){ return x[0] !== i && filtro(P[x[0]]); })
                                    .sort(function(x, y){ return x[1] - y[1]; }).slice(0, k).map(function(x){ return x[0]; }); }
    var visto = {};
    function unir(i, j){ var key = Math.min(i, j) + '-' + Math.max(i, j); if (i === j || visto[key]) return; visto[key] = 1; ar.push([i, j]); }
    P.forEach(function(n, i){
      if (n.hub) cerca(i, function(m){ return m.hub; }, 3).forEach(function(j){ unir(i, j); });
      else if (n.z < 0) cerca(i, function(){ return true; }, 3).forEach(function(j){ unir(i, j); });
      else { unir(i, n.z); cerca(i, function(m){ return m.z === n.z && !m.hub; }, rnd() < .5 ? 2 : 1).forEach(function(j){ unir(i, j); }); }
    });
    var ady = P.map(function(){ return []; }); ar.forEach(function(e, k){ ady[e[0]].push(k); ady[e[1]].push(k); });
    var gL = document.createElementNS(NS, 'g'), gN = document.createElementNS(NS, 'g'), gP = document.createElementNS(NS, 'g');
    [gL, gN, gP].forEach(function(g){ gEsf.appendChild(g); });
    var lin = ar.map(function(){ var l = document.createElementNS(NS, 'line'); l.setAttribute('stroke', C.lin); l.setAttribute('stroke-width', '.7'); gL.appendChild(l); return l; });
    var pts = P.map(function(){ var c = document.createElementNS(NS, 'circle'); gN.appendChild(c); return c; });
    var MAXF = 70, pool = [];
    for (var i = 0; i < MAXF; i++){ var d = document.createElementNS(NS, 'circle'); d.setAttribute('r', '2.3'); d.setAttribute('fill', RED); d.setAttribute('opacity', '0'); gP.appendChild(d); pool.push(d); }
    var fuegos = [], brillo = P.map(function(){ return 0; }), objetivo = 12;
    function disparar(desde){
      var k, dir;
      if (desde != null && ady[desde].length){ k = ady[desde][Math.floor(rnd()*ady[desde].length)]; dir = ar[k][0] === desde ? 0 : 1; }
      else { k = Math.floor(rnd()*ar.length); dir = rnd() < .5 ? 0 : 1; }
      fuegos.push({k: k, dir: dir, u: 0, v: .018 + rnd()*.022});
    }
    function paso(){
      for (var i = 0; i < brillo.length; i++) brillo[i] *= .965;
      for (var j = fuegos.length - 1; j >= 0; j--){ var f = fuegos[j]; f.u += f.v;
        if (f.u >= 1){ var dest = ar[f.k][f.dir ? 0 : 1]; brillo[dest] = 1; fuegos.splice(j, 1); if (fuegos.length < MAXF && rnd() < .72) disparar(dest); } }
      while (fuegos.length < objetivo) disparar(null);
    }
    var ci = Math.cos(.32), si = Math.sin(.32);
    function proy(p, ct, st){ var x1 = p[0]*ct + p[2]*st, z1 = -p[0]*st + p[2]*ct, y2 = p[1]*ci - z1*si, z2 = p[1]*si + z1*ci; return [cx + x1*rr, cy + y2*rr, (z2 + 1)/2]; }
    function dibujar(){
      var ct = Math.cos(t), st = Math.sin(t), Q = P.map(function(n){ return proy(n.p, ct, st); });
      ar.forEach(function(e, k){ var a = Q[e[0]], c = Q[e[1]], l = lin[k];
        l.setAttribute('x1', a[0].toFixed(1)); l.setAttribute('y1', a[1].toFixed(1)); l.setAttribute('x2', c[0].toFixed(1)); l.setAttribute('y2', c[1].toFixed(1));
        l.setAttribute('opacity', (C.lo + (C.hi - C.lo)*(a[2] + c[2])/2).toFixed(2)); });
      Q.forEach(function(q, i){ var n = P[i], c = pts[i], g = brillo[i];
        c.setAttribute('cx', q[0].toFixed(1)); c.setAttribute('cy', q[1].toFixed(1));
        c.setAttribute('r', (n.r*(.6 + .55*q[2])*(1 + .7*g)).toFixed(2));
        c.setAttribute('fill', g > .03 ? mezcla(n.hub ? C.hub : C.nod, RED, Math.min(1, g)) : (n.hub ? C.hub : C.nod));
        c.setAttribute('opacity', (.2 + .8*q[2]).toFixed(2)); });
      pool.forEach(function(d, j){ var f = fuegos[j]; if (!f) { d.setAttribute('opacity', '0'); return; }
        var e = ar[f.k], A = Q[e[f.dir]], B = Q[e[f.dir ? 0 : 1]], u = Math.min(1, f.u);
        d.setAttribute('cx', (A[0] + (B[0] - A[0])*u).toFixed(1)); d.setAttribute('cy', (A[1] + (B[1] - A[1])*u).toFixed(1));
        d.setAttribute('opacity', (.35 + .65*(A[2] + (B[2] - A[2])*u)).toFixed(2)); });
    }
    var quieto = !INT || matchMedia('(prefers-reduced-motion: reduce)').matches, vivo = false, pedido = false;
    // sin movimiento (PDF, vista estática): se simulan unos segundos de disparos con la semilla fija y se dibuja una vez
    function asentar(){ for (var s = 0; s < 260; s++) paso(); dibujar(); }
    function bucle(){ pedido = false; if (!vivo) return; t += .0016; paso(); dibujar(); pedido = true; requestAnimationFrame(bucle); }
    if (!quieto && 'IntersectionObserver' in window){
      new IntersectionObserver(function(es){ vivo = es[0].isIntersecting; if (vivo && !pedido){ pedido = true; requestAnimationFrame(bucle); } }).observe(root);
    }
    var listo = false;
    // k: disparos simultáneos
    return { activar: function(k){ objetivo = Math.max(1, Math.min(MAXF - 10, Math.round(k))); if (!listo) { listo = true; asentar(); } else if (!vivo) dibujar(); } };
  })();

  function mapa(){
    var todos = UI.activo === 'todos', h1 = '', h2 = '', h3 = '', h4 = '';
    DEPTS.forEach(function(d){
      var lista = quien(d.id), k = lista.length, mio = !todos && cubre(UI.activo, d.id);
      var vivo = todos ? k > 0 : mio;
      h1 += '<line class="rad' + (vivo ? ' vivo' : '') + '" x1="' + (cx + d.c*(RC+4)) + '" y1="' + (cy + d.s*(RC+4)) + '" x2="' + (d.x - d.c*(RD+6)) + '" y2="' + (d.y - d.s*(RD+6)) + '"/>';
      if (todos){
        posSat(d, k).forEach(function(p, i){
          var a = lista[i], key = d.id + ':' + a.id, nuevo = !UI.vistos[key] ? ' nuevo' : '';
          h3 += '<g class="sat' + nuevo + '" data-a="' + a.id + '" data-d="' + d.id + '"><circle cx="' + p.x + '" cy="' + p.y + '" r="' + SR + '" style="fill:' + a.color + '"/>' +
                '<text x="' + p.x + '" y="' + (p.y + .5) + '" text-anchor="middle" dominant-baseline="central">' + esc(a.siglas) + '</text></g>';
        });
      }
      // un solo color para lo cubierto; en la vista de todos, cuántos lo cubren va en la insignia
      var cub = (todos && k) || mio, relleno = cub ? RED : '#FFFFFF', icono = cub ? '#FFFFFF' : RED, trazo = RED;
      // rótulo donde no tapa las siglas: a la derecha en los de arriba y abajo del todo, debajo en los laterales de la mitad
      // superior y encima en los de la inferior (las siglas van hacia fuera del círculo)
      var L = partir(d.nombre), nl = L.length, tx, ty, an;
      if (Math.abs(d.s) > .9) { tx = d.x + RD + 14; an = 'start'; ty = d.y + 4 - (nl - 1)*7.5; }
      else { tx = d.x; an = 'middle'; ty = d.s < 0 ? d.y + RD + 20 : d.y - RD - 12 - (nl - 1)*15; }
      var ancho = Math.max.apply(null, L.map(function(x){ return x.length; }))*6.9 + 14, rx = an === 'start' ? tx - 6 : tx - ancho/2;
      h4 += '<g class="dep" data-d="' + d.id + '">' +
        '<circle class="an" cx="' + d.x + '" cy="' + d.y + '" r="' + (RD + 5) + '"/>' +
        '<circle class="nu" cx="' + d.x + '" cy="' + d.y + '" r="' + RD + '" fill="' + relleno + '" style="stroke:' + trazo + '"/>' +
        '<text class="ms ic" x="' + d.x + '" y="' + (d.y + 1) + '" text-anchor="middle" dominant-baseline="central" font-size="' + Math.round(RD*.8) + '" fill="' + icono + '">' + d.icono + '</text>' +
        '<rect class="dbg" x="' + rx + '" y="' + (ty - 12) + '" width="' + ancho + '" height="' + (17 + (nl - 1)*15) + '" rx="6"/>' +
        '<text class="dtx" x="' + tx + '" y="' + ty + '" text-anchor="' + an + '">' +
        L.map(function(x, j){ return '<tspan x="' + tx + '" dy="' + (j ? 15 : 0) + '">' + esc(x) + '</tspan>'; }).join('') + '</text>' +
        insignia(d, k, todos, tx, ty + (nl - 1)*7.5) + '</g>';
    });
    gDyn.innerHTML = h1 + h2 + h3 + h4;
    DEPTS.forEach(function(d){ quien(d.id).forEach(function(a){ UI.vistos[d.id + ':' + a.id] = 1; }); });
    gDyn.querySelectorAll('.sat').forEach(function(g){
      g.addEventListener('mouseenter', function(){ verTip(g.dataset.a, g.dataset.d); });
      g.addEventListener('mouseleave', function(){ tip.style.opacity = 0; });
    });
    if (INT) gDyn.querySelectorAll('.dep').forEach(function(g){ g.addEventListener('click', function(ev){ ev.stopPropagation(); pulsar(g.dataset.d); }); });
  }

  // nombres de más de 16 caracteres, en dos líneas, cortando en el espacio más cercano a la mitad
  function partir(t){
    if (t.length <= 16 || t.indexOf(' ') < 0) return [t];
    var mejor = -1; for (var i = 0; i < t.length; i++) if (t[i] === ' ' && (mejor < 0 || Math.abs(i - t.length/2) < Math.abs(mejor - t.length/2))) mejor = i;
    return [t.slice(0, mejor), t.slice(mejor + 1)];
  }

  // insignia con cuántos cubren el departamento: a 135° de la dirección hacia fuera (lejos de las siglas y del radio),
  // del lado que queda más lejos del rótulo
  function insignia(d, k, todos, tx, ty){
    if (!todos || !k) return '';
    var r = RD*.42, best = null;
    [d.dir + 2.356, d.dir - 2.356].forEach(function(a){ var x = d.x + (RD + 2)*Math.cos(a), y = d.y + (RD + 2)*Math.sin(a), dd = Math.hypot(x - tx, y - ty);
      if (!best || dd > best.dd) best = {x: x, y: y, dd: dd}; });
    return '<g class="ins"><circle cx="' + best.x.toFixed(1) + '" cy="' + best.y.toFixed(1) + '" r="' + r.toFixed(1) + '"/>' +
           '<text x="' + best.x.toFixed(1) + '" y="' + (best.y + .5).toFixed(1) + '" text-anchor="middle" dominant-baseline="central">' + k + '</text></g>';
  }

  function tira(dm){
    var w = 250, x0 = 24, paso = (w - 48)/3, s = '<svg width="' + w + '" height="24" style="display:block;margin-top:2px">';
    s += '<line x1="' + x0 + '" y1="13" x2="' + (x0 + 3*paso) + '" y2="13" stroke="#F1DEDC" stroke-width="2"/>';
    for (var i = 0; i <= 3; i++) s += '<line x1="' + (x0 + i*paso) + '" y1="8" x2="' + (x0 + i*paso) + '" y2="18" stroke="#E3B3B0"/>';
    var por = {0:[], 1:[], 2:[], 3:[]};
    S.actores.forEach(function(a){ var v = nivel(a.id, dm.id); if (v !== null) por[v].push(a); });
    Object.keys(por).forEach(function(k){ var arr = por[k]; arr.forEach(function(a, j){
      var x = x0 + k*paso + (j - (arr.length - 1)/2)*19;
      s += '<g><title>' + esc(a.nombre) + ': ' + k + '</title><circle cx="' + x + '" cy="13" r="9" fill="' + a.color + '" stroke="#FFFFFF" stroke-width="1.5"/>' +
           '<text x="' + x + '" y="13.5" text-anchor="middle" dominant-baseline="central" font-size="8" font-weight="700" fill="#FFFFFF" font-family="Rubik">' + esc(a.siglas) + '</text></g>';
    }); });
    return s + '</svg>';
  }

  function panel(){
    var todos = UI.activo === 'todos', h = '<div class="chips">';
    S.actores.forEach(function(a, i){ var on = UI.activo === a.id; h += '<span class="chip' + (on ? ' on' : ' corto') + '" data-a="' + a.id + '" title="' + esc(a.nombre) + (INT ? ' · tecla ' + (i + 1) : '') + '"><span class="sg" style="background:' + a.color + '">' + esc(a.siglas) + '</span>' + (on ? esc(a.nombre) : '') + '</span>'; });
    h += '<span class="chip' + (todos ? ' on' : '') + '" data-a="todos"' + (INT ? ' title="Todos · tecla 0"' : '') + '><span class="ms">groups</span>Todos</span></div>';
    if (todos){
      var conAlguno = DEPTS.filter(function(d){ return quien(d.id).length > 0; }).length;
      var cuentas = S.actores.map(function(a){ return (S.cobertura[a.id] || []).length; }), conDatos = cuentas.filter(function(c){ return c > 0; });
      var medias = DIMS.map(function(dm){ var v = S.actores.map(function(a){ return nivel(a.id, dm.id); }).filter(function(x){ return x !== null; }); return v.length ? v.reduce(function(a, b){ return a + b; }, 0)/v.length : null; });
      h += '<div class="pce">Autodiagnóstico · todos</div><div class="pti">' + plural(S.actores.length, 'participante') + '</div>' +
           '<div class="psb"><b>' + conAlguno + ' de ' + DEPTS.length + '</b> departamentos con IA' +
           (conDatos.length ? ' · <b>' + num(conDatos.reduce(function(a, b){ return a + b; }, 0)/conDatos.length) + '</b> por startup de media' : '') + '</div><div class="dims">';
      DIMS.forEach(function(dm, k){ var m = medias[k];
        h += '<div class="dim"><div><div class="dn"><span class="ms">' + dm.icono + '</span>' + esc(dm.nombre) + '' + '</div>' +
             '<div class="dp">' + esc(dm.pregunta) + '</div>' + tira(dm) + '</div><div class="med">' + (m === null ? '<span style="color:' + FG4 + '">Sin datos</span>' : '<b>' + num(m) + '</b>media') + '</div></div>'; });
    } else {
      var a = actor(UI.activo), cub = (S.cobertura[a.id] || []).length;
      h += '<div class="pce">Autodiagnóstico</div><div class="pti">' + esc(a.nombre) + '</div>' +
           '<div class="psb"><b>' + cub + ' de ' + DEPTS.length + '</b> departamentos con IA</div><div class="dims">';
      DIMS.forEach(function(dm){ var v = nivel(a.id, dm.id), p = '';
        for (var i = 1; i <= 3; i++) p += '<span class="pt' + (v !== null && v >= i ? ' on' : '') + '" data-dim="' + dm.id + '" data-n="' + i + '" title="' + i + ' · ' + esc(dm.niveles[i]) + '"></span>';
        h += '<div class="dim"><div><div class="dn"><span class="ms">' + dm.icono + '</span>' + esc(dm.nombre) + '</div><div class="dp">' + esc(dm.pregunta) + '</div>' +
             '<div class="dv">' + (v === null ? '<span style="color:' + FG4 + '">Sin respuesta</span>' : '<b>' + v + '</b> · ' + esc(dm.niveles[v])) + '</div></div>' +
             '<div class="pts">' + p + '<span class="pn">' + (v === null ? '–' : v + '/3') + '</span></div></div>'; });
    }
    h += '</div>';
    panelEl.innerHTML = h;
    if (!INT) return;
    panelEl.querySelectorAll('.chip').forEach(function(c){ c.addEventListener('click', function(){ elegir(c.dataset.a); });
      if (c.dataset.a !== 'todos') c.addEventListener('dblclick', function(){ var a = actor(c.dataset.a), nm = prompt('Nombre', a.nombre); if (nm && nm.trim()) { a.nombre = nm.trim(); render(); } }); });
    panelEl.querySelectorAll('.pt').forEach(function(b){ b.addEventListener('click', function(){
      if (!UI.editar) return;
      var a = UI.activo, d = b.dataset.dim, k = +b.dataset.n, act = nivel(a, d);
      S.niveles[a] = S.niveles[a] || {}; S.niveles[a][d] = act === k ? k - 1 : k; render();
    }); });
  }

  function verTip(aid, did){
    var a = actor(aid), d = DEPTS.filter(function(x){ return x.id === did; })[0], nt = nota(aid, did), c = root.querySelector('.sat[data-a="' + aid + '"][data-d="' + did + '"] circle');
    if (!a || !c) return;
    tip.innerHTML = '<b>' + esc(a.nombre) + '</b><div class="ts">' + esc(d.nombre) + (nt && (nt.texto || nt.herramienta) ? ' · ' + esc([nt.texto, nt.herramienta].filter(Boolean).join(' · ')) : '') + '</div>';
    tip.style.left = Math.min(+c.getAttribute('cx') + 16, W - 260) + 'px'; tip.style.top = (+c.getAttribute('cy') - 16) + 'px'; tip.style.opacity = 1;
  }

  // clic en un departamento: en la vista de un participante lo marca o desmarca; en la de todos no hace nada
  function pulsar(did){
    if (UI.activo === 'todos' || !UI.editar) return;
    var a = UI.activo, l = S.cobertura[a] = S.cobertura[a] || [], i = l.indexOf(did);
    if (i >= 0) l.splice(i, 1); else l.push(did);
    render();
  }
  function elegir(id){ UI.activo = id; render(); }

  // imagen PNG del estado actual (la slide entera si la pieza está en una)
  function imagen(){
    var nodo = root.closest('.slide') || root, w = nodo.offsetWidth, h = nodo.offsetHeight;
    var css = Array.prototype.map.call(document.styleSheets, function(s){ try { return Array.prototype.map.call(s.cssRules, function(r){ return r.cssText; }).join('\n'); } catch (_) { return ''; } }).join('\n');
    var copia = nodo.cloneNode(true);
    copia.querySelectorAll('.be-barra,.be-tip,.be-aviso,script').forEach(function(x){ x.remove(); });
    copia.querySelectorAll('.nuevo').forEach(function(x){ x.classList.remove('nuevo'); });
    copia.classList.remove('actual'); copia.style.transform = 'none'; copia.style.margin = '0'; copia.style.position = 'relative'; copia.style.left = '0'; copia.style.top = '0';
    var xhtml = new XMLSerializer().serializeToString(copia);
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + w*2 + '" height="' + h*2 + '" viewBox="0 0 ' + w + ' ' + h + '"><foreignObject x="0" y="0" width="' + w + '" height="' + h + '">' +
              '<div xmlns="http://www.w3.org/1999/xhtml" style="width:' + w + 'px;height:' + h + 'px;background:#FFFFFF;font-family:Rubik,Inter,Helvetica Neue,Arial,sans-serif;color:#1E1E1E"><style><![CDATA[' + css + ']]></style>' + xhtml + '</div></foreignObject></svg>';
    var img = new Image();
    img.onload = function(){
      var cv = document.createElement('canvas'); cv.width = w*2; cv.height = h*2;
      var cx2 = cv.getContext('2d'); cx2.fillStyle = '#FFFFFF'; cx2.fillRect(0, 0, cv.width, cv.height); cx2.drawImage(img, 0, 0);
      cv.toBlob(function(b){ if (b) { descargar('Diagnóstico ' + hoy() + '.png', b); aviso('Imagen descargada'); } else aviso('No se pudo generar la imagen'); }, 'image/png');
    };
    img.onerror = function(){ aviso('No se pudo generar la imagen'); };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  }

  // datos inventados para ensayar la dinámica
  function ejemplo(){
    var A = ['a','b','c','d','e'], dd = DEPTS.map(function(d){ return d.id; });
    S = {actores: A.map(function(x){ return {id: x, nombre: 'Startup ' + x.toUpperCase(), siglas: x.toUpperCase()}; }), cobertura: {}, niveles: {}, notas: {}};
    var semilla = 7; function rnd(){ semilla = (semilla*9301 + 49297) % 233280; return semilla/233280; }
    A.forEach(function(a, i){
      S.cobertura[a] = dd.filter(function(d, j){ return j === 0 || rnd() < .4 + i*.05; });
      S.niveles[a] = {}; DIMS.forEach(function(dm, m){ S.niveles[a][dm.id] = Math.min(3, Math.floor(rnd()*3) + (m === DIMS.length - 1 ? 0 : (i === 4 ? 1 : 0))); });
    });
    pintar(); UI.vistos = {}; UI.activo = 'todos';
  }

  if (INT){
    var bEd = barra.querySelector('[data-b="editar"]'), fIn = barra.querySelector('input[type=file]');
    bEd.classList.add('on');
    barra.addEventListener('click', function(ev){
      var b = ev.target.closest('button'); if (!b) return; ev.stopPropagation();
      var k = b.dataset.b;
      if (k === 'editar'){ UI.editar = !UI.editar; bEd.classList.toggle('on', UI.editar); render(); aviso(UI.editar ? 'Edición activada' : 'Solo lectura'); }
      else if (k === 'ejemplo'){ if ((Object.keys(S.cobertura).length || Object.keys(S.niveles).length) && !confirm('Se sustituyen los datos por un ejemplo inventado. Exporta antes si quieres conservarlos. ¿Seguir?')) return; ejemplo(); render(); aviso('Ejemplo con datos inventados'); }
      else if (k === 'vaciar'){ if (!confirm('Se borran la cobertura, las notas y los niveles y se vuelve a los datos de partida. ¿Seguir?')) return; S = inicial(); S.notas = S.notas || {}; pintar(); UI.vistos = {}; UI.activo = 'todos'; render(); aviso('Datos de partida'); }
      else if (k === 'exportar'){ var o = JSON.parse(JSON.stringify(S)); o.departamentos = DEPTS.map(function(d){ return {id: d.id, nombre: d.nombre}; }); o.exportado = new Date().toISOString(); descargar('Diagnóstico ' + hoy() + '.json', new Blob([JSON.stringify(o, null, 2)], {type: 'application/json'})); }
      else if (k === 'importar'){ fIn.click(); }
      else if (k === 'imagen'){ imagen(); }
    });
    fIn.addEventListener('change', function(){
      var f = fIn.files[0]; if (!f) return;
      f.text().then(function(t){ var o = JSON.parse(t); if (!valido(o)) throw new Error('formato no válido');
        if (!confirm('Se sustituyen los datos por los del archivo. ¿Seguir?')) return; S = o; S.notas = S.notas || {}; pintar(); UI.vistos = {}; UI.activo = 'todos'; render(); aviso('Datos importados'); })
       .catch(function(e){ alert('No se pudo leer el archivo: ' + e.message); }).then(function(){ fIn.value = ''; });
    });
    document.addEventListener('keydown', function(ev){
      var sl = root.closest('.slide');
      if (document.body.classList.contains('presentando') && sl && !sl.classList.contains('actual')) return;
      if (ev.target.closest && ev.target.closest('input,textarea')) return;
      if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
      var k = ev.key.toLowerCase();
      if (k === '0') { elegir('todos'); ev.preventDefault(); }
      else if (/^[1-9]$/.test(k) && S.actores[+k - 1]) { elegir(S.actores[+k - 1].id); ev.preventDefault(); }
      else if (k === 'e') { bEd.click(); ev.preventDefault(); }
      else if (k === 'h') { barra.classList.toggle('vis'); ev.preventDefault(); }
    });
  }

  function render(){
    if (UI.activo !== 'todos' && !actor(UI.activo)) UI.activo = 'todos';
    mapa(); panel();
    var pares = UI.activo === 'todos' ? S.actores.reduce(function(s, a){ return s + (S.cobertura[a.id] || []).length; }, 0) : (S.cobertura[UI.activo] || []).length * 3;
    esfera.activar(12 + pares*1.6);
    guardar();
  }
  render();
}
window.BrainEA = iniciar;
iniciar(raiz);
})();
"""


# ====================================================================================================================
# flujo_centralizacion: de la información dispersa al inversor informado, en pasos
# ====================================================================================================================

def _b64(s):
    return base64.b64encode(s.encode("utf-8")).decode()


def _logo(t):
    """Una fuente como logo (SVG a color, o de un solo trazado con `color`), icono de Material Symbols o etiqueta."""
    if isinstance(t, str):
        return f'<span class="fc-chip">{E(t)}</span>'
    nombre = E(t["nombre"], quote=True)
    if "icono" in t:
        return f'<span class="fc-logo" title="{nombre}"><span class="ms">{_icono_ok(t["icono"])}</span></span>'
    import re
    from pathlib import Path
    svg = Path(t["svg"]).read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([^"]+)"', svg).group(1)
    fondo = t.get("fondo", "#FFFFFF")
    if "color" in t:                                # monocromo: un trazado pintado con el color de la marca
        trazos = re.findall(r'<path[^>]*\sd="([^"]+)"', svg)
        if len(trazos) != 1:
            raise ValueError(f"Logo «{t['nombre']}»: con color hace falta un SVG de un solo trazado")
        dentro = f'<path fill="{t["color"]}" d="{trazos[0]}"/>'
    else:                                           # a color: el contenido tal cual, con ids únicos
        dentro = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
        _logo.n = getattr(_logo, "n", 0) + 1
        for i in set(re.findall(r'id="([^"]+)"', dentro)):
            dentro = dentro.replace(f'id="{i}"', f'id="{i}-l{_logo.n}"').replace(f"#{i})", f"#{i}-l{_logo.n})").replace(f'"#{i}"', f'"#{i}-l{_logo.n}"')
    return (f'<span class="fc-logo" title="{nombre}" style="background:{fondo}">'
            f'<svg viewBox="{vb}" width="22" height="22" preserveAspectRatio="xMidYMid meet">{dentro}</svg></span>')





def flujo_centralizacion(fuentes, base, destino, automatizacion, pasos, interactivo=False, W=1152, H=470,
                         rotulos=("Dónde vive hoy", "Base única", "Dashboard", "Quién lo ve"), medio=None):
    """Slide que se construye por pasos: las fuentes de cada departamento (izquierda) convergen en una base única,
    de la que se alimenta un dashboard al que entra quien lo consulta, y una franja de automatización lo mantiene al día.

    fuentes: [(icono, departamento, [herramienta, ...])], de 4 a 7 filas, con 2 o 3 herramientas cada una. Cada
        herramienta es un texto (sale como etiqueta), un dict(nombre, svg=ruta, fondo='#FFFFFF') para su logo a color (o
        con color=, de un solo trazado pintado de ese color), o dict(nombre, icono) para una fuente sin marca. Los logos van con el proyecto
        y su origen en FUENTES.md; el nombre sale al pasar por encima.
    base: (icono, título, texto). destino: (icono, título, [chip, ...]). automatizacion: [(icono, título, texto)], 2 o 3.
    pasos: [(título, texto)], exactamente 5: 1 fuentes, 2 base, 3 dashboard, 4 destino, 5 automatización.
    interactivo: True arranca en el paso 1 y avanza con clic, con los puntos de arriba o con las flechas y la barra
        espaciadora en modo presentación (la flecha solo pasa de slide al llegar al último paso). False, o al imprimir:
        todo a la vista, con el texto del último paso.
    medio: (icono, título, texto o [chip, ...]) para la tarjeta del centro, cuando no es un dashboard (por ejemplo, el
        pipeline de un CRM). Sin él, la tarjeta dibuja un dashboard en miniatura.
    Cuándo usarla: contar un sistema que se monta por capas (centralizar, visualizar, compartir, automatizar).
    Cuándo no: un proceso lineal sin capas (proceso_flechas) o sin sesión en directo (convergencia)."""
    if not 4 <= len(fuentes) <= 7:
        raise ValueError("flujo_centralizacion: de 4 a 7 fuentes")
    if len(pasos) != 5:
        raise ValueError("flujo_centralizacion: 5 pasos")
    if not 2 <= len(automatizacion) <= 3:
        raise ValueError("flujo_centralizacion: 2 o 3 piezas de automatización")
    for f in fuentes:
        _icono_ok(f[0])
    for x in (base, destino, *automatizacion):
        _icono_ok(x[0])
    WF = 392                                       # ancho de la columna de fuentes
    rh = H / len(fuentes)
    ya = H - 100                                   # franja de automatización, abajo
    yc = int((172 + ya - 20) / 2)                  # centro de las tarjetas, entre los pasos y la automatización
    xb, wb = 468, 176                              # base
    xd, wd = 700, 196                              # dashboard
    xi, wi = 952, W - 952                          # destino
    hc = 156
    top = yc - hc / 2
    h = []
    svg = [f'<svg class="fc-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    for i, (ic, dep, herr) in enumerate(fuentes):
        y = rh * i + 4
        hh = rh - 8
        if all(isinstance(t, str) for t in herr):
            h.append(f'<div class="fc-src" style="left:0;top:{y:.0f}px;width:{WF}px;height:{hh:.0f}px">'
                     f'<span class="fc-ic ms">{ic}</span><div class="fc-st"><div class="fc-dep">{E(dep)}</div><div class="fc-chips">'
                     + "".join(f'<span class="fc-chip">{E(t)}</span>' for t in herr) + '</div></div></div>')
        else:
            h.append(f'<div class="fc-src" style="left:0;top:{y:.0f}px;width:{WF}px;height:{hh:.0f}px">'
                     f'<span class="fc-ic ms">{ic}</span><div class="fc-dep fc-dep1">{E(dep)}</div><div class="fc-logos">'
                     + "".join(_logo(t) for t in herr) + '</div></div>')
        y0, y1 = y + hh / 2, yc + (i - (len(fuentes) - 1) / 2) * 16
        d = f"M{WF} {y0:.1f} C{WF + 40} {y0:.1f} {xb - 44} {y1:.1f} {xb} {y1:.1f}"
        svg.append(f'<path class="fc-traza v2" pathLength="1" d="{d}"/>')
        svg.append(f'<circle class="fc-flujo v5" r="3"><animateMotion dur="{2.2 + (i % 3) * .35:.2f}s" begin="{i * .3:.1f}s" repeatCount="indefinite" path="{d}"/></circle>')
    for x0, x1, cls in ((xb + wb, xd, "v3"), (xd + wd, xi, "v4")):
        d = f"M{x0 + 4} {yc} L{x1 - 8} {yc}"
        svg.append(f'<path class="fc-traza {cls}" pathLength="1" d="{d}"/><path class="fc-punta {cls}" d="M{x1 - 12} {yc - 5} L{x1 - 4} {yc} L{x1 - 12} {yc + 5}"/>')
        svg.append(f'<circle class="fc-flujo v5" r="3"><animateMotion dur="1.6s" repeatCount="indefinite" path="{d}"/></circle>')
    svg.append("</svg>")
    # fantasmas: dónde aparecerá cada pieza
    for x, w, cls in ((xb, wb, "v2"), (xd, wd, "v3"), (xi, wi, "v4")):
        h.append(f'<div class="fc-fant" style="left:{x}px;top:{top}px;width:{w}px;height:{hc}px"></div>')
    for k, (x, w, r) in enumerate(((xb, wb, rotulos[1]), (xd, wd, rotulos[2]), (xi, wi, rotulos[3]))):
        h.append(f'<div class="fc-rot v{k + 2}" style="left:{x}px;top:{top - 22}px;width:{w}px">{E(r)}</div>')
    ic, tit, txt = base
    h.append(f'<div class="fc-card fc-base v2" style="left:{xb}px;top:{top}px;width:{wb}px;height:{hc}px">'
             f'<span class="fc-bi ms">{ic}</span><div class="fc-ct">{E(tit)}</div><div class="fc-cx">{E(txt)}</div></div>')
    barras = "".join(f'<rect x="{8 + j * 26}" y="{78 - v}" width="18" height="{v}" rx="2" fill="{"#BC2D29" if j == 5 else "#DCD6CC"}"/>'
                     for j, v in enumerate((22, 28, 33, 40, 46, 56)))
    kp = "".join(f'<rect x="{8 + j * 54}" y="6" width="48" height="24" rx="4" fill="#F7F4F0"/><rect x="{13 + j * 54}" y="12" width="{22 + j * 6}" height="4" rx="2" fill="#ABA197"/>'
                 f'<rect x="{13 + j * 54}" y="20" width="18" height="5" rx="2" fill="{"#BC2D29" if j == 0 else "#574E48"}"/>' for j in range(3))
    if medio:
        ic, tit, txt = medio
        _icono_ok(ic)
        cuerpo_m = (f'<div class="fc-cx">{E(txt)}</div>' if isinstance(txt, str)
                    else "".join(f'<span class="fc-chip fc-chip2">{E(c)}</span>' for c in txt))
        h.append(f'<div class="fc-card fc-dest v3" style="left:{xd}px;top:{top}px;width:{wd}px;height:{hc}px">'
                 f'<span class="fc-bi ms">{ic}</span><div class="fc-ct">{E(tit)}</div>{cuerpo_m}</div>')
    else:
        h.append(f'<div class="fc-card fc-dash v3" style="left:{xd}px;top:{top}px;width:{wd}px;height:{hc}px">'
                 f'<svg width="{wd - 20}" height="86" viewBox="0 0 170 86">{kp}{barras}<line x1="6" y1="79" x2="164" y2="79" stroke="#DCD6CC"/></svg>'
                 f'<div class="fc-ct">Dashboard</div><div class="fc-cx">Lee de la base: se actualiza, no se rehace</div></div>')
    ic, tit, chips = destino
    h.append(f'<div class="fc-card fc-dest v4" style="left:{xi}px;top:{top}px;width:{wi}px;height:{hc}px">'
             f'<span class="fc-bi ms">{ic}</span><div class="fc-ct">{E(tit)}</div>'
             + "".join(f'<span class="fc-chip fc-chip2">{E(c)}</span>' for c in chips) + '</div>')
    ancho_a = (W - xb - 12 * (len(automatizacion) - 1)) / len(automatizacion)
    for k, (ic, tit, txt) in enumerate(automatizacion):
        h.append(f'<div class="fc-auto v5" style="left:{xb + k * (ancho_a + 12):.0f}px;top:{ya:.0f}px;width:{ancho_a:.0f}px;height:96px">'
                 f'<span class="fc-ai ms">{ic}</span><div><div class="fc-at">{E(tit)}</div><div class="fc-ax">{E(txt)}</div></div></div>')
    # pasos: texto arriba a la derecha y puntos para saltar
    caps = "".join(f'<div class="fc-cap cap-{k + 1}"><div class="fc-cn">{k + 1:02d}</div><div><div class="fc-ctit">{E(t)}</div><div class="fc-ctxt">{E(x)}</div></div></div>'
                   for k, (t, x) in enumerate(pasos))
    puntos = "".join(f'<button class="fc-pt" data-p="{k + 1}" title="Paso {k + 1}">{k + 1}</button>' for k in range(5))
    h.append(f'<div class="fc-caps" style="left:{xb}px;top:0;width:{W - xb}px">{caps}<div class="fc-pts">{puntos}</div></div>')
    clases = " ".join(f"en-{k}" for k in range(1, 6))
    css = CSS_FLUJO + "@media print{.fc .fc-cap{display:none!important}.fc .cap-5{display:flex!important}}"
    return (f'<style>{css}</style><div class="fc {clases}" data-paso="5" data-interactivo="{1 if interactivo else 0}" '
            f'style="width:{W}px;height:{H}px">{"".join(svg)}{"".join(h)}</div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_FLUJO)}"></script>')


CSS_FLUJO = """
.fc{position:relative;flex:none;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E}
.fc .fc-svg{position:absolute;left:0;top:0;overflow:visible}
.fc .v2,.fc .v3,.fc .v4,.fc .v5{opacity:0;transition:opacity .5s ease,transform .5s ease}
.fc.en-2 .v2,.fc.en-3 .v3,.fc.en-4 .v4,.fc.en-5 .v5{opacity:1}
.fc .fc-card.v2,.fc .fc-card.v3,.fc .fc-card.v4,.fc .fc-auto{transform:translateY(8px)}
.fc.en-2 .fc-card.v2,.fc.en-3 .fc-card.v3,.fc.en-4 .fc-card.v4,.fc.en-5 .fc-auto{transform:none}
.fc .fc-traza{fill:none;stroke:#E3B3B0;stroke-width:1.4;stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset 1.1s ease,opacity .3s}
.fc.en-2 .fc-traza.v2,.fc.en-3 .fc-traza.v3,.fc.en-4 .fc-traza.v4{stroke-dashoffset:0}
.fc .fc-punta{fill:none;stroke:#E3B3B0;stroke-width:1.4}
.fc .fc-flujo{fill:#BC2D29}
.fc .fc-src{position:absolute;display:flex;align-items:center;gap:12px;padding:0 14px;background:#FFFFFF;border:1px solid #ECE7E1;border-radius:12px;box-sizing:border-box}
.fc .fc-ic{flex:none;width:34px;height:34px;border-radius:50%;border:1.5px solid #BC2D29;color:#BC2D29;display:flex;align-items:center;justify-content:center;font-size:19px}
.fc .fc-dep{font-size:13.5px;font-weight:600;margin-bottom:5px}
.fc .fc-dep1{flex:1;margin:0;line-height:1.25}
.fc .fc-logos{display:flex;gap:6px;flex:none}
.fc .fc-logo{width:38px;height:38px;border-radius:10px;border:1px solid #ECE7E1;display:flex;align-items:center;justify-content:center;box-sizing:border-box;background:#FFFFFF}
.fc .fc-logo .ms{font-size:19px;color:#857B72}
.fc .fc-chips{display:flex;gap:5px;flex-wrap:wrap}
.fc .fc-chip{display:inline-block;padding:2px 8px;border-radius:999px;background:#F3F0EC;color:#574E48;font-size:11px;white-space:nowrap}
.fc .fc-chip2{margin:3px 3px 0 0;background:#F8E5E2;color:#7A1217}
.fc .fc-fant{position:absolute;border:1.2px dashed #E6DFD8;border-radius:14px;box-sizing:border-box}
.fc .fc-rot{position:absolute;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:#857B72;font-weight:500;text-align:center}
.fc .fc-card{position:absolute;box-sizing:border-box;border-radius:14px;padding:14px 14px 12px;display:flex;flex-direction:column;align-items:center;text-align:center;justify-content:center;
  background:#FFFFFF;border:1px solid #ECE7E1;box-shadow:0 8px 24px rgba(30,30,30,.06)}
.fc .fc-base{background:#BC2D29;border-color:#BC2D29;color:#FFFFFF}
.fc .fc-base .fc-cx{color:#FBE3E1}
.fc .fc-bi{font-size:30px;margin-bottom:6px;color:inherit}
.fc .fc-dest .fc-bi{color:#BC2D29}
.fc .fc-ct{font-size:15px;font-weight:700;line-height:1.2}
.fc .fc-cx{font-size:11.5px;color:#574E48;margin-top:4px;line-height:1.3}
.fc .fc-dash svg{display:block;margin-bottom:6px}
.fc .fc-auto{position:absolute;box-sizing:border-box;display:flex;gap:10px;align-items:flex-start;padding:12px 14px;border-radius:12px;background:#FFF9EE;border:1px solid #F5EACE}
.fc .fc-ai{flex:none;font-size:20px;color:#BC2D29}
.fc .fc-at{font-size:13px;font-weight:600;margin-bottom:3px}
.fc .fc-ax{font-size:11.5px;color:#574E48;line-height:1.35}
.fc .fc-caps{position:absolute;height:150px}
.fc .fc-cap{display:none;gap:14px;align-items:flex-start}
.fc[data-paso="1"] .cap-1,.fc[data-paso="2"] .cap-2,.fc[data-paso="3"] .cap-3,.fc[data-paso="4"] .cap-4,.fc[data-paso="5"] .cap-5{display:flex}
.fc .fc-cn{font-size:38px;line-height:1;color:#BC2D29;font-weight:300}
.fc .fc-ctit{font-size:19px;font-weight:700;margin:2px 0 4px}
.fc .fc-ctxt{font-size:13px;color:#574E48;line-height:1.4;max-width:560px}
.fc .fc-pts{display:flex;gap:6px;margin-top:12px;margin-left:56px}
.fc .fc-pt{width:22px;height:22px;border-radius:50%;border:1.2px solid #E3B3B0;background:#FFFFFF;color:#857B72;font:600 10.5px Rubik,sans-serif;padding:0;cursor:pointer}
.fc[data-paso="1"] .fc-pt[data-p="1"],.fc[data-paso="2"] .fc-pt[data-p="2"],.fc[data-paso="3"] .fc-pt[data-p="3"],.fc[data-paso="4"] .fc-pt[data-p="4"],.fc[data-paso="5"] .fc-pt[data-p="5"]{background:#BC2D29;border-color:#BC2D29;color:#FFFFFF}
.fc[data-interactivo="1"]{cursor:pointer}
@media (prefers-reduced-motion:reduce){.fc *{transition:none!important}.fc .fc-flujo{display:none}}
@media print{.fc .v2,.fc .v3,.fc .v4,.fc .v5{opacity:1!important;transform:none!important}.fc .fc-traza{stroke-dashoffset:0!important}.fc .fc-flujo,.fc .fc-pts{display:none!important}}
"""

JS_FLUJO = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
var N = 5, p = N, INT = raiz.dataset.interactivo === '1';
function ir(k){ p = Math.max(1, Math.min(N, k)); for (var i = 2; i <= N; i++) raiz.classList.toggle('en-' + i, i <= p); raiz.dataset.paso = p; }
if (!INT) return;
ir(1);
raiz.querySelectorAll('.fc-pt').forEach(function(b){ b.addEventListener('click', function(ev){ ev.stopPropagation(); ir(+b.dataset.p); }); });
raiz.addEventListener('click', function(){ if (p < N) ir(p + 1); });
// en modo presentación, las flechas avanzan los pasos antes que las slides (el deck respeta preventDefault)
document.addEventListener('keydown', function(ev){
  var sl = raiz.closest('.slide');
  if (!document.body.classList.contains('presentando') || !sl || !sl.classList.contains('actual')) return;
  if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
  var k = ev.key;
  if ((k === 'ArrowRight' || k === 'ArrowDown' || k === 'PageDown' || k === ' ') && p < N) { ir(p + 1); ev.preventDefault(); }
  else if ((k === 'ArrowLeft' || k === 'ArrowUp' || k === 'PageUp') && p > 1) { ir(p - 1); ev.preventDefault(); }
});
})();
"""


# ====================================================================================================================
# dashboard_interactivo: el dashboard tal como lo ve un inversor, con pestañas y selector de mes
# ====================================================================================================================

DB_PAD, DB_TOP, DB_KH, DB_GAP = 14, 36, 112, 12   # márgenes del lienzo, barra superior, alto de las cifras y separación


def dashboard_interactivo(meses, pestanas, etiqueta="Datos sintéticos", interactivo=False, W=1152, H=470):
    """Dashboard de ejemplo, tal como lo ve quien lo recibe, con un acabado de app (controles segmentados, cifras que
    cuentan hasta su valor al cambiar de mes, transiciones suaves que se desactivan con «reducir movimiento»): arriba,
    pestañas y selector de mes; en el cuerpo, una fila de cifras con su variación y su minilínea y, debajo, una o dos
    gráficas y, si la hay, la nota del equipo de ese mes.

    meses: [(corto, largo)], p. ej. [("Jun", "junio"), ...], de 3 a 12. También trimestres ([("T1 26", "T1 de 2026"), ...]):
      un rótulo con cifras no se pasa a minúsculas en «vs …».
    pestanas: [dict(id, nombre, icono, kpis=[...], graficas=[...], nota=opcional)], de 2 a 6. Por pestaña, de 2 a 4 kpis
      y 1 o 2 gráficas.
      kpi: dict(titulo, valores (uno por mes), unidad, dec=0, bueno='sube' | 'baja' | None, bueno_mes=opcional (si la
        variación mensual se lee distinto que frente al plan), plan=opcional (un valor por mes), rotulo_plan='plan'
        (p. ej. 'objetivo'), exp=opcional, sale al pasar por encima).
      gráfica: dict(tipo, titulo, sub=opcional (texto gris a la derecha del título), peso=1 (ancho relativo), exp=opcional):
        'barras' (valores, plan=opcional, raya discontinua), 'linea' (valores, unidad, dec), 'embudo' (etapas=[(nombre,
        [valores por mes])]), 'lista' (items=[dict(desde, texto, estado o estados por mes)], rotulos),
        'indicadores' (filas=[dict(texto, valor: texto o lista por mes, grupo=opcional ('E', 'S', 'G'...), ref=opcional,
        estado o estados=opcional, desde=0)], cabeceras=opcional, rotulos) para una tabla de lo que se reporta, o
        'pieza' (crear=función(mes, ancho, alto) que devuelve una pieza de ea_elementos): se genera en Python para cada
        mes con el tamaño exacto del hueco, así el dashboard reutiliza el embudo, el anillo o la bala del sistema.
        Estados: 'ok', 'curso', 'riesgo', 'pide', 'medido', 'estimado', 'pendiente'.
      nota: dict(titulo, textos={índice de mes: texto o [(rótulo, texto), ...]}); cada mes muestra el último anterior o
        igual. Con rótulos sale como un update en miniatura (lo mejor, lo que no salió, la petición).
    etiqueta: texto de la esquina (los datos inventados se rotulan siempre).
    interactivo: True para pulsar pestañas y meses. False (y en PDF): la primera pestaña en el último mes.
    Cuándo usarla: enseñar en directo un cuadro de mando como lo ve quien lo recibe. Cuándo no: para dar cifras
    reales en un informe (usa cifra_delta y las gráficas de ea_elementos)."""
    if not 3 <= len(meses) <= 12:
        raise ValueError("dashboard_interactivo: de 3 a 12 meses")
    if not 2 <= len(pestanas) <= 6:
        raise ValueError("dashboard_interactivo: de 2 a 6 pestañas")
    n = len(meses)
    Wi = W - 2 * DB_PAD
    y_kpi = DB_PAD + DB_TOP + DB_GAP
    y_graf = y_kpi + DB_KH + DB_GAP
    GA = H - y_graf - DB_PAD
    if GA < 180:
        raise ValueError("dashboard_interactivo: H demasiado bajo para las gráficas")
    salida = []
    for p in pestanas:
        _icono_ok(p["icono"])
        if not 2 <= len(p["kpis"]) <= 4 or not 1 <= len(p["graficas"]) <= 2:
            raise ValueError(f"Pestaña «{p['nombre']}»: de 2 a 4 kpis y 1 o 2 gráficas")
        for k in p["kpis"]:
            if len(k["valores"]) != n or (k.get("plan") and len(k["plan"]) != n):
                raise ValueError(f"KPI «{k['titulo']}»: un valor por mes")
        con_nota = "nota" in p
        wn = round(Wi * .27) if con_nota else 0
        graf = p["graficas"]
        disp = Wi - wn - DB_GAP * (len(graf) - (0 if con_nota else 1))
        pesos = [g.get("peso", 1) for g in graf]
        anchos = [int(disp * w / sum(pesos)) for w in pesos]
        gs = []
        for g, gw in zip(graf, anchos):
            t = g["tipo"]
            if t not in ("barras", "linea", "embudo", "lista", "indicadores", "pieza"):
                raise ValueError(f"Gráfica «{g['titulo']}»: tipo no válido")
            if t in ("barras", "linea") and len(g["valores"]) != n:
                raise ValueError(f"Gráfica «{g['titulo']}»: un valor por mes")
            if t == "embudo" and any(len(v) != n for _, v in g["etapas"]):
                raise ValueError(f"Gráfica «{g['titulo']}»: un valor por mes en cada etapa")
            if t == "indicadores":
                for f in g["filas"]:
                    if isinstance(f["valor"], list) and len(f["valor"]) != n:
                        raise ValueError(f"Indicador «{f['texto']}»: un valor por mes")
            d = {k: v for k, v in g.items() if k != "crear"}
            d["w"] = gw
            if t == "pieza":
                cw, ch = gw - 32, GA - 28 - 26
                htmls = [g["crear"](i, cw, ch) for i in range(n)]
                unicos = list(dict.fromkeys(htmls))
                d["html"], d["idx"] = unicos, [unicos.index(h) for h in htmls]
            gs.append(d)
        q = {**p, "graficas": gs, "wn": wn}
        if con_nota:
            q["nota"] = {**p["nota"], "textos": {str(k): v for k, v in p["nota"]["textos"].items()}}
        salida.append(q)
    datos = dict(meses=[list(m) for m in meses], pestanas=salida, etiqueta=etiqueta,
                 lay=dict(pad=DB_PAD, top=DB_TOP, kh=DB_KH, gap=DB_GAP, ykpi=y_kpi, ygraf=y_graf, ga=GA))
    return (f'<style>{CSS_DASH}</style><div class="db" data-interactivo="{1 if interactivo else 0}" data-w="{W}" data-h="{H}" '
            f'data-datos="{_b64(json.dumps(datos, ensure_ascii=False))}" style="width:{W}px;height:{H}px"></div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_DASH)}"></script>')


CSS_DASH = """
.db{position:relative;flex:none;box-sizing:border-box;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E;background:#F5F3F0;border-radius:20px;font-variant-numeric:tabular-nums}
.db .db-top{position:absolute;display:flex;align-items:center;gap:12px}
.db .db-seg{position:relative;display:flex;background:#E8E4DF;border-radius:11px;padding:3px}
.db .db-ind{position:absolute;top:3px;bottom:3px;left:0;width:0;border-radius:8px;background:#FFFFFF;box-shadow:0 1px 2px rgba(30,30,30,.10),0 3px 10px rgba(30,30,30,.06)}
.db.listo .db-ind{transition:transform .42s cubic-bezier(.22,1,.36,1),width .42s cubic-bezier(.22,1,.36,1)}
.db .db-s{position:relative;z-index:1;display:inline-flex;align-items:center;gap:6px;height:30px;padding:0 12px;border:none;background:none;border-radius:8px;font:500 12.5px Rubik,sans-serif;color:#6F665F;white-space:nowrap;transition:color .2s,transform .12s}
.db .db-s .ms{font-size:16px;transition:color .2s}
.db .db-s.on{color:#1E1E1E}
.db .db-s.on .ms{color:#BC2D29}
.db .db-mes{padding:0 10px}
.db.int .db-s{cursor:pointer}
.db.int .db-s:active{transform:scale(.95)}
.db .db-tag{font-size:11px;color:#857B72;white-space:nowrap;display:inline-flex;align-items:center;gap:5px}
.db .db-tag:before{content:"";width:6px;height:6px;border-radius:50%;background:#C9C1B7}
.db .db-meses{margin-left:auto}
.db .db-cuerpo{position:absolute}
.db .db-kpis{display:flex;gap:12px}
.db .db-p{box-sizing:border-box;background:#FFFFFF;border-radius:16px;box-shadow:0 1px 2px rgba(30,30,30,.05),0 0 0 1px rgba(30,30,30,.03)}
.db .db-k{padding:13px 16px 12px;display:flex;flex-direction:column}
.db .db-kt{font-size:12.5px;color:#857B72;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.db .db-kr{display:flex;align-items:flex-end;justify-content:space-between;gap:10px;margin-top:5px}
.db .db-kv{font-size:30px;font-weight:700;letter-spacing:-.025em;line-height:1;white-space:nowrap}
.db .db-kv small{font-size:14px;font-weight:600;letter-spacing:0;margin-left:4px;color:#574E48}
.db .db-kd{display:flex;align-items:center;gap:10px;margin-top:auto;font-size:11.5px;color:#857B72;white-space:nowrap;overflow:hidden}
.db .db-kd span.v{display:inline-flex;align-items:center;gap:5px}
.db .db-ch{display:inline-block;padding:2px 7px;border-radius:6px;font-weight:600;font-size:11.5px}
.db .db-ch.bien{background:#E6F2EA;color:#2F7D4A}
.db .db-ch.mal{background:#F8E5E2;color:#A3201E}
.db .db-ch.neu{background:#F1EEEA;color:#574E48}
.db .db-graf{display:flex;gap:12px}
.db .db-g{padding:14px 16px;display:flex;flex-direction:column;min-width:0;overflow:hidden}
.db .db-gt{display:flex;align-items:baseline;justify-content:space-between;gap:8px;height:18px;margin-bottom:8px;font-size:13.5px;font-weight:600;letter-spacing:-.005em;white-space:nowrap}
.db .db-gt i{font-style:normal;font-weight:400;font-size:11.5px;color:#857B72;overflow:hidden;text-overflow:ellipsis;display:inline-flex;align-items:center}
.db .db-li{display:flex;align-items:center;gap:8px;padding:7px 0;border-top:1px solid #F1EDE8;font-size:12.5px}
.db .db-li:first-child{border-top:none}
.db .db-li .tx{flex:1;min-width:0}
.db .db-li .mm{font-size:11px;color:#ABA197;min-width:28px;white-space:nowrap}
.db .db-pi{flex:none;padding:2px 8px;border-radius:6px;font-size:11px;font-weight:600;white-space:nowrap}
.db .db-pi.ok,.db .db-pi.medido{background:#E6F2EA;color:#2F7D4A}
.db .db-pi.curso,.db .db-pi.pendiente{background:#F1EEEA;color:#574E48}
.db .db-pi.riesgo,.db .db-pi.estimado{background:#FFF1D6;color:#8A5A00}
.db .db-pi.pide{background:#F8E5E2;color:#7A1217}
.db .db-it{width:100%;border-collapse:collapse;font-size:12px}
.db .db-it th{font-size:10.5px;font-weight:500;color:#857B72;text-align:left;padding:0 6px 5px 0;border-bottom:1px solid #ECE7E1;white-space:nowrap}
.db .db-it td{padding:0 6px 0 0;border-top:1px solid #F3F0EC;white-space:nowrap}
.db .db-it tr:nth-child(2) td{border-top:none}
.db .db-it td.tx{white-space:normal;line-height:1.2}
.db .db-it td.vl{font-weight:600;text-align:right;padding-right:12px}
.db .db-it th.vl{text-align:right;padding-right:12px}
.db .db-it td.rf{font-size:10.5px;color:#857B72}
.db .db-it td.es,.db .db-it th.es{text-align:right;padding-right:0}
.db .db-gr{display:inline-flex;align-items:center;justify-content:center;width:17px;height:17px;border-radius:5px;background:#F1EEEA;color:#574E48;font-size:10px;font-weight:700;margin-right:7px;vertical-align:1px}
.db .db-gr.E{background:#F8E5E2;color:#7A1217}
.db .db-gr.G{background:#1E1E1E;color:#FFFFFF}
.db .db-nota{background:#FFF9EE;box-shadow:0 0 0 1px #F5EACE}
.db .db-nt{font-size:12px;color:#857B72;font-weight:500;display:flex;align-items:center;gap:6px;margin-bottom:10px}
.db .db-nt .ms{font-size:16px;color:#BC2D29}
.db .db-nx{font-size:14.5px;color:#1E1E1E;line-height:1.55}
.db .db-nr{padding:8px 0;border-top:1px solid #F5EACE}
.db .db-nr:first-child{border-top:none;padding-top:0}
.db .db-nr b{display:block;font-size:11px;color:#7A1217;font-weight:600;margin-bottom:3px}
.db .db-nr span{font-size:13.5px;line-height:1.45}
.db .db-nf{margin-top:auto;font-size:11px;color:#857B72}
.db .entra{animation:dbIn .34s cubic-bezier(.22,1,.36,1)}
.db .entra-s{animation:dbFade .22s ease-out}
@keyframes dbIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@keyframes dbFade{from{opacity:.35}to{opacity:1}}
@media (prefers-reduced-motion:reduce){.db *,.db.listo .db-ind{animation:none!important;transition:none!important}}
@media print{.db *{animation:none!important;transition:none!important}}
"""

JS_DASH = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
if (window.DashEA) { window.DashEA(raiz); return; }
var RED = '#BC2D29', GRIS = '#DCD6CC', FUT = '#F1EDE8', RAMPA = ['#7A1217', '#A3201E', '#BC2D29', '#DE5A55', '#EFA39F'];
var QUIETO = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function num(v, dec){ var s = Math.abs(v).toFixed(dec || 0).split('.'), e = s[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.'); return (v < 0 ? '−' : '') + e + (s[1] ? ',' + s[1] : ''); }
function fmt(v, u, dec){ return num(v, dec) + (u ? ' ' + u : ''); }
var PILL = {ok: 'Cumplido', curso: 'En curso', riesgo: 'Retrasado', pide: 'Petición', medido: 'Medido', estimado: 'Estimado', pendiente: 'Pendiente'};

function iniciar(root){
  var bin = atob(root.dataset.datos), by = new Uint8Array(bin.length);
  for (var q = 0; q < bin.length; q++) by[q] = bin.charCodeAt(q);
  var D = JSON.parse(new TextDecoder('utf-8').decode(by)), W = +root.dataset.w, H = +root.dataset.h, INT = root.dataset.interactivo === '1';
  var L = D.lay, M = D.meses, n = M.length, st = {tab: 0, mes: n - 1}, antes = null, vivo = {};
  if (INT) root.classList.add('int');
  var Wi = W - 2*L.pad;
  root.innerHTML = '<div class="db-top" style="left:' + L.pad + 'px;right:' + L.pad + 'px;top:' + L.pad + 'px;height:' + L.top + 'px">' +
    '<div class="db-seg db-tabs"><div class="db-ind"></div>' + D.pestanas.map(function(p, k){ return '<button class="db-s db-tab" data-t="' + k + '"><span class="ms">' + p.icono + '</span>' + esc(p.nombre) + '</button>'; }).join('') + '</div>' +
    '<span class="db-tag">' + esc(D.etiqueta) + '</span>' +
    '<div class="db-seg db-meses"><div class="db-ind"></div>' + M.map(function(m, k){ return '<button class="db-s db-mes" data-m="' + k + '">' + esc(m[0]) + '</button>'; }).join('') + '</div></div>' +
    '<div class="db-cuerpo" style="left:' + L.pad + 'px;width:' + Wi + 'px;top:' + L.ykpi + 'px"><div class="db-kpis" style="height:' + L.kh + 'px"></div><div class="db-graf" style="margin-top:' + L.gap + 'px;height:' + L.ga + 'px"></div></div>';
  var $ = function(s){ return root.querySelector(s); };

  function marcar(sel, k){
    var seg = $(sel), bs = seg.querySelectorAll('.db-s'), ind = seg.querySelector('.db-ind');
    bs.forEach(function(b, j){ b.classList.toggle('on', j === k); });
    ind.style.transform = 'translateX(' + bs[k].offsetLeft + 'px)'; ind.style.width = bs[k].offsetWidth + 'px';
  }
  function delta(k, i){
    if (i === 0) return null;
    var a = k.valores[i], b = k.valores[i - 1], d, txt;
    if (k.unidad === '%') { d = a - b; txt = (d >= 0 ? '+' : '−') + num(Math.abs(d), k.dec || 0) + ' pp'; }
    else if (k.unidad === 'meses' || k.unidad === '') { d = a - b; txt = (d >= 0 ? '+' : '−') + num(Math.abs(d), k.dec || 0); }
    else { if (!b) return null; d = (a - b)/b*100; txt = (d >= 0 ? '+' : '−') + num(Math.abs(d), 0) + ' %'; }
    if (Math.abs(d) < 1e-9) txt = 'igual';
    var bueno = 'bueno_mes' in k ? k.bueno_mes : k.bueno;
    return {txt: txt, tono: !bueno || Math.abs(d) < 1e-9 ? 'neu' : ((d > 0) === (bueno === 'sube') ? 'bien' : 'mal')};
  }
  function contraPlan(k, i){
    if (!k.plan || k.plan[i] == null) return null;
    var a = k.valores[i], b = k.plan[i], d, txt;
    if (k.unidad === '%') { d = a - b; txt = (d >= 0 ? '+' : '−') + num(Math.abs(d), k.dec || 0) + ' pp'; }
    else { if (!b) return null; d = (a - b)/b*100; txt = (d >= 0 ? '+' : '−') + num(Math.abs(d), 0) + ' %'; }
    if (Math.abs(d) < 1e-9) txt = 'en ' + (k.rotulo_plan || 'plan');
    return {txt: txt, tono: !k.bueno || Math.abs(d) < 1e-9 ? 'neu' : ((d > 0) === (k.bueno === 'sube') ? 'bien' : 'mal')};
  }
  function mini(vals, w, h, hasta){
    var mn = Math.min.apply(null, vals), mx = Math.max.apply(null, vals), r = mx - mn || 1, pts = [];
    for (var i = 0; i <= hasta; i++) pts.push([3 + i*(w - 8)/(n - 1), h - 4 - (vals[i] - mn)/r*(h - 10)]);
    var s = '<svg width="' + w + '" height="' + h + '" style="flex:none">';
    if (pts.length > 1) s += '<path d="M' + pts.map(function(p){ return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(' L') + ' L' + pts[pts.length-1][0].toFixed(1) + ' ' + h + ' L3 ' + h + ' Z" fill="#F8E5E2" opacity=".55"/>';
    s += '<polyline points="' + pts.map(function(p){ return p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' ') + '" fill="none" stroke="' + RED + '" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>';
    var u = pts[pts.length - 1]; return s + '<circle cx="' + u[0] + '" cy="' + u[1] + '" r="3" fill="' + RED + '"/></svg>';
  }
  function barras(g, w, h, i){
    var mx = Math.max.apply(null, g.valores.concat(g.plan || [])) || 1, bw = (w - 10)/n, s = '<svg width="' + w + '" height="' + h + '">';
    g.valores.forEach(function(v, j){
      var bh = v/mx*(h - 44), x = 5 + j*bw + bw*.2, y = h - 20 - bh, c = j === i ? RED : (j < i ? GRIS : FUT);
      var yt = g.plan && g.plan[j] != null ? Math.min(y, h - 20 - g.plan[j]/mx*(h - 44)) : y;
      s += '<rect x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + (bw*.6).toFixed(1) + '" height="' + bh.toFixed(1) + '" rx="5" fill="' + c + '"/>';
      if (g.plan && g.plan[j] != null) { var yp = h - 20 - g.plan[j]/mx*(h - 44); s += '<line x1="' + (x - 3).toFixed(1) + '" y1="' + yp.toFixed(1) + '" x2="' + (x + bw*.6 + 3).toFixed(1) + '" y2="' + yp.toFixed(1) + '" stroke="#1E1E1E" stroke-width="1.6" stroke-dasharray="3 2"/>'; }
      if (j <= i) s += '<text x="' + (x + bw*.3).toFixed(1) + '" y="' + (yt - 6).toFixed(1) + '" text-anchor="middle" font-size="12" font-weight="' + (j === i ? 700 : 600) + '" fill="' + (j === i ? RED : '#1E1E1E') + '" font-family="Rubik">' + num(v, g.dec || 0) + '</text>';
      s += '<text x="' + (x + bw*.3).toFixed(1) + '" y="' + (h - 5) + '" text-anchor="middle" font-size="11" fill="' + (j === i ? '#1E1E1E' : '#857B72') + '" font-weight="' + (j === i ? 600 : 400) + '" font-family="Rubik">' + esc(M[j][0]) + '</text>';
    });
    return s + '<line x1="5" y1="' + (h - 20) + '" x2="' + (w - 5) + '" y2="' + (h - 20) + '" stroke="#E6E1DA"/></svg>';
  }
  function curva(g, w, h, i){
    var vals = g.valores, mx = Math.max.apply(null, vals)*1.08, x = function(j){ return 14 + j*(w - 28)/(n - 1); }, y = function(v){ return h - 22 - v/mx*(h - 44); };
    var s = '<svg width="' + w + '" height="' + h + '"><line x1="8" y1="' + (h - 22) + '" x2="' + (w - 8) + '" y2="' + (h - 22) + '" stroke="#E6E1DA"/>';
    s += '<polyline points="' + vals.map(function(v, j){ return x(j).toFixed(1) + ',' + y(v).toFixed(1); }).join(' ') + '" fill="none" stroke="' + FUT + '" stroke-width="2" stroke-dasharray="3 4"/>';
    s += '<polyline points="' + vals.slice(0, i + 1).map(function(v, j){ return x(j).toFixed(1) + ',' + y(v).toFixed(1); }).join(' ') + '" fill="none" stroke="' + RED + '" stroke-width="2.2" stroke-linejoin="round"/>';
    vals.forEach(function(v, j){ if (j > i) return; s += '<circle cx="' + x(j).toFixed(1) + '" cy="' + y(v).toFixed(1) + '" r="' + (j === i ? 4.5 : 2.6) + '" fill="' + (j === i ? RED : '#FFFFFF') + '" stroke="' + RED + '" stroke-width="1.5"/>'; });
    s += '<text x="' + x(i).toFixed(1) + '" y="' + (y(vals[i]) - 10).toFixed(1) + '" text-anchor="' + (i === n - 1 ? 'end' : i === 0 ? 'start' : 'middle') + '" font-size="12" font-weight="700" fill="' + RED + '" font-family="Rubik">' + esc(fmt(vals[i], g.unidad, g.dec)) + '</text>';
    M.forEach(function(m, j){ s += '<text x="' + x(j).toFixed(1) + '" y="' + (h - 6) + '" text-anchor="middle" font-size="11" fill="' + (j === i ? '#1E1E1E' : '#857B72') + '" font-family="Rubik">' + esc(m[0]) + '</text>'; });
    return s + '</svg>';
  }
  function embudo(g, w, h, i){
    var E = g.etapas, mx = E[0][1][i] || 1, fila = Math.min(46, (h - 4)/E.length), s = '<svg width="' + w + '" height="' + (fila*E.length) + '">';
    E.forEach(function(e, j){
      var v = e[1][i], bw = Math.max(26, v/mx*(w - 160)), x = 96 + (w - 160 - bw)/2, y = j*fila + 4;
      s += '<text x="0" y="' + (y + (fila - 9)/2) + '" dominant-baseline="central" font-size="12" font-weight="600" fill="#1E1E1E" font-family="Rubik">' + esc(e[0]) + '</text>';
      s += '<rect x="' + x.toFixed(1) + '" y="' + y + '" width="' + bw.toFixed(1) + '" height="' + (fila - 9).toFixed(1) + '" rx="5" fill="' + RAMPA[Math.min(j, RAMPA.length - 1)] + '"/>';
      s += '<text x="' + (x + bw/2).toFixed(1) + '" y="' + (y + (fila - 9)/2) + '" dominant-baseline="central" text-anchor="middle" font-size="12" font-weight="700" fill="' + (j < 3 ? '#FFFFFF' : '#7A1217') + '" font-family="Rubik">' + num(v) + '</text>';
      if (j) s += '<text x="' + (w - 2) + '" y="' + (y + (fila - 9)/2) + '" dominant-baseline="central" text-anchor="end" font-size="11" fill="#857B72" font-family="Rubik">' + num(E[j-1][1][i] ? v/E[j-1][1][i]*100 : 0) + ' %</text>';
    });
    return s + '</svg>';
  }
  function lista(g, i){
    var it = g.items.filter(function(x){ return x.desde <= i; }).slice().reverse().slice(0, 7), s = '';
    if (!it.length) return '<div class="db-li" style="color:#ABA197">Nada todavía</div>';
    it.forEach(function(x){ var e = x.estados ? x.estados[i] : x.estado; s += '<div class="db-li"><span class="mm">' + esc(M[x.desde][0]) + '</span><span class="tx">' + esc(x.texto) + '</span>' + (e ? '<span class="db-pi ' + e + '">' + esc(g.rotulos && g.rotulos[e] || PILL[e]) + '</span>' : '') + '</div>'; });
    return s;
  }
  function indicadores(g, i, h){
    var fs = g.filas.filter(function(x){ return (x.desde || 0) <= i; }), cab = g.cabeceras, fh = Math.floor((h - (cab ? 22 : 0))/Math.max(fs.length, 1));
    var s = '<table class="db-it">';
    if (cab) s += '<tr><th>' + esc(cab[0]) + '</th><th class="vl">' + esc(cab[1] || '') + '</th>' + (cab[2] ? '<th>' + esc(cab[2]) + '</th>' : '') + (cab[3] ? '<th class="es">' + esc(cab[3]) + '</th>' : '') + '</tr>';
    fs.forEach(function(x){
      var v = Array.isArray(x.valor) ? x.valor[i] : x.valor, e = x.estados ? x.estados[i] : x.estado;
      s += '<tr style="height:' + fh + 'px"><td class="tx">' + (x.grupo ? '<span class="db-gr ' + esc(x.grupo) + '">' + esc(x.grupo) + '</span>' : '') + esc(x.texto) + '</td>' +
        '<td class="vl">' + esc(v == null ? '—' : v) + '</td>' + (cab && cab[2] || x.ref ? '<td class="rf">' + esc(x.ref || '') + '</td>' : '') +
        '<td class="es">' + (e ? '<span class="db-pi ' + e + '">' + esc(g.rotulos && g.rotulos[e] || PILL[e]) + '</span>' : '') + '</td></tr>';
    });
    return s + '</table>';
  }
  function nota(T, i){
    var t = null, desde = null;
    for (var k = i; k >= 0 && t === null; k--) if (T.nota.textos[String(k)] != null) { t = T.nota.textos[String(k)]; desde = k; }
    return '<div class="db-nt"><span class="ms">forum</span>' + esc(T.nota.titulo || 'Nota del equipo') + ' · ' + esc(M[i][1]) + '</div>' +
      (Array.isArray(t) ? '<div>' + t.map(function(r){ return '<div class="db-nr"><b>' + esc(r[0]) + '</b><span>' + esc(r[1]) + '</span></div>'; }).join('') + '</div>'
                        : '<div class="db-nx">' + esc(t || 'Sin nota este mes.') + '</div>') + (desde !== null && desde !== i ? '<div class="db-nf">Nota de ' + esc(M[desde][1]) + '</div>' : '');
  }
  function contar(el, clave, a, dec){
    var de = clave in vivo ? vivo[clave] : a;   // parte del valor que se ve en pantalla, también si se interrumpe a medias
    if (QUIETO || Math.abs(de - a) < 1e-9) { vivo[clave] = a; el.textContent = num(a, dec); return; }
    var t0 = null;
    function paso(t){ if (t0 === null) t0 = t; var p = Math.min(1, (t - t0)/460), e = 1 - Math.pow(1 - p, 3), v = de + (a - de)*e;
      vivo[clave] = p < 1 ? v : a; el.textContent = num(p < 1 ? v : a, dec); if (p < 1 && el.isConnected) el._raf = requestAnimationFrame(paso); }
    el.textContent = num(de, dec); el._raf = requestAnimationFrame(paso);
    el._fin = setTimeout(function(){ cancelAnimationFrame(el._raf); vivo[clave] = a; el.textContent = num(a, dec); }, 520);   // por si el navegador frena la animación
  }
  function animar(el, cls){ el.classList.remove('entra', 'entra-s'); void el.offsetWidth; el.classList.add(cls); }

  function render(){
    var T = D.pestanas[st.tab], i = st.mes, mismo = antes && antes.tab === st.tab;
    marcar('.db-tabs', st.tab); marcar('.db-meses', i);
    var nk = T.kpis.length, kw = (Wi - 12*(nk - 1))/nk;
    root.querySelectorAll('.db-kv b').forEach(function(b){ cancelAnimationFrame(b._raf); clearTimeout(b._fin); });
    if (!mismo) vivo = {};
    $('.db-kpis').innerHTML = T.kpis.map(function(k, j){
      var d = delta(k, i), c = contraPlan(k, i), sw = Math.floor((kw - 32)*.38);
      return '<div class="db-p db-k" style="width:' + kw + 'px"' + (k.exp ? ' title="' + esc(k.exp) + '"' : '') + '><div class="db-kt">' + esc(k.titulo) + '</div>' +
        '<div class="db-kr"><div class="db-kv"><b data-k="' + j + '">' + esc(num(k.valores[i], k.dec)) + '</b>' + (k.unidad ? '<small>' + esc(k.unidad) + '</small>' : '') + '</div>' + mini(k.valores, sw, 30, i) + '</div>' +
        '<div class="db-kd">' + (d ? '<span class="v"><span class="db-ch ' + d.tono + '">' + esc(d.txt) + '</span>vs ' + esc(/\d/.test(M[i - 1][0]) ? M[i - 1][0] : M[i - 1][0].toLowerCase()) + '</span>' : '<span>' + (/\d/.test(M[0][0]) ? 'Primer periodo' : 'Primer mes') + '</span>') +
        (c ? '<span class="v"><span class="db-ch ' + c.tono + '">' + esc(c.txt) + '</span>vs ' + esc(k.rotulo_plan || 'plan') + '</span>' : '') + '</div></div>'; }).join('');
    T.kpis.forEach(function(k, j){ var b = root.querySelector('.db-kv b[data-k="' + j + '"]'); if (mismo) contar(b, j, k.valores[i], k.dec); else vivo[j] = k.valores[i]; });
    var gh = L.ga - 28 - 26;
    var h = T.graficas.map(function(g){
      var cw = g.w - 32, c = g.tipo === 'barras' ? barras(g, cw, gh, i) : g.tipo === 'linea' ? curva(g, cw, gh, i) : g.tipo === 'embudo' ? embudo(g, cw, gh, i)
            : g.tipo === 'indicadores' ? indicadores(g, i, gh) : g.tipo === 'pieza' ? '<div style="display:flex;justify-content:center;align-items:center;height:' + gh + 'px">' + g.html[g.idx[i]] + '</div>' : lista(g, i);
      return '<div class="db-p db-g" style="width:' + g.w + 'px"' + (g.exp ? ' title="' + esc(g.exp) + '"' : '') + '><div class="db-gt"><span>' + esc(g.titulo) + '</span>' + (g.sub || g.plan ? '<i>' + esc(g.sub || '') + (g.plan ? (g.sub ? ' · ' : '') + '<svg width="16" height="8" style="margin:0 4px 0 2px"><line x1="0" y1="4" x2="16" y2="4" stroke="#1E1E1E" stroke-width="1.6" stroke-dasharray="3 2"/></svg>' + esc(g.rotulo_plan || 'plan') : '') + '</i>' : '') + '</div>' + c + '</div>'; }).join('');
    if (T.nota) h += '<div class="db-p db-g db-nota" style="width:' + T.wn + 'px">' + nota(T, i) + '</div>';
    $('.db-graf').innerHTML = h;
    if (antes) animar(mismo ? $('.db-graf') : $('.db-cuerpo'), mismo ? 'entra-s' : 'entra');
    antes = {tab: st.tab, mes: i};
  }
  render();
  // El indicador se recoloca sin animación si cambia el tamaño de los botones (la fuente que llega tarde, la slide que se muestra)
  if (window.ResizeObserver) {
    var ro = new ResizeObserver(function(){ var l = root.classList.contains('listo'); root.classList.remove('listo'); marcar('.db-tabs', st.tab); marcar('.db-meses', st.mes); void root.offsetWidth; if (l) root.classList.add('listo'); });
    root.querySelectorAll('.db-s').forEach(function(b){ ro.observe(b); });
  }
  requestAnimationFrame(function(){ requestAnimationFrame(function(){ root.classList.add('listo'); }); });
  if (!INT) return;
  root.querySelectorAll('.db-tab').forEach(function(b){ b.onclick = function(){ if (st.tab !== +b.dataset.t) { st.tab = +b.dataset.t; render(); } }; });
  root.querySelectorAll('.db-mes').forEach(function(b){ b.onclick = function(){ if (st.mes !== +b.dataset.m) { st.mes = +b.dataset.m; render(); } }; });
}
window.DashEA = iniciar;
iniciar(raiz);
})();
"""


# ====================================================================================================================
# pipeline_interactivo: el pipeline comercial de un CRM, con el criterio de salida de cada etapa
# ====================================================================================================================

PL_PAD, PL_TOP, PL_PANEL, PL_GAP, PL_CAB, PL_CARD = 14, 32, 118, 10, 44, 44


def pipeline_interactivo(etapas, oportunidades, etiqueta="Datos sintéticos", unidad="K€", seleccion=None,
                         interactivo=False, W=1152, H=470):
    """Pipeline comercial como lo vería el equipo en su CRM, con un acabado de app: una columna por etapa con sus
    oportunidades y, debajo, el detalle de la que se pulsa: qué tiene que cumplir para pasar de etapa (casillas que se
    marcan en directo), qué hace la IA en esa etapa y el botón para avanzarla, que solo se activa con todo cumplido. Las
    oportunidades que llevan en su etapa más días de los previstos salen marcadas como atascadas, y arriba se recalculan
    las abiertas, el valor ponderado, las atascadas y las ganadas.

    etapas: [dict(nombre, criterios=[texto, ...] (1 a 3), ia=texto, prob=0 a 100, limite=días)], de 4 a 7; la última
        es el cierre, donde caen las ganadas y las perdidas (sus criterios se muestran, no se marcan).
    oportunidades: [dict(cuenta, segmento, valor, etapa=índice, dias, decide=None, siguiente="", cumple=[bool, ...],
        resultado=None | 'ganada' | 'perdida')]; en el cierre, resultado obligatorio. decide=None sale como dato que falta.
    seleccion: índice de la oportunidad abierta al cargar y en el PDF (por defecto, la primera atascada).
    interactivo: True deja pulsar, marcar criterios, avanzar o perder oportunidades y reiniciar el ejemplo. False, o
        al imprimir: el estado de los datos con la oportunidad seleccionada.
    Cuándo usarla: explicar un proceso comercial por etapas con criterios de salida en una sesión en directo.
    Cuándo no: sin sesión en directo (chevrones o fases_gates) o para enseñar conversión entre etapas (embudo)."""
    ne = len(etapas)
    if not 4 <= ne <= 7:
        raise ValueError("pipeline_interactivo: de 4 a 7 etapas")
    for e in etapas:
        if not 1 <= len(e["criterios"]) <= 3:
            raise ValueError(f"Etapa «{e['nombre']}»: de 1 a 3 criterios de salida")
    alto_tablero = H - 2 * PL_PAD - PL_TOP - 2 * PL_GAP - PL_PANEL
    cabe = int((alto_tablero - PL_CAB + 5) // (PL_CARD + 5))
    if cabe < 3:
        raise ValueError("pipeline_interactivo: H demasiado bajo")
    cuenta = [0] * ne
    for o in oportunidades:
        k = o["etapa"]
        if not 0 <= k < ne:
            raise ValueError(f"Oportunidad «{o['cuenta']}»: etapa fuera de rango")
        if k == ne - 1 and o.get("resultado") not in ("ganada", "perdida"):
            raise ValueError(f"Oportunidad «{o['cuenta']}»: en el cierre hace falta resultado")
        if k < ne - 1 and o.get("cumple") and len(o["cumple"]) != len(etapas[k]["criterios"]):
            raise ValueError(f"Oportunidad «{o['cuenta']}»: una casilla por criterio de su etapa")
        cuenta[k] += 1
    if max(cuenta) > cabe:
        raise ValueError(f"pipeline_interactivo: caben {cabe} oportunidades por columna con este alto")
    if seleccion is None:
        seleccion = next((i for i, o in enumerate(oportunidades)
                          if o["etapa"] < ne - 1 and o["dias"] > etapas[o["etapa"]]["limite"]), 0)
    datos = dict(etapas=etapas, ops=oportunidades, etiqueta=etiqueta, unidad=unidad, sel=seleccion, cabe=cabe,
                 lay=dict(pad=PL_PAD, top=PL_TOP, gap=PL_GAP, panel=PL_PANEL, cab=PL_CAB, card=PL_CARD, tablero=alto_tablero))
    return (f'<style>{CSS_PIPE}</style><div class="pl" data-interactivo="{1 if interactivo else 0}" data-w="{W}" data-h="{H}" '
            f'data-datos="{_b64(json.dumps(datos, ensure_ascii=False))}" style="width:{W}px;height:{H}px"></div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_PIPE)}"></script>')


CSS_PIPE = """
.pl{position:relative;flex:none;box-sizing:border-box;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E;background:#F5F3F0;border-radius:20px;font-variant-numeric:tabular-nums}
.pl .pl-top{position:absolute;display:flex;align-items:center;gap:22px}
.pl .pl-st{display:flex;align-items:baseline;gap:6px;font-size:12.5px;color:#857B72;white-space:nowrap}
.pl .pl-st b{font-size:22px;font-weight:700;letter-spacing:-.02em;color:#1E1E1E}
.pl .pl-st.rojo b{color:#BC2D29}
.pl .pl-sep{width:1px;height:22px;background:#E1DBD3}
.pl .pl-der{margin-left:auto;display:flex;align-items:center;gap:14px}
.pl .pl-tag{font-size:11px;color:#857B72;white-space:nowrap;display:inline-flex;align-items:center;gap:5px}
.pl .pl-tag:before{content:"";width:6px;height:6px;border-radius:50%;background:#C9C1B7}
.pl .pl-reset{border:none;background:#E8E4DF;border-radius:8px;height:26px;padding:0 10px;font:500 11.5px Rubik,sans-serif;color:#574E48;cursor:pointer;transition:transform .12s}
.pl .pl-reset:active{transform:scale(.95)}
.pl .pl-tab{position:absolute;display:flex;gap:10px}
.pl .pl-col{flex:1;min-width:0;display:flex;flex-direction:column;gap:5px;border-radius:14px;padding:0 0 6px}
.pl .pl-ch{height:38px;display:flex;flex-direction:column;justify-content:center;padding:0 4px;border-bottom:2px solid #E1DBD3;margin-bottom:4px}
.pl .pl-col.cierre .pl-ch{border-bottom-color:#1E1E1E}
.pl .pl-cht{display:flex;align-items:center;justify-content:space-between;gap:6px;font-size:12.5px;font-weight:600;white-space:nowrap}
.pl .pl-chn{min-width:18px;height:18px;padding:0 5px;border-radius:9px;background:#E8E4DF;color:#574E48;font-size:10.5px;font-weight:600;display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box}
.pl .pl-chs{font-size:11px;color:#857B72;margin-top:2px;white-space:nowrap}
.pl .pl-c{position:relative;box-sizing:border-box;height:44px;flex:none;background:#FFFFFF;border-radius:11px;padding:6px 10px;box-shadow:0 1px 2px rgba(30,30,30,.05),0 0 0 1px rgba(30,30,30,.03);display:flex;flex-direction:column;justify-content:space-between;transition:box-shadow .2s,transform .12s}
.pl.int .pl-c{cursor:pointer}
.pl.int .pl-c:active{transform:scale(.97)}
.pl .pl-c.sel{box-shadow:0 0 0 2px #BC2D29,0 6px 16px rgba(188,45,41,.14)}
.pl .pl-c.atasc:before{content:"";position:absolute;left:0;top:9px;bottom:9px;width:3px;border-radius:0 3px 3px 0;background:#C98A0B}
.pl .pl-cn{font-size:12.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.15}
.pl .pl-cm{display:flex;align-items:center;justify-content:space-between;gap:6px;font-size:11px;color:#857B72;white-space:nowrap}
.pl .pl-cm b{color:#1E1E1E;font-weight:600}
.pl .pl-pi{flex:none;padding:1px 6px;border-radius:5px;font-size:10.5px;font-weight:600;white-space:nowrap}
.pl .pl-pi.atasc{background:#FFF1D6;color:#8A5A00}
.pl .pl-pi.falta{background:#F8E5E2;color:#7A1217}
.pl .pl-pi.ganada{background:#E6F2EA;color:#2F7D4A}
.pl .pl-pi.perdida{background:#F1EEEA;color:#857B72}
.pl .pl-mas{font-size:11px;color:#857B72;text-align:center;padding:4px}
.pl .pl-panel{position:absolute;box-sizing:border-box;background:#FFFFFF;border-radius:16px;box-shadow:0 1px 2px rgba(30,30,30,.05),0 0 0 1px rgba(30,30,30,.03);display:flex;gap:22px;padding:14px 18px}
.pl .pl-pv{flex:1;display:flex;align-items:center;justify-content:center;color:#857B72;font-size:14px}
.pl .pl-p1{width:250px;flex:none;display:flex;flex-direction:column;min-width:0}
.pl .pl-ey{font-size:11px;color:#857B72;font-weight:500;letter-spacing:.02em;margin-bottom:3px;white-space:nowrap}
.pl .pl-pn{font-size:18px;font-weight:700;letter-spacing:-.015em;line-height:1.15;margin-bottom:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pl .pl-pd{font-size:12px;color:#574E48;line-height:1.5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pl .pl-pd b{font-weight:600;color:#1E1E1E}
.pl .pl-pd .no{color:#A3201E;font-weight:600}
.pl .pl-p2{flex:1;min-width:0;display:flex;flex-direction:column}
.pl .pl-ct{font-size:12px;font-weight:600;margin-bottom:6px;white-space:nowrap}
.pl .pl-cr{display:flex;align-items:center;gap:9px;padding:4px 0;font-size:13px;line-height:1.25;border:none;background:none;text-align:left;font-family:inherit;color:#1E1E1E}
.pl.int .pl-cr.mk{cursor:pointer}
.pl .pl-ck{flex:none;width:18px;height:18px;border-radius:50%;box-sizing:border-box;border:1.6px solid #C9C1B7;display:flex;align-items:center;justify-content:center;transition:background .2s,border-color .2s}
.pl .pl-cr.ok .pl-ck{background:#2F7D4A;border-color:#2F7D4A}
.pl .pl-cr.ok .pl-ck:after{content:"";width:5px;height:9px;border:solid #FFFFFF;border-width:0 2px 2px 0;transform:translateY(-1px) rotate(45deg)}
.pl .pl-cr.ok .pl-tx{color:#574E48}
.pl .pl-p3{width:250px;flex:none;background:#FFF9EE;border-radius:12px;padding:10px 12px;box-sizing:border-box;box-shadow:0 0 0 1px #F5EACE}
.pl .pl-p3 .pl-ct{display:flex;align-items:center;gap:6px}
.pl .pl-p3 .ms{font-size:16px;color:#BC2D29}
.pl .pl-p3 .pl-ia{font-size:12.5px;line-height:1.45;color:#1E1E1E;font-weight:400;white-space:normal}
.pl .pl-p4{width:150px;flex:none;display:flex;flex-direction:column;justify-content:center;gap:8px}
.pl .pl-av{height:38px;border:none;border-radius:10px;background:#BC2D29;color:#FFFFFF;font:600 13px Rubik,sans-serif;display:flex;align-items:center;justify-content:center;gap:6px;transition:background .2s,transform .12s,opacity .2s}
.pl .pl-av .ms{font-size:17px}
.pl.int .pl-av{cursor:pointer}
.pl.int .pl-av:active{transform:scale(.96)}
.pl .pl-av[disabled]{background:#E8E4DF;color:#ABA197;cursor:default;transform:none;pointer-events:none}
.pl .pl-fa{font-size:11px;color:#857B72;text-align:center;line-height:1.3}
.pl .pl-pe{border:none;background:none;font:500 11.5px Rubik,sans-serif;color:#857B72;text-decoration:underline;text-underline-offset:2px;padding:0}
.pl.int .pl-pe{cursor:pointer}
.pl .pl-tiembla{animation:plNo .32s}
.pl .entra{animation:plIn .3s cubic-bezier(.22,1,.36,1)}
@keyframes plIn{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:none}}
@keyframes plNo{0%,100%{transform:none}25%{transform:translateX(-4px)}75%{transform:translateX(4px)}}
@media (prefers-reduced-motion:reduce){.pl *{animation:none!important;transition:none!important}}
@media print{.pl *{animation:none!important;transition:none!important}.pl .pl-reset,.pl .pl-pe{display:none}}
"""

JS_PIPE = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
if (window.PipeEA) { window.PipeEA(raiz); return; }
var QUIETO = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function num(v, dec){ var s = Math.abs(v).toFixed(dec || 0).split('.'), e = s[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.'); return (v < 0 ? '−' : '') + e + (s[1] ? ',' + s[1] : ''); }

function iniciar(root){
  var bin = atob(root.dataset.datos), by = new Uint8Array(bin.length);
  for (var q = 0; q < bin.length; q++) by[q] = bin.charCodeAt(q);
  var D = JSON.parse(new TextDecoder('utf-8').decode(by)), W = +root.dataset.w, H = +root.dataset.h, INT = root.dataset.interactivo === '1';
  var L = D.lay, E = D.etapas, NE = E.length, U = D.unidad, ops, sel, vivo = {};
  if (INT) root.classList.add('int');
  var reloj = 0;
  function copia(){ reloj = 0; ops = D.ops.map(function(o, k){ var c = JSON.parse(JSON.stringify(o)); c.id = k; c.t = -k; if (c.etapa < NE - 1 && !c.cumple) c.cumple = E[c.etapa].criterios.map(function(){ return false; }); return c; }); sel = D.sel; }
  copia();
  var Wi = W - 2*L.pad, yTab = L.pad + L.top + L.gap, yPan = yTab + L.tablero + L.gap;
  root.innerHTML = '<div class="pl-top" style="left:' + (L.pad + 4) + 'px;right:' + L.pad + 'px;top:' + L.pad + 'px;height:' + L.top + 'px"></div>' +
    '<div class="pl-tab" style="left:' + L.pad + 'px;width:' + Wi + 'px;top:' + yTab + 'px;height:' + L.tablero + 'px"></div>' +
    '<div class="pl-panel" style="left:' + L.pad + 'px;width:' + Wi + 'px;top:' + yPan + 'px;height:' + L.panel + 'px"></div>';
  var $ = function(s){ return root.querySelector(s); };
  function atascada(o){ return o.etapa < NE - 1 && o.dias > E[o.etapa].limite; }
  function resumen(){
    var ab = 0, pond = 0, at = 0, ga = 0, gv = 0;
    ops.forEach(function(o){ if (o.etapa < NE - 1) { ab++; pond += o.valor*E[o.etapa].prob/100; if (atascada(o)) at++; } else if (o.resultado === 'ganada') { ga++; gv += o.valor; } });
    return {ab: ab, pond: Math.round(pond), at: at, ga: ga, gv: gv};
  }
  function contar(el, clave, a){
    var de = clave in vivo ? vivo[clave] : a;
    cancelAnimationFrame(el._raf); clearTimeout(el._fin);
    if (QUIETO || de === a) { vivo[clave] = a; el.textContent = num(a); return; }
    var t0 = null;
    function paso(t){ if (t0 === null) t0 = t; var p = Math.min(1, (t - t0)/420), e = 1 - Math.pow(1 - p, 3), v = de + (a - de)*e;
      vivo[clave] = p < 1 ? v : a; el.textContent = num(p < 1 ? v : a); if (p < 1) el._raf = requestAnimationFrame(paso); }
    el._raf = requestAnimationFrame(paso);
    el._fin = setTimeout(function(){ cancelAnimationFrame(el._raf); vivo[clave] = a; el.textContent = num(a); }, 480);
  }
  function arriba(){
    var r = resumen(), t = $('.pl-top');
    if (!t.firstChild) {
      t.innerHTML = '<div class="pl-st"><b data-k="ab"></b>abiertas</div><span class="pl-sep"></span>' +
        '<div class="pl-st"><b data-k="pond"></b>' + esc(U) + ' ponderado</div><span class="pl-sep"></span>' +
        '<div class="pl-st"><b data-k="at"></b>atascadas</div><span class="pl-sep"></span>' +
        '<div class="pl-st"><b data-k="ga"></b>ganadas</div>' +
        '<div class="pl-der"><span class="pl-tag">' + esc(D.etiqueta) + '</span>' + (INT ? '<button class="pl-reset">Reiniciar ejemplo</button>' : '') + '</div>';
      ['ab', 'pond', 'at', 'ga'].forEach(function(k){ vivo[k] = r[k]; t.querySelector('[data-k="' + k + '"]').textContent = num(r[k]); });
      var rb = t.querySelector('.pl-reset'); if (rb) rb.onclick = function(){ copia(); vivo = {}; t.innerHTML = ''; arriba(); tablero(); panel(); };
      return;
    }
    ['ab', 'pond', 'at', 'ga'].forEach(function(k){ contar(t.querySelector('[data-k="' + k + '"]'), k, r[k]); });
  }
  function tarjeta(o){
    var pie;
    if (o.etapa === NE - 1) pie = '<span>' + esc(o.segmento) + '</span><span class="pl-pi ' + o.resultado + '">' + (o.resultado === 'ganada' ? 'Ganada' : 'Perdida') + '</span>';
    else if (atascada(o)) pie = '<span><b>' + num(o.valor) + ' ' + esc(U) + '</b></span><span class="pl-pi atasc">' + num(o.dias) + ' días · atascada</span>';
    else if (!o.decide && o.etapa >= 2) pie = '<span><b>' + num(o.valor) + ' ' + esc(U) + '</b></span><span class="pl-pi falta">Falta quién decide</span>';
    else pie = '<span><b>' + num(o.valor) + ' ' + esc(U) + '</b> · ' + esc(o.segmento) + '</span><span>' + num(o.dias) + ' d</span>';
    return '<div class="pl-c' + (o.id === sel ? ' sel' : '') + (atascada(o) ? ' atasc' : '') + '" data-id="' + o.id + '"><div class="pl-cn">' + esc(o.cuenta) + '</div><div class="pl-cm">' + pie + '</div></div>';
  }
  function tablero(){
    $('.pl-tab').innerHTML = E.map(function(e, k){
      var cs = ops.filter(function(o){ return o.etapa === k; }).sort(function(a, b){ return b.t - a.t; }), suma = cs.reduce(function(a, o){ return a + (k < NE - 1 || o.resultado === 'ganada' ? o.valor : 0); }, 0);
      var vis = cs.length > D.cabe ? cs.slice(0, D.cabe - 1) : cs;
      return '<div class="pl-col' + (k === NE - 1 ? ' cierre' : '') + '"><div class="pl-ch"><div class="pl-cht"><span>' + esc(e.nombre) + '</span><span class="pl-chn">' + cs.length + '</span></div>' +
        '<div class="pl-chs">' + num(suma) + ' ' + esc(U) + (k < NE - 1 ? ' · ' + e.prob + ' %' : ' ganados') + '</div></div>' +
        vis.map(tarjeta).join('') + (cs.length > vis.length ? '<div class="pl-mas">+' + (cs.length - vis.length) + ' más</div>' : '') + '</div>';
    }).join('');
    if (INT) root.querySelectorAll('.pl-c').forEach(function(c){ c.onclick = function(){ var id = +c.dataset.id; if (id !== sel) { sel = id; marcarSel(); panel(true); } }; });
  }
  function marcarSel(){ root.querySelectorAll('.pl-c').forEach(function(c){ c.classList.toggle('sel', +c.dataset.id === sel); }); }
  function panel(anim){
    var P = $('.pl-panel'), o = ops.filter(function(x){ return x.id === sel; })[0];
    if (!o) { P.innerHTML = '<div class="pl-pv">Pulsa una oportunidad: verás qué necesita para pasar de etapa y qué hace la IA.</div>'; return; }
    var e = E[o.etapa], fin = o.etapa === NE - 1, sig = fin ? null : E[o.etapa + 1];
    var h = '<div class="pl-p1"><div class="pl-ey">' + esc(e.nombre.toUpperCase()) + (fin ? '' : ' · ' + num(o.dias) + ' días' + (atascada(o) ? ' (previsto: ' + e.limite + ')' : '')) + '</div>' +
      '<div class="pl-pn">' + esc(o.cuenta) + '</div>' +
      '<div class="pl-pd">' + esc(o.segmento) + ' · <b>' + num(o.valor) + ' ' + esc(U) + '</b>' + (fin ? '' : ' · ponderado ' + num(Math.round(o.valor*e.prob/100)) + ' ' + esc(U)) + '</div>' +
      '<div class="pl-pd">Decide: ' + (o.decide ? '<b>' + esc(o.decide) + '</b>' : '<span class="no">sin identificar</span>') + '</div>' +
      (o.siguiente ? '<div class="pl-pd">Siguiente paso: <b>' + esc(o.siguiente) + '</b></div>' : '') + '</div>';
    h += '<div class="pl-p2"><div class="pl-ct">' + (fin ? 'Criterio de cierre' : 'Para pasar a ' + esc(sig.nombre.toLowerCase())) + '</div>' +
      e.criterios.map(function(c, j){ var ok = fin ? (o.resultado === 'ganada' ? j === 0 : j === e.criterios.length - 1) : o.cumple[j];
        return '<button class="pl-cr' + (ok ? ' ok' : '') + (fin ? '' : ' mk') + '" data-j="' + j + '"><span class="pl-ck"></span><span class="pl-tx">' + esc(c) + '</span></button>'; }).join('') + '</div>';
    h += '<div class="pl-p3"><div class="pl-ct"><span class="ms">auto_awesome</span>La IA en esta etapa</div><div class="pl-ia">' + esc(e.ia) + '</div></div>';
    if (!fin) {
      var faltan = o.cumple.filter(function(x){ return !x; }).length, ult = o.etapa === NE - 2;
      h += '<div class="pl-p4"><button class="pl-av"' + (faltan ? ' disabled' : '') + '>' + (ult ? 'Cerrar como ganada' : 'Avanzar') + '<span class="ms">arrow_forward</span></button>' +
        '<div class="pl-fa">' + (faltan ? 'Falta' + (faltan > 1 ? 'n ' : ' ') + faltan + ' criterio' + (faltan > 1 ? 's' : '') : 'Listo para avanzar') + '</div>' +
        (INT ? '<div class="pl-fa"><button class="pl-pe">Marcar como perdida</button></div>' : '') + '</div>';
    } else h += '<div class="pl-p4"><div class="pl-fa">' + (o.resultado === 'ganada' ? 'Suma al dashboard: clientes, ingresos y conversión de pilotos' : 'El motivo de pérdida alimenta el siguiente cliente ideal') + '</div></div>';
    P.innerHTML = h;
    if (anim && !QUIETO) { P.classList.remove('entra'); void P.offsetWidth; P.classList.add('entra'); }
    if (!INT || fin) return;
    P.querySelectorAll('.pl-cr.mk').forEach(function(b){ b.onclick = function(){ var j = +b.dataset.j; o.cumple[j] = !o.cumple[j]; panel(false); }; });
    var av = P.querySelector('.pl-av');
    P.querySelector('.pl-p4').onclick = function(ev){ if (av.disabled && ev.target.closest('.pl-av, .pl-p4') && !ev.target.closest('.pl-pe')) { var cr = P.querySelector('.pl-p2'); cr.classList.remove('pl-tiembla'); void cr.offsetWidth; cr.classList.add('pl-tiembla'); } };
    av.onclick = function(){ if (!av.disabled) mover(o, o.etapa === NE - 2 ? 'ganada' : null); };
    P.querySelector('.pl-pe').onclick = function(ev){ ev.stopPropagation(); mover(o, 'perdida'); };
  }
  function mover(o, res){
    var el = root.querySelector('.pl-c[data-id="' + o.id + '"]'), r0 = el ? el.getBoundingClientRect() : null;
    o.t = ++reloj;
    if (res) { o.etapa = NE - 1; o.resultado = res; delete o.cumple; }
    else { o.etapa += 1; o.dias = 0; o.cumple = E[o.etapa].criterios.map(function(){ return false; }); o.siguiente = ''; }
    tablero(); arriba(); panel(true);
    var nu = root.querySelector('.pl-c[data-id="' + o.id + '"]');
    if (!r0 || !nu || QUIETO) return;
    // FLIP: la tarjeta sale de donde estaba y viaja a su columna nueva
    var esc_ = root.getBoundingClientRect().width / root.offsetWidth || 1, r1 = nu.getBoundingClientRect();
    nu.style.transition = 'none'; nu.style.transform = 'translate(' + ((r0.left - r1.left)/esc_) + 'px,' + ((r0.top - r1.top)/esc_) + 'px)'; nu.style.zIndex = 5;
    void nu.offsetWidth;
    nu.style.transition = 'transform .5s cubic-bezier(.22,1,.36,1),box-shadow .2s'; nu.style.transform = '';
    setTimeout(function(){ nu.style.zIndex = ''; nu.style.transition = ''; }, 520);
  }
  arriba(); tablero(); panel(false);
}
window.PipeEA = iniciar;
iniciar(raiz);
})();
"""


# ====================================================================================================================
# ficha_cliente_ideal: la ficha del cliente ideal que se rellena en directo y escribe las instrucciones para la IA
# ====================================================================================================================

def ficha_cliente_ideal(campos, plantilla, ejemplo, resultado, clave, interactivo=False, W=1152, H=470, ancho_ficha=548):
    """Ficha del cliente ideal que se rellena en directo (opciones que se pulsan y campos de texto) y, a su lado, las
    instrucciones para la IA, que se escriben solas a medida que se rellena la ficha y se pueden copiar; una segunda
    vista enseña el resultado preparado de antemano con la ficha de ejemplo, por si no hay conexión en la sala.

    campos: [dict(id, nombre, icono, opciones=[texto o (etiqueta, texto en las instrucciones)], multiple=False,
        union='o')] o, para texto libre, dict(id, nombre, icono, libre=True, ayuda='p. ej., …'); de 4 a 7.
    plantilla: texto de las instrucciones con {id} donde va cada campo; lo que falta sale como hueco con su nombre.
    ejemplo: {id: texto o [etiquetas]}: la ficha con la que se preparó el resultado; se carga con un botón y es la que
        sale en el PDF.
    resultado: dict(nota, columnas=(c1, c2, c3), filas=[(c1, c2, c3)], mensaje=(título, texto)); la tercera columna
        es el encaje («Alto», «Medio»). Todo inventado o preparado antes, y rotulado como tal en `nota`.
    clave: nombre con que se guarda lo rellenado en este navegador (sobrevive a recargar la página).
    interactivo: True arranca con la ficha vacía (o con lo guardado); False con el ejemplo. Al imprimir, si está vacía, el ejemplo.
    Cuándo usarla: un ejercicio en directo en el que una ficha se convierte en instrucciones para la IA.
    Cuándo no: una ficha que solo se enseña (ficha_hipotesis, columnas_requisitos)."""
    if not 4 <= len(campos) <= 7:
        raise ValueError("ficha_cliente_ideal: de 4 a 7 campos")
    ids = [c["id"] for c in campos]
    for c in campos:
        _icono_ok(c["icono"])
        if not c.get("libre") and not c.get("opciones"):
            raise ValueError(f"Campo «{c['nombre']}»: opciones o libre=True")
        if "{" + c["id"] + "}" not in plantilla:
            raise ValueError(f"Campo «{c['nombre']}»: falta {{{c['id']}}} en la plantilla")
    for k in ejemplo:
        if k not in ids:
            raise ValueError(f"ficha_cliente_ideal: «{k}» del ejemplo no es un campo")
    norm = []
    for c in campos:
        d = dict(c)
        if not c.get("libre"):
            d["opciones"] = [list(o) if isinstance(o, (list, tuple)) else [o, o[0].lower() + o[1:]] for o in c["opciones"]]
            etiquetas = [o[0] for o in d["opciones"]]
            v = ejemplo.get(c["id"], [])
            for x in (v if isinstance(v, list) else [v]):
                if x not in etiquetas:
                    raise ValueError(f"Ejemplo: «{x}» no es una opción de «{c['nombre']}»")
        norm.append(d)
    datos = dict(campos=norm, plantilla=plantilla, ejemplo=ejemplo, resultado=resultado, clave=clave, wf=ancho_ficha)
    return (f'<style>{CSS_FICHA}</style><div class="fi" data-interactivo="{1 if interactivo else 0}" data-w="{W}" data-h="{H}" '
            f'data-datos="{_b64(json.dumps(datos, ensure_ascii=False))}" style="width:{W}px;height:{H}px"></div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_FICHA)}"></script>')


CSS_FICHA = """
.fi{position:relative;flex:none;box-sizing:border-box;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E;background:#F5F3F0;border-radius:20px;display:flex;gap:12px;padding:14px}
.fi .fi-p{box-sizing:border-box;background:#FFFFFF;border-radius:16px;box-shadow:0 1px 2px rgba(30,30,30,.05),0 0 0 1px rgba(30,30,30,.03);display:flex;flex-direction:column;min-width:0}
.fi .fi-f{padding:12px 18px 10px}
.fi .fi-h{display:flex;align-items:center;justify-content:space-between;gap:10px;height:30px;margin-bottom:4px}
.fi .fi-ht{font-size:14.5px;font-weight:700;letter-spacing:-.01em;display:flex;align-items:center;gap:8px}
.fi .fi-n{font-size:11.5px;font-weight:500;color:#857B72}
.fi .fi-bs{display:flex;gap:6px}
.fi .fi-b{border:none;background:#E8E4DF;border-radius:8px;height:26px;padding:0 10px;font:500 11.5px Rubik,sans-serif;color:#574E48;cursor:pointer;transition:transform .12s;white-space:nowrap}
.fi .fi-b:active{transform:scale(.95)}
.fi .fi-rows{flex:1;display:flex;flex-direction:column;justify-content:space-between}
.fi .fi-r{display:flex;gap:12px;align-items:center;border-top:1px solid #F1EDE8;padding:5px 0;flex:1}
.fi .fi-r:first-child{border-top:none}
.fi .fi-l{width:134px;flex:none;display:flex;align-items:center;gap:8px;font-size:12.5px;font-weight:600;line-height:1.2}
.fi .fi-l .ms{font-size:18px;color:#BC2D29;flex:none}
.fi .fi-r.lleno .fi-l .ms{color:#BC2D29}
.fi .fi-r:not(.lleno) .fi-l .ms{color:#C9C1B7}
.fi .fi-o{flex:1;display:flex;flex-wrap:wrap;gap:5px;min-width:0}
.fi .fi-c{border:1px solid #E6E0D9;background:#FFFFFF;border-radius:999px;height:25px;padding:0 10px;font:500 11.5px Rubik,sans-serif;color:#574E48;white-space:nowrap;transition:background .18s,color .18s,border-color .18s,transform .12s}
.fi.int .fi-c{cursor:pointer}
.fi.int .fi-c:active{transform:scale(.94)}
.fi .fi-c.on{background:#F8E5E2;border-color:#E3B3B0;color:#7A1217}
.fi .fi-i{flex:1;border:none;border-bottom:1.5px solid #E6E0D9;background:transparent;font:400 13px Rubik,sans-serif;color:#1E1E1E;padding:4px 2px;outline:none;min-width:0;transition:border-color .2s}
.fi .fi-i:focus{border-bottom-color:#BC2D29}
.fi .fi-i::placeholder{color:#ABA197}
.fi .fi-d{padding:12px 18px 14px}
.fi .fi-seg{position:relative;display:flex;background:#E8E4DF;border-radius:11px;padding:3px}
.fi .fi-ind{position:absolute;top:3px;bottom:3px;left:0;width:0;border-radius:8px;background:#FFFFFF;box-shadow:0 1px 2px rgba(30,30,30,.10),0 3px 10px rgba(30,30,30,.06)}
.fi.listo .fi-ind{transition:transform .42s cubic-bezier(.22,1,.36,1),width .42s cubic-bezier(.22,1,.36,1)}
.fi .fi-s{position:relative;z-index:1;display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 12px;border:none;background:none;border-radius:8px;font:500 12px Rubik,sans-serif;color:#6F665F;white-space:nowrap;cursor:pointer}
.fi .fi-s .ms{font-size:15px}
.fi .fi-s.on{color:#1E1E1E}
.fi .fi-s.on .ms{color:#BC2D29}
.fi .fi-v{flex:1;min-height:0;margin-top:12px;display:flex;flex-direction:column}
.fi .fi-tx{flex:1;font-size:14px;line-height:1.62;color:#1E1E1E}
.fi .fi-tx mark{background:#F8E5E2;color:#7A1217;border-radius:4px;padding:1px 4px;font-weight:500;transition:background .3s}
.fi .fi-tx mark.nuevo{background:#F2C9C4}
.fi .fi-tx .fi-hu{display:inline-block;border:1px dashed #D5CDC4;color:#ABA197;border-radius:4px;padding:0 5px;font-size:12px;line-height:1.5}
.fi .fi-pie{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:8px;font-size:11.5px;color:#857B72}
.fi .fi-cp{border:none;background:#1E1E1E;color:#FFFFFF;border-radius:9px;height:30px;padding:0 12px;font:600 12px Rubik,sans-serif;display:inline-flex;align-items:center;gap:6px;cursor:pointer;transition:transform .12s,background .2s}
.fi .fi-cp:active{transform:scale(.95)}
.fi .fi-cp.ok{background:#2F7D4A}
.fi .fi-cp .ms{font-size:15px}
.fi .fi-nota{font-size:11.5px;color:#857B72;margin-bottom:6px}
.fi .fi-t{width:100%;border-collapse:collapse;font-size:12px}
.fi .fi-t th{font-size:10.5px;font-weight:500;color:#857B72;text-align:left;padding:0 8px 5px 0;border-bottom:1px solid #ECE7E1}
.fi .fi-t td{padding:5px 8px 5px 0;border-top:1px solid #F3F0EC;vertical-align:top;line-height:1.3}
.fi .fi-t tr:nth-child(2) td{border-top:none}
.fi .fi-t td:first-child{font-weight:600;width:36%}
.fi .fi-t td:last-child,.fi .fi-t th:last-child{text-align:right;padding-right:0;white-space:nowrap}
.fi .fi-pi{display:inline-block;padding:1px 7px;border-radius:5px;font-size:10.5px;font-weight:600;background:#F1EEEA;color:#574E48}
.fi .fi-pi.alto{background:#F8E5E2;color:#7A1217}
.fi .fi-m{margin-top:auto;background:#FFF9EE;border-radius:12px;box-shadow:0 0 0 1px #F5EACE;padding:9px 12px}
.fi .fi-mt{font-size:11.5px;font-weight:600;color:#7A1217;margin-bottom:3px;display:flex;align-items:center;gap:5px}
.fi .fi-mt .ms{font-size:15px}
.fi .fi-mx{font-size:12.5px;line-height:1.45}
.fi .entra{animation:fiIn .3s cubic-bezier(.22,1,.36,1)}
@keyframes fiIn{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.fi *,.fi.listo .fi-ind{animation:none!important;transition:none!important}}
@media print{.fi *{animation:none!important;transition:none!important}.fi .fi-bs,.fi .fi-cp{display:none!important}}
"""

JS_FICHA = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
if (window.FichaEA) { window.FichaEA(raiz); return; }
var QUIETO = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function unir(xs, u){ return xs.length < 2 ? (xs[0] || '') : xs.slice(0, -1).join(', ') + ' ' + u + ' ' + xs[xs.length - 1]; }

function iniciar(root){
  var bin = atob(root.dataset.datos), by = new Uint8Array(bin.length);
  for (var q = 0; q < bin.length; q++) by[q] = bin.charCodeAt(q);
  var D = JSON.parse(new TextDecoder('utf-8').decode(by)), INT = root.dataset.interactivo === '1', C = D.campos, KEY = 'ficha-ea-' + D.clave;
  var vista = 0, val = {}, ultimo = null;
  function deEjemplo(){ var v = {}; C.forEach(function(c){ var x = D.ejemplo[c.id]; v[c.id] = c.libre ? (x || '') : (x == null ? [] : (Array.isArray(x) ? x.slice() : [x])); }); return v; }
  function vacio(){ var v = {}; C.forEach(function(c){ v[c.id] = c.libre ? '' : []; }); return v; }
  function guardar(){ try { localStorage.setItem(KEY, JSON.stringify(val)); } catch (e) {} }
  if (!INT) val = deEjemplo();
  else { val = vacio(); try { var g = JSON.parse(localStorage.getItem(KEY) || 'null'); if (g) C.forEach(function(c){ if (g[c.id] != null) val[c.id] = g[c.id]; }); } catch (e) {} }
  if (INT) root.classList.add('int');
  root.innerHTML = '<div class="fi-p fi-f" style="width:' + D.wf + 'px"><div class="fi-h"><div class="fi-ht">Ficha del cliente ideal<span class="fi-n"></span></div>' +
      (INT ? '<div class="fi-bs"><button class="fi-b" data-a="ej">Cargar ejemplo</button><button class="fi-b" data-a="va">Vaciar</button></div>' : '') + '</div>' +
      '<div class="fi-rows">' + C.map(function(c){
        return '<div class="fi-r" data-c="' + c.id + '"><div class="fi-l"><span class="ms">' + c.icono + '</span>' + esc(c.nombre) + '</div>' +
          (c.libre ? '<input class="fi-i" data-c="' + c.id + '" placeholder="' + esc(c.ayuda || '') + '"' + (INT ? '' : ' readonly') + '>'
                   : '<div class="fi-o">' + c.opciones.map(function(o){ return '<button class="fi-c" data-c="' + c.id + '" data-o="' + esc(o[0]) + '">' + esc(o[0]) + '</button>'; }).join('') + '</div>') + '</div>';
      }).join('') + '</div></div>' +
    '<div class="fi-p fi-d" style="flex:1"><div style="display:flex;align-items:center;justify-content:space-between"><div class="fi-seg"><div class="fi-ind"></div>' +
      '<button class="fi-s" data-v="0"><span class="ms">auto_awesome</span>Instrucciones para la IA</button><button class="fi-s" data-v="1"><span class="ms">table_chart</span>Resultado preparado</button></div></div>' +
      '<div class="fi-v"></div></div>';
  var $ = function(s){ return root.querySelector(s); };
  function lleno(c){ return c.libre ? !!(val[c.id] || '').trim() : val[c.id].length > 0; }
  function texto(c){ if (c.libre) return (val[c.id] || '').trim(); var m = {}; c.opciones.forEach(function(o){ m[o[0]] = o[1]; }); return unir(c.opciones.filter(function(o){ return val[c.id].indexOf(o[0]) >= 0; }).map(function(o){ return m[o[0]]; }), c.union || 'o'); }
  function prompt(html){
    return D.plantilla.replace(/\{(\w+)\}/g, function(_, id){
      var c = C.filter(function(x){ return x.id === id; })[0]; if (!c) return _;
      if (!lleno(c)) return html ? '<span class="fi-hu">' + esc(c.nombre.toLowerCase()) + '</span>' : '[' + c.nombre.toLowerCase() + ']';
      return html ? '<mark' + (id === ultimo ? ' class="nuevo"' : '') + '>' + esc(texto(c)) + '</mark>' : texto(c);
    });
  }
  function marcar(k){
    var bs = root.querySelectorAll('.fi-s'), ind = $('.fi-ind');
    bs.forEach(function(b, j){ b.classList.toggle('on', j === k); });
    ind.style.transform = 'translateX(' + bs[k].offsetLeft + 'px)'; ind.style.width = bs[k].offsetWidth + 'px';
  }
  function ficha(){
    var n = 0;
    C.forEach(function(c){
      var r = root.querySelector('.fi-r[data-c="' + c.id + '"]'); r.classList.toggle('lleno', lleno(c)); if (lleno(c)) n++;
      if (c.libre) { var i = r.querySelector('.fi-i'); if (document.activeElement !== i) i.value = val[c.id] || ''; }
      else r.querySelectorAll('.fi-c').forEach(function(b){ b.classList.toggle('on', val[c.id].indexOf(b.dataset.o) >= 0); });
    });
    $('.fi-n').textContent = n + ' de ' + C.length;
  }
  function derecha(anim){
    var V = $('.fi-v'), R = D.resultado;
    marcar(vista);
    if (vista === 0) V.innerHTML = '<div class="fi-tx">' + prompt(true) + '</div><div class="fi-pie"><span>Se escribe sola: pegadla en un chat con búsqueda web.</span>' + (INT ? '<button class="fi-cp"><span class="ms">description</span>Copiar</button>' : '') + '</div>';
    else V.innerHTML = '<div class="fi-nota">' + esc(R.nota) + '</div><table class="fi-t"><tr>' + R.columnas.map(function(c){ return '<th>' + esc(c) + '</th>'; }).join('') + '</tr>' +
      R.filas.map(function(f){ return '<tr><td>' + esc(f[0]) + '</td><td>' + esc(f[1]) + '</td><td><span class="fi-pi ' + (/^alto/i.test(f[2]) ? 'alto' : '') + '">' + esc(f[2]) + '</span></td></tr>'; }).join('') + '</table>' +
      '<div class="fi-m"><div class="fi-mt"><span class="ms">mail</span>' + esc(R.mensaje[0]) + '</div><div class="fi-mx">' + esc(R.mensaje[1]) + '</div></div>';
    if (anim && !QUIETO) { V.classList.remove('entra'); void V.offsetWidth; V.classList.add('entra'); }
    var cp = V.querySelector('.fi-cp');
    if (cp) cp.onclick = function(){
      var t = prompt(false), ok = function(){ cp.classList.add('ok'); cp.lastChild.textContent = 'Copiado'; setTimeout(function(){ cp.classList.remove('ok'); cp.lastChild.textContent = 'Copiar'; }, 1400); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ok, function(){});
      else { var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); ok(); } catch (e) {} a.remove(); }
    };
  }
  function todo(anim){ ficha(); derecha(anim); }
  todo(false);
  if (window.ResizeObserver) {
    var ro = new ResizeObserver(function(){ var l = root.classList.contains('listo'); root.classList.remove('listo'); marcar(vista); void root.offsetWidth; if (l) root.classList.add('listo'); });
    root.querySelectorAll('.fi-s').forEach(function(b){ ro.observe(b); });
  }
  requestAnimationFrame(function(){ requestAnimationFrame(function(){ root.classList.add('listo'); }); });
  // al imprimir con la ficha vacía, sale la del ejemplo; al volver, lo que hubiera
  var previo = null;
  window.addEventListener('beforeprint', function(){ if (!C.some(lleno)) { previo = val; val = deEjemplo(); ultimo = null; todo(false); } });
  window.addEventListener('afterprint', function(){ if (previo) { val = previo; previo = null; todo(false); } });
  root.querySelectorAll('.fi-s').forEach(function(b){ b.onclick = function(){ var v = +b.dataset.v; if (v !== vista) { vista = v; derecha(true); } }; });
  if (!INT) return;
  root.querySelectorAll('.fi-c').forEach(function(b){ b.onclick = function(){
    var c = C.filter(function(x){ return x.id === b.dataset.c; })[0], o = b.dataset.o, a = val[c.id], k = a.indexOf(o);
    if (k >= 0) a.splice(k, 1); else if (c.multiple) a.push(o); else val[c.id] = [o];
    if (!c.multiple && k < 0) val[c.id] = [o];
    ultimo = c.id; guardar(); ficha(); if (vista === 0) derecha(false);
  }; });
  root.querySelectorAll('.fi-i').forEach(function(i){
    i.oninput = function(){ val[i.dataset.c] = i.value; ultimo = i.dataset.c; guardar(); ficha(); if (vista === 0) derecha(false); };
    i.onkeydown = function(ev){ ev.stopPropagation(); if (ev.key === 'Enter' || ev.key === 'Escape') i.blur(); };
  });
  root.querySelectorAll('.fi-b').forEach(function(b){ b.onclick = function(){ val = b.dataset.a === 'ej' ? deEjemplo() : vacio(); ultimo = null; guardar(); todo(true); }; });
}
window.FichaEA = iniciar;
iniciar(raiz);
})();
"""


# ====================================================================================================================
# alternar: variantes ya generadas de una misma pieza, con un control segmentado para pasar de una a otra
# ====================================================================================================================

def alternar(pregunta, opciones, inicial=0, interactivo=False, W=1152):
    """Un control segmentado con una pregunta («¿Cómo vendéis?») encima de varias variantes de la misma pieza, ya
    generadas en Python con el mismo tamaño (por ejemplo, una tabla con cada columna destacada). Pulsar una opción
    cambia de variante con un fundido.

    opciones: [(rótulo, html)], de 2 a 6. inicial: la que se ve al cargar y en el PDF.
    Cuándo usarla: que cada participante se reconozca en una columna o una lectura de la misma pieza.
    Cuándo no: datos que cambian por periodo (dashboard_interactivo) o pasos que se construyen (flujo_centralizacion)."""
    if not 2 <= len(opciones) <= 6:
        raise ValueError("alternar: de 2 a 6 opciones")
    botones = "".join(f'<button class="al-s{" on" if k == inicial else ""}" data-k="{k}">{E(r)}</button>' for k, (r, _) in enumerate(opciones))
    capas = "".join(f'<div class="al-v" data-k="{k}"{"" if k == inicial else " hidden"}>{h}</div>' for k, (_, h) in enumerate(opciones))
    return (f'<style>{CSS_ALT}</style><div class="al" data-interactivo="{1 if interactivo else 0}" style="width:{W}px">'
            f'<div class="al-top"><span class="al-q">{E(pregunta)}</span><div class="al-seg"><div class="al-ind"></div>{botones}</div></div>'
            f'<div class="al-c">{capas}</div></div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_ALT)}"></script>')


CSS_ALT = """
.al{flex:none;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E}
.al .al-top{display:flex;align-items:center;gap:14px;margin-bottom:12px}
.al .al-q{font-size:13px;font-weight:600;color:#574E48;white-space:nowrap}
.al .al-seg{position:relative;display:flex;background:#EFEBE6;border-radius:11px;padding:3px}
.al .al-ind{position:absolute;top:3px;bottom:3px;left:0;width:0;border-radius:8px;background:#FFFFFF;box-shadow:0 1px 2px rgba(30,30,30,.10),0 3px 10px rgba(30,30,30,.06)}
.al.listo .al-ind{transition:transform .42s cubic-bezier(.22,1,.36,1),width .42s cubic-bezier(.22,1,.36,1)}
.al .al-s{position:relative;z-index:1;height:28px;padding:0 13px;border:none;background:none;border-radius:8px;font:500 12.5px Rubik,sans-serif;color:#6F665F;white-space:nowrap;transition:color .2s,transform .12s}
.al .al-s.on{color:#BC2D29}
.al[data-interactivo="1"] .al-s{cursor:pointer}
.al[data-interactivo="1"] .al-s:active{transform:scale(.95)}
.al .al-v.entra{animation:alIn .3s ease-out}
@keyframes alIn{from{opacity:.25}to{opacity:1}}
@media (prefers-reduced-motion:reduce){.al *,.al.listo .al-ind{animation:none!important;transition:none!important}}
@media print{.al *{animation:none!important;transition:none!important}}
"""

JS_ALT = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling, INT = raiz.dataset.interactivo === '1';
var bs = raiz.querySelectorAll('.al-s'), vs = raiz.querySelectorAll('.al-v'), ind = raiz.querySelector('.al-ind'), k0 = 0;
bs.forEach(function(b, j){ if (b.classList.contains('on')) k0 = j; });
function marcar(k){ bs.forEach(function(b, j){ b.classList.toggle('on', j === k); }); ind.style.transform = 'translateX(' + bs[k].offsetLeft + 'px)'; ind.style.width = bs[k].offsetWidth + 'px'; }
function ir(k){ marcar(k); vs.forEach(function(v, j){ v.hidden = j !== k; if (j === k) { v.classList.remove('entra'); void v.offsetWidth; v.classList.add('entra'); } }); k0 = k; }
marcar(k0);
if (window.ResizeObserver) { var ro = new ResizeObserver(function(){ var l = raiz.classList.contains('listo'); raiz.classList.remove('listo'); marcar(k0); void raiz.offsetWidth; if (l) raiz.classList.add('listo'); }); bs.forEach(function(b){ ro.observe(b); }); }
requestAnimationFrame(function(){ requestAnimationFrame(function(){ raiz.classList.add('listo'); }); });
if (!INT) return;
bs.forEach(function(b, j){ b.onclick = function(){ if (j !== k0) ir(j); }; });
})();
"""


# ====================================================================================================================
# pasos_ia: una secuencia de pasos con la IA (qué le dais, qué le pedís, qué os devuelve) que va llenando un documento
# ====================================================================================================================

def pasos_ia(pasos, documento="Playbook", ejemplo="", interactivo=False, W=1152, H=470, ancho_lista=320):
    """Secuencia de 3 a 6 pasos de trabajo con la IA. A la izquierda, los pasos y, debajo, el documento que se va
    llenando (una sección por paso); a la derecha, el paso abierto: qué le dais a la IA, qué le pedís (las
    instrucciones) y qué os devuelve (un ejemplo en filas). Avanza con clic, con los pasos de la lista o con las flechas
    en modo presentación (la flecha solo pasa de slide al llegar al último).

    pasos: [dict(nombre, corto, dais=[texto, ...], pedis=texto, devuelve=dict(titulo, columnas=None|[...],
        filas=[(c1, c2[, c3])]), seccion=texto)]. documento: título del documento que se llena. ejemplo: rótulo del
        caso inventado («Ejemplo: …»). interactivo: True arranca en el paso 1; False, o al imprimir, en el último.
    Cuándo usarla: enseñar cómo se construye algo con la IA en varios pasos encadenados.
    Cuándo no: un proceso sin IA (proceso_flechas) o pasos sin resultado que enseñar (lista_numerada)."""
    if not 3 <= len(pasos) <= 6:
        raise ValueError("pasos_ia: de 3 a 6 pasos")
    for p in pasos:
        if not p["devuelve"]["filas"]:
            raise ValueError(f"Paso «{p['nombre']}»: el ejemplo necesita filas")
    datos = dict(pasos=pasos, documento=documento, ejemplo=ejemplo, wl=ancho_lista)
    return (f'<style>{CSS_PASOS}</style><div class="px" data-interactivo="{1 if interactivo else 0}" '
            f'data-datos="{_b64(json.dumps(datos, ensure_ascii=False))}" style="width:{W}px;height:{H}px"></div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_PASOS)}"></script>')


CSS_PASOS = """
.px{position:relative;flex:none;box-sizing:border-box;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E;background:#F5F3F0;border-radius:20px;display:flex;gap:12px;padding:14px}
.px .px-iz{flex:none;display:flex;flex-direction:column;gap:12px}
.px .px-p{box-sizing:border-box;background:#FFFFFF;border-radius:16px;box-shadow:0 1px 2px rgba(30,30,30,.05),0 0 0 1px rgba(30,30,30,.03)}
.px .px-lista{padding:6px}
.px .px-it{display:flex;gap:11px;align-items:center;width:100%;border:none;background:none;text-align:left;padding:6px 10px;border-radius:11px;font-family:inherit;color:#1E1E1E;transition:background .2s}
.px[data-interactivo="1"] .px-it{cursor:pointer}
.px .px-it.on{background:#F8E5E2}
.px .px-n{flex:none;width:26px;height:26px;border-radius:50%;border:1.5px solid #E3B3B0;color:#BC2D29;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center;box-sizing:border-box;transition:background .2s,color .2s,border-color .2s}
.px .px-it.on .px-n,.px .px-it.hecho .px-n{background:#BC2D29;border-color:#BC2D29;color:#FFFFFF}
.px .px-it .t{font-size:13px;font-weight:600;line-height:1.2}
.px .px-it .c{font-size:11.5px;color:#857B72;line-height:1.3;margin-top:1px}
.px .px-doc{flex:1;padding:10px 14px;display:flex;flex-direction:column;min-height:0}
.px .px-dt{font-size:12px;font-weight:600;display:flex;align-items:center;gap:6px;margin-bottom:5px}
.px .px-dt .ms{font-size:16px;color:#BC2D29}
.px .px-dt span.n{margin-left:auto;font-size:11px;color:#857B72;font-weight:500}
.px .px-sec{display:flex;align-items:center;gap:8px;font-size:11.5px;line-height:1.25;padding:3px 0;color:#ABA197;transition:color .3s}
.px .px-sec:before{content:"";flex:none;width:7px;height:7px;border-radius:2px;background:#E6E0D9;transition:background .3s}
.px .px-sec.ok{color:#1E1E1E}
.px .px-sec.ok:before{background:#BC2D29}
.px .px-de{flex:1;min-width:0;display:flex;flex-direction:column;gap:12px}
.px .px-cab{display:flex;align-items:baseline;justify-content:space-between;gap:12px;padding:2px 4px 0}
.px .px-h{font-size:18px;font-weight:700;letter-spacing:-.015em}
.px .px-h small{font-size:12px;color:#BC2D29;font-weight:600;letter-spacing:.06em;margin-right:8px}
.px .px-ej{font-size:11px;color:#857B72;white-space:nowrap;display:inline-flex;align-items:center;gap:5px}
.px .px-ej:before{content:"";width:6px;height:6px;border-radius:50%;background:#C9C1B7}
.px .px-fila{display:flex;gap:12px;flex:none}
.px .px-b{padding:12px 14px}
.px .px-bt{font-size:11px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#857B72;display:flex;align-items:center;gap:6px;margin-bottom:8px}
.px .px-bt .ms{font-size:15px;color:#BC2D29;text-transform:none;letter-spacing:0}
.px .px-chips{display:flex;flex-direction:column;gap:6px}
.px .px-chip{display:flex;align-items:center;gap:7px;font-size:12.5px;line-height:1.3}
.px .px-chip:before{content:"";flex:none;width:5px;height:5px;border-radius:50%;background:#BC2D29}
.px .px-pr{background:#FFF9EE;box-shadow:0 0 0 1px #F5EACE}
.px .px-prt{font-size:13px;line-height:1.5;color:#1E1E1E}
.px .px-out{flex:1;min-height:0;display:flex;flex-direction:column}
.px .px-tb{width:100%;border-collapse:collapse;font-size:12.5px}
.px .px-tb th{font-size:10.5px;font-weight:500;color:#857B72;text-align:left;padding:0 10px 6px 0;border-bottom:1px solid #ECE7E1}
.px .px-tb td{padding:7px 10px 7px 0;border-top:1px solid #F3F0EC;vertical-align:top;line-height:1.35}
.px .px-tb tr:first-child td{border-top:none}
.px .px-tb td:first-child{font-weight:600;white-space:nowrap}
.px .px-tb td.pi span{display:inline-block;padding:1px 7px;border-radius:5px;background:#F1EEEA;color:#574E48;font-size:11px;font-weight:600;white-space:nowrap}
.px .entra{animation:pxIn .32s cubic-bezier(.22,1,.36,1)}
@keyframes pxIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.px *{animation:none!important;transition:none!important}}
@media print{.px *{animation:none!important;transition:none!important}}
"""

JS_PASOS = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
var QUIETO = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
var bin = atob(raiz.dataset.datos), by = new Uint8Array(bin.length);
for (var q = 0; q < bin.length; q++) by[q] = bin.charCodeAt(q);
var D = JSON.parse(new TextDecoder('utf-8').decode(by)), P = D.pasos, N = P.length, INT = raiz.dataset.interactivo === '1', p = INT ? 0 : N - 1;
raiz.innerHTML = '<div class="px-iz" style="width:' + D.wl + 'px"><div class="px-p px-lista">' + P.map(function(x, k){
    return '<button class="px-it" data-k="' + k + '"><span class="px-n">' + (k + 1) + '</span><span><div class="t">' + esc(x.nombre) + '</div><div class="c">' + esc(x.corto) + '</div></span></button>'; }).join('') + '</div>' +
  '<div class="px-p px-doc"><div class="px-dt"><span class="ms">description</span>' + esc(D.documento) + '<span class="n"></span></div>' +
  P.map(function(x, k){ return '<div class="px-sec" data-k="' + k + '">' + esc(x.seccion) + '</div>'; }).join('') + '</div></div>' +
  '<div class="px-de"></div>';
var $ = function(s){ return raiz.querySelector(s); };
function tabla(d){
  var cols = d.columnas, s = '<table class="px-tb">';
  if (cols) s += '<tr>' + cols.map(function(c){ return '<th>' + esc(c) + '</th>'; }).join('') + '</tr>';
  d.filas.forEach(function(f){ s += '<tr>' + f.map(function(c, j){ return j === 2 ? '<td class="pi"><span>' + esc(c) + '</span></td>' : '<td>' + esc(c) + '</td>'; }).join('') + '</tr>'; });
  return s + '</table>';
}
function ir(k, anim){
  p = Math.max(0, Math.min(N - 1, k));
  raiz.querySelectorAll('.px-it').forEach(function(b, j){ b.classList.toggle('on', j === p); b.classList.toggle('hecho', j < p); });
  raiz.querySelectorAll('.px-sec').forEach(function(s, j){ s.classList.toggle('ok', j <= p); });
  $('.px-dt .n').textContent = (p + 1) + ' de ' + N;
  var x = P[p], de = $('.px-de');
  de.innerHTML = '<div class="px-cab"><div class="px-h"><small>PASO ' + (p + 1) + '</small>' + esc(x.nombre) + '</div>' + (D.ejemplo ? '<span class="px-ej">' + esc(D.ejemplo) + '</span>' : '') + '</div>' +
    '<div class="px-fila"><div class="px-p px-b" style="width:38%"><div class="px-bt"><span class="ms">upload</span>Le dais</div><div class="px-chips">' + x.dais.map(function(t){ return '<div class="px-chip">' + esc(t) + '</div>'; }).join('') + '</div></div>' +
    '<div class="px-p px-b px-pr" style="flex:1"><div class="px-bt"><span class="ms">auto_awesome</span>Le pedís</div><div class="px-prt">' + esc(x.pedis) + '</div></div></div>' +
    '<div class="px-p px-b px-out"><div class="px-bt"><span class="ms">description</span>Os devuelve · ' + esc(x.devuelve.titulo) + '</div>' + tabla(x.devuelve) + '</div>';
  if (anim && !QUIETO) { de.classList.remove('entra'); void de.offsetWidth; de.classList.add('entra'); }
}
ir(p, false);
if (!INT) return;
raiz.querySelectorAll('.px-it').forEach(function(b){ b.onclick = function(ev){ ev.stopPropagation(); ir(+b.dataset.k, true); }; });
$('.px-de').addEventListener('click', function(){ if (p < N - 1) ir(p + 1, true); });
document.addEventListener('keydown', function(ev){
  var sl = raiz.closest('.slide');
  if (!document.body.classList.contains('presentando') || !sl || !sl.classList.contains('actual')) return;
  if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
  var k = ev.key;
  if ((k === 'ArrowRight' || k === 'ArrowDown' || k === 'PageDown' || k === ' ') && p < N - 1) { ir(p + 1, true); ev.preventDefault(); }
  else if ((k === 'ArrowLeft' || k === 'ArrowUp' || k === 'PageUp') && p > 0) { ir(p - 1, true); ev.preventDefault(); }
});
})();
"""


# ====================================================================================================================
# funnel_fases: el embudo canónico con, a su derecha, lo que pasa en cada fase; se descubre fase a fase
# ====================================================================================================================

def funnel_fases(etapas, columnas, objetivo=None, cabecera_embudo="", interactivo=False, W=1152, H=470, ancho_embudo=520):
    """El embudo canónico de discos (ea_elementos.embudo) con una fila alineada con cada disco: lo que pasa en esa fase,
    en 2 o 3 columnas (por ejemplo, herramientas, lo que hace la IA y lo que decidís vosotros). En una sesión, las
    filas aparecen fase a fase con clic o con las flechas; en el PDF salen todas.

    etapas: [dict(nombre, sub, valor, celdas=[texto, ...])], de 2 a 5 (límite del embudo canónico).
    objetivo: dict(nombre, sub, valor, celdas) opcional: el escalón discontinuo final, con su fila.
    columnas: rótulos de las columnas (2 o 3). cabecera_embudo: rótulo sobre el embudo (qué cuentan sus cifras).
    Cuándo usarla: un funnel cuyas fases se explican con lo que se hace en cada una.
    Cuándo no: más de 5 fases (dividir en dos) o un embudo solo de cifras (ea_elementos.embudo)."""
    from ea_elementos.embudo_canonico import funnel_svg
    if not 2 <= len(etapas) <= 5:
        raise ValueError("funnel_fases: de 2 a 5 etapas")
    if not 2 <= len(columnas) <= 3:
        raise ValueError("funnel_fases: 2 o 3 columnas")
    filas = list(etapas) + ([objetivo] if objetivo else [])
    for f in filas:
        if len(f["celdas"]) != len(columnas):
            raise ValueError(f"Fase «{f['nombre']}»: una celda por columna")
    cab = 30
    esc_ = ancho_embudo / 800                         # el lienzo del embudo mide 800 de ancho (con insignias)
    hueco = 12
    alto = int((((H - cab) / esc_ - 2) / len(filas)) - hueco)
    alto = max(60, min(alto, 120))
    paso = alto + hueco
    lab, sub = 15 * 800 / ancho_embudo, 12 * 800 / ancho_embudo
    svg = funnel_svg([(e["nombre"], e["sub"], e["valor"]) for e in etapas],
                     goal=(objetivo["nombre"], objetivo["sub"], objetivo["valor"]) if objetivo else None,
                     label_size=lab, sub_size=sub, alto=alto, hueco=hueco)
    xt = ancho_embudo + 24
    wt = W - xt
    h = [f'<div class="ff-emb" style="left:0;top:{cab}px;width:{ancho_embudo}px">{svg}</div>']
    if cabecera_embudo:
        h.append(f'<div class="ff-rot" style="left:0;top:4px;width:{ancho_embudo}px">{E(cabecera_embudo)}</div>')
    anchos = [round(wt / len(columnas))] * len(columnas)
    h.append(f'<div class="ff-cols" style="left:{xt}px;top:4px;width:{wt}px">' +
             "".join(f'<div style="width:{a}px">{E(c)}</div>' for a, c in zip(anchos, columnas)) + '</div>')
    for i, f in enumerate(filas):
        cy = cab + (2 + i * paso + alto / 2 + 4) * esc_
        hf = paso * esc_ - 6
        h.append(f'<div class="ff-f{" obj" if i >= len(etapas) else ""}" data-k="{i}" style="left:{xt}px;top:{cy - hf / 2:.0f}px;width:{wt}px;height:{hf:.0f}px">' +
                 "".join(f'<div class="ff-c" style="width:{a}px"><span>{_negrita(c)}</span></div>' for a, c in zip(anchos, f["celdas"])) + '</div>')
    return (f'<style>{CSS_FF}</style><div class="ff" data-interactivo="{1 if interactivo else 0}" data-n="{len(filas)}" '
            f'style="width:{W}px;height:{H}px">{"".join(h)}</div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_FF)}"></script>')


def _negrita(t):
    """Texto con **negrita**, escapado."""
    import re
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", E(t))


CSS_FF = """
.ff{position:relative;flex:none;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E}
.ff>div{position:absolute;box-sizing:border-box}
.ff .ff-rot{font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:#857B72;font-weight:500}
.ff .ff-cols{display:flex;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:#857B72;font-weight:500}
.ff .ff-cols>div{padding:0 14px;box-sizing:border-box}
.ff .ff-f{display:flex;align-items:stretch;background:#FFFFFF;border:1px solid #ECE7E1;border-radius:12px;transition:opacity .45s ease,transform .45s cubic-bezier(.22,1,.36,1),box-shadow .2s,border-color .2s}
.ff .ff-f.obj{border-style:dashed;border-color:#E3B3B0}
.ff .ff-c{display:flex;align-items:center;padding:0 14px;font-size:12.5px;line-height:1.35;color:#3A332E;box-sizing:border-box;border-left:1px solid #F1EDE8}
.ff .ff-c:first-child{border-left:none}
.ff .ff-c b{color:#1E1E1E;font-weight:600}
.ff .ff-f.oculta{opacity:0;transform:translateX(10px)}
.ff .ff-f.actual{border-color:#E3B3B0;box-shadow:0 6px 18px rgba(188,45,41,.10)}
.ff[data-interactivo="1"]{cursor:pointer}
@media (prefers-reduced-motion:reduce){.ff *{transition:none!important}}
@media print{.ff .ff-f{opacity:1!important;transform:none!important;box-shadow:none!important}}
"""

JS_FF = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling, N = +raiz.dataset.n, p = N, fs = raiz.querySelectorAll('.ff-f');
if (raiz.dataset.interactivo !== '1') return;
function ir(k){ p = Math.max(1, Math.min(N, k)); fs.forEach(function(f, j){ f.classList.toggle('oculta', j >= p); f.classList.toggle('actual', j === p - 1 && p < N + 1); }); }
ir(1);
raiz.addEventListener('click', function(){ if (p < N) ir(p + 1); });
window.addEventListener('beforeprint', function(){ fs.forEach(function(f){ f.classList.remove('oculta', 'actual'); }); });
window.addEventListener('afterprint', function(){ ir(p); });
document.addEventListener('keydown', function(ev){
  var sl = raiz.closest('.slide');
  if (!document.body.classList.contains('presentando') || !sl || !sl.classList.contains('actual')) return;
  if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
  var k = ev.key;
  if ((k === 'ArrowRight' || k === 'ArrowDown' || k === 'PageDown' || k === ' ') && p < N) { ir(p + 1); ev.preventDefault(); }
  else if ((k === 'ArrowLeft' || k === 'ArrowUp' || k === 'PageUp') && p > 1) { ir(p - 1); ev.preventDefault(); }
});
})();
"""


# ====================================================================================================================
# crm_interactivo: un CRM de ejemplo (estructura de un CRM abierto actual) que se recorre en directo
# ====================================================================================================================

def crm_interactivo(espacio, etapas, oportunidades, empresas, dashboard, workflows, preguntas,
                    etiqueta="Recreación con datos sintéticos", vista="pipeline", interactivo=False, W=1152, H=520):
    """Un CRM de ejemplo con la estructura de un CRM abierto actual (barra lateral con objetos y vistas), para enseñar
    cómo se ve y cómo se opera: tabla de empresas y de personas, pipeline en kanban con importes por etapa y
    oportunidades estancadas, ficha de empresa (personas con su papel en la decisión, cronología, correos y tareas),
    tareas, dashboard comercial, workflows (disparador, acciones y pasos de IA) y preguntas a la IA con respuestas
    preparadas. Una tarjeta del pipeline o una fila de empresas abre su ficha.

    espacio: dict(nombre, inicial). etapas: [dict(nombre, limite=días)] (la última, ganada). oportunidades:
        [dict(nombre, empresa=id, importe, etapa=índice, cierre, responsable=iniciales, dias)].
    empresas: [dict(id, nombre, segmento, region, responsable, fuente, personas=[dict(nombre, cargo, rol)],
        cronologia=[dict(icono, titulo, texto, fecha)], correos=[dict(de, asunto, fecha)], tareas=[dict(texto, fecha,
        hecha=False)])]; rol: 'Decide', 'Evalúa', 'Usa' o 'Influye'.
    dashboard: dict(kpis=[(título, valor, sub)]) (el pipeline por etapa y las oportunidades en riesgo salen de los datos).
    workflows: [dict(nombre, descripcion, activo, pasos=[dict(tipo='disparador'|'accion'|'ia'|'filtro', icono, titulo, texto)])].
    preguntas: [dict(pregunta, respuesta, filas=[[...]], columnas=[...])]; la primera sale respondida.
    vista: la que se ve al cargar y en el PDF. Todo es inventado y va rotulado con `etiqueta`.
    Cuándo usarla: enseñar cómo se trabaja en un CRM en una sesión. Cuándo no: sin sesión en directo (usa capturas)."""
    ids = {e["id"] for e in empresas}
    for o in oportunidades:
        if o["empresa"] not in ids or not 0 <= o["etapa"] < len(etapas):
            raise ValueError(f"Oportunidad «{o['nombre']}»: empresa o etapa fuera de rango")
    for e in empresas:
        for c in e.get("cronologia", []):
            _icono_ok(c["icono"])
    for w in workflows:
        for p in w["pasos"]:
            _icono_ok(p["icono"])
    if vista not in ("empresas", "personas", "pipeline", "tareas", "dashboard", "workflows", "ia"):
        raise ValueError("crm_interactivo: vista no válida")
    datos = dict(espacio=espacio, etapas=etapas, ops=oportunidades, empresas=empresas, dashboard=dashboard,
                 workflows=workflows, preguntas=preguntas, etiqueta=etiqueta, vista=vista)
    return (f'<style>{CSS_CRM}</style><div class="cr" data-interactivo="{1 if interactivo else 0}" data-w="{W}" data-h="{H}" '
            f'data-datos="{_b64(json.dumps(datos, ensure_ascii=False))}" style="width:{W}px;height:{H}px"></div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_CRM)}"></script>')


CSS_CRM = """
.cr{position:relative;flex:none;box-sizing:border-box;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E;background:#FFFFFF;border:1px solid #E6E0D9;border-radius:14px;overflow:hidden;display:flex;font-variant-numeric:tabular-nums;box-shadow:0 10px 30px rgba(30,30,30,.06)}
.cr *{box-sizing:border-box}
.cr .cr-sb{width:172px;flex:none;background:#FAF8F6;border-right:1px solid #EFEBE6;padding:10px 8px;display:flex;flex-direction:column;gap:1px}
.cr .cr-ws{display:flex;align-items:center;gap:8px;padding:4px 6px 10px;font-size:13px;font-weight:600}
.cr .cr-ws i{font-style:normal;width:20px;height:20px;border-radius:5px;background:#1E1E1E;color:#FFFFFF;font-size:11px;font-weight:700;display:flex;align-items:center;justify-content:center}
.cr .cr-sec{font-size:10.5px;color:#ABA197;font-weight:500;padding:10px 8px 4px}
.cr .cr-it{display:flex;align-items:center;gap:8px;height:28px;padding:0 8px;border:none;background:none;border-radius:7px;font:400 12.5px Rubik,sans-serif;color:#574E48;text-align:left;width:100%;transition:background .15s}
.cr .cr-it .ms{font-size:16px;color:#857B72}
.cr .cr-it.on{background:#EFEBE6;color:#1E1E1E;font-weight:500}
.cr .cr-it.ia .ms{color:#BC2D29}
.cr[data-interactivo="1"] .cr-it,.cr[data-interactivo="1"] .cr-click{cursor:pointer}
.cr .cr-it:hover{background:#F2EEEA}
.cr .cr-tag{margin-top:auto;font-size:10.5px;color:#ABA197;padding:8px;line-height:1.35}
.cr .cr-main{flex:1;min-width:0;display:flex;flex-direction:column}
.cr .cr-top{height:44px;flex:none;display:flex;align-items:center;gap:8px;padding:0 16px;border-bottom:1px solid #EFEBE6;font-size:13px}
.cr .cr-top .ms{font-size:17px;color:#857B72}
.cr .cr-top b{font-weight:600}
.cr .cr-top .gris{color:#857B72}
.cr .cr-top .back{border:none;background:#F3F0EC;border-radius:6px;height:24px;padding:0 8px;font:500 11.5px Rubik,sans-serif;color:#574E48}
.cr .cr-ops{margin-left:auto;display:flex;gap:14px;font-size:12px;color:#857B72}
.cr .cr-body{flex:1;min-height:0;overflow:hidden;position:relative}
.cr .cr-vb{display:flex;align-items:center;gap:8px;height:38px;padding:0 16px;font-size:12px;color:#574E48;border-bottom:1px solid #F3F0EC}
.cr .cr-vb .ms{font-size:15px;color:#857B72}
.cr .cr-vb .n{color:#ABA197}
.cr .cr-tb{width:100%;border-collapse:collapse;font-size:12.5px}
.cr .cr-tb th{font-size:11.5px;font-weight:400;color:#857B72;text-align:left;padding:7px 12px;border-bottom:1px solid #EFEBE6;border-right:1px solid #F3F0EC;white-space:nowrap}
.cr .cr-tb td{padding:0 12px;height:36px;border-bottom:1px solid #F3F0EC;border-right:1px solid #F3F0EC;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:230px}
.cr .cr-tb tr.cr-click:hover td{background:#FAF8F6}
.cr .cr-av{display:inline-flex;align-items:center;justify-content:center;flex:none;width:18px;height:18px;border-radius:5px;background:#EFEBE6;color:#574E48;font-size:10px;font-weight:700;vertical-align:-4px;margin-right:7px}
.cr .cr-pe{border-radius:50%;background:#E3DCD4}
.cr .cr-chip{display:inline-block;padding:1px 7px;border-radius:5px;background:#F3F0EC;color:#574E48;font-size:11.5px;white-space:nowrap}
.cr .cr-rol{display:inline-block;padding:1px 7px;border-radius:5px;font-size:11px;font-weight:600}
.cr .cr-rol.Decide{background:#BC2D29;color:#FFFFFF}
.cr .cr-rol.Evalúa{background:#F8E5E2;color:#7A1217}
.cr .cr-rol.Influye,.cr .cr-rol.Usa{background:#F1EEEA;color:#574E48}
.cr .cr-kb{display:flex;gap:6px;padding:8px 8px;height:100%}
.cr .cr-col{flex:1;min-width:0;display:flex;flex-direction:column;gap:6px;background:#FAF8F6;border-radius:10px;padding:8px 5px}
.cr .cr-ch{display:flex;align-items:center;gap:6px;padding:0 4px 4px;font-size:12px;white-space:nowrap}
.cr .cr-st{padding:1px 7px;border-radius:5px;background:#EFEBE6;color:#3A332E;font-weight:500}
.cr .cr-col.fin .cr-st{background:#E6F2EA;color:#2F7D4A}
.cr .cr-ch .n{color:#ABA197}
.cr .cr-ch .s{margin-left:auto;color:#857B72;font-size:11px}
.cr .cr-cd{background:#FFFFFF;border:1px solid #ECE7E1;border-radius:9px;padding:7px 9px;display:flex;flex-direction:column;gap:4px;transition:box-shadow .15s,transform .12s}
.cr[data-interactivo="1"] .cr-cd:hover{box-shadow:0 4px 12px rgba(30,30,30,.08)}
.cr[data-interactivo="1"] .cr-cd:active{transform:scale(.97)}
.cr .cr-cn{font-size:12px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cr .cr-cl{display:flex;align-items:center;gap:6px;font-size:11px;color:#574E48;white-space:nowrap;overflow:hidden}
.cr .cr-cl .ms{font-size:13px;color:#ABA197}
.cr .cr-cl b{font-weight:600;color:#1E1E1E}
.cr .cr-cf{display:flex;align-items:center;justify-content:space-between;font-size:10.5px;color:#857B72}
.cr .cr-es{padding:1px 6px;border-radius:5px;background:#FFF1D6;color:#8A5A00;font-weight:600}
.cr .cr-fi{display:flex;height:100%}
.cr .cr-fl{width:290px;flex:none;border-right:1px solid #EFEBE6;padding:14px 16px;overflow:hidden}
.cr .cr-fh{display:flex;align-items:center;gap:10px;margin-bottom:12px}
.cr .cr-fh i{font-style:normal;width:34px;height:34px;border-radius:8px;background:#1E1E1E;color:#FFFFFF;font-size:15px;font-weight:700;display:flex;align-items:center;justify-content:center}
.cr .cr-fh b{font-size:15px;display:block}
.cr .cr-fh span{font-size:11.5px;color:#857B72}
.cr .cr-fd{display:flex;align-items:center;gap:8px;font-size:12px;padding:4px 0}
.cr .cr-fd .k{width:96px;flex:none;color:#857B72;display:flex;align-items:center;gap:6px}
.cr .cr-fd .k .ms{font-size:14px}
.cr .cr-ft{font-size:11px;color:#857B72;font-weight:500;margin:12px 0 6px;display:flex;justify-content:space-between}
.cr .cr-pp{display:flex;align-items:center;gap:8px;padding:4px 0;font-size:12px}
.cr .cr-pp .nm{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cr .cr-pp .nm small{color:#857B72;font-size:11px;margin-left:4px}
.cr .cr-fr{flex:1;min-width:0;display:flex;flex-direction:column}
.cr .cr-tabs{display:flex;gap:4px;padding:0 14px;border-bottom:1px solid #EFEBE6;height:38px;align-items:flex-end}
.cr .cr-tab{border:none;background:none;font:500 12px Rubik,sans-serif;color:#857B72;padding:0 8px 9px;border-bottom:2px solid transparent;display:flex;align-items:center;gap:5px}
.cr .cr-tab .ms{font-size:15px}
.cr .cr-tab.on{color:#1E1E1E;border-bottom-color:#1E1E1E}
.cr .cr-tl{padding:12px 18px;overflow:hidden}
.cr .cr-ev{display:flex;gap:10px;padding:0 0 12px;position:relative}
.cr .cr-ev:before{content:"";position:absolute;left:12px;top:26px;bottom:0;width:1px;background:#EFEBE6}
.cr .cr-ev:last-child:before{display:none}
.cr .cr-ei{flex:none;width:25px;height:25px;border-radius:50%;background:#F3F0EC;display:flex;align-items:center;justify-content:center}
.cr .cr-ei .ms{font-size:14px;color:#574E48}
.cr .cr-ev.ia .cr-ei{background:#F8E5E2}
.cr .cr-ev.ia .cr-ei .ms{color:#BC2D29}
.cr .cr-et{font-size:12.5px;font-weight:500;display:flex;gap:8px}
.cr .cr-et span{margin-left:auto;font-size:11px;color:#ABA197;font-weight:400;white-space:nowrap}
.cr .cr-ex{font-size:12px;color:#574E48;line-height:1.4;margin-top:2px}
.cr .cr-ml{display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid #F3F0EC;font-size:12.5px}
.cr .cr-ml .de{width:150px;flex:none;color:#574E48;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cr .cr-ml .as{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cr .cr-ml .fe{color:#ABA197;font-size:11px;white-space:nowrap}
.cr .cr-ck{flex:none;width:15px;height:15px;border-radius:50%;border:1.5px solid #C9C1B7}
.cr .cr-ck.ok{background:#2F7D4A;border-color:#2F7D4A}
.cr .cr-db{padding:14px 16px;display:flex;flex-direction:column;gap:12px;height:100%}
.cr .cr-kp{display:flex;gap:10px}
.cr .cr-k{flex:1;border:1px solid #EFEBE6;border-radius:10px;padding:10px 12px}
.cr .cr-k .t{font-size:11.5px;color:#857B72}
.cr .cr-k .v{font-size:24px;font-weight:700;letter-spacing:-.02em;margin-top:4px}
.cr .cr-k .s{font-size:11px;color:#857B72;margin-top:2px}
.cr .cr-dg{display:flex;gap:10px;flex:1;min-height:0}
.cr .cr-g{border:1px solid #EFEBE6;border-radius:10px;padding:10px 12px;display:flex;flex-direction:column;min-width:0}
.cr .cr-gt{font-size:12px;font-weight:600;margin-bottom:8px}
.cr .cr-bars{flex:1;min-height:0;display:flex;gap:14px;align-items:stretch;padding:4px 6px 0}
.cr .cr-bc{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:5px;min-width:0}
.cr .cr-bc .b{width:70%;border-radius:5px 5px 0 0;background:#E3B3B0;max-height:calc(100% - 40px)}
.cr .cr-bc .b.on{background:#BC2D29}
.cr .cr-bc .v{font-size:12px;font-weight:600}
.cr .cr-bc .l{font-size:11px;color:#857B72;white-space:nowrap}
.cr .cr-wf{display:flex;height:100%}
.cr .cr-wl{width:260px;flex:none;border-right:1px solid #EFEBE6;padding:10px}
.cr .cr-wi{display:flex;flex-direction:column;gap:3px;width:100%;border:none;background:none;text-align:left;padding:9px 10px;border-radius:8px;font-family:inherit;color:#1E1E1E}
.cr .cr-wi.on{background:#F3F0EC}
.cr .cr-wi b{font-size:12.5px;font-weight:600;display:flex;align-items:center;gap:6px}
.cr .cr-wi span{font-size:11.5px;color:#857B72;line-height:1.35}
.cr .cr-on{margin-left:auto;font-size:10.5px;font-weight:600;color:#2F7D4A;background:#E6F2EA;padding:1px 6px;border-radius:5px}
.cr .cr-wd{flex:1;min-width:0;background:#FAF8F6;background-image:radial-gradient(#E6E0D9 1px,transparent 1px);background-size:16px 16px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:10px}
.cr .cr-nd{width:330px;background:#FFFFFF;border:1px solid #E6E0D9;border-radius:10px;padding:8px 12px;display:flex;gap:10px;align-items:center}
.cr .cr-nd .ms{flex:none;width:28px;height:28px;border-radius:7px;background:#F3F0EC;color:#574E48;font-size:16px;display:flex;align-items:center;justify-content:center}
.cr .cr-nd.ia{border-color:#E3B3B0}
.cr .cr-nd.ia .ms{background:#F8E5E2;color:#BC2D29}
.cr .cr-nd.disparador .ms{background:#1E1E1E;color:#FFFFFF}
.cr .cr-nd small{display:block;font-size:10px;color:#ABA197;text-transform:uppercase;letter-spacing:.08em}
.cr .cr-nd b{display:block;font-size:12.5px;font-weight:600}
.cr .cr-nd span{display:block;font-size:11.5px;color:#574E48;line-height:1.3}
.cr .cr-ln{width:1px;height:14px;background:#C9C1B7}
.cr .cr-ia{display:flex;flex-direction:column;height:100%}
.cr .cr-msgs{flex:1;min-height:0;overflow:hidden;padding:14px 22px;display:flex;flex-direction:column;gap:10px;justify-content:flex-end}
.cr .cr-u{align-self:flex-end;background:#F3F0EC;border-radius:12px 12px 4px 12px;padding:8px 12px;font-size:12.5px;max-width:70%}
.cr .cr-a{display:flex;gap:9px;align-items:flex-start;max-width:92%}
.cr .cr-a>.ms{flex:none;font-size:18px;color:#BC2D29;margin-top:2px}
.cr .cr-a .tx{font-size:12.5px;line-height:1.5}
.cr .cr-a .cr-tb{margin-top:6px;border:1px solid #EFEBE6;border-radius:8px}
.cr .cr-a .cr-tb td{height:30px}
.cr .cr-sg{display:flex;flex-wrap:wrap;gap:6px;padding:10px 22px 14px;border-top:1px solid #F3F0EC}
.cr .cr-q{border:1px solid #E6E0D9;background:#FFFFFF;border-radius:999px;height:28px;padding:0 12px;font:400 12px Rubik,sans-serif;color:#574E48;display:inline-flex;align-items:center;gap:6px}
.cr .cr-q .ms{font-size:14px;color:#BC2D29}
.cr .cr-q.usada{opacity:.45}
.cr .entra{animation:crIn .28s cubic-bezier(.22,1,.36,1)}
@keyframes crIn{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.cr *{animation:none!important;transition:none!important}}
@media print{.cr *{animation:none!important;transition:none!important}.cr{box-shadow:none}}
"""

JS_CRM = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
if (window.CrmEA) { window.CrmEA(raiz); return; }
var QUIETO = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function num(v){ return String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }
function k(v){ return num(v) + ' K€'; }
function ini(s){ return esc(s.split(/\s+/).filter(function(w){ return w.length > 2 || /^[A-ZÁÉÍÓÚ]/.test(w); }).slice(0, 2).map(function(w){ return w[0].toUpperCase(); }).join('')); }

function iniciar(root){
  var bin = atob(root.dataset.datos), by = new Uint8Array(bin.length);
  for (var q = 0; q < bin.length; q++) by[q] = bin.charCodeAt(q);
  var D = JSON.parse(new TextDecoder('utf-8').decode(by)), INT = root.dataset.interactivo === '1';
  var EMP = {}; D.empresas.forEach(function(e){ EMP[e.id] = e; });
  var st = {vista: D.vista, ficha: null, tab: 0, wf: 0, chat: [0]};
  var NAV = [['ia', 'auto_awesome', 'Pregunta a la IA'], null, ['empresas', 'apartment', 'Empresas'], ['personas', 'person', 'Personas'],
             ['pipeline', 'target', 'Oportunidades'], ['tareas', 'task_alt', 'Tareas'], ['dashboard', 'monitoring', 'Dashboards'], ['workflows', 'account_tree', 'Workflows']];
  root.innerHTML = '<div class="cr-sb"><div class="cr-ws"><i>' + esc(D.espacio.inicial) + '</i>' + esc(D.espacio.nombre) + '</div>' +
    '<button class="cr-it"><span class="ms">search</span>Buscar</button>' +
    NAV.map(function(n){ return n ? '<button class="cr-it' + (n[0] === 'ia' ? ' ia' : '') + '" data-v="' + n[0] + '"><span class="ms">' + n[1] + '</span>' + esc(n[2]) + '</button>' : '<div class="cr-sec">Espacio de trabajo</div>'; }).join('') +
    '<div class="cr-tag">' + esc(D.etiqueta) + '</div></div><div class="cr-main"><div class="cr-top"></div><div class="cr-body"></div></div>';
  var $ = function(s){ return root.querySelector(s); };
  function estancada(o){ return o.etapa < D.etapas.length - 1 && o.dias > D.etapas[o.etapa].limite; }
  function top(icono, titulo, n, ops, atras){
    return (atras ? '<button class="back cr-click" data-atras="1">‹ ' + esc(atras) + '</button><span class="gris">/</span>' : '<span class="ms">' + icono + '</span>') +
      '<b>' + esc(titulo) + '</b>' + (n != null ? '<span class="gris">· ' + n + '</span>' : '') + (ops ? '<div class="cr-ops"><span>Filtro</span><span>Orden</span><span>Opciones</span></div>' : '');
  }
  function vEmpresas(){
    return '<div class="cr-vb"><span class="ms">table_chart</span>Todas las empresas <span class="n">· ' + D.empresas.length + '</span></div><table class="cr-tb"><tr><th>Empresa</th><th>Segmento</th><th>Región</th><th>Responsable</th><th>Fuente de la cuenta</th><th>Oportunidades</th></tr>' +
      D.empresas.map(function(e){ var os = D.ops.filter(function(o){ return o.empresa === e.id; });
        return '<tr class="cr-click" data-emp="' + esc(e.id) + '"><td><span class="cr-av">' + ini(e.nombre) + '</span><span style="font-weight:500">' + esc(e.nombre) + '</span></td><td><span class="cr-chip">' + esc(e.segmento) + '</span></td><td>' + esc(e.region) + '</td><td><span class="cr-av cr-pe">' + esc(e.responsable) + '</span></td><td>' + esc(e.fuente) + '</td><td>' + os.map(function(o){ return '<span class="cr-chip">' + esc(D.etapas[o.etapa].nombre) + '</span>'; }).join(' ') + '</td></tr>'; }).join('') + '</table>';
  }
  function vPersonas(){
    var ps = []; D.empresas.forEach(function(e){ (e.personas || []).forEach(function(p){ ps.push([p, e]); }); });
    return '<div class="cr-vb"><span class="ms">table_chart</span>Todas las personas <span class="n">· ' + ps.length + '</span></div><table class="cr-tb"><tr><th>Nombre</th><th>Cargo</th><th>Empresa</th><th>Papel en la compra</th></tr>' +
      ps.slice(0, 11).map(function(x){ return '<tr class="cr-click" data-emp="' + esc(x[1].id) + '"><td><span class="cr-av cr-pe">' + ini(x[0].nombre) + '</span>' + esc(x[0].nombre) + '</td><td>' + esc(x[0].cargo) + '</td><td><span class="cr-av">' + ini(x[1].nombre) + '</span>' + esc(x[1].nombre) + '</td><td><span class="cr-rol ' + esc(x[0].rol) + '">' + esc(x[0].rol) + '</span></td></tr>'; }).join('') + '</table>';
  }
  function vPipeline(){
    return '<div class="cr-vb"><span class="ms">filter_alt</span>Pipeline de ventas <span class="n">· ' + D.ops.length + '</span></div><div class="cr-kb" style="height:calc(100% - 38px)">' + D.etapas.map(function(e, j){
      var os = D.ops.filter(function(o){ return o.etapa === j; }), s = os.reduce(function(a, o){ return a + o.importe; }, 0);
      return '<div class="cr-col' + (j === D.etapas.length - 1 ? ' fin' : '') + '"><div class="cr-ch"><span class="cr-st">' + esc(e.nombre) + '</span><span class="n">' + os.length + '</span><span class="s">' + k(s) + '</span></div>' +
        os.map(function(o){ var em = EMP[o.empresa];
          return '<div class="cr-cd cr-click" data-emp="' + esc(o.empresa) + '"><div class="cr-cn">' + esc(o.nombre) + '</div><div class="cr-cl"><span class="cr-av">' + ini(em.nombre) + '</span>' + esc(em.nombre) + '</div>' +
            '<div class="cr-cl"><span class="ms">payments</span><b>' + k(o.importe) + '</b></div>' +
            '<div class="cr-cf"><span class="cr-av cr-pe">' + esc(o.responsable) + '</span>' + (estancada(o) ? '<span class="cr-es">Estancada · ' + o.dias + ' d</span>' : (j < D.etapas.length - 1 ? '<span>' + o.dias + ' días en etapa</span>' : '<span>Ganada</span>')) + '</div></div>'; }).join('') + '</div>'; }).join('') + '</div>';
  }
  function vFicha(){
    var e = EMP[st.ficha], os = D.ops.filter(function(o){ return o.empresa === e.id; });
    var h = '<div class="cr-fi"><div class="cr-fl"><div class="cr-fh"><i>' + ini(e.nombre) + '</i><div><b>' + esc(e.nombre) + '</b><span>' + esc(e.segmento) + ' · ' + esc(e.region) + '</span></div></div>' +
      [['person', 'Responsable', '<span class="cr-av cr-pe">' + esc(e.responsable) + '</span>'], ['travel_explore', 'Fuente', esc(e.fuente)], ['location_on', 'Región', esc(e.region)]].map(function(f){ return '<div class="cr-fd"><span class="k"><span class="ms">' + f[0] + '</span>' + f[1] + '</span><span>' + f[2] + '</span></div>'; }).join('') +
      '<div class="cr-ft"><span>Personas</span><span>' + (e.personas || []).length + '</span></div>' + (e.personas || []).map(function(p){ return '<div class="cr-pp"><span class="cr-av cr-pe">' + ini(p.nombre) + '</span><span class="nm">' + esc(p.nombre) + '<small>' + esc(p.cargo) + '</small></span><span class="cr-rol ' + esc(p.rol) + '">' + esc(p.rol) + '</span></div>'; }).join('') +
      '<div class="cr-ft"><span>Oportunidades</span><span>' + os.length + '</span></div>' + os.map(function(o){ return '<div class="cr-pp"><span class="nm">' + esc(o.nombre) + '</span><span class="cr-chip">' + esc(D.etapas[o.etapa].nombre) + '</span></div>'; }).join('') + '</div>';
    var T = [['history', 'Cronología', e.cronologia || []], ['mail', 'Correos', e.correos || []], ['task_alt', 'Tareas', e.tareas || []]];
    h += '<div class="cr-fr"><div class="cr-tabs">' + T.map(function(t, j){ return '<button class="cr-tab cr-click' + (j === st.tab ? ' on' : '') + '" data-tab="' + j + '"><span class="ms">' + t[0] + '</span>' + t[1] + ' <span style="color:#ABA197">' + t[2].length + '</span></button>'; }).join('') + '</div><div class="cr-tl">';
    if (st.tab === 0) h += e.cronologia.map(function(c){ return '<div class="cr-ev' + (c.ia ? ' ia' : '') + '"><span class="cr-ei"><span class="ms">' + c.icono + '</span></span><div style="flex:1;min-width:0"><div class="cr-et">' + esc(c.titulo) + '<span>' + esc(c.fecha) + '</span></div>' + (c.texto ? '<div class="cr-ex">' + esc(c.texto) + '</div>' : '') + '</div></div>'; }).join('');
    else if (st.tab === 1) h += e.correos.map(function(m){ return '<div class="cr-ml"><span class="cr-av cr-pe">' + ini(m.de) + '</span><span class="de">' + esc(m.de) + '</span><span class="as">' + esc(m.asunto) + '</span><span class="fe">' + esc(m.fecha) + '</span></div>'; }).join('');
    else h += e.tareas.map(function(t){ return '<div class="cr-ml"><span class="cr-ck' + (t.hecha ? ' ok' : '') + '"></span><span class="as">' + esc(t.texto) + '</span><span class="fe">' + esc(t.fecha) + '</span></div>'; }).join('');
    return h + '</div></div></div>';
  }
  function vTareas(){
    var ts = []; D.empresas.forEach(function(e){ (e.tareas || []).forEach(function(t){ ts.push([t, e]); }); });
    ts.sort(function(a, b){ return (a[0].hecha ? 1 : 0) - (b[0].hecha ? 1 : 0); });
    return '<div class="cr-vb"><span class="ms">task_alt</span>Mis tareas <span class="n">· ' + ts.filter(function(t){ return !t[0].hecha; }).length + ' abiertas</span></div><div style="padding:4px 18px">' +
      ts.slice(0, 10).map(function(x){ return '<div class="cr-ml cr-click" data-emp="' + esc(x[1].id) + '"><span class="cr-ck' + (x[0].hecha ? ' ok' : '') + '"></span><span class="as">' + esc(x[0].texto) + '</span><span class="cr-chip"><span class="cr-av" style="margin-right:5px;width:14px;height:14px;font-size:8px;vertical-align:-2px">' + ini(x[1].nombre) + '</span>' + esc(x[1].nombre) + '</span><span class="fe">' + esc(x[0].fecha) + '</span></div>'; }).join('') + '</div>';
  }
  function vDashboard(){
    var E2 = D.etapas.slice(0, -1), sumas = E2.map(function(e, j){ return D.ops.filter(function(o){ return o.etapa === j; }).reduce(function(a, o){ return a + o.importe; }, 0); });
    var mx = Math.max.apply(null, sumas) || 1, bw = 100 / E2.length;
    var barras = '<div class="cr-bars">' + sumas.map(function(s, j){ return '<div class="cr-bc"><span class="v">' + num(s) + '</span><div class="b' + (j === 3 ? ' on' : '') + '" style="height:' + (s / mx * 100).toFixed(1) + '%"></div><span class="l">' + esc(E2[j].nombre) + '</span></div>'; }).join('') + '</div>';
    var riesgo = D.ops.filter(estancada);
    return '<div class="cr-db"><div class="cr-kp">' + D.dashboard.kpis.map(function(x){ return '<div class="cr-k"><div class="t">' + esc(x[0]) + '</div><div class="v">' + esc(x[1]) + '</div><div class="s">' + esc(x[2]) + '</div></div>'; }).join('') + '</div>' +
      '<div class="cr-dg"><div class="cr-g" style="flex:1"><div class="cr-gt">Pipeline abierto por etapa (K€)</div>' + barras + '</div>' +
      '<div class="cr-g" style="flex:1.15"><div class="cr-gt">Oportunidades en riesgo · ' + riesgo.length + '</div><table class="cr-tb"><tr><th>Oportunidad</th><th>Etapa</th><th>Importe</th><th>Sin avanzar</th></tr>' +
      riesgo.map(function(o){ return '<tr class="cr-click" data-emp="' + esc(o.empresa) + '"><td>' + esc(o.nombre) + '</td><td><span class="cr-chip">' + esc(D.etapas[o.etapa].nombre) + '</span></td><td>' + k(o.importe) + '</td><td><span class="cr-es">' + o.dias + ' días</span></td></tr>'; }).join('') + '</table></div></div></div>';
  }
  function vWorkflows(){
    var w = D.workflows[st.wf];
    return '<div class="cr-wf"><div class="cr-wl">' + D.workflows.map(function(x, j){ return '<button class="cr-wi cr-click' + (j === st.wf ? ' on' : '') + '" data-wf="' + j + '"><b>' + esc(x.nombre) + (x.activo ? '<span class="cr-on">Activo</span>' : '') + '</b><span>' + esc(x.descripcion) + '</span></button>'; }).join('') + '</div>' +
      '<div class="cr-wd">' + w.pasos.map(function(p, j){ var tipo = {disparador: 'Disparador', accion: 'Acción', ia: 'Agente de IA', filtro: 'Filtro'}[p.tipo] || p.tipo;
        return (j ? '<div class="cr-ln"></div>' : '') + '<div class="cr-nd ' + esc(p.tipo) + '"><span class="ms">' + p.icono + '</span><div><small>' + tipo + '</small><b>' + esc(p.titulo) + '</b><span>' + esc(p.texto) + '</span></div></div>'; }).join('') + '</div></div>';
  }
  function respuesta(j){
    var p = D.preguntas[j];
    return '<div class="cr-u">' + esc(p.pregunta) + '</div><div class="cr-a"><span class="ms">auto_awesome</span><div><div class="tx">' + esc(p.respuesta) + '</div>' +
      (p.filas ? '<table class="cr-tb">' + (p.columnas ? '<tr>' + p.columnas.map(function(c){ return '<th>' + esc(c) + '</th>'; }).join('') + '</tr>' : '') + p.filas.map(function(f){ return '<tr>' + f.map(function(c){ return '<td>' + esc(c) + '</td>'; }).join('') + '</tr>'; }).join('') + '</table>' : '') + '</div></div>';
  }
  function vIA(){
    return '<div class="cr-ia"><div class="cr-msgs">' + st.chat.slice(-2).map(respuesta).join('') + '</div><div class="cr-sg">' +
      D.preguntas.map(function(p, j){ return '<button class="cr-q cr-click' + (st.chat.indexOf(j) >= 0 ? ' usada' : '') + '" data-q="' + j + '"><span class="ms">auto_awesome</span>' + esc(p.pregunta) + '</button>'; }).join('') + '</div></div>';
  }
  function render(anim){
    var v = st.vista, T = $('.cr-top'), B = $('.cr-body');
    root.querySelectorAll('.cr-it[data-v]').forEach(function(b){ b.classList.toggle('on', b.dataset.v === (v === 'ficha' ? 'empresas' : v)); });
    var cfg = {empresas: ['apartment', 'Empresas', D.empresas.length, 1], personas: ['person', 'Personas', null, 1], pipeline: ['target', 'Oportunidades', D.ops.length, 1],
               tareas: ['task_alt', 'Tareas', null, 0], dashboard: ['monitoring', 'Dashboard comercial', null, 0], workflows: ['account_tree', 'Workflows', D.workflows.length, 0], ia: ['auto_awesome', 'Pregunta a la IA', null, 0]}[v];
    T.innerHTML = v === 'ficha' ? top('', EMP[st.ficha].nombre, null, 0, st.volver === 'pipeline' ? 'Oportunidades' : 'Empresas') : top(cfg[0], cfg[1], cfg[2], cfg[3]);
    B.innerHTML = {empresas: vEmpresas, personas: vPersonas, pipeline: vPipeline, ficha: vFicha, tareas: vTareas, dashboard: vDashboard, workflows: vWorkflows, ia: vIA}[v]();
    if (anim && !QUIETO) { B.classList.remove('entra'); void B.offsetWidth; B.classList.add('entra'); }
    if (!INT) return;
    root.querySelectorAll('.cr-main [data-emp]').forEach(function(x){ x.onclick = function(){ st.volver = st.vista === 'ficha' ? st.volver : st.vista; st.ficha = x.dataset.emp; st.tab = 0; st.vista = 'ficha'; render(true); }; });
    var at = root.querySelector('[data-atras]'); if (at) at.onclick = function(){ st.vista = st.volver || 'empresas'; render(true); };
    root.querySelectorAll('[data-tab]').forEach(function(x){ x.onclick = function(){ st.tab = +x.dataset.tab; render(false); }; });
    root.querySelectorAll('[data-wf]').forEach(function(x){ x.onclick = function(){ st.wf = +x.dataset.wf; render(false); }; });
    root.querySelectorAll('[data-q]').forEach(function(x){ x.onclick = function(){ st.chat.push(+x.dataset.q); render(false); var m = root.querySelector('.cr-msgs'); if (!QUIETO) { m.classList.add('entra'); } }; });
  }
  render(false);
  if (!INT) return;
  root.querySelectorAll('.cr-it[data-v]').forEach(function(b){ b.onclick = function(){ st.vista = b.dataset.v; render(true); }; });
}
window.CrmEA = iniciar;
iniciar(raiz);
})();
"""


# ====================================================================================================================
# mercado_dos_caminos: la plantilla de mercado funcionando (top-down y bottom-up), con su revisión en directo
# ====================================================================================================================

_CONFIANZAS = ("publicado", "estimacion", "hipotesis", "sin")


def mercado_dos_caminos(arriba, abajo, unidad="M€", etiqueta="", tolerancia=(25, 50), interactivo=False, W=1152, H=470,
                        ancho_centro=300):
    """La plantilla de dimensionamiento funcionando: a un lado el top-down (del mercado total a lo alcanzable, filtro a
    filtro) y al otro el bottom-up (de las cuentas al mercado); en el centro, si los dos caminos se encuentran y la
    revisión de la plantilla, que salta en directo (cifras sin fuente, filtros que faltan, cuota poco creíble, más
    cuentas de las que se pueden atender, caminos que no se encuentran). En una sesión, cada supuesto se mueve con
    − y + y su nivel de confianza cambia con un clic; «Restablecer» vuelve al ejemplo. En el PDF sale el ejemplo.

    arriba, abajo: dict(titulo, sub, escala=1, filas=[...]). escala pasa el valor del camino a `unidad` (1e-6 si el
        camino calcula en euros y la unidad es M€). Filas, en orden de cálculo:
        - dict(tipo="base", nombre, valor, unidad="", paso, min, max, fuente, confianza): la primera, el punto de partida;
        - dict(tipo="filtro", ...): un porcentaje que se queda (también reduce las cuentas);
        - dict(tipo="factor", ..., unidad): multiplica el valor (precio, hectáreas), no las cuentas;
        - dict(tipo="resultado", nombre): el valor acumulado en `unidad`; el último de cada camino es el que se compara;
        - dict(tipo="limite", ..., ok, mal): un tope para las cuentas que salen (base por filtros); ok y mal admiten
          {n} (cuentas) y {lim} (el tope).
        Cualquier fila con valor admite alerta=dict(si=">"|">="|"<"|"<=", umbral, ok, mal) ({v}, el valor).
        confianza: "publicado", "estimacion", "hipotesis" o "sin" (sin fuente).
    tolerancia: (ok, aviso) en % de diferencia entre los dos caminos. etiqueta: rótulo del ejemplo inventado.
    Cuándo usarla: enseñar una plantilla de mercado en directo y por qué se cruzan los dos caminos.
    Cuándo no: una cifra de mercado ya cerrada (ea_elementos.dimensionamiento) o sin sesión en directo."""
    for c in (arriba, abajo):
        fs = c["filas"]
        if not fs or fs[0]["tipo"] != "base":
            raise ValueError(f"Camino «{c['titulo']}»: la primera fila es la base")
        if not any(f["tipo"] == "resultado" for f in fs):
            raise ValueError(f"Camino «{c['titulo']}»: falta una fila de resultado")
        for f in fs:
            if f["tipo"] not in ("base", "filtro", "factor", "resultado", "limite"):
                raise ValueError(f"Fila «{f.get('nombre')}»: tipo no válido")
            if f["tipo"] != "resultado" and f.get("confianza", "publicado") not in _CONFIANZAS:
                raise ValueError(f"Fila «{f['nombre']}»: confianza no válida")
    datos = dict(caminos=[arriba, abajo], unidad=unidad, etiqueta=etiqueta, tol=list(tolerancia), wc=ancho_centro)
    return (f'<style>{CSS_MC}</style><div class="mc" data-interactivo="{1 if interactivo else 0}" '
            f'data-datos="{_b64(json.dumps(datos, ensure_ascii=False))}" style="width:{W}px;height:{H}px"></div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_MC)}"></script>')


CSS_MC = """
.mc{position:relative;flex:none;box-sizing:border-box;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E;background:#F5F3F0;border-radius:20px;display:flex;gap:12px;padding:14px}
.mc .mc-p{box-sizing:border-box;background:#FFFFFF;border-radius:16px;box-shadow:0 1px 2px rgba(30,30,30,.05),0 0 0 1px rgba(30,30,30,.03)}
.mc .mc-cam{flex:1;min-width:0;display:flex;flex-direction:column;padding:12px 14px 10px}
.mc .mc-cab{display:flex;align-items:baseline;gap:10px;padding-bottom:8px;border-bottom:1px solid #ECE7E1}
.mc .mc-h{font-size:17px;font-weight:700;letter-spacing:-.015em}
.mc .mc-sb{font-size:11.5px;color:#857B72}
.mc .mc-filas{flex:1;display:flex;flex-direction:column}
.mc .mc-r{flex:1 1 0;min-height:0;display:flex;align-items:center;gap:10px;border-bottom:1px solid #F3F0EC}
.mc .mc-r:last-child{border-bottom:none}
.mc .mc-in{flex:1;min-width:0}
.mc .mc-t{font-size:13px;font-weight:600;line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mc .mc-s{display:flex;align-items:center;gap:6px;margin-top:3px;min-width:0}
.mc .mc-fu{font-size:11px;color:#857B72;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mc .mc-cf{flex:none;font-family:inherit;font-size:10px;font-weight:600;letter-spacing:.02em;padding:1px 6px;border-radius:5px;border:1px solid transparent;background:#F1EEEA;color:#574E48;line-height:1.35}
.mc[data-interactivo="1"] .mc-cf{cursor:pointer}
.mc .mc-cf.publicado{background:#3A332E;color:#FFFFFF}
.mc .mc-cf.estimacion{background:#F1EEEA;color:#574E48}
.mc .mc-cf.hipotesis{background:#FFFFFF;color:#574E48;border:1px dashed #ABA197}
.mc .mc-cf.sin{background:#F8E5E2;color:#A3201E;border-color:#E3B3B0}
.mc .mc-st{flex:none;display:flex;align-items:center;gap:4px}
.mc .mc-op{font-size:12px;color:#ABA197;width:12px;text-align:right}
.mc .mc-b{width:22px;height:22px;border-radius:7px;border:none;background:#F1EEEA;color:#574E48;font-family:inherit;font-size:15px;line-height:1;padding:0;cursor:pointer;transition:background .15s,transform .1s}
.mc .mc-b:active{transform:scale(.92);background:#E6E0D9}
.mc .mc-b[disabled]{opacity:.35;pointer-events:none}
.mc[data-interactivo="0"] .mc-b{visibility:hidden}
.mc .mc-val{min-width:68px;text-align:center;font-size:13.5px;font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap;transition:color .2s}
.mc .mc-r.mal .mc-val{color:#A3201E}
.mc .mc-r.res{flex:0 0 auto;padding:7px 10px;margin:4px 0;border-radius:9px;background:#FAF8F6;border-bottom:none;justify-content:space-between}
.mc .mc-r.res .mc-t{font-size:12px;font-weight:500;color:#574E48}
.mc .mc-rv{font-size:14px;font-weight:700;font-variant-numeric:tabular-nums;white-space:nowrap}
.mc .mc-r.som{background:#F8E5E2}
.mc .mc-r.som .mc-t{color:#7A1217;font-weight:600}
.mc .mc-r.som .mc-rv{color:#BC2D29;font-size:16px}
.mc .mc-r.limite{border:1px dashed #DCD6CC;border-radius:9px;padding:0 10px;margin-top:4px;flex:0 0 46px}
.mc .mc-r.limite.mal{border-color:#E3B3B0;background:#FDF6F5}
.mc .mc-cen{flex:none;display:flex;flex-direction:column;gap:12px}
.mc .mc-ej{font-size:11px;color:#857B72;display:flex;align-items:center;gap:6px;padding:2px 4px 0}
.mc .mc-ej:before{content:"";width:6px;height:6px;border-radius:50%;background:#C9C1B7;flex:none}
.mc .mc-bx{padding:12px 14px}
.mc .mc-bt{font-size:11px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#857B72;margin-bottom:10px}
.mc .mc-bar{margin-bottom:9px}
.mc .mc-bl{display:flex;justify-content:space-between;font-size:12px;color:#574E48;margin-bottom:4px}
.mc .mc-bl span:last-child{font-weight:700;color:#1E1E1E;font-variant-numeric:tabular-nums}
.mc .mc-tr{height:10px;border-radius:5px;background:#F1EEEA;overflow:hidden}
.mc .mc-fi{height:100%;border-radius:5px;background:#3A332E;transition:width .45s cubic-bezier(.22,1,.36,1)}
.mc .mc-est{display:flex;align-items:center;gap:7px;margin-top:12px;padding:8px 10px;border-radius:10px;font-size:12.5px;font-weight:600;line-height:1.3}
.mc .mc-est .ms,.mc .mc-ck .ms{font-size:18px;text-transform:none;letter-spacing:0;flex:none}
.mc .ok{color:#2F7D4A}.mc .av{color:#8A5A00}.mc .mal{color:#A3201E}
.mc .mc-est.ok{background:#E6F2EA}.mc .mc-est.av{background:#FFF1D6}.mc .mc-est.mal{background:#F8E5E2}
.mc .mc-rev{flex:1;display:flex;flex-direction:column;min-height:0}
.mc .mc-cks{flex:1;display:flex;flex-direction:column;justify-content:space-between}
.mc .mc-ck{display:flex;align-items:flex-start;gap:7px;font-size:12px;line-height:1.3}
.mc .mc-ck .mc-ct{color:#1E1E1E;padding-top:1px}
.mc .mc-ck.mal .mc-ct{color:#A3201E;font-weight:600}
.mc .mc-ck.cambia{animation:mcIn .4s cubic-bezier(.22,1,.36,1)}
@keyframes mcIn{from{opacity:.2;transform:translateX(4px)}to{opacity:1;transform:none}}
.mc .mc-reset{align-self:flex-end;margin-top:10px;font-family:inherit;font-size:11.5px;font-weight:500;color:#574E48;background:#F1EEEA;border:none;border-radius:8px;padding:5px 11px;cursor:pointer}
.mc[data-interactivo="0"] .mc-reset{display:none}
@media (prefers-reduced-motion:reduce){.mc *{animation:none!important;transition:none!important}}
@media print{.mc *{animation:none!important;transition:none!important}.mc .mc-b{visibility:hidden}.mc .mc-reset{display:none}}
"""

JS_MC = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
var bin = atob(raiz.dataset.datos), by = new Uint8Array(bin.length);
for (var q = 0; q < bin.length; q++) by[q] = bin.charCodeAt(q);
var D = JSON.parse(new TextDecoder('utf-8').decode(by)), C = D.caminos, INT = raiz.dataset.interactivo === '1';
var CF = {publicado: 'Publicado', estimacion: 'Estimación', hipotesis: 'Hipótesis', sin: 'Sin fuente'}, ORD = ['publicado', 'estimacion', 'hipotesis', 'sin'];
var NB = ' ', st, previo = {};
function inicial(){ st = C.map(function(c){ return c.filas.map(function(f){ return {v: f.valor, cf: f.confianza || 'publicado'}; }); }); }
function num(v, d){ var s = (+v).toFixed(d), p = s.split('.'), e = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.'); return p[1] ? e + ',' + p[1] : e; }
function auto(v){ var a = Math.abs(v); return num(v, a < 10 ? 2 : a < 100 ? 1 : 0); }
function decs(f, v){ if (Math.abs(v - Math.round(v)) < 1e-9) return 0; var p = String(f.paso || 1).split('.')[1]; return p ? p.length : 1; }
function txt(f, v){ var n = num(v, decs(f, v)); return f.tipo === 'filtro' ? n + NB + '%' : (f.unidad ? n + NB + f.unidad : n); }
function ultimoRes(c){ var j = -1; c.filas.forEach(function(f, i){ if (f.tipo === 'resultado') j = i; }); return j; }
function calc(k){
  var c = C[k], run = 0, cu = 0;
  return c.filas.map(function(f, i){
    var v = st[k][i].v;
    if (f.tipo === 'base') { run = v; cu = v; }
    else if (f.tipo === 'filtro') { run *= v / 100; cu *= v / 100; }
    else if (f.tipo === 'factor') { run *= v; }
    return {run: run * (c.escala || 1), cu: cu};
  });
}
function fila(k, f, i, ult){
  if (f.tipo === 'resultado') return '<div class="mc-r res' + (i === ult ? ' som' : '') + '" data-k="' + k + '" data-i="' + i + '"><span class="mc-t">' + esc(f.nombre) + '</span><span class="mc-rv"></span></div>';
  var op = (f.tipo === 'filtro' || f.tipo === 'factor') ? '×' : (f.tipo === 'limite' ? '≤' : '');
  return '<div class="mc-r ' + f.tipo + '" data-k="' + k + '" data-i="' + i + '"><div class="mc-in"><div class="mc-t">' + esc(f.nombre) + '</div>' +
    '<div class="mc-s"><button class="mc-cf" tabindex="-1"></button><span class="mc-fu">' + esc(f.fuente || '') + '</span></div></div>' +
    '<div class="mc-st"><span class="mc-op">' + op + '</span><button class="mc-b" data-d="-1" aria-label="Bajar">−</button><span class="mc-val"></span><button class="mc-b" data-d="1" aria-label="Subir">+</button></div></div>';
}
function camino(k){ var c = C[k], u = ultimoRes(c);
  return '<div class="mc-p mc-cam"><div class="mc-cab"><span class="mc-h">' + esc(c.titulo) + '</span><span class="mc-sb">' + esc(c.sub || '') + '</span></div><div class="mc-filas">' +
    c.filas.map(function(f, i){ return fila(k, f, i, u); }).join('') + '</div></div>'; }
raiz.innerHTML = camino(0) +
  '<div class="mc-cen" style="width:' + D.wc + 'px">' + (D.etiqueta ? '<div class="mc-ej">' + esc(D.etiqueta) + '</div>' : '') +
  '<div class="mc-p mc-bx"><div class="mc-bt">¿Se encuentran?</div>' +
  C.map(function(c, k){ return '<div class="mc-bar" data-b="' + k + '"><div class="mc-bl"><span>' + esc(c.titulo) + '</span><span></span></div><div class="mc-tr"><div class="mc-fi"></div></div></div>'; }).join('') +
  '<div class="mc-est"></div></div>' +
  '<div class="mc-p mc-bx mc-rev"><div class="mc-bt">Revisión de la plantilla</div><div class="mc-cks"></div><button class="mc-reset">Restablecer el ejemplo</button></div></div>' +
  camino(1);
function cumple(a, v){ return a.si === '>' ? v > a.umbral : a.si === '>=' ? v >= a.umbral : a.si === '<' ? v < a.umbral : v <= a.umbral; }
function actualizar(){
  var R = [calc(0), calc(1)], cks = [], malas = {};
  var sin = 0, hip = 0;
  C.forEach(function(c, k){ c.filas.forEach(function(f, i){ if (f.tipo === 'resultado') return; if (st[k][i].cf === 'sin') { sin++; malas[k + '-' + i] = 1; } if (st[k][i].cf === 'hipotesis') hip++; }); });
  cks.push(sin ? ['mal', sin === 1 ? '1 cifra sin fuente' : sin + ' cifras sin fuente'] : hip ? ['av', 'Todas con fuente; ' + hip + ' hipótesis por validar'] : ['ok', 'Todas las cifras con fuente']);
  C.forEach(function(c, k){ c.filas.forEach(function(f, i){
    if (!f.alerta) return; var v = st[k][i].v, m = cumple(f.alerta, v);
    if (m) malas[k + '-' + i] = 1;
    cks.push([m ? 'mal' : 'ok', (m ? f.alerta.mal : f.alerta.ok).replace('{v}', txt(f, v))]); }); });
  C.forEach(function(c, k){ c.filas.forEach(function(f, i){
    if (f.tipo !== 'limite') return; var n = Math.round(R[k][i].cu), lim = st[k][i].v, m = n > lim;
    if (m) malas[k + '-' + i] = 1;
    cks.push([m ? 'mal' : 'ok', (m ? f.mal : f.ok).replace('{n}', num(n, 0)).replace('{lim}', num(lim, 0))]); }); });
  var a = R[0][ultimoRes(C[0])].run, b = R[1][ultimoRes(C[1])].run, mx = Math.max(a, b) || 1, d = Math.round(Math.abs(a - b) / mx * 100);
  var e = d <= D.tol[0] ? 'ok' : d <= D.tol[1] ? 'av' : 'mal';
  var te = {ok: 'Se encuentran: ' + d + NB + '% de diferencia', av: 'Se acercan (' + d + NB + '%): revisad el supuesto más débil',
            mal: 'No se encuentran (' + d + NB + '%): falta un supuesto o sobra un filtro'}[e];
  raiz.querySelectorAll('.mc-r').forEach(function(el){
    var k = +el.dataset.k, i = +el.dataset.i, f = C[k].filas[i], s = st[k][i];
    if (f.tipo === 'resultado') { el.querySelector('.mc-rv').textContent = auto(R[k][i].run) + NB + D.unidad; return; }
    el.querySelector('.mc-val').textContent = txt(f, s.v);
    var cf = el.querySelector('.mc-cf'); cf.className = 'mc-cf ' + s.cf; cf.textContent = CF[s.cf];
    el.classList.toggle('mal', !!malas[k + '-' + i]);
    var bs = el.querySelectorAll('.mc-b'); bs[0].disabled = s.v <= (f.min != null ? f.min : 0) + 1e-9; bs[1].disabled = f.max != null && s.v >= f.max - 1e-9;
  });
  [a, b].forEach(function(v, k){ var br = raiz.querySelector('[data-b="' + k + '"]'); br.querySelector('.mc-bl span:last-child').textContent = auto(v) + NB + D.unidad; br.querySelector('.mc-fi').style.width = (v / mx * 88) + '%'; });
  var es = raiz.querySelector('.mc-est'); es.className = 'mc-est ' + e;
  es.innerHTML = '<span class="ms">' + (e === 'ok' ? 'check_circle' : e === 'av' ? 'warning' : 'error') + '</span><span>' + esc(te) + '</span>';
  raiz.querySelector('.mc-cks').innerHTML = cks.map(function(x, j){
    var cambia = previo[j] != null && previo[j] !== x[0];
    return '<div class="mc-ck ' + x[0] + (cambia ? ' cambia' : '') + '"><span class="ms">' + (x[0] === 'ok' ? 'check_circle' : x[0] === 'av' ? 'warning' : 'error') + '</span><span class="mc-ct">' + esc(x[1]) + '</span></div>'; }).join('');
  previo = {}; cks.forEach(function(x, j){ previo[j] = x[0]; });
}
inicial(); actualizar();
if (!INT) return;
raiz.addEventListener('click', function(ev){
  var b = ev.target.closest('.mc-b'), cf = ev.target.closest('.mc-cf'), r = ev.target.closest('.mc-r');
  if (ev.target.closest('.mc-reset')) { inicial(); previo = {}; actualizar(); ev.stopPropagation(); return; }
  if (!r || r.classList.contains('res')) return;
  var k = +r.dataset.k, i = +r.dataset.i, f = C[k].filas[i], s = st[k][i];
  if (b) { var p = f.paso || 1, v = s.v + (+b.dataset.d) * p;
    v = Math.round(v / p) * p; v = parseFloat(v.toFixed(6));
    if (f.min != null) v = Math.max(f.min, v); else v = Math.max(0, v);
    if (f.max != null) v = Math.min(f.max, v);
    s.v = v; actualizar(); ev.stopPropagation(); }
  else if (cf) { s.cf = ORD[(ORD.indexOf(s.cf) + 1) % ORD.length]; actualizar(); ev.stopPropagation(); }
});
})();
"""


# ====================================================================================================================
# hoja_fuentes: una hoja de supuestos con su fuente; cada fila enseña cómo la encontró la IA y qué validáis
# ====================================================================================================================

def hoja_fuentes(filas, directorio=None, archivo="Plantilla", seleccion=0, etiqueta="", validar=None,
                 interactivo=False, W=1152, H=470, ancho_hoja=690):
    """Una hoja de cálculo de supuestos (supuesto, valor, fuente, confianza y estado) y, al lado, la fila abierta: lo que
    se le pidió a la IA, la fuente que citó, lo que devolvió y lo que valida el equipo, con un botón para marcarla
    como validada. Con `directorio`, una segunda pestaña con las fuentes abiertas por las que empezar. En el PDF sale
    la fila `seleccion` abierta.

    filas: [dict(supuesto, valor, fuente, confianza, validada=False, grupo=None, detalle=dict(pedis, organismo, tabla,
        enlace, devuelve, validais=None|[...]))]; confianza como en mercado_dos_caminos. `grupo` abre una fila de
        sección («Top-down»). validar: comprobaciones por defecto cuando la fila no trae las suyas.
    directorio: [(fuente, qué da, cobertura, acceso)].
    Cuándo usarla: enseñar que cada cifra de una plantilla lleva su fuente y cómo se le pide a la IA que busque y cite.
    Cuándo no: una lista de fuentes sin plantilla detrás (tabla_comparativa)."""
    if not filas:
        raise ValueError("hoja_fuentes: hacen falta filas")
    for f in filas:
        if f.get("confianza", "publicado") not in _CONFIANZAS:
            raise ValueError(f"Fila «{f['supuesto']}»: confianza no válida")
    validar = validar or ["Abrir el enlace y ver la cifra en la tabla", "Mismo año y misma unidad que el resto",
                          "Anotar la fecha de consulta"]
    datos = dict(filas=filas, directorio=directorio or [], archivo=archivo, sel=seleccion, etiqueta=etiqueta,
                 validar=validar, wh=ancho_hoja)
    return (f'<style>{CSS_HF}</style><div class="hf" data-interactivo="{1 if interactivo else 0}" '
            f'data-datos="{_b64(json.dumps(datos, ensure_ascii=False))}" style="width:{W}px;height:{H}px"></div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_HF)}"></script>')


CSS_HF = """
.hf{position:relative;flex:none;box-sizing:border-box;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E;background:#F5F3F0;border-radius:20px;display:flex;gap:12px;padding:14px}
.hf .hf-p{box-sizing:border-box;background:#FFFFFF;border-radius:16px;box-shadow:0 1px 2px rgba(30,30,30,.05),0 0 0 1px rgba(30,30,30,.03)}
.hf .hf-hoja{flex:none;display:flex;flex-direction:column;overflow:hidden}
.hf .hf-bar{flex:none;display:flex;align-items:center;gap:8px;height:38px;padding:0 10px 0 14px;border-bottom:1px solid #ECE7E1}
.hf .hf-bar .ms{font-size:18px;color:#BC2D29;text-transform:none;letter-spacing:0}
.hf .hf-arch{font-size:13px;font-weight:600}
.hf .hf-tabs{margin-left:auto;display:flex;gap:2px;background:#F1EEEA;border-radius:9px;padding:2px}
.hf .hf-tab{font-family:inherit;font-size:11.5px;font-weight:500;color:#574E48;border:none;background:none;border-radius:7px;padding:4px 10px}
.hf[data-interactivo="1"] .hf-tab{cursor:pointer}
.hf .hf-tab.on{background:#FFFFFF;color:#1E1E1E;box-shadow:0 1px 2px rgba(30,30,30,.08)}
.hf .hf-fx{flex:none;display:flex;align-items:center;height:30px;border-bottom:1px solid #ECE7E1;font-size:12px}
.hf .hf-nb{width:52px;flex:none;text-align:center;color:#574E48;font-weight:600;border-right:1px solid #ECE7E1;height:100%;display:flex;align-items:center;justify-content:center}
.hf .hf-fxi{font-style:italic;color:#ABA197;padding:0 8px;font-family:Georgia,serif}
.hf .hf-fxt{color:#3A332E;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hf .hf-tb{flex:1;min-height:0;display:flex;flex-direction:column}
.hf .hf-tr{flex:1 1 0;min-height:0;display:flex;align-items:stretch;border-bottom:1px solid #F1EDE8;font-size:12px}
.hf .hf-tr>div{display:flex;align-items:center;padding:0 8px;border-right:1px solid #F3F0EC;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;box-sizing:border-box}
.hf .hf-tr>div:last-child{border-right:none}
.hf .hf-tr .hf-n{justify-content:center;color:#ABA197;background:#FAF8F6;font-size:10.5px;padding:0}
.hf .hf-tr.cab{flex:0 0 26px;background:#FAF8F6;color:#857B72;font-size:10.5px;font-weight:600;letter-spacing:.04em;text-transform:uppercase}
.hf .hf-tr.gr{flex:0 0 24px;background:#FAF8F6}
.hf .hf-tr.gr>div{font-size:10.5px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#857B72}
.hf .hf-tr.dato{transition:background .2s}
.hf[data-interactivo="1"] .hf-tr.dato{cursor:pointer}
.hf .hf-tr.dato.sel{background:#FDF6F5}
.hf .hf-tr.dato.sel .hf-n{background:#F8E5E2;color:#BC2D29;font-weight:700}
.hf .hf-tr.dato.sel .hf-c3{box-shadow:inset 0 0 0 2px #BC2D29}
.hf .hf-num{justify-content:flex-end;font-variant-numeric:tabular-nums;font-weight:600}
.hf .hf-c3{color:#3A332E}
.hf .hf-cf{font-size:10px;font-weight:600;padding:1px 6px;border-radius:5px;border:1px solid transparent;line-height:1.35}
.hf .hf-cf.publicado{background:#3A332E;color:#FFFFFF}
.hf .hf-cf.estimacion{background:#F1EEEA;color:#574E48}
.hf .hf-cf.hipotesis{background:#FFFFFF;color:#574E48;border:1px dashed #ABA197}
.hf .hf-cf.sin{background:#F8E5E2;color:#A3201E;border-color:#E3B3B0}
.hf .hf-es{display:inline-flex;align-items:center;gap:4px;font-size:11px;font-weight:600}
.hf .hf-es .ms{font-size:15px;text-transform:none;letter-spacing:0}
.hf .ok{color:#2F7D4A}.hf .av{color:#8A5A00}
.hf .hf-det{flex:1;min-width:0;display:flex;flex-direction:column;gap:9px}
.hf .hf-dh{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:2px 4px 0}
.hf .hf-dt{font-size:16px;font-weight:700;letter-spacing:-.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hf .hf-dt small{font-size:11px;color:#BC2D29;font-weight:600;letter-spacing:.06em;margin-right:7px}
.hf .hf-ej{font-size:11px;color:#857B72;white-space:nowrap;display:inline-flex;align-items:center;gap:5px;margin-left:6px}
.hf .hf-ej:before{content:"";width:6px;height:6px;border-radius:50%;background:#C9C1B7}
.hf .hf-b{padding:9px 13px}
.hf .hf-bt{font-size:10.5px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#857B72;display:flex;align-items:center;gap:6px;margin-bottom:6px}
.hf .hf-bt .ms{font-size:15px;color:#BC2D29;text-transform:none;letter-spacing:0}
.hf .hf-pr{background:#FFF9EE;box-shadow:0 0 0 1px #F5EACE}
.hf .hf-tx{font-size:12.5px;line-height:1.4;color:#1E1E1E}
.hf .hf-org{font-size:13px;font-weight:600}
.hf .hf-tab2{font-size:12px;color:#574E48;margin-top:1px}
.hf .hf-url{display:flex;align-items:center;gap:5px;font-size:11.5px;color:#BC2D29;margin-top:4px}
.hf .hf-url .ms{font-size:14px;text-transform:none;letter-spacing:0}
.hf .hf-url.no{color:#857B72}
.hf .hf-val{flex:1;min-height:0;display:flex;flex-direction:column}
.hf .hf-li{display:flex;align-items:center;gap:7px;font-size:12px;line-height:1.3;padding:2px 0}
.hf .hf-li:before{content:"";flex:none;width:5px;height:5px;border-radius:50%;background:#BC2D29}
.hf .hf-btn{margin-left:auto;font-family:inherit;font-size:11px;font-weight:600;letter-spacing:0;text-transform:none;border:none;border-radius:7px;padding:3px 9px;cursor:pointer;background:#1E1E1E;color:#FFFFFF;display:inline-flex;align-items:center;gap:5px}
.hf .hf-btn .ms{font-size:14px;color:inherit}
.hf .hf-btn.hecha{background:#E6F2EA;color:#2F7D4A}
.hf[data-interactivo="0"] .hf-btn{visibility:hidden}
.hf .hf-dir .hf-tr{flex:0 0 auto;min-height:38px}
.hf .hf-dir .hf-tr>div{white-space:normal;line-height:1.3;padding:5px 8px}
.hf .entra{animation:hfIn .3s cubic-bezier(.22,1,.36,1)}
@keyframes hfIn{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.hf *{animation:none!important;transition:none!important}}
@media print{.hf *{animation:none!important;transition:none!important}.hf .hf-btn{visibility:hidden}}
"""

JS_HF = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
var QUIETO = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
var bin = atob(raiz.dataset.datos), by = new Uint8Array(bin.length);
for (var q = 0; q < bin.length; q++) by[q] = bin.charCodeAt(q);
var D = JSON.parse(new TextDecoder('utf-8').decode(by)), F = D.filas, INT = raiz.dataset.interactivo === '1';
var CF = {publicado: 'Publicado', estimacion: 'Estimación', hipotesis: 'Hipótesis', sin: 'Sin fuente'};
var sel = D.sel, pest = 0, val = F.map(function(f){ return !!f.validada; });
var COLS = ['', 'Supuesto', 'Valor', 'Fuente', 'Confianza', 'Estado'], AN = [34, 0, 78, 0, 86, 92];
var libre = D.wh - AN.reduce(function(a, b){ return a + b; }, 0), w1 = Math.round(libre * .5), w3 = libre - w1;
AN[1] = w1; AN[3] = w3;
var fil = {};
function celdas(vals, cls){ return vals.map(function(v, j){ return '<div class="' + (cls[j] || '') + '" style="width:' + AN[j] + 'px">' + v + '</div>'; }).join(''); }
function hoja(){
  if (pest === 1) {
    var an = [Math.round(D.wh * .24), Math.round(D.wh * .42), Math.round(D.wh * .17)]; an.push(D.wh - an[0] - an[1] - an[2]);
    return '<div class="hf-tb hf-dir"><div class="hf-tr cab">' + ['Fuente', 'Qué da', 'Cobertura', 'Acceso'].map(function(c, j){ return '<div style="width:' + an[j] + 'px">' + c + '</div>'; }).join('') + '</div>' +
      D.directorio.map(function(r){ return '<div class="hf-tr">' + r.map(function(c, j){ return '<div style="width:' + an[j] + 'px' + (j === 0 ? ';font-weight:600' : '') + '">' + esc(c) + '</div>'; }).join('') + '</div>'; }).join('') + '</div>';
  }
  var s = '<div class="hf-tb"><div class="hf-tr cab">' + celdas(['1'].concat(COLS.slice(1).map(esc)), ['hf-n']) + '</div>', n = 1;
  fil = {};
  F.forEach(function(f, i){
    if (f.grupo) { n++; s += '<div class="hf-tr gr">' + celdas([n, esc(f.grupo), '', '', '', ''], ['hf-n']) + '</div>'; }
    n++; fil[i] = n;
    s += '<div class="hf-tr dato' + (i === sel ? ' sel' : '') + '" data-i="' + i + '">' + celdas([n, esc(f.supuesto), esc(f.valor), esc(f.fuente),
      '<span class="hf-cf ' + (f.confianza || 'publicado') + '">' + CF[f.confianza || 'publicado'] + '</span>',
      val[i] ? '<span class="hf-es ok"><span class="ms">check_circle</span>Validado</span>' : '<span class="hf-es av"><span class="ms">schedule</span>Por validar</span>'],
      ['hf-n', '', 'hf-num', 'hf-c3']) + '</div>';
  });
  return s + '</div>';
}
function esUrl(t){ return /^[\w.-]+\.[a-z]{2,}(\/\S*)?$/i.test(t || ''); }
function detalle(anim){
  var f = F[sel], d = f.detalle || {}, v = d.validais || D.validar;
  var h = '<div class="hf-dh"><div class="hf-dt"><small>FILA ' + fil[sel] + '</small>' + esc(f.supuesto) + '</div></div>' +
    '<div class="hf-p hf-b hf-pr"><div class="hf-bt"><span class="ms">auto_awesome</span>Le pedís a la IA</div><div class="hf-tx">' + esc(d.pedis) + '</div></div>' +
    '<div class="hf-p hf-b"><div class="hf-bt"><span class="ms">link</span>Fuente que cita</div><div class="hf-org">' + esc(d.organismo) + '</div>' + (d.tabla ? '<div class="hf-tab2">' + esc(d.tabla) + '</div>' : '') +
      (d.enlace ? '<div class="hf-url' + (esUrl(d.enlace) ? '' : ' no') + '"><span class="ms">' + (esUrl(d.enlace) ? 'link' : 'description') + '</span>' + esc(d.enlace) + '</div>' : '') + '</div>' +
    '<div class="hf-p hf-b"><div class="hf-bt"><span class="ms">description</span>Os devuelve</div><div class="hf-tx">' + esc(d.devuelve) + '</div></div>' +
    '<div class="hf-p hf-b hf-val"><div class="hf-bt"><span class="ms">fact_check</span>Validáis vosotros' +
      '<button class="hf-btn' + (val[sel] ? ' hecha' : '') + '"><span class="ms">' + (val[sel] ? 'check_circle' : 'task_alt') + '</span>' + (val[sel] ? 'Validada' : 'Marcar como validada') + '</button></div>' +
      v.map(function(t){ return '<div class="hf-li">' + esc(t) + '</div>'; }).join('') + '</div>';
  var de = raiz.querySelector('.hf-det'); de.innerHTML = h;
  if (anim && !QUIETO) { de.classList.remove('entra'); void de.offsetWidth; de.classList.add('entra'); }
}
function fx(){
  var f = F[sel];
  raiz.querySelector('.hf-nb').textContent = pest === 1 ? 'A1' : 'C' + fil[sel];
  raiz.querySelector('.hf-fxt').textContent = pest === 1 ? 'Fuentes abiertas por las que empezar' : f.fuente + (f.detalle && f.detalle.enlace ? ' · ' + f.detalle.enlace : '');
}
function pintar(anim){
  raiz.querySelector('.hf-cuerpo').innerHTML = hoja();
  raiz.querySelectorAll('.hf-tab').forEach(function(t, j){ t.classList.toggle('on', j === pest); });
  fx(); detalle(anim);
}
raiz.innerHTML = '<div class="hf-p hf-hoja" style="width:' + D.wh + 'px"><div class="hf-bar"><span class="ms">table_chart</span><span class="hf-arch">' + esc(D.archivo) + '</span>' + (D.etiqueta ? '<span class="hf-ej">' + esc(D.etiqueta) + '</span>' : '') +
  '<div class="hf-tabs"><button class="hf-tab">Supuestos</button>' + (D.directorio.length ? '<button class="hf-tab">Fuentes abiertas</button>' : '') + '</div></div>' +
  '<div class="hf-fx"><span class="hf-nb"></span><span class="hf-fxi">fx</span><span class="hf-fxt"></span></div><div class="hf-cuerpo" style="flex:1;min-height:0;display:flex;flex-direction:column"></div></div>' +
  '<div class="hf-det"></div>';
pintar(false);
if (!INT) return;
raiz.addEventListener('click', function(ev){
  var t = ev.target.closest('.hf-tab'), r = ev.target.closest('.hf-tr.dato'), b = ev.target.closest('.hf-btn');
  if (t) { pest = Array.prototype.indexOf.call(raiz.querySelectorAll('.hf-tab'), t); pintar(false); ev.stopPropagation(); }
  else if (r) { sel = +r.dataset.i; pintar(true); ev.stopPropagation(); }
  else if (b) { val[sel] = !val[sel]; pintar(false); ev.stopPropagation(); }
});
})();
"""


# ====================================================================================================================
# cascada_mercado: del «antes» de un pitch (un porcentaje del mercado mundial) al SOM, filtro a filtro
# ====================================================================================================================

_TIPOS_CM = {"publicado": "Publicado", "estimacion": "Estimación", "hipotesis": "Hipótesis", "sin": "Sin fuente",
             "calculado": "Calculado"}


def cascada_mercado(base, pasos, antes, despues, unidad="M€", formato="filas", etiqueta="", interactivo=False,
                    W=1152, H=454, ancho_lado=220):
    """El antes y el después de un dimensionamiento: a la izquierda, la cifra que suele salir en un pitch (un
    porcentaje del mercado mundial); en el centro, la cascada a la que se añaden los filtros uno a uno, cada uno con su
    fuente, su tipo y el error que corrige; a la derecha, la cifra que queda y las comprobaciones que la sostienen. En
    una sesión, cada clic (o flecha) añade un paso; en el PDF sale la cascada completa.

    base: dict(nombre, valor, fuente, confianza): el mercado de partida, en `unidad`.
    pasos: en orden; cada uno es
        - dict(tipo="filtro", nombre, corto, detalle, pct, fuente, confianza, corrige, hito=None|"SAM"|"SOM",
          escenarios=None|(bajo, alto)): un porcentaje que se queda; escenarios da el rango del SOM;
        - dict(tipo="control", nombre, corto, valor_txt, texto, estado="ok"|"av"|"mal", fuente, confianza, corrige,
          valor=None): una comprobación (el otro camino, la capacidad); con valor, se dibuja junto al resultado.
    antes: dict(rotulo, valor, cita, fallos=[...]): la cifra del pitch en `unidad` y lo que le falta.
    despues: dict(rotulo, nota): rótulos de la tarjeta final (la cifra se calcula).
    formato: "filas" (una fila por filtro con la barra de lo que queda), "ecuacion" (la cuenta que se escribe término
        a término), "log" (columnas en escala logarítmica con la línea del «antes»), "zoom" (el nivel actual llena el
        escenario, la parte que se queda se marca con su tamaño real y la cámara entra en ella) o "lupas" (un cuadrado
        por nivel, con la parte que se queda ampliada en el siguiente).
    supuesto (en base y en cada paso, opcional): qué aplica ese paso, para la tarjeta del después.
    unidades (en un control, opcional): (usadas, total), que el zoom dibuja como puntos (cuentas que se atienden).
    confianza: "publicado", "estimacion", "hipotesis", "sin" o "calculado".
    Cuándo usarla: enseñar por qué una cifra de mercado de pitch no se sostiene y cómo se llega a una defendible.
    Cuándo no: una cifra ya cerrada sin sesión (ea_elementos.dimensionamiento) o una plantilla para mover supuestos
        (mercado_dos_caminos)."""
    if formato not in ("filas", "ecuacion", "log", "zoom", "lupas"):
        raise ValueError("cascada_mercado: formato «filas», «ecuacion», «log», «zoom» o «lupas»")
    if not pasos or len(pasos) > 8:
        raise ValueError("cascada_mercado: de 1 a 8 pasos")
    for p in [base] + list(pasos):
        if p.get("confianza", "publicado") not in _TIPOS_CM:
            raise ValueError(f"«{p.get('nombre')}»: confianza no válida")
    for p in pasos:
        if p.get("tipo") not in ("filtro", "control"):
            raise ValueError(f"Paso «{p.get('nombre')}»: tipo «filtro» o «control»")
        if p["tipo"] == "control" and p.get("estado", "ok") not in ("ok", "av", "mal"):
            raise ValueError(f"Paso «{p['nombre']}»: estado no válido")
    datos = dict(base=base, pasos=pasos, antes=antes, despues=despues, unidad=unidad, formato=formato,
                 etiqueta=etiqueta, tipos=_TIPOS_CM, wl=ancho_lado)
    return (f'<style>{CSS_CM}</style><div class="cm" data-interactivo="{1 if interactivo else 0}" '
            f'data-datos="{_b64(json.dumps(datos, ensure_ascii=False))}" style="width:{W}px;height:{H}px"></div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_CM)}"></script>')


CSS_CM = """
.cm{position:relative;flex:none;box-sizing:border-box;font-family:'Rubik',system-ui,sans-serif;color:#1E1E1E;background:#F5F3F0;border-radius:20px;display:flex;gap:12px;padding:14px}
.cm .cm-p{box-sizing:border-box;background:#FFFFFF;border-radius:16px;box-shadow:0 1px 2px rgba(30,30,30,.05),0 0 0 1px rgba(30,30,30,.03)}
.cm .cm-lado{flex:none;display:flex;flex-direction:column;justify-content:space-between;padding:14px 16px}
.cm .cm-rt{font-size:10.5px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:#857B72}
.cm .cm-rs{font-size:12px;color:#574E48;margin-top:3px;line-height:1.3}
.cm .cm-big{font-size:46px;font-weight:700;letter-spacing:-.03em;line-height:1;margin-top:16px;font-variant-numeric:tabular-nums;transition:color .3s}
.cm .cm-big small{font-size:18px;font-weight:600;letter-spacing:-.01em;margin-left:4px}
.cm .cm-ant .cm-big{color:#857B72}
.cm .cm-cita{font-size:14px;line-height:1.4;color:#3A332E;margin-top:12px}
.cm .cm-lt{font-size:10.5px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:#857B72;margin-bottom:8px}
.cm .cm-fallos{display:flex;flex-direction:column;gap:8px}
.cm .cm-fa{display:flex;align-items:flex-start;gap:6px;font-size:12.5px;line-height:1.3;color:#A3201E}
.cm .cm-fa .ms,.cm .cm-no .ms{font-size:16px;flex:none;letter-spacing:0;text-transform:none}
.cm .cm-des .cm-big{color:#3A332E}
.cm .cm-des.fin .cm-big{color:#BC2D29}
.cm .cm-rango{font-size:12.5px;color:#574E48;margin-top:8px;line-height:1.35;min-height:34px}
.cm .cm-notas{display:flex;flex-direction:column;gap:8px;min-height:90px}
.cm .cm-no{display:flex;align-items:flex-start;gap:6px;font-size:12.5px;line-height:1.3;color:#1E1E1E;animation:cmIn .4s cubic-bezier(.22,1,.36,1)}
.cm .ok{color:#2F7D4A}.cm .av{color:#8A5A00}.cm .mal{color:#A3201E}
.cm .cm-cen{flex:1;min-width:0;display:flex;flex-direction:column;padding:12px 16px}
.cm .cm-cab{display:flex;align-items:center;gap:10px;padding-bottom:8px;border-bottom:1px solid #ECE7E1}
.cm .cm-ej{font-size:11px;color:#857B72;display:flex;align-items:center;gap:6px;flex:1;min-width:0}
.cm .cm-ej:before{content:"";width:6px;height:6px;border-radius:50%;background:#C9C1B7;flex:none}
.cm .cm-pts{display:flex;gap:5px}
.cm .cm-pt{width:7px;height:7px;border-radius:50%;background:#E6E0D9;transition:background .25s}
.cm .cm-pt.si{background:#3A332E}
.cm .cm-bt{font-family:inherit;font-size:11.5px;font-weight:500;color:#574E48;background:#F1EEEA;border:none;border-radius:8px;padding:4px 10px;cursor:pointer;transition:background .15s,transform .1s}
.cm .cm-bt:active{transform:scale(.95);background:#E6E0D9}
.cm .cm-bt[disabled]{opacity:.35;pointer-events:none}
.cm[data-interactivo="0"] .cm-bt{display:none}
.cm .cm-vis{flex:1;min-height:0;position:relative;margin-top:8px}
.cm .cm-nota{flex:none;display:flex;gap:12px;align-items:center;margin-top:8px;padding:9px 12px;border-radius:11px;background:#FAF8F6;min-height:44px;box-sizing:border-box}
.cm .cm-nn{flex:none;font-size:10.5px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#857B72}
.cm .cm-nt{flex:1;min-width:0;font-size:12.5px;line-height:1.35;color:#3A332E}
.cm .cm-nt b{color:#1E1E1E;font-weight:600}
.cm .cm-cf{flex:none;display:inline-block;font-size:10px;font-weight:600;letter-spacing:.02em;padding:1px 6px;border-radius:5px;border:1px solid transparent;line-height:1.35;white-space:nowrap}
.cm .cm-cf.publicado{background:#3A332E;color:#FFFFFF}
.cm .cm-cf.estimacion{background:#F1EEEA;color:#574E48}
.cm .cm-cf.hipotesis{background:#FFFFFF;color:#574E48;border:1px dashed #ABA197}
.cm .cm-cf.sin{background:#F8E5E2;color:#A3201E;border-color:#E3B3B0}
.cm .cm-cf.calculado{background:#FFFFFF;color:#574E48;border-color:#DCD6CC}
.cm .oculto{opacity:0!important;transform:translateY(6px)}
.cm .cm-anim{transition:opacity .4s ease,transform .45s cubic-bezier(.22,1,.36,1)}
/* filas */
.cm .cm-fs{position:absolute;inset:0;display:flex;flex-direction:column;gap:4px}
.cm .cm-f{flex:1 1 0;min-height:0;display:flex;align-items:center;gap:10px;padding:0 10px;border-radius:9px;border:1px solid transparent}
.cm .cm-f.actual{border-color:#E3B3B0;box-shadow:0 4px 14px rgba(188,45,41,.08)}
.cm .cm-f.SAM{background:#F5F3F0}.cm .cm-f.SOM{background:#F8E5E2}
.cm .cm-n{flex:none;width:20px;height:20px;border-radius:50%;background:#F1EEEA;color:#574E48;font-size:10.5px;font-weight:600;display:flex;align-items:center;justify-content:center}
.cm .cm-f.ctl .cm-n{background:none;width:20px}
.cm .cm-n .ms{font-size:18px;letter-spacing:0;text-transform:none}
.cm .cm-fn{flex:1;min-width:0;font-size:12.5px;line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cm .cm-fn b{font-weight:600}
.cm .cm-fn span{color:#857B72;font-size:11.5px;margin-left:6px}
.cm .cm-hito{flex:none;font-size:10px;font-weight:700;letter-spacing:.06em;color:#574E48;margin-right:-2px}
.cm .cm-f.SOM .cm-hito{color:#BC2D29}
.cm .cm-tr{flex:none;width:72px;height:8px;border-radius:4px;background:#F1EEEA;overflow:hidden}
.cm .cm-fi{display:block;height:100%;border-radius:4px;background:#ABA197;transition:width .55s cubic-bezier(.22,1,.36,1)}
.cm .cm-q{flex:none;width:56px;font-size:11px;color:#857B72;font-variant-numeric:tabular-nums;white-space:nowrap}
.cm .cm-v{flex:none;width:74px;text-align:right;font-size:13.5px;font-weight:700;font-variant-numeric:tabular-nums;white-space:nowrap}
.cm .cm-f.SOM .cm-v{color:#BC2D29}
/* ecuación */
.cm .cm-eq{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;gap:18px}
.cm .cm-tks{display:flex;align-items:stretch;justify-content:center;gap:4px}
.cm .cm-tk{flex:1 1 0;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:10px 4px;border-radius:12px;background:#FAF8F6;border:1px solid transparent}
.cm .cm-tk.actual{border-color:#E3B3B0;background:#FFFFFF;box-shadow:0 4px 14px rgba(188,45,41,.08)}
.cm .cm-tk.res{background:#F8E5E2}
.cm .cm-tv{font-size:20px;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums;white-space:nowrap}
.cm .cm-tk.res .cm-tv{color:#BC2D29}
.cm .cm-tl{font-size:11px;color:#857B72;margin-top:4px;text-align:center;line-height:1.2}
.cm .cm-op{flex:none;align-self:center;font-size:18px;color:#ABA197;width:12px;text-align:center}
.cm .cm-acs{display:flex;justify-content:center;gap:6px;flex-wrap:wrap}
.cm .cm-ac{font-size:12px;color:#574E48;padding:4px 9px;border-radius:8px;background:#F5F3F0;font-variant-numeric:tabular-nums;white-space:nowrap}
.cm .cm-ac b{color:#1E1E1E}
.cm .cm-ac.SOM{background:#F8E5E2}.cm .cm-ac.SOM b{color:#BC2D29}
.cm .cm-cks{display:flex;gap:10px}
.cm .cm-ck{flex:1;display:flex;gap:8px;align-items:flex-start;padding:10px 12px;border-radius:12px;border:1px solid #ECE7E1;font-size:12px;line-height:1.35}
.cm .cm-ck .ms{font-size:18px;flex:none;letter-spacing:0;text-transform:none}
.cm .cm-ck .cm-ckt{display:block;font-size:12.5px;font-weight:600;margin-bottom:2px}
/* log */
.cm .cm-svg{position:absolute;inset:0}
.cm .cm-svg text{font-family:'Rubik',system-ui,sans-serif}
.cm .cm-col{transition:opacity .4s ease}
.cm .cm-col rect.b{transition:y .6s cubic-bezier(.22,1,.36,1),height .6s cubic-bezier(.22,1,.36,1)}
.cm[data-interactivo="1"]{cursor:pointer}
.cm[data-interactivo="1"] .cm-bt{cursor:pointer}
/* después: supuesto del paso y comparado final */
.cm .cm-lado>div{flex:none}
.cm .cm-sup{flex:none;padding:10px 12px;border-radius:12px;background:#FAF8F6;display:flex;flex-direction:column;gap:5px;min-height:118px;box-sizing:border-box}
.cm .cm-sup .cm-lt{margin-bottom:2px}
.cm .cm-sn{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-size:13px;line-height:1.25}
.cm .cm-spv{font-size:18px;font-weight:700;color:#BC2D29;white-space:nowrap;font-variant-numeric:tabular-nums}
.cm .cm-sd{font-size:12px;line-height:1.35;color:#574E48}
.cm .cm-sf{font-size:11px;color:#857B72;line-height:1.4}
.cm .cm-so{font-size:12px;color:#3A332E;padding-top:6px;margin-top:2px;border-top:1px dashed #DCD6CC;font-variant-numeric:tabular-nums}
.cm .cm-sup.fin{background:none;padding:0}
.cm .cm-gw{display:flex;gap:10px;align-items:center}
.cm .cm-gr{flex:none;display:grid;grid-template-columns:repeat(10,8px);gap:2px}
.cm .cm-gr i{width:8px;height:8px;border-radius:2px;background:#E6E0D9}
.cm .cm-gr i.r{background:#BC2D29}
.cm .cm-gl{font-size:12px;line-height:1.35;color:#3A332E}
/* zoom */
.cm .cm-zs{position:absolute;left:0;right:0;top:0;bottom:44px;overflow:hidden;border-radius:12px;background:#F1EEEA}
.cm .cm-zl{position:absolute;inset:0;transform-origin:0 100%}
.cm .cm-zl.zoom .cm-zt{opacity:0;transition:opacity .2s}
.cm .cm-zo{position:absolute;inset:0}
.cm .cm-zo.neutro{background:#FAF8F6}
.cm .cm-zi{position:absolute;left:0;bottom:0;box-sizing:border-box;background:#F8E5E2;border:1.5px solid #BC2D29;border-radius:2px;transition:width .5s cubic-bezier(.22,1,.36,1),height .5s cubic-bezier(.22,1,.36,1)}
.cm .cm-zi.som{background:#F3D3CF}
.cm .cm-zt{position:absolute;left:12px;top:10px;font-size:12.5px;color:#3A332E;white-space:nowrap;font-variant-numeric:tabular-nums}
.cm .cm-zt b{font-weight:600;color:#1E1E1E}
.cm .cm-zt em{font-style:normal;color:#A3201E;font-weight:600;margin-left:4px}
.cm .cm-zti{top:auto}
.cm .cm-zc{position:absolute;right:10px;top:8px;font-size:12px;color:#574E48;background:#FFFFFF;border-radius:8px;padding:5px 10px;box-shadow:0 1px 2px rgba(30,30,30,.06)}
.cm .cm-zc b{color:#1E1E1E}
.cm .cm-zb{position:absolute;left:0;bottom:0;box-sizing:border-box;border:2px dashed #3A332E;border-radius:2px}
.cm .cm-zd{position:absolute;top:44px;display:flex;flex-direction:column;align-items:flex-end;gap:8px}
.cm .cm-zdg{display:grid;gap:4px}
.cm .cm-zdg i{width:8px;height:8px;border-radius:50%;background:#FFFFFF;border:1px solid #E3B3B0;box-sizing:border-box}
.cm .cm-zdg i.u{background:#BC2D29;border-color:#BC2D29}
.cm .cm-zdl{font-size:12px;color:#3A332E}
.cm .cm-zf{position:absolute;left:0;right:0;bottom:0;height:34px;display:flex;align-items:center;gap:5px;overflow:hidden}
.cm .cm-zch{font-size:11.5px;color:#574E48;padding:4px 8px;border-radius:8px;background:#F5F3F0;white-space:nowrap;font-variant-numeric:tabular-nums;border:1px solid transparent}
.cm .cm-zch b{color:#1E1E1E}
.cm .cm-zch i{font-style:normal;font-size:10px;font-weight:700;color:#574E48}
.cm .cm-zch.SOM{background:#F8E5E2}.cm .cm-zch.SOM b,.cm .cm-zch.SOM i{color:#BC2D29}
.cm .cm-zch.actual{border-color:#E3B3B0;background:#FFFFFF}
.cm .cm-za{color:#ABA197;font-size:13px}
/* lupas */
.cm .cm-lu{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;gap:14px}
.cm .cm-lsv{display:block}
.cm .cm-lsv text{font-family:'Rubik',system-ui,sans-serif}
.cm .cm-lg{transition:opacity .45s ease}
@keyframes cmIn{from{opacity:0;transform:translateX(4px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.cm *{animation:none!important;transition:none!important}}
@media print{.cm *{animation:none!important;transition:none!important}.cm .cm-bt{display:none}}
"""

JS_CM = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
var D = JSON.parse(decodeURIComponent(escape(atob(raiz.dataset.datos))));
var INT = raiz.dataset.interactivo === '1', P = D.pasos, N = P.length, U = D.unidad, p = INT ? 0 : N;
var RM = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function neg(s){ return esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>'); }
function miles(s){ return s.replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }
function fmt(v){
  if (v >= 100) return miles(String(Math.round(v)));
  if (v >= 10) { var r = Math.round(v * 10) / 10; return (r === Math.round(r) ? String(Math.round(r)) : r.toFixed(1)).replace('.', ','); }
  if (v >= 1) return (Math.round(v * 10) / 10).toFixed(1).replace('.', ',').replace(',0', '');
  return v.toFixed(2).replace('.', ',');
}
function redondo(n){ if (n >= 1000) { var m = Math.pow(10, Math.floor(Math.log10(n)) - 1); return miles(String(Math.round(n / m) * m)); } return miles(String(Math.round(n))); }
function pct(v){ return String(v).replace('.', ',') + ' %'; }
function chip(c){ return '<span class="cm-cf ' + c + '">' + esc(D.tipos[c]) + '</span>'; }
function ic(n, cl){ return '<span class="ms ' + (cl || '') + '">' + n + '</span>'; }
var ICE = {ok: 'check_circle', av: 'warning', mal: 'error'}, EST = {ok: 'converge', av: 'se acerca', mal: 'no converge'};
// V[0] = base; V[k] = tras el paso k (los controles no cambian el valor). NIV: pasos que crean un nivel (0 = base)
var V = [D.base.valor], ult = 0, esc_ = null, NIV = [0];
P.forEach(function(s, k){ var v = V[k]; if (s.tipo === 'filtro') { v = v * s.pct / 100; if (s.escenarios) esc_ = [V[k] * s.escenarios[0] / 100, V[k] * s.escenarios[1] / 100]; ult = k + 1; NIV.push(k + 1); } V.push(v); });
var FIN = V[N];
function corto(k){ return k === 0 ? (D.base.corto || D.base.nombre) : (P[k - 1].corto || P[k - 1].nombre); }
function hitoDe(k){ return k > 0 ? P[k - 1].hito : null; }

var ant = D.antes, des = D.despues;
var h = '<div class="cm-p cm-lado cm-ant" style="width:' + D.wl + 'px"><div><div class="cm-rt">Antes</div><div class="cm-rs">' + esc(ant.rotulo) + '</div></div>' +
  '<div><div class="cm-big">' + fmt(ant.valor) + '<small>' + esc(U) + '</small></div><div class="cm-cita">' + neg(ant.cita) + '</div></div>' +
  '<div><div class="cm-lt">' + esc(ant.rotulo_fallos || 'Lo que le falta') + '</div><div class="cm-fallos">' + (ant.fallos || []).map(function(f){ return '<div class="cm-fa">' + ic('cancel') + '<span>' + esc(f) + '</span></div>'; }).join('') + '</div></div></div>';
h += '<div class="cm-p cm-cen"><div class="cm-cab"><div class="cm-ej">' + esc(D.etiqueta) + '</div><div class="cm-pts">' +
  P.map(function(){ return '<span class="cm-pt"></span>'; }).join('') + '</div>' +
  '<button class="cm-bt" data-a="atras">‹</button><button class="cm-bt" data-a="sig">Añadir paso ›</button><button class="cm-bt" data-a="ini">Inicio</button></div>' +
  '<div class="cm-vis"></div><div class="cm-nota"><div class="cm-nn"></div><div class="cm-nt"></div></div></div>';
h += '<div class="cm-p cm-lado cm-des" style="width:' + D.wl + 'px"><div><div class="cm-rt">Después</div><div class="cm-rs cm-drs"></div></div>' +
  '<div><div class="cm-big cm-dv"></div><div class="cm-rango"></div></div><div class="cm-sup"></div>' +
  '<div><div class="cm-lt cm-ltn">' + esc(des.rotulo_notas || 'Lo que la sostiene') + '</div><div class="cm-notas"></div></div></div>';
raiz.innerHTML = h;
var vis = raiz.querySelector('.cm-vis'), $ = function(s){ return raiz.querySelector(s); };

// ---------------------------------------------------------------- formatos
var F = {};
F.filas = {
  montar: function(){
    var r = '<div class="cm-fs">';
    r += '<div class="cm-f cm-anim" data-k="0"><span class="cm-n">0</span><div class="cm-fn"><b>' + esc(D.base.nombre) + '</b><span>' + esc(D.base.detalle || '') + '</span></div>' +
         chip(D.base.confianza) + '<span class="cm-tr" style="visibility:hidden"></span><span class="cm-q"></span><span class="cm-v">' + fmt(V[0]) + ' ' + esc(U) + '</span></div>';
    P.forEach(function(s, i){
      var k = i + 1;
      if (s.tipo === 'filtro') {
        r += '<div class="cm-f cm-anim ' + (s.hito || '') + '" data-k="' + k + '"><span class="cm-n">' + k + '</span><div class="cm-fn"><b>' + esc(s.nombre) + '</b><span>' + esc(s.detalle || '') + '</span></div>' +
             (s.hito ? '<span class="cm-hito">' + esc(s.hito) + '</span>' : '') + chip(s.confianza) +
             '<span class="cm-tr"><span class="cm-fi" style="width:' + Math.max(2, Math.min(100, s.pct)) + '%"></span></span><span class="cm-q">queda ' + pct(s.pct) + '</span>' +
             '<span class="cm-v">' + fmt(V[k]) + ' ' + esc(U) + '</span></div>';
      } else {
        r += '<div class="cm-f cm-anim ctl" data-k="' + k + '"><span class="cm-n">' + ic(ICE[s.estado || 'ok'], s.estado || 'ok') + '</span><div class="cm-fn"><b>' + esc(s.nombre) + '</b><span>' + esc(s.detalle || '') + '</span></div>' +
             chip(s.confianza) + '<span class="cm-v" style="width:auto">' + esc(s.valor_txt) + '</span></div>';
      }
    });
    vis.innerHTML = r + '</div>';
  },
  pintar: function(){
    vis.querySelectorAll('.cm-f').forEach(function(f){ var k = +f.dataset.k; f.classList.toggle('oculto', k > p); f.classList.toggle('actual', INT && k === p && p > 0); });
  }
};
function tarjetasControl(){
  return P.map(function(s, i){ return [s, i + 1]; }).filter(function(x){ return x[0].tipo === 'control'; }).map(function(x){ var s = x[0];
    return '<div class="cm-ck cm-anim" data-k="' + x[1] + '">' + ic(ICE[s.estado || 'ok'], s.estado || 'ok') + '<div><span class="cm-ckt">' + esc(s.nombre) + ' · ' + esc(s.valor_txt) + '</span>' + esc(s.detalle || '') + '</div></div>'; }).join('');
}
F.ecuacion = {
  montar: function(){
    var t = '<div class="cm-tk cm-anim" data-k="0"><div class="cm-tv">' + fmt(V[0]) + '</div><div class="cm-tl">' + esc(corto(0)) + '</div></div>', a = '<div class="cm-ac cm-anim" data-k="0">Partís de <b>' + fmt(V[0]) + '</b></div>';
    NIV.slice(1).forEach(function(k){ var s = P[k - 1];
      t += '<span class="cm-op cm-anim" data-k="' + k + '">×</span><div class="cm-tk cm-anim" data-k="' + k + '"><div class="cm-tv">' + pct(s.pct) + '</div><div class="cm-tl">' + esc(corto(k)) + '</div></div>';
      a += '<div class="cm-ac cm-anim ' + (s.hito || '') + '" data-k="' + k + '">' + (s.hito ? esc(s.hito) + ' ' : '') + '<b>' + fmt(V[k]) + '</b></div>'; });
    t += '<span class="cm-op cm-anim" data-k="' + ult + '">=</span><div class="cm-tk res cm-anim" data-k="' + ult + '"><div class="cm-tv">' + fmt(V[ult]) + '</div><div class="cm-tl">' + esc(U) + ' · SOM</div></div>';
    vis.innerHTML = '<div class="cm-eq"><div class="cm-tks">' + t + '</div><div class="cm-acs">' + a + '</div><div class="cm-cks">' + tarjetasControl() + '</div></div>';
  },
  pintar: function(){
    vis.querySelectorAll('[data-k]').forEach(function(e){ var k = +e.dataset.k; e.classList.toggle('oculto', k > p); e.classList.toggle('actual', INT && e.classList.contains('cm-tk') && k === p && p > 0 && p !== ult); });
  }
};
F.log = {
  montar: function(){
    var w = vis.clientWidth || 640, hh = vis.clientHeight || 300, iz = 54, de = 8, ar = 22, ab = 40, lo = -1, hi = 4;
    V.concat([ant.valor]).forEach(function(v){ var l = Math.log10(v); if (l > hi) hi = Math.ceil(l); if (l < lo) lo = Math.floor(l); });
    var y = function(v){ return ar + (hi - Math.log10(Math.max(v, Math.pow(10, lo)))) / (hi - lo) * (hh - ar - ab); };
    var s = '<svg class="cm-svg" width="' + w + '" height="' + hh + '" viewBox="0 0 ' + w + ' ' + hh + '">';
    for (var e = lo; e <= hi; e++) { var yy = y(Math.pow(10, e));
      s += '<line x1="' + iz + '" x2="' + (w - de) + '" y1="' + yy + '" y2="' + yy + '" stroke="#ECE7E1" stroke-width="1"/><text x="' + (iz - 8) + '" y="' + (yy + 4) + '" text-anchor="end" font-size="11" fill="#857B72">' + (e < 0 ? String(Math.pow(10, e)).replace('.', ',') : fmt(Math.pow(10, e))) + '</text>'; }
    var ya = y(ant.valor);
    s += '<g class="cm-ref"><line x1="' + iz + '" x2="' + (w - de) + '" y1="' + ya + '" y2="' + ya + '" stroke="#857B72" stroke-width="1.5" stroke-dasharray="6 4"/><text x="' + (w - de - 4) + '" y="' + (ya - 8) + '" text-anchor="end" font-size="11.5" font-weight="600" fill="#574E48">El «antes»: ' + fmt(ant.valor) + ' ' + esc(U) + '</text></g>';
    var cols = NIV.map(function(k){ var hi_ = hitoDe(k); return {k: k, v: V[k], l: corto(k), c: hi_ === 'SOM' ? '#BC2D29' : (hi_ === 'SAM' ? '#574E48' : '#C9C1B7'), hito: hi_}; });
    P.forEach(function(st, i){ if (st.tipo === 'control' && st.valor != null) cols.push({k: i + 1, v: st.valor, l: st.corto || st.nombre, c: '#FFFFFF', borde: true, est: st.estado || 'ok'}); });
    var paso = (w - iz - de) / cols.length, bw = Math.min(54, paso * .56), base = y(Math.pow(10, lo));
    cols.forEach(function(c, j){ var x = iz + paso * j + (paso - bw) / 2, top = y(c.v);
      s += '<g class="cm-col" data-k="' + c.k + '"><rect x="' + x + '" y="' + top + '" width="' + bw + '" height="' + (base - top) + '" rx="5" fill="' + c.c + '"' + (c.borde ? ' stroke="#3A332E" stroke-width="1.5" stroke-dasharray="4 3"' : '') + '/>' +
           '<text x="' + (x + bw / 2) + '" y="' + (top - 7) + '" text-anchor="middle" font-size="12.5" font-weight="700" stroke="#FFFFFF" stroke-width="4" paint-order="stroke" fill="' + (c.hito === 'SOM' ? '#BC2D29' : '#1E1E1E') + '">' + fmt(c.v) + '</text>' +
           '<text x="' + (x + bw / 2) + '" y="' + (base + 16) + '" text-anchor="middle" font-size="11" fill="#574E48">' + esc(c.l) + '</text>' +
           (c.hito ? '<text x="' + (x + bw / 2) + '" y="' + (base + 30) + '" text-anchor="middle" font-size="10" font-weight="700" fill="' + (c.hito === 'SOM' ? '#BC2D29' : '#574E48') + '">' + esc(c.hito) + '</text>' : '') +
           (c.borde ? '<text x="' + (x + bw / 2) + '" y="' + (base + 30) + '" text-anchor="middle" font-size="10" font-weight="600" fill="' + ({ok:'#2F7D4A', av:'#8A5A00', mal:'#A3201E'})[c.est] + '">' + EST[c.est] + '</text>' : '') + '</g>'; });
    vis.innerHTML = s + '</svg>';
  },
  pintar: function(){ vis.querySelectorAll('.cm-col').forEach(function(g){ g.style.opacity = +g.dataset.k <= p ? 1 : 0; }); }
};
// zoom: el nivel actual llena el escenario; la parte que se queda se dibuja dentro con su tamaño real y la cámara entra en ella
F.zoom = {
  montar: function(){
    var f = NIV.map(function(k, j){ var hi_ = hitoDe(k);
      return (j ? '<span class="cm-za cm-anim" data-k="' + k + '">›</span>' : '') + '<span class="cm-zch cm-anim ' + (hi_ || '') + '" data-k="' + k + '">' + esc(corto(k)) + ' <b>' + fmt(V[k]) + '</b>' + (hi_ ? ' <i>' + esc(hi_) + '</i>' : '') + '</span>'; }).join('');
    vis.innerHTML = '<div class="cm-zs"><div class="cm-zl"></div><div class="cm-zc"></div></div><div class="cm-zf">' + f + '</div>';
    this.capa = vis.querySelector('.cm-zl'); this.vista = null;
  },
  vistaDe: function(q){
    if (q > ult) return {ctl: true};
    if (q === 0) return {fuera: 0, dentro: null};
    var j = NIV.indexOf(q); return {fuera: NIV[j - 1], dentro: q};
  },
  dibujar: function(v, crecer){
    var r = '', C = this.capa;
    C.style.transition = 'none'; C.style.transform = 'none'; C.classList.remove('zoom');
    if (!v.ctl) {
      var fu = v.fuera, de = v.dentro, hi_ = hitoDe(fu);
      r += '<div class="cm-zo"><span class="cm-zt"><b>' + esc(corto(fu)) + '</b> · ' + fmt(V[fu]) + ' ' + esc(U) + (hi_ ? ' · ' + esc(hi_) : '') + '</span></div>';
      if (de != null) {
        var f = Math.sqrt(V[de] / V[fu]), s = P[de - 1], dentro = f >= .42;
        r += '<div class="cm-zi' + (s.hito === 'SOM' ? ' som' : '') + '" data-f="' + f + '" style="width:' + (crecer ? 0 : f * 100) + '%;height:' + (crecer ? 0 : f * 100) + '%"></div>' +
             '<span class="cm-zt cm-zti cm-anim' + (crecer ? ' oculto' : '') + '" style="' + (dentro ? 'left:12px;bottom:calc(' + f * 100 + '% - 30px)' : 'left:calc(' + f * 100 + '% + 10px);bottom:8px') + '"><b>' + esc(s.corto || s.nombre) + '</b> · ' + fmt(V[de]) + ' ' + esc(U) + ' <em>queda ' + pct(s.pct) + (s.hito ? ' · ' + esc(s.hito) : '') + '</em></span>';
      }
      $('.cm-zc').innerHTML = de != null ? 'Lo marcado: <b>1 € de cada ' + redondo(V[0] / V[de]) + '</b> del punto de partida' : 'Punto de partida: <b>' + fmt(V[0]) + ' ' + esc(U) + '</b>';
    } else {
      var k = 0.86;
      r += '<div class="cm-zo neutro"></div><div class="cm-zi som" style="width:' + k * 100 + '%;height:' + k * 100 + '%"><span class="cm-zt" style="left:12px;top:10px"><b>SOM</b> · ' + fmt(V[ult]) + ' ' + esc(U) + '</span></div>';
      P.forEach(function(s, i){
        if (s.tipo !== 'control' || i + 1 > p) return;
        if (s.unidades) { var u = s.unidades[0], t = s.unidades[1], d = '';
          for (var c = 0; c < t; c++) d += '<i' + (c < u ? ' class="u"' : '') + '></i>';
          r += '<div class="cm-zd cm-anim" style="right:calc(' + (100 - k * 100) + '% + 18px)"><div class="cm-zdg" style="grid-template-columns:repeat(' + Math.ceil(Math.sqrt(t * 1.6)) + ',8px)">' + d + '</div><div class="cm-zdl"><b>' + u + ' de ' + t + '</b> cuentas que podéis atender</div></div>'; }
        if (s.valor != null) { var fb = Math.min(1, k * Math.sqrt(s.valor / V[ult]));
          r += '<div class="cm-zb cm-anim" style="width:' + fb * 100 + '%;height:' + fb * 100 + '%"><span class="cm-zt" style="left:12px;top:30px">Bottom-up · ' + fmt(s.valor) + ' ' + esc(U) + ' · <span class="' + (s.estado || 'ok') + '">' + EST[s.estado || 'ok'] + '</span></span></div>'; }
      });
      $('.cm-zc').innerHTML = 'El SOM: <b>1 € de cada ' + redondo(V[0] / V[ult]) + '</b> del punto de partida';
    }
    C.innerHTML = r;
    if (crecer) { var zi = C.querySelector('.cm-zi'), zt = C.querySelector('.cm-zti'); void zi.offsetWidth;
      var f2 = +zi.dataset.f; zi.style.width = f2 * 100 + '%'; zi.style.height = f2 * 100 + '%'; setTimeout(function(){ if (zt) zt.classList.remove('oculto'); }, 380); }
  },
  pintar: function(prev){
    var self = this, v = this.vistaDe(p), anima = INT && !RM && prev === p - 1 && prev >= 1;
    clearTimeout(this.t);
    vis.querySelectorAll('.cm-zf [data-k]').forEach(function(e){ e.classList.toggle('oculto', +e.dataset.k > p); e.classList.toggle('actual', +e.dataset.k === Math.min(p, ult) && INT); });
    var antes_ = this.vista; this.vista = v;
    if (anima && !(antes_ && antes_.ctl)) {
      // la cámara entra en la parte marcada y, al llegar, se dibuja el filtro siguiente
      var zi = this.capa.querySelector('.cm-zi'), f = zi ? +zi.dataset.f : 1, esc2 = (v.ctl ? .86 : 1) / f;
      this.capa.classList.add('zoom'); this.capa.style.transition = 'transform .75s cubic-bezier(.65,0,.35,1)'; this.capa.style.transform = 'scale(' + esc2 + ')';
      this.t = setTimeout(function(){ self.dibujar(v, !v.ctl); }, 780);
    } else this.dibujar(v, INT && !RM && prev === p - 1 && p >= 1 && !v.ctl);
  }
};
// lupas: cada mercado es un cuadrado; la parte que se queda, marcada, se amplía en el siguiente
F.lupas = {
  montar: function(){
    var w = vis.clientWidth || 640, hh = vis.clientHeight || 300, n = NIV.length, gap = 26, y0 = 26, s = '';
    var S = Math.min((w - 8 - (n - 1) * gap) / n, 130), Sh = Math.max(S, Math.min(S * 1.7, hh - y0 - 58 - 14 - 78)), x0 = (w - n * S - (n - 1) * gap) / 2;
    NIV.forEach(function(k, j){
      var x = x0 + j * (S + gap), hi_ = hitoDe(k), som = hi_ === 'SOM';
      s += '<g class="cm-lg" data-k="' + k + '"><rect x="' + x + '" y="' + y0 + '" width="' + S + '" height="' + Sh + '" rx="4" fill="' + (som ? '#F8E5E2' : '#F1EEEA') + '" stroke="' + (som ? '#BC2D29' : '#DCD6CC') + '" stroke-width="' + (som ? 1.5 : 1) + '"/>' +
           '<text x="' + (x + S / 2) + '" y="' + (y0 + Sh + 20) + '" text-anchor="middle" font-size="15" font-weight="700" fill="' + (som ? '#BC2D29' : '#1E1E1E') + '">' + fmt(V[k]) + '</text>' +
           '<text x="' + (x + S / 2) + '" y="' + (y0 + Sh + 36) + '" text-anchor="middle" font-size="11.5" fill="#574E48">' + esc(corto(k)) + '</text>' +
           (hi_ ? '<text x="' + (x + S / 2) + '" y="' + (y0 + Sh + 51) + '" text-anchor="middle" font-size="10" font-weight="700" fill="' + (som ? '#BC2D29' : '#574E48') + '">' + esc(hi_) + '</text>' : '') + '</g>';
      if (j < n - 1) { var k2 = NIV[j + 1], f = Math.sqrt(V[k2] / V[k]), a = S * f, b = Sh * f, xn = x + S + gap;
        s += '<g class="cm-lg" data-k="' + k2 + '"><rect x="' + x + '" y="' + (y0 + Sh - b) + '" width="' + a + '" height="' + b + '" fill="#E3B3B0" fill-opacity=".55" stroke="#BC2D29" stroke-width="1"/>' +
             '<line x1="' + (x + a) + '" y1="' + (y0 + Sh - b) + '" x2="' + xn + '" y2="' + y0 + '" stroke="#BC2D29" stroke-opacity=".45"/>' +
             '<line x1="' + (x + a) + '" y1="' + (y0 + Sh) + '" x2="' + xn + '" y2="' + (y0 + Sh) + '" stroke="#BC2D29" stroke-opacity=".45"/>' +
             '<text x="' + (x + S + gap / 2) + '" y="' + (y0 - 8) + '" text-anchor="middle" font-size="11.5" font-weight="600" fill="#A3201E">' + pct(P[k2 - 1].pct) + '</text></g>'; }
    });
    vis.innerHTML = '<div class="cm-lu"><svg class="cm-lsv" width="' + w + '" height="' + (y0 + Sh + 58) + '">' + s + '</svg><div class="cm-cks">' + tarjetasControl() + '</div></div>';
  },
  pintar: function(){ vis.querySelectorAll('[data-k]').forEach(function(e){ var k = +e.dataset.k; if (e.tagName === 'g') e.style.opacity = k <= p ? 1 : 0; else e.classList.toggle('oculto', k > p); }); }
};
var Fm = F[D.formato];

function despues(){
  var fin = p === N, ds = $('.cm-des'), hito = null;
  for (var k = p; k >= 1; k--) { if (P[k - 1].tipo === 'filtro' && P[k - 1].hito) { hito = P[k - 1].hito; break; } }
  ds.classList.toggle('fin', fin);
  $('.cm-drs').textContent = fin ? des.rotulo : (p === 0 ? 'Todavía sin filtros' : 'Tras ' + p + (p === 1 ? ' paso' : ' pasos') + (hito ? ' · ' + hito : ''));
  $('.cm-dv').innerHTML = fmt(V[p]) + '<small>' + esc(U) + '</small>';
  $('.cm-rango').innerHTML = (esc_ && p >= ult) ? 'Entre ' + fmt(esc_[0]) + ' y ' + fmt(esc_[1]) + ' ' + esc(U) + ' según la cuota' : '';
  var r = '';
  if (fin) {
    var c = Math.max(1, Math.round(FIN / ant.valor * 100)), g = '', ra = ant.valor / FIN, rr = ra >= 20 ? Math.round(ra / 10) * 10 : Math.round(ra);
    for (var i = 0; i < 100; i++) g += '<i' + (i >= 100 - c ? ' class="r"' : '') + '></i>';
    r = '<div class="cm-lt">Comparado con el «antes»</div><div class="cm-gw"><div class="cm-gr">' + g + '</div><div class="cm-gl">Si el «antes» fueran estos 100 cuadros, el SOM es <b>' + (c === 1 ? 'uno' : c) + '</b>: unas ' + rr + ' veces menos</div></div>';
  } else if (p === 0) {
    r = '<div class="cm-lt">Punto de partida</div><div class="cm-sn"><b>' + esc(D.base.nombre) + '</b></div><div class="cm-sd">' + esc(D.base.supuesto || '') + '</div><div class="cm-sf">' + esc(D.base.fuente) + ' ' + chip(D.base.confianza) + '</div>';
  } else {
    var s = P[p - 1];
    if (s.tipo === 'filtro') r = '<div class="cm-lt">Supuesto del paso ' + p + '</div><div class="cm-sn"><b>' + esc(s.nombre) + '</b><span class="cm-spv">' + pct(s.pct) + '</span></div><div class="cm-sd">' + esc(s.supuesto || s.detalle || '') + '</div>' +
      '<div class="cm-sf">' + esc(s.fuente) + ' ' + chip(s.confianza) + '</div><div class="cm-so">' + fmt(V[p - 1]) + ' × ' + pct(s.pct) + ' = <b>' + fmt(V[p]) + ' ' + esc(U) + '</b></div>';
    else r = '<div class="cm-lt">Comprobación</div><div class="cm-sn"><b>' + esc(s.nombre) + '</b><span class="cm-spv">' + esc(s.valor_txt) + '</span></div><div class="cm-sd">' + esc(s.supuesto || s.detalle || '') + '</div><div class="cm-sf">' + esc(s.fuente) + ' ' + chip(s.confianza) + '</div>';
  }
  $('.cm-sup').innerHTML = r; $('.cm-sup').classList.toggle('fin', fin);
  var notas = '';
  P.forEach(function(s, i){ if (s.tipo === 'control' && i + 1 <= p) notas += '<div class="cm-no">' + ic(ICE[s.estado || 'ok'], s.estado || 'ok') + '<span>' + neg(s.texto) + '</span></div>'; });
  if (!notas && fin && des.siguiente) { notas = '<div class="cm-no">' + ic('arrow_forward') + '<span>' + neg(des.siguiente) + '</span></div>'; $('.cm-ltn').textContent = des.rotulo_siguiente || 'Antes de usarla'; }
  else $('.cm-ltn').textContent = des.rotulo_notas || 'Lo que la sostiene';
  $('.cm-notas').innerHTML = notas; $('.cm-ltn').style.visibility = notas ? 'visible' : 'hidden';
}
function pintar(prev){
  Fm.pintar(prev);
  raiz.querySelectorAll('.cm-pt').forEach(function(e, j){ e.classList.toggle('si', j < p); });
  var bt = function(a){ return raiz.querySelector('.cm-bt[data-a="' + a + '"]'); };
  bt('atras').disabled = p === 0; bt('sig').disabled = p === N; bt('ini').disabled = p === 0;
  var nn = $('.cm-nn'), nt = $('.cm-nt');
  if (p === 0) { nn.textContent = 'Partida'; nt.innerHTML = '<b>' + esc(D.base.nombre) + ': ' + fmt(V[0]) + ' ' + esc(U) + '</b> · ' + esc(D.base.fuente) + '. ' + (INT ? 'Cada clic añade un filtro.' : ''); }
  else if (p === N && !INT) { nn.textContent = 'Resumen'; nt.innerHTML = neg(des.nota || ''); }
  else { var s = P[p - 1]; nn.textContent = 'Paso ' + p + ' de ' + N; nt.innerHTML = '<b>Error que corrige:</b> ' + neg(s.corrige || ''); }
  despues();
}
function ir(k){ var prev = p; p = Math.max(0, Math.min(N, k)); pintar(prev); }
Fm.montar(); pintar(null);
requestAnimationFrame(function(){ if (D.formato === 'log' || D.formato === 'lupas') Fm.montar(); if (D.formato === 'zoom') Fm.vista = null; pintar(null); });
if (INT) {
  raiz.addEventListener('click', function(ev){
    var b = ev.target.closest('.cm-bt');
    if (b) { ev.stopPropagation(); var a = b.dataset.a; ir(a === 'sig' ? p + 1 : a === 'atras' ? p - 1 : 0); return; }
    if (p < N) ir(p + 1);
  });
  document.addEventListener('keydown', function(ev){
    var sl = raiz.closest('.slide');
    if (!document.body.classList.contains('presentando') || !sl || !sl.classList.contains('actual')) return;
    if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
    var k = ev.key;
    if ((k === 'ArrowRight' || k === 'ArrowDown' || k === 'PageDown' || k === ' ') && p < N) { ir(p + 1); ev.preventDefault(); }
    else if ((k === 'ArrowLeft' || k === 'ArrowUp' || k === 'PageUp') && p > 0) { ir(p - 1); ev.preventDefault(); }
  });
  var guard = p;
  window.addEventListener('beforeprint', function(){ guard = p; INT = false; ir(N); });
  window.addEventListener('afterprint', function(){ INT = true; ir(guard); });
}
})();

"""


# ====================================================================================================================
# bottomup_construccion: el mercado que se construye desde las cuentas, escalón a escalón
# ====================================================================================================================

def bottomup_construccion(rejilla, pasos, unidad="M€", etiqueta="", interactivo=False, W=1152, H=454, ancho_lado=230,
                          ancho_escalera=430):
    """El bottom-up que se construye en directo: una rejilla de puntos (cada punto, un grupo de cuentas) que se
    filtra, toma valor y se convierte en mercado, junto a una escalera que sube un escalón por paso con su cifra. A la
    derecha, el supuesto de cada escalón con su fuente, su tipo y la cuenta; en el último, el cruce con el otro camino.
    En una sesión, cada clic (o flecha) sube un escalón; en el PDF sale completa.

    rejilla: dict(total, por_punto, cols=25, nombre, oscuros, rojos, anillo): cuántas unidades hay y cuántas representa
        cada cuadro (la rejilla sale completa, sin filas a medias) y los rótulos de la leyenda, que se ve entera desde el
        principio para que nada se mueva.
    pasos: en orden, dict(nombre, cifra, rotulo, supuesto, fuente, confianza, op=None, evita, leyenda=None, hito=None,
        grande=None, puntos=dict(oscuros, rojos, anillo), cruce=None). puntos es el estado acumulado de la rejilla
        (cuántos puntos van en oscuro, en rojo y con anillo; el anillo solo se dibuja si la rejilla trae rótulo `anillo`); leyenda cambia lo que vale un punto; grande es la cifra
        de la tarjeta de la derecha; cruce=dict(a=(rótulo, valor), b=(rótulo, valor), estado="ok"|"av"|"mal", texto)
        compara los dos caminos en el último escalón.
    confianza: "publicado", "estimacion", "hipotesis", "sin" o "calculado".
    Cuándo usarla: enseñar cómo se calcula un bottom-up desde las cuentas, con la cuenta de cada escalón.
    Cuándo no: un top-down (cascada_mercado) o una cifra ya cerrada (ea_elementos.dimensionamiento)."""
    if not 2 <= len(pasos) <= 8:
        raise ValueError("bottomup_construccion: de 2 a 8 pasos")
    n_pt, cols = rejilla["total"] / rejilla["por_punto"], rejilla.get("cols", 25)
    if n_pt != int(n_pt) or int(n_pt) % cols:
        raise ValueError("bottomup_construccion: total / por_punto tiene que llenar la rejilla entera (múltiplo de cols)")
    for s in pasos:
        if s.get("confianza", "publicado") not in _TIPOS_CM:
            raise ValueError(f"«{s.get('nombre')}»: confianza no válida")
        if s.get("cruce") and s["cruce"].get("estado", "ok") not in ("ok", "av", "mal"):
            raise ValueError(f"«{s.get('nombre')}»: estado del cruce no válido")
    datos = dict(rejilla=rejilla, pasos=pasos, unidad=unidad, etiqueta=etiqueta, tipos=_TIPOS_CM, wl=ancho_lado, we=ancho_escalera)
    return (f'<style>{CSS_CM}{CSS_BU}</style><div class="cm bu" data-interactivo="{1 if interactivo else 0}" '
            f'data-datos="{_b64(json.dumps(datos, ensure_ascii=False))}" style="width:{W}px;height:{H}px"></div>'
            f'<script src="data:text/javascript;base64,{_b64(JS_BU)}"></script>')


CSS_BU = """
.bu .bu-vis{flex:1;min-height:0;position:relative;margin-top:10px;display:flex;gap:18px}
.bu .bu-izq{flex:1;min-width:0;display:flex;flex-direction:column;gap:8px}
.bu .bu-ley{font-size:12px;color:#574E48;line-height:1.3;min-height:32px}
.bu .bu-ley b{color:#1E1E1E}
.bu .bu-gr{display:grid;flex:1;min-height:0;align-content:center;justify-content:start}
.bu .bu-gr i{border-radius:2px;background:#E6E0D9;box-sizing:border-box;transition:background .35s ease,box-shadow .35s ease,transform .35s ease}
.bu .bu-gr i.o{background:#574E48}
.bu .bu-gr i.r{background:#BC2D29}
.bu .bu-gr i.a{box-shadow:0 0 0 1.5px #2F7D4A}
.bu .bu-key{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:11px;color:#574E48}
.bu .bu-key span{display:flex;align-items:center;gap:5px;transition:opacity .3s}
.bu .bu-key span.off{opacity:.3}
.bu .bu-key i{width:9px;height:9px;border-radius:2px;display:inline-block;background:#E6E0D9;box-sizing:border-box}
.bu .bu-key i.o{background:#574E48}.bu .bu-key i.r{background:#BC2D29}.bu .bu-key i.a{background:#FFFFFF;border:1.5px solid #2F7D4A}
.bu .bu-esc{flex:none;position:relative}
.bu .bu-ru{position:absolute;display:flex;align-items:center;gap:10px;padding:0 12px;box-sizing:border-box;border-radius:9px;background:#FAF8F6;border:1px solid transparent}
.bu .bu-ru.actual{border-color:#E3B3B0;background:#FFFFFF;box-shadow:0 4px 14px rgba(188,45,41,.08)}
.bu .bu-ru.SOM{background:#F8E5E2}
.bu .bu-ru .bu-n{flex:none;width:20px;height:20px;border-radius:50%;background:#F1EEEA;color:#574E48;font-size:10.5px;font-weight:600;display:flex;align-items:center;justify-content:center}
.bu .bu-ru .bu-c{flex:none;font-size:15px;font-weight:700;letter-spacing:-.01em;white-space:nowrap;font-variant-numeric:tabular-nums}
.bu .bu-ru.SOM .bu-c{color:#BC2D29}
.bu .bu-ru .bu-l{flex:1;min-width:0;font-size:11.5px;color:#574E48;line-height:1.25}
.bu .bu-ru .bu-l b{display:block;font-size:12px;font-weight:600;color:#1E1E1E}
.bu .bu-ru .ms{font-size:18px;letter-spacing:0;text-transform:none}
.bu .bu-cmp{display:flex;flex-direction:column;gap:7px}
.bu .bu-bar .bu-bl{display:flex;justify-content:space-between;font-size:12px;color:#574E48;margin-bottom:3px}
.bu .bu-bar .bu-bl b{color:#1E1E1E;font-variant-numeric:tabular-nums}
.bu .bu-tr{height:9px;border-radius:5px;background:#F1EEEA;overflow:hidden}
.bu .bu-fi{display:block;height:100%;border-radius:5px;background:#3A332E}
.bu .bu-fi.r{background:#BC2D29}
.bu .bu-pill{display:flex;align-items:center;gap:6px;padding:7px 9px;border-radius:9px;font-size:12px;font-weight:600;line-height:1.3}
.bu .bu-pill .ms{font-size:17px;letter-spacing:0;text-transform:none;flex:none}
.bu .bu-pill.ok{background:#E6F2EA}.bu .bu-pill.av{background:#FFF1D6}.bu .bu-pill.mal{background:#F8E5E2}
"""

JS_BU = r"""
(function(){
'use strict';
var raiz = document.currentScript.previousElementSibling;
var D = JSON.parse(decodeURIComponent(escape(atob(raiz.dataset.datos))));
var INT = raiz.dataset.interactivo === '1', P = D.pasos, N = P.length, p = INT ? 1 : N, R = D.rejilla;
function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function neg(s){ return esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>'); }
function chip(c){ return '<span class="cm-cf ' + c + '">' + esc(D.tipos[c]) + '</span>'; }
function ic(n, cl){ return '<span class="ms ' + (cl || '') + '">' + n + '</span>'; }
var ICE = {ok: 'check_circle', av: 'warning', mal: 'error'};
var NP = Math.round(R.total / R.por_punto), COLS = R.cols || 25, FILAS = Math.ceil(NP / COLS);

var h = '<div class="cm-p cm-cen"><div class="cm-cab"><div class="cm-ej">' + esc(D.etiqueta) + '</div><div class="cm-pts">' +
  P.map(function(){ return '<span class="cm-pt"></span>'; }).join('') + '</div>' +
  '<button class="cm-bt" data-a="atras">‹</button><button class="cm-bt" data-a="sig">Subir escalón ›</button><button class="cm-bt" data-a="ini">Inicio</button></div>' +
  '<div class="bu-vis"><div class="bu-izq"><div class="bu-ley"></div><div class="bu-gr"></div><div class="bu-key"></div></div><div class="bu-esc" style="width:' + D.we + 'px"></div></div>' +
  '<div class="cm-nota"><div class="cm-nn"></div><div class="cm-nt"></div></div></div>';
h += '<div class="cm-p cm-lado cm-des" style="width:' + D.wl + 'px"><div><div class="cm-rt">Bottom-up</div><div class="cm-rs cm-drs"></div></div>' +
  '<div><div class="cm-big cm-dv"></div><div class="cm-rango"></div></div><div class="cm-sup"></div><div class="bu-fin"></div></div>';
raiz.innerHTML = h;
var $ = function(s){ return raiz.querySelector(s); }, gr = $('.bu-gr'), escal = $('.bu-esc');

function montar(){
  // cuadros de tamaño entero y fijo: con 1fr el navegador reparte píxeles y unas filas salen más bajas que otras
  var izq = $('.bu-izq'), w = izq.clientWidth || 380, hh = (izq.clientHeight || 300) - $('.bu-ley').offsetHeight - $('.bu-key').offsetHeight - 18, gap = 2, d = Math.max(3, Math.floor(Math.min((w - gap * (COLS - 1)) / COLS, (hh - gap * (FILAS - 1)) / FILAS)));
  if (d >= 8) gap = 3, d = Math.max(3, Math.floor(Math.min((w - gap * (COLS - 1)) / COLS, (hh - gap * (FILAS - 1)) / FILAS)));
  gr.style.gridTemplateColumns = 'repeat(' + COLS + ',' + d + 'px)'; gr.style.gridTemplateRows = 'repeat(' + FILAS + ',' + d + 'px)'; gr.style.gap = gap + 'px';
  var g = '';
  for (var i = 0; i < FILAS * COLS; i++) {   // orden de dibujo por filas; el índice lógico empieza abajo a la izquierda
    var fila = Math.floor(i / COLS), col = i % COLS, k = (FILAS - 1 - fila) * COLS + col;
    g += '<i data-i="' + k + '"></i>';
  }
  gr.innerHTML = g;
  var he = escal.clientHeight || 300, n = N, alto = Math.min(54, (he - 6 * (n - 1)) / n), paso = (he - alto) / Math.max(1, n - 1), dx = Math.min(22, (D.we - 250) / Math.max(1, n - 1));
  escal.innerHTML = P.map(function(s, j){
    var marca = s.cruce ? ic(ICE[s.cruce.estado || 'ok'], s.cruce.estado || 'ok') : '<span class="bu-n">' + (j + 1) + '</span>';
    return '<div class="bu-ru cm-anim ' + (s.hito || '') + '" data-k="' + (j + 1) + '" style="left:' + (j * dx) + 'px;right:' + ((n - 1 - j) * dx) + 'px;bottom:' + (j * paso) + 'px;height:' + alto + 'px">' +
      marca + '<span class="bu-c">' + esc(s.cifra) + '</span><span class="bu-l"><b>' + esc(s.nombre) + '</b>' + esc(s.rotulo) + '</span></div>'; }).join('');
}
function pintar(){
  var st = P[p - 1].puntos || {}, ley = '';
  for (var k = p; k >= 1; k--) if (P[k - 1].leyenda) { ley = P[k - 1].leyenda; break; }
  gr.querySelectorAll('i').forEach(function(e){ var i = +e.dataset.i;
    e.classList.toggle('o', i < (st.oscuros || 0)); e.classList.toggle('r', i < (st.rojos || 0)); e.classList.toggle('a', !!R.anillo && i < (st.anillo || 0)); });
  $('.bu-ley').innerHTML = neg(ley);
  var key = '<span><i></i>' + esc(R.nombre) + '</span>' +
    '<span class="' + (st.oscuros ? '' : 'off') + '"><i class="o"></i>' + esc(R.oscuros || 'Vuestras cuentas') + '</span>' +
    '<span class="' + (st.rojos ? '' : 'off') + '"><i class="r"></i>' + esc(R.rojos || 'Os compran en 3 años') + '</span>' +
    (R.anillo ? '<span class="' + (st.anillo ? '' : 'off') + '"><i class="a"></i>' + esc(R.anillo) + '</span>' : '');
  $('.bu-key').innerHTML = key;
  escal.querySelectorAll('.bu-ru').forEach(function(e){ var k = +e.dataset.k; e.classList.toggle('oculto', k > p); e.classList.toggle('actual', INT && k === p); });
  raiz.querySelectorAll('.cm-pt').forEach(function(e, j){ e.classList.toggle('si', j < p); });
  var bt = function(a){ return raiz.querySelector('.cm-bt[data-a="' + a + '"]'); };
  bt('atras').disabled = p === 1; bt('sig').disabled = p === N; bt('ini').disabled = p === 1;
  var s = P[p - 1];
  $('.cm-nn').textContent = 'Escalón ' + p + ' de ' + N; $('.cm-nt').innerHTML = '<b>Error que evita:</b> ' + neg(s.evita || '');
  $('.cm-drs').textContent = s.nombre;
  var gde = s.grande || s.cifra, m = /^(.*?)\s*(M€|€|ha|cuentas)?$/.exec(gde);
  $('.cm-dv').innerHTML = esc(m[1]) + (m[2] ? '<small>' + esc(m[2]) + '</small>' : '');
  $('.cm-rango').innerHTML = esc(s.bajo || '');
  $('.cm-sup').innerHTML = '<div class="cm-lt">Supuesto del escalón ' + p + '</div><div class="cm-sd">' + esc(s.supuesto || '') + '</div>' +
    '<div class="cm-sf">' + esc(s.fuente || '') + ' ' + chip(s.confianza || 'calculado') + '</div>' + (s.op ? '<div class="cm-so">' + neg(s.op) + '</div>' : '');
  var f = '';
  if (s.cruce) { var c = s.cruce, mx = Math.max(c.a[1], c.b[1]);
    f = '<div class="cm-lt">Cruce de los dos caminos</div><div class="bu-cmp">' + [c.a, c.b].map(function(x, j){
      return '<div class="bu-bar"><div class="bu-bl"><span>' + esc(x[0]) + '</span><b>' + esc(x[2] || x[1]) + '</b></div><div class="bu-tr"><span class="bu-fi' + (j ? ' r' : '') + '" style="width:' + (x[1] / mx * 100) + '%"></span></div></div>'; }).join('') +
      '<div class="bu-pill ' + (c.estado || 'ok') + '">' + ic(ICE[c.estado || 'ok'], c.estado || 'ok') + '<span>' + neg(c.texto) + '</span></div></div>'; }
  $('.bu-fin').innerHTML = f;
}
function ir(k){ p = Math.max(1, Math.min(N, k)); pintar(); }
montar(); pintar();
requestAnimationFrame(function(){ montar(); pintar(); });
if (INT) {
  raiz.addEventListener('click', function(ev){
    var b = ev.target.closest('.cm-bt');
    if (b) { ev.stopPropagation(); var a = b.dataset.a; ir(a === 'sig' ? p + 1 : a === 'atras' ? p - 1 : 1); return; }
    if (p < N) ir(p + 1);
  });
  document.addEventListener('keydown', function(ev){
    var sl = raiz.closest('.slide');
    if (!document.body.classList.contains('presentando') || !sl || !sl.classList.contains('actual')) return;
    if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
    var k = ev.key;
    if ((k === 'ArrowRight' || k === 'ArrowDown' || k === 'PageDown' || k === ' ') && p < N) { ir(p + 1); ev.preventDefault(); }
    else if ((k === 'ArrowLeft' || k === 'ArrowUp' || k === 'PageUp') && p > 1) { ir(p - 1); ev.preventDefault(); }
  });
  var guard = p;
  window.addEventListener('beforeprint', function(){ guard = p; INT = false; ir(N); });
  window.addEventListener('afterprint', function(){ INT = true; ir(guard); });
}
})();
"""
