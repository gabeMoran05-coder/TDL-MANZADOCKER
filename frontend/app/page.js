'use client';

import { useEffect, useState } from 'react';

const campos = [
  ['solicitados', 'Servicios solicitados', 'servicios'],
  ['capacidad', 'Capacidad disponible', 'servicios'],
  ['tarifa', 'Ingreso por servicio', 'MXN'],
  ['costo_variable', 'Costo variable por servicio', 'MXN'],
  ['horas_espera', 'Espera por servicio', 'horas'],
  ['costo_hora', 'Costo por hora de espera', 'MXN'],
  ['costos_fijos', 'Costos fijos del periodo', 'MXN'],
  ['suscripcion', 'Costo de la herramienta', 'MXN'],
];
const dinero = (valor) => new Intl.NumberFormat('es-MX', { style: 'currency', currency: 'MXN', maximumFractionDigits: 0 }).format(valor);

export default function Home() {
  const [indicador, setIndicador] = useState(null);
  const [estado, setEstado] = useState('Cargando el dato publicado…');
  const [valores, setValores] = useState({});
  const [resultado, setResultado] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    const controlador = new AbortController();
    fetch('/api/v1/observatorio/', { signal: controlador.signal })
      .then((r) => { if (!r.ok) throw new Error(); return r.json(); })
      .then((dato) => { setIndicador(dato); setEstado('Dato observado'); })
      .catch((e) => { if (e.name !== 'AbortError') setEstado('Dato no disponible. Inicia la API local.'); });
    return () => controlador.abort();
  }, []);

  async function calcular(e) {
    e.preventDefault(); setError(''); setResultado(null);
    try {
      const body = Object.fromEntries(campos.map(([clave]) => [clave, Number(valores[clave])]));
      const respuesta = await fetch('/api/v1/escenarios/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
      if (!respuesta.ok) throw new Error();
      const datos = await respuesta.json(); setResultado(datos.resultados);
    } catch { setError('No se pudo calcular el escenario. Revisa los valores y que la API local esté disponible.'); }
  }

  return <main>
    <header className="topbar"><a className="brand" href="#inicio" aria-label="PortIQ inicio"><span className="brandmark">P<span>.</span></span><span>PORTIQ<small>PORT INTELLIGENCE</small></span></a><nav aria-label="Principal"><a href="#observatorio">Observatorio</a><a href="#simulador">Simulador</a><a href="#metodologia">Metodología</a></nav><a className="toplink" href="https://tdl-manzadocker.streamlit.app/">Abrir observatorio <span aria-hidden="true">↗</span></a></header>
    <section className="hero" id="inicio"><div className="hero-copy"><p className="eyebrow"><span></span> INTELIGENCIA PARA EL TRANSPORTE</p><h1>Mejores decisiones comienzan con <em>mejor información.</em></h1><p className="intro">Inteligencia portuaria que convierte tus datos en mejores decisiones. Conoce tus costos, planea tu capacidad y entiende el contexto del puerto.</p><div className="actions"><a className="button primary" href="#simulador">Explorar simulador</a><a className="button secondary" href="#observatorio">Ver el observatorio</a></div><p className="subtle">Una herramienta en desarrollo para transportistas de Manzanillo.</p></div>
    <div className="hero-art" aria-label="Resumen del observatorio"><div className="art-top"><div><span className="mini-label">CONTEXTO PORTUARIO</span><h2>Manzanillo, México</h2></div><span className="badge">{estado}</span></div><div className="art-rule"></div><div className="art-main"><span className="mini-label">MOVIMIENTO MENSUAL</span><strong>{indicador ? new Intl.NumberFormat('es-MX').format(indicador.teu) : '—'} <small>TEU</small></strong><p>{indicador ? `Periodo: ${indicador.periodo.slice(0, 7)}` : 'Esperando datos del observatorio'}</p></div><div className="port-shape" aria-hidden="true"><div className="horizon"></div><div className="crane one"></div><div className="crane two"></div><div className="containers"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></div><div className="art-foot"><span>Fuente: ASIPONA Manzanillo</span><span>Dato observado</span></div></div></section>
    <section className="band"><div><span>01 / CONTEXTO</span><p>Información portuaria con procedencia.</p></div><div><span>02 / PLANEACIÓN</span><p>Escenarios con tus propios costos.</p></div><div><span>03 / CLARIDAD</span><p>Supuestos visibles en cada cálculo.</p></div></section>
    <section className="section overview" id="observatorio"><div><p className="eyebrow">EL CONTEXTO IMPORTA</p><h2>Conoce el puerto.<br/><em>Planea tu operación.</em></h2></div><div><p>El movimiento portuario ayuda a entender el entorno; tus ingresos y costos dependen de tu operación. PortIQ mantiene esas dos perspectivas separadas.</p><a className="text-link" href="https://tdl-manzadocker.streamlit.app/">Explorar el observatorio existente ↗</a></div></section>
    <section className="simulator" id="simulador"><div className="sim-intro"><p className="eyebrow">HERRAMIENTA DE PLANEACIÓN</p><h2>Haz cuentas<br/><em>con claridad.</em></h2><p>Introduce tus propios datos para estimar capacidad, costo de espera y resultado operativo mensual.</p><div className="notice"><strong>Antes de comenzar</strong><p>Es un escenario, no una predicción de ingresos ni ahorro comprobado. Usa cifras del mismo periodo y evita incluir la espera dos veces.</p></div><p className="privacy">Las entradas se procesan en la API local de desarrollo y no se guardan.</p></div><div className="form-card"><div className="form-heading"><div><span className="mini-label">ESCENARIO MENSUAL</span><h3>Tu operación</h3></div><span className="form-label">MXN · SIN IVA</span></div><form onSubmit={calcular}><div className="fields">{campos.map(([clave, nombre, unidad]) => <label key={clave}>{nombre}<span className="input-wrap"><input type="number" min="0" step={clave === 'solicitados' || clave === 'capacidad' ? '1' : 'any'} required value={valores[clave] ?? ''} onChange={(e) => { setValores({...valores, [clave]: e.target.value}); setResultado(null); }}/><span>{unidad}</span></span></label>)}</div><button className="button primary submit" type="submit">Calcular escenario</button></form>{error && <p className="error" role="alert">{error}</p>}{resultado && <div className="result" aria-live="polite"><span className="mini-label">RESULTADO OPERATIVO ESTIMADO</span><strong>{dinero(resultado.resultado_operativo_estimado)}</strong><p>{resultado.servicios_atendibles} servicios atendibles · {resultado.servicios_sin_capacidad} sin capacidad</p><p>Costo estimado de espera: {dinero(resultado.costo_esperas_estimado)}</p></div>}</div></section>
    <section className="method section" id="metodologia"><p className="eyebrow">TRANSPARENCIA POR DISEÑO</p><h2>La fuente y los supuestos<br/><em>siempre a la vista.</em></h2><div className="method-grid"><article><span>01</span><h3>Datos con origen</h3><p>El observatorio usa fuentes públicas y conserva información de procedencia.</p></article><article><span>02</span><h3>Estimaciones identificadas</h3><p>Un escenario financiero depende de las cifras que introduces y no acredita un ahorro.</p></article><article><span>03</span><h3>Herramientas en evolución</h3><p>La plataforma empresarial y sus integraciones privadas siguen en desarrollo.</p></article></div></section>
    <footer><a className="brand" href="#inicio"><span className="brandmark">P<span>.</span></span><span>PORTIQ<small>PORT INTELLIGENCE</small></span></a><p>Contexto portuario. Decisiones más informadas.</p><a href="https://github.com/gabeMoran05-coder/TDL-MANZADOCKER">Código y metodología</a></footer>
  </main>;
}
