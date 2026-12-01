'use client';

import { useEffect, useState } from 'react';

const dinero = (n) => new Intl.NumberFormat('es-MX', {style: 'currency', currency: 'MXN'}).format(Number(n));

export default function Operacion() {
  const [token, setToken] = useState('');
  const [cuenta, setCuenta] = useState({ usuario: '', password: '' });
  const [empresas, setEmpresas] = useState([]);
  const [empresa, setEmpresa] = useState('');
  const [servicios, setServicios] = useState([]);
  const [form, setForm] = useState({fecha: '', referencia: '', ingreso_mxn: '', costo_mxn: ''});
  const [error, setError] = useState('');
  const [sesion, setSesion] = useState(false);

  async function csrf() {
    const r = await fetch('/api/v1/csrf/', {cache: 'no-store'});
    if (!r.ok) throw new Error('No fue posible conectar con la API local.');
    const dato = await r.json(); setToken(dato.csrfToken); return dato.csrfToken;
  }
  async function cargarEmpresas() {
    const r = await fetch('/api/v1/empresas/', {cache: 'no-store'});
    if (!r.ok) { setSesion(false); return; }
    const lista = await r.json(); setEmpresas(lista); setSesion(true);
    setEmpresa((actual) => lista.some((e) => String(e.id) === String(actual)) ? actual : String(lista[0]?.id ?? ''));
  }
  useEffect(() => { csrf().then(cargarEmpresas).catch((e) => setError(e.message)); }, []);
  useEffect(() => {
    if (!empresa) { setServicios([]); return; }
    let activa = true;
    fetch(`/api/v1/empresas/${empresa}/servicios/`, {cache: 'no-store'})
      .then((r) => { if (!r.ok) throw new Error('No fue posible cargar los servicios.'); return r.json(); })
      .then((datos) => { if (activa) setServicios(datos); })
      .catch((e) => { if (activa) { setServicios([]); setError(e.message); } });
    return () => { activa = false; };
  }, [empresa]);
  async function entrar(e) {
    e.preventDefault(); setError('');
    try {
      const t = await csrf();
      const r = await fetch('/api/v1/sesion/', {method:'POST', headers:{'Content-Type':'application/json','X-CSRFToken':t}, body:JSON.stringify(cuenta)});
      setCuenta({usuario:'', password:''});
      if (!r.ok) throw new Error('Credenciales inválidas o acceso no disponible.');
      await csrf(); await cargarEmpresas();
    } catch (e) { setError(e.message); }
  }
  async function salir() {
    setError('');
    try {
      const r = await fetch('/api/v1/sesion/cerrar/', {method:'POST', headers:{'X-CSRFToken':token}});
      if (!r.ok) throw new Error('No se pudo cerrar la sesión.');
      setSesion(false); setEmpresas([]); setEmpresa(''); setServicios([]); await csrf();
    } catch (e) { setError(e.message); }
  }
  async function registrar(e) {
    e.preventDefault(); setError('');
    try {
      const r = await fetch(`/api/v1/empresas/${empresa}/servicios/`, {method:'POST', headers:{'Content-Type':'application/json','X-CSRFToken':token}, body:JSON.stringify(form)});
      if (!r.ok) throw new Error('No se pudo guardar. Revisa los importes y tus permisos.');
      const creado = await r.json(); setServicios((anterior) => [creado, ...anterior].slice(0, 100));
      setForm({fecha:'', referencia:'', ingreso_mxn:'', costo_mxn:''});
    } catch (e) { setError(e.message); }
  }
  return <main><header className="topbar"><a className="brand" href="/"><span className="brandmark">P<span>.</span></span><span>PORTIQ<small>PORT INTELLIGENCE</small></span></a><a className="toplink" href="/">Volver al inicio</a></header>
    <section className="private-page"><div className="private-header"><div><p className="eyebrow">ESPACIO DE DESARROLLO LOCAL</p><h1>Mi operación</h1><p>Registra servicios y consulta su margen directo.</p></div>{sesion && <button className="button secondary" onClick={salir}>Cerrar sesión</button>}</div>
    <div className="notice"><strong>Entorno de prueba</strong><p>Los registros se guardan en esta computadora. Todavía no cuenta con todas las protecciones necesarias para información empresarial real.</p></div>
    {error && <p className="error" role="alert">{error}</p>}
    {!sesion ? <div className="form-card private-login"><h2>Iniciar sesión</h2><p>Usa un usuario creado en el entorno local.</p><form onSubmit={entrar} className="private-fields"><label>Usuario<input required autoComplete="username" value={cuenta.usuario} onChange={(e) => setCuenta({...cuenta, usuario:e.target.value})}/></label><label>Contraseña<input required type="password" autoComplete="current-password" value={cuenta.password} onChange={(e) => setCuenta({...cuenta, password:e.target.value})}/></label><button className="button primary">Entrar</button></form></div> : <>
      <div className="company-picker"><label>Empresa <select value={empresa} onChange={(e) => {setError(''); setServicios([]); setEmpresa(e.target.value);}}>{empresas.map((e) => <option key={e.id} value={e.id}>{e.nombre}</option>)}</select></label></div>
      {!empresa ? <p>Tu usuario aún no tiene una empresa activa asignada.</p> : <div className="operation-grid"><div className="form-card"><h2>Registrar servicio</h2><p>Importes en MXN, sin IVA.</p><form onSubmit={registrar} className="private-fields"><label>Fecha<input required type="date" value={form.fecha} onChange={(e) => setForm({...form,fecha:e.target.value})}/></label><label>Referencia<input required maxLength={120} value={form.referencia} onChange={(e) => setForm({...form,referencia:e.target.value})}/></label><label>Ingreso<input required type="number" min="0" step="0.01" value={form.ingreso_mxn} onChange={(e) => setForm({...form,ingreso_mxn:e.target.value})}/></label><label>Costo directo<input required type="number" min="0" step="0.01" value={form.costo_mxn} onChange={(e) => setForm({...form,costo_mxn:e.target.value})}/></label><button className="button primary">Guardar servicio</button></form></div>
      <div className="form-card"><h2>Servicios recientes</h2><p>Margen directo = ingreso menos costo directo; no incluye costos fijos.</p>{servicios.length === 0 ? <p>No hay servicios registrados.</p> : <div className="table-wrap"><table><thead><tr><th>Fecha</th><th>Referencia</th><th>Ingreso</th><th>Costo</th><th>Margen</th></tr></thead><tbody>{servicios.map((s) => <tr key={s.id}><td>{s.fecha}</td><td>{s.referencia}</td><td>{dinero(s.ingreso_mxn)}</td><td>{dinero(s.costo_mxn)}</td><td>{dinero(s.margen_mxn)}</td></tr>)}</tbody></table></div>}<p className="privacy">Se muestran hasta 100 registros recientes.</p></div></div>}
    </>}</section></main>;
}
