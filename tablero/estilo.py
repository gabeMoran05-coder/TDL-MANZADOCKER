"""Apariencia del tablero: misma composición, paleta y tipografía que el inicio de PortIQ.

Solo cambia cómo se ve. No lee archivos ni altera cálculos o controles: las piezas
reciben ya calculadas las cifras que muestran. Los colores salen de
frontend/app/styles.css (navy #0f172a, azul #2563eb, papel #f8fafc).
"""

from __future__ import annotations

from html import escape

import streamlit as st

# Paleta compartida con las gráficas
AZUL = "#2563eb"
NAVY = "#0f172a"
TENUE = "#64748b"      # etiquetas de ejes: 4.76:1 sobre blanco
REJILLA = "#dbe3ee"

CSS = """
<style>
:root{
  --navy:#0f172a; --azul:#2563eb; --azul-hover:#1d4ed8; --tenue:#64748b; --texto2:#475569;
  --linea:#dce4ee; --papel:#f8fafc; --banda:#e9eff8; --simulador:#eaf0f8; --oscura:#101e34;
  --ease-out:cubic-bezier(0.23,1,0.32,1);
}
[data-testid="stApp"]{background:var(--papel);}
/* Misma familia tipográfica que el front; los íconos de Streamlit conservan su fuente */
[data-testid="stApp"] :is(p, h1, h2, h3, h4, span, a, label, li, button, input, textarea, div, summary,
  strong, small, em, td, th):not([data-testid="stIconMaterial"]):not(code):not(pre){
  font-family:Inter, "Segoe UI", system-ui, -apple-system, sans-serif;}
html{scroll-behavior:smooth;}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto;}}

/* La barra de Streamlit es fija (~60 px); la dejamos ligera para que no tape la marca */
[data-testid="stHeader"]{background:#f8fafcd9; backdrop-filter:blur(6px);}
[data-testid="stMainBlockContainer"]{max-width:1240px; padding:3.6rem 2.5rem 0;}

/* ---------- Barra superior (como .topbar del front) ---------- */
.tdl-top{display:flex; align-items:center; gap:48px; height:76px;}
.tdl-marca{display:flex; align-items:center; gap:10px; font-weight:800; letter-spacing:.1em;
  line-height:1; color:var(--navy); font-size:14px; text-decoration:none;}
.tdl-marca small{display:block; color:var(--tenue); font-size:9px; letter-spacing:.12em; margin-top:5px;}
.tdl-sello{display:flex; align-items:center; justify-content:center; width:40px; height:40px;
  background:var(--navy); border-radius:9px; color:#fff; font-size:21px; letter-spacing:-.08em; flex:none;}
.tdl-sello span{color:#60a5fa;}
.tdl-nav{display:flex; gap:30px; font-size:14px;}
.tdl-nav a, .tdl-top .tdl-enlace{color:var(--texto2) !important; text-decoration:none; font-weight:500;
  transition:color 180ms ease;}
.tdl-top .tdl-enlace{margin-left:auto; color:var(--navy) !important; font-weight:700;}

/* ---------- Hero (como .hero del front) ---------- */
.tdl-hero{display:grid; grid-template-columns:1fr 1fr; gap:7%; align-items:center; padding:56px 0 72px;}
.tdl-ceja{font-size:12px; letter-spacing:.14em; font-weight:800; color:var(--azul);
  text-transform:uppercase; margin:0;}
.tdl-ceja::before{content:""; display:inline-block; width:22px; height:2px; background:var(--azul);
  vertical-align:middle; margin-right:8px;}
.tdl-hero h1{font-size:clamp(40px, 5vw, 66px); line-height:1.04; letter-spacing:-.055em; font-weight:800;
  margin:22px 0; padding:0; color:var(--navy);}
.tdl-hero h1 em{font-style:normal; color:var(--azul);}
.tdl-intro{font-size:18px; line-height:1.6; color:var(--texto2); max-width:560px; margin:0;}
.tdl-acciones{display:flex; gap:12px; margin:30px 0 20px; flex-wrap:wrap;}
.tdl-boton{border-radius:7px; padding:14px 20px; font-weight:700; display:inline-block;
  text-decoration:none !important; font-size:16px;
  transition:background-color 180ms ease, transform 160ms var(--ease-out);}
.tdl-boton:active{transform:scale(.97);}
.tdl-primario{background:var(--azul); color:#fff !important;}
.tdl-secundario{background:#fff; color:var(--navy) !important; border:1px solid #cbd5e1;}
.tdl-sutil{font-size:13px; color:var(--tenue); margin:0;}

/* Tarjeta oscura con el puerto dibujado */
.tdl-arte{background:var(--oscura); color:#f8fafc; border-radius:14px; padding:28px 30px 22px;
  box-shadow:0 25px 55px #0f172a25; overflow:hidden;}
.tdl-arte-top, .tdl-arte-pie{display:flex; justify-content:space-between; gap:12px; align-items:center;}
.tdl-mini{font-size:12px; letter-spacing:.14em; font-weight:800; color:#91b9ff; text-transform:uppercase;}
.tdl-arte h2{font-size:20px; margin:6px 0 0; padding:0; color:#fff; font-weight:700; letter-spacing:-.01em;}
.tdl-insignia{font-size:12px; border:1px solid #52647b; color:#dbeafe; border-radius:20px; padding:5px 12px;
  white-space:nowrap;}
.tdl-regla{height:1px; background:#35445a; margin:22px 0;}
.tdl-cifra{display:block; font-size:52px; line-height:1.1; margin-top:12px; letter-spacing:-.04em;
  font-weight:800; color:#fff;}
.tdl-cifra small{font-size:17px; font-weight:500; color:#a2b6ce; letter-spacing:0;}
.tdl-periodo{font-size:14px; color:#a2b6ce; margin:8px 0 0;}
.tdl-puerto{height:128px; position:relative; margin:14px 0 4px;}
.tdl-horizonte{position:absolute; bottom:7px; left:0; width:100%; height:2px; background:#476282;}
.tdl-contenedores{position:absolute; bottom:9px; left:12%; display:flex; align-items:flex-end; gap:3px;}
.tdl-contenedores i{display:block; width:34px; border:1px solid #7498c0; background:#3b6ea8;}
.tdl-contenedores i:nth-child(3n){background:#27517d;}
.tdl-contenedores i:nth-child(4n){background:#437db8;}
.tdl-contenedores i:last-child{background:#60a5fa; border-color:#bfdbfe;}
.tdl-grua{position:absolute; height:104px; width:2px; background:#6e8eb0; bottom:9px;}
.tdl-grua::before{content:""; position:absolute; width:110px; height:2px; background:#6e8eb0; top:12px;
  left:-22px; transform:rotate(-12deg);}
.tdl-grua::after{content:""; position:absolute; width:1px; height:48px; background:#6e8eb0; top:4px; left:78px;}
.tdl-grua.uno{left:24%;} .tdl-grua.dos{left:70%; height:86px;}
.tdl-arte-pie{border-top:1px solid #35445a; padding-top:16px; color:#a2b6ce; font-size:13px;}

/* ---------- Banda de tres puntos (como .band del front) ---------- */
.tdl-banda{display:grid; grid-template-columns:repeat(3,1fr); gap:35px; padding:26px 0;
  background:var(--banda); box-shadow:0 0 0 100vmax var(--banda); clip-path:inset(0 -100vmax);}
.tdl-banda div + div{border-left:1px solid #cbd5e1; padding-left:35px;}
.tdl-banda span{color:var(--azul); font-size:11px; letter-spacing:.12em; font-weight:800;}
.tdl-banda p{margin:5px 0 0; font-weight:600; font-size:15px; color:var(--navy);}

/* ---------- Encabezado de cada sección ---------- */
.tdl-seccion{padding:72px 0 6px; scroll-margin-top:70px;}
.tdl-seccion h2{font-size:clamp(32px, 3.4vw, 48px); line-height:1.06; letter-spacing:-.05em; font-weight:800;
  margin:14px 0 0; padding:0; color:var(--navy);}
.tdl-seccion h2 em{font-style:normal; color:var(--azul);}

/* Títulos de Streamlit */
h3{font-weight:750 !important; letter-spacing:-.03em; color:var(--navy);}
h3 [data-testid="stHeaderActionElement"]{display:none;}

/* Secciones como tarjetas blancas (como .form-card del front) */
[class*="st-key-tarjeta_"]{background:#fff; border:1px solid var(--linea); border-radius:12px;
  padding:28px 30px 24px; box-shadow:0 15px 40px #0f172a0c;}
[class*="st-key-tarjeta_"] h3{padding-top:0;}
/* Si una sección no tiene nada que mostrar (p. ej. falta el análisis), no se dibuja la tarjeta */
.st-key-tarjeta_pca:not(:has(h3, [data-testid="stAlert"])),
.st-key-tarjeta_manova:not(:has(h3, [data-testid="stAlert"])){display:none;}

/* Pronóstico: tarjeta oscura, cifras apiladas */
.st-key-tarjeta_respuesta{background:var(--oscura); border-color:var(--oscura);
  box-shadow:0 25px 55px #0f172a25; color:#f8fafc;}
.st-key-tarjeta_respuesta h3{color:#fff !important;}
.st-key-tarjeta_respuesta [data-testid="stHorizontalBlock"]{flex-direction:column; gap:0;}
.st-key-tarjeta_respuesta [data-testid="stColumn"]{width:100% !important; flex:1 1 auto !important;}
.st-key-tarjeta_respuesta [data-testid="stMetric"]{background:transparent; border:0;
  border-top:1px solid #35445a; border-radius:0; padding:16px 0 10px; box-shadow:none;}
.st-key-tarjeta_respuesta [data-testid="stMetricLabel"] p{color:#91b9ff !important;}
.st-key-tarjeta_respuesta [data-testid="stMetricValue"]{color:#fff; font-size:clamp(32px, 3.4vw, 46px);
  letter-spacing:-.04em; font-weight:800;}
.st-key-tarjeta_respuesta blockquote{border-left:3px solid #60a5fa; margin-top:8px; opacity:1;}
.st-key-tarjeta_respuesta blockquote p{color:#c7d4e4; font-size:15px;}
.st-key-tarjeta_respuesta blockquote strong{color:#fff;}

/* Simulador: banda azul clara a todo lo ancho, texto a la izquierda y formulario a la derecha */
.st-key-simulador{background:var(--simulador); box-shadow:0 0 0 100vmax var(--simulador);
  clip-path:inset(0 -100vmax); padding:0 0 64px; margin-top:72px;}
.st-key-simulador .tdl-seccion{padding-top:64px;}
.st-key-intro_negocio h3{font-size:clamp(30px, 3vw, 42px) !important; line-height:1.08; letter-spacing:-.045em;}
.st-key-intro_negocio [data-testid="stMarkdownContainer"] p{font-size:17px; color:var(--texto2);}
.st-key-intro_negocio [data-testid="stCaptionContainer"]{border-left:3px solid var(--azul);
  padding:2px 0 2px 16px; color:#334155;}
.st-key-tarjeta_negocio [data-testid="stExpander"] details{border:0; background:transparent;}
.st-key-tarjeta_negocio [data-testid="stExpander"] summary{border-bottom:1px solid #e2e8f0;
  padding-left:0; font-size:17px;}

/* Métricas como mini tarjetas con etiqueta azul */
[data-testid="stMetric"]{background:var(--papel); border:1px solid var(--linea); border-radius:10px;
  padding:14px 16px;}
[data-testid="stMetricLabel"] p{font-size:11px !important; letter-spacing:.12em; font-weight:800;
  text-transform:uppercase; color:var(--azul); line-height:1.35;}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] *{white-space:normal !important;
  overflow:visible !important; text-overflow:clip !important;}
[data-testid="stMetricValue"]{font-weight:750; letter-spacing:-.03em; color:var(--navy);}
.st-key-tarjeta_negocio [data-testid="stMetric"]{background:#eff6ff; border-color:#dbeafe; padding:12px 14px;}
/* En el formulario las columnas son angostas: cifras más chicas para que no se corten con "…" */
.st-key-tarjeta_negocio [data-testid="stMetricValue"]{font-size:clamp(20px, 1.7vw, 26px);}

/* Desplegables */
[data-testid="stExpander"] details{background:#fff; border:1px solid var(--linea); border-radius:10px;}
[data-testid="stExpander"] summary{font-weight:650;}

/* Botones de Streamlit como los del front */
.stButton button, .stDownloadButton button{background:var(--azul); color:#fff; border:0;
  border-radius:7px; font-weight:700; padding:.65rem 1.15rem;
  transition:background-color 180ms ease, transform 160ms var(--ease-out);}
.stButton button p, .stDownloadButton button p{color:#fff; font-weight:700;}
.stButton button:active:not(:disabled), .stDownloadButton button:active{transform:scale(.97);}
.stButton button:disabled{background:#cbd5e1; color:#475569;}
.stButton button:disabled p{color:#475569;}

@media (hover:hover) and (pointer:fine){
  .stButton button:hover:not(:disabled), .stDownloadButton button:hover{background:var(--azul-hover); color:#fff;}
  .tdl-primario:hover{background:var(--azul-hover);}
  .tdl-secundario:hover{background:#eff6ff;}
  .tdl-nav a:hover{color:var(--azul) !important;}
  [data-testid="stExpander"] summary:hover{color:var(--azul);}
}

/* Foco visible ámbar, igual que el front (los campos ya muestran su borde azul de foco) */
a:focus-visible, button:focus-visible, summary:focus-visible{
  outline:3px solid #f59e0b !important; outline-offset:3px;}

[data-testid="stMarkdownContainer"] a{color:#1d4ed8; font-weight:600;}

/* Pie oscuro a todo lo ancho (como footer del front) */
.st-key-pie{background:var(--navy); box-shadow:0 0 0 100vmax var(--navy); clip-path:inset(0 -100vmax);
  padding:40px 0 44px; margin-top:88px;}
.st-key-pie .tdl-marca{color:#fff;}
.st-key-pie .tdl-sello{background:var(--azul);} .st-key-pie .tdl-sello span{color:#fff;}
.st-key-pie .tdl-marca small{color:#a2b6ce;}
.st-key-pie p, .st-key-pie [data-testid="stCaptionContainer"]{color:#a2b6ce !important;}
.st-key-pie strong{color:#fff;}
.st-key-pie a{color:#93c5fd !important;}

@media (max-width:900px){
  .tdl-nav{display:none;}
  .tdl-hero{grid-template-columns:1fr; padding-top:28px; gap:40px;}
  .tdl-banda{grid-template-columns:1fr; gap:14px;}
  .tdl-banda div + div{border:0; padding:0;}
}
@media (max-width:640px){
  [data-testid="stMainBlockContainer"]{padding-left:16px; padding-right:16px;}
  .tdl-top{height:64px;}
  .tdl-top{gap:16px;}
  .tdl-marca{white-space:nowrap;}
  .tdl-top .tdl-marca small{display:none;}
  .tdl-top .tdl-enlace{font-size:13px; white-space:nowrap;}
  .tdl-largo{display:none;}
  .tdl-arte{padding:24px 22px 20px;}
  .tdl-cifra{font-size:40px;}
  .tdl-contenedores{left:4%;}
  .tdl-contenedores i{width:24px;}
  .tdl-seccion{padding-top:52px;}
  [class*="st-key-tarjeta_"]{padding:22px 18px 18px;}
}
@media (prefers-reduced-motion:reduce){
  .stButton button, .stDownloadButton button, .tdl-boton{transition:none;}
}
</style>
"""

MARCA = ('<span class="tdl-sello" aria-hidden="true">M<span>.</span></span>'
         '<span>TRUSTED DATA LAB<small>OBSERVATORIO · MANZANILLO</small></span>')


def aplicar() -> None:
    """Inyecta la hoja de estilo (no ocupa espacio en la página)."""
    st.html(CSS)


def barra_superior(repo: str) -> None:
    st.html(
        '<header class="tdl-top">'
        f'<a class="tdl-marca" href="#inicio" aria-label="Inicio del observatorio">{MARCA}</a>'
        '<nav class="tdl-nav" aria-label="Secciones">'
        '<a href="#pronostico">Pronóstico</a><a href="#operacion">Planeación</a>'
        '<a href="#entorno">Entorno</a><a href="#confianza">Confianza</a></nav>'
        f'<a class="tdl-enlace" href="{escape(repo)}" target="_blank" rel="noopener">'
        'Código<span class="tdl-largo"> y metodología</span> <span aria-hidden="true">↗</span></a>'
        '</header>'
    )


def hero(valor: float, mes: str, serie: list[tuple[str, float]]) -> None:
    """Hero de dos columnas. `serie`: (mes, TEU) de los últimos meses observados."""
    valores = [v for _, v in serie]
    bajo, alto = min(valores), max(valores)
    barras = "".join(
        f'<i title="{escape(m)}: {v:,.0f} TEU" '
        f'style="height:{28 + 44 * (v - bajo) / ((alto - bajo) or 1):.0f}px"></i>'
        for m, v in serie)
    st.html(
        '<section class="tdl-hero" id="inicio">'
        '<div>'
        '<p class="tdl-ceja">Observatorio del Puerto de Manzanillo</p>'
        '<h1>Lo que mueve el puerto, <em>mes a mes y con datos.</em></h1>'
        '<p class="tdl-intro">Contenedores movidos cada mes, medidos en TEU (un TEU = un contenedor '
        'de 20 pies), con su pronóstico, un simulador de costos para transportistas y el contexto '
        'geográfico del puerto.</p>'
        '<div class="tdl-acciones">'
        '<a class="tdl-boton tdl-primario" href="#pronostico">Ver el pronóstico</a>'
        '<a class="tdl-boton tdl-secundario" href="#operacion">Calcular mi operación</a></div>'
        f'<p class="tdl-sutil">Último mes publicado por ASIPONA: <strong>{escape(mes)}</strong>.</p>'
        '</div>'
        f'<div class="tdl-arte" role="img" aria-label="Movimiento de {escape(mes)}: {valor:,.0f} TEU">'
        '<div class="tdl-arte-top"><div><span class="tdl-mini">Contexto portuario</span>'
        '<h2>Manzanillo, México</h2></div><span class="tdl-insignia">Dato observado</span></div>'
        '<div class="tdl-regla"></div>'
        '<span class="tdl-mini">Movimiento mensual</span>'
        f'<strong class="tdl-cifra">{valor:,.0f} <small>TEU</small></strong>'
        f'<p class="tdl-periodo">Periodo: {escape(mes)}</p>'
        '<div class="tdl-puerto" aria-hidden="true"><div class="tdl-horizonte"></div>'
        '<div class="tdl-grua uno"></div><div class="tdl-grua dos"></div>'
        f'<div class="tdl-contenedores">{barras}</div></div>'
        '<div class="tdl-arte-pie"><span>Fuente: ASIPONA Manzanillo</span>'
        f'<span>Contenedores: últimos {len(serie)} meses</span></div>'
        '</div>'
        '</section>'
    )


def banda(puntos: list[tuple[str, str]]) -> None:
    st.html('<section class="tdl-banda">' + "".join(
        f'<div><span>{i:02d} / {escape(t.upper())}</span><p>{escape(p)}</p></div>'
        for i, (t, p) in enumerate(puntos, 1)) + '</section>')


def seccion(ancla: str, ceja: str, titulo: str = "", resalte: str = "") -> None:
    """Encabezado de sección: ceja azul y, si se da, título grande con una parte en azul."""
    h2 = f'<h2>{escape(titulo)} <em>{escape(resalte)}</em></h2>' if titulo else ""
    st.html(f'<div class="tdl-seccion" id="{ancla}"><p class="tdl-ceja">{escape(ceja)}</p>{h2}</div>')


def pie_marca() -> None:
    st.html(f'<div class="tdl-marca">{MARCA}</div>')


def tarjeta(nombre: str):
    """Contenedor que el CSS dibuja como tarjeta blanca (u oscura para el pronóstico)."""
    return st.container(key=f"tarjeta_{nombre}")
