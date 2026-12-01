'use client';

import { useEffect, useState } from 'react';
import ComparadorCotizacion from './comparador';

const vacia = {fecha:'', origen:'', destino:'', distancia_km:'', proveedor:'Manual', perfil_vehiculo:'Sin validar', fecha_consulta_utc:null, procedencia_distancia:'manual', advertencias_ruta:'', costo_km_mxn:'', casetas_mxn:'', otros_costos_mxn:'', espera_horas:'', costo_hora_mxn:'', precio_mxn:'', supuestos:'', estado:'borrador'};
const campos = [
  ['fecha','Fecha','date'], ['origen','Origen','text'], ['destino','Destino','text'],
  ['distancia_km','Distancia total (km)','number'], ['proveedor','Proveedor o fuente','text'],
  ['perfil_vehiculo','Perfil de vehículo','text'], ['costo_km_mxn','Costo por km sin espera (MXN)','number'],
  ['casetas_mxn','Casetas ingresadas manualmente (MXN)','number'], ['otros_costos_mxn','Otros costos, sin casetas ni espera (MXN)','number'],
  ['espera_horas','Espera (horas)','number'], ['costo_hora_mxn','Costo por hora de espera (MXN)','number'],
  ['precio_mxn','Precio del servicio (MXN)','number'], ['advertencias_ruta','Advertencias de la ruta','text'], ['supuestos','Supuestos y limitaciones','text'],
];
const moneda = (v) => new Intl.NumberFormat('es-MX',{style:'currency',currency:'MXN'}).format(Number(v));

export default function Cotizaciones() {
  const [token,setToken] = useState(''); const [empresas,setEmpresas] = useState([]); const [empresa,setEmpresa] = useState('');
  const [sesion,setSesion] = useState(null); const [error,setError] = useState(''); const [form,setForm] = useState(vacia);
  const [editando,setEditando] = useState(null); const [items,setItems] = useState([]); const [lugares,setLugares] = useState([]);
  const [lugar,setLugar] = useState({nombre:'',latitud:'',longitud:''});
  useEffect(() => { let activo=true; async function inicializar(){
    try { const [c,e] = await Promise.all([fetch('/api/v1/csrf/'),fetch('/api/v1/empresas/',{cache:'no-store'})]);
      if(!activo)return; if(!e.ok){setSesion(false);return;} const lista=await e.json(); const t=await c.json();
      setToken(t.csrfToken);setEmpresas(lista);setEmpresa(String(lista[0]?.id||''));setSesion(true);
    } catch {if(activo)setError('No se pudo conectar con la API local.');}
  } inicializar(); return()=>{activo=false;}; },[]);
  useEffect(()=>{ let activo=true;setItems([]);setLugares([]);setEditando(null);setForm(vacia);if(!empresa)return;
    Promise.all(['cotizaciones','ubicaciones'].map(x=>fetch(`/api/v1/empresas/${empresa}/${x}/`,{cache:'no-store'})))
      .then(async ([a,b])=>{if(!a.ok||!b.ok)throw new Error();return Promise.all([a.json(),b.json()]);})
      .then(([a,b])=>{if(activo){setItems(a);setLugares(b);}}).catch(()=>{if(activo)setError('No se pudieron cargar los datos de la empresa.');});
    return()=>{activo=false;};
  },[empresa]);
  async function peticion(url,metodo,body){const r=await fetch(url,{method:metodo,headers:{'Content-Type':'application/json','X-CSRFToken':token},body:JSON.stringify(body)});if(!r.ok)throw new Error('No se pudo guardar. Revisa los datos y tus permisos.');return r.json();}
  async function guardar(e){e.preventDefault();setError('');try{
    const url=`/api/v1/empresas/${empresa}/cotizaciones/${editando ? `${editando}/` : ''}`;
    const dato=await peticion(url,editando?'PATCH':'POST',form);
    setItems(prev=>[dato,...prev.filter(x=>x.id!==dato.id)].slice(0,100));setEditando(null);setForm(vacia);
  }catch(e){setError(e.message);}}
  async function duplicar(id){setError('');try{const x=await peticion(`/api/v1/empresas/${empresa}/cotizaciones/${id}/duplicar/`,'POST',{});setItems(prev=>[x,...prev].slice(0,100));}catch(e){setError(e.message);}}
  async function guardarLugar(e){e.preventDefault();setError('');try{const x=await peticion(`/api/v1/empresas/${empresa}/ubicaciones/`,'POST',lugar);setLugares(prev=>[x,...prev].slice(0,100));setLugar({nombre:'',latitud:'',longitud:''});}catch(e){setError(e.message);}}
  function editar(x){setEditando(x.id);setForm(Object.fromEntries(Object.keys(vacia).map(k=>[k,x[k]??vacia[k]])));document.getElementById('formulario').scrollIntoView({behavior:'smooth'});}
  function transferir(x){setEditando(null);setForm({...vacia,...x});document.getElementById('formulario').scrollIntoView({behavior:'smooth'});}
  return <main><header className="topbar"><a className="brand" href="/"><span className="brandmark">P<span>.</span></span><span>PORTIQ<small>PORT INTELLIGENCE</small></span></a><a className="toplink" href="/operacion/">Volver a mi operación</a></header>
    <section className="private-page"><div className="private-header"><div><p className="eyebrow">ESPACIO DE PRUEBA LOCAL</p><h1>Recorridos y cotizaciones</h1><p>Guarda los supuestos de cada servicio para tu empresa.</p></div></div>
    <div className="notice"><strong>Solo datos de prueba</strong><p>Se guardan en esta computadora. La ruta se captura manualmente; este formulario no valida accesos ni calcula casetas o restricciones. No usar con datos empresariales reales.</p></div>
    {error&&<p className="error" role="alert">{error}</p>}
    {sesion===false?<p>Para continuar, <a className="text-link" href="/operacion/">inicia sesión en Mi operación</a>.</p>:sesion&&<>
      <div className="company-picker"><label>Empresa<select value={empresa} onChange={e=>{setError('');setEmpresa(e.target.value);}}>{empresas.map(e=><option key={e.id} value={e.id}>{e.nombre}</option>)}</select></label></div>
      {!empresa?<p>No tienes una empresa activa asignada.</p>:<>
      <ComparadorCotizacion key={empresa} empresa={empresa} token={token} lugares={lugares} onTransfer={transferir}/>
      <div className="operation-grid"><div className="form-card" id="formulario"><h2>{editando?'Editar cotización':'Nueva cotización'}</h2><p>Revisa la ruta y los datos antes de guardar. Montos estimados en MXN, sin IVA. No dupliques casetas ni espera en otros costos; usa cero solo si está confirmado.</p>
        <p>Procedencia de distancia: {form.procedencia_distancia === 'proveedor' ? 'respuesta del proveedor, revisable por el usuario' : 'captura o modificación manual'}. {form.fecha_consulta_utc ? `Consulta: ${form.fecha_consulta_utc}` : ''}</p>
        {lugares.length>0&&<div className="private-fields">{['origen','destino'].map(k=><label key={k}>Usar ubicación guardada como {k}<select value="" onChange={e=>{const l=lugares.find(x=>String(x.id)===e.target.value);if(l)setForm(actual=>({...actual,[k]:l.nombre,procedencia_distancia:'manual',fecha_consulta_utc:null}));}}><option value="">Seleccionar</option>{lugares.map(l=><option key={l.id} value={l.id}>{l.nombre}</option>)}</select></label>)}</div>}
        <form onSubmit={guardar} className="private-fields">{campos.map(([key,label,tipo])=><label key={key}>{label}<input required={!['supuestos','advertencias_ruta'].includes(key)} type={tipo} min={tipo==='number'?'0':undefined} step={key==='distancia_km'?'0.001':tipo==='number'?'0.01':undefined} maxLength={tipo==='text'?(['supuestos','advertencias_ruta'].includes(key)?2000:200):undefined} value={form[key]} onChange={e=>{const valor=e.target.value;setForm(actual=>({...actual,[key]:valor,...(['origen','destino','distancia_km','proveedor','perfil_vehiculo'].includes(key)?{procedencia_distancia:'manual',fecha_consulta_utc:null}:{})}));}}/></label>)}
          <label>Estado<select value={form.estado} onChange={e=>setForm({...form,estado:e.target.value})}><option value="borrador">Borrador</option><option value="enviada">Enviada</option><option value="aceptada">Aceptada</option><option value="rechazada">Rechazada</option></select></label>
          <button className="button primary">{editando?'Guardar cambios':'Guardar cotización'}</button>{editando&&<button type="button" className="button secondary" onClick={()=>{setEditando(null);setForm(vacia);}}>Cancelar edición</button>}</form>
      </div><div className="form-card"><h2>Cotizaciones guardadas</h2><p>Casetas y tiempos de espera son supuestos introducidos por el usuario. Máximo 100 registros recientes.</p>{items.length===0?<p>No hay cotizaciones.</p>:items.map(x=><article className="quote-card" key={x.id}><h3>{x.origen} · {x.destino}</h3><p>{x.fecha} · {x.estado} · {x.distancia_km} km · {x.proveedor} / {x.perfil_vehiculo}</p><p>Costo sin espera {moneda(x.costo_sin_espera)} · espera {moneda(x.costo_espera)} · costo total {moneda(x.costo_total)} · margen {moneda(x.margen_estimado)}</p><div className="quote-actions"><button className="button secondary" onClick={()=>editar(x)}>Editar</button><button className="button secondary" onClick={()=>duplicar(x.id)}>Duplicar</button><a className="button secondary" href={`/api/v1/empresas/${empresa}/cotizaciones/${x.id}/exportar/`}>Exportar CSV</a></div></article>)}</div></div>
      <div className="form-card saved-places"><h2>Ubicaciones frecuentes</h2><p>Guarda coordenadas revisadas; no acreditan un acceso autorizado. Los nombres se pueden escribir en la cotización.</p><form onSubmit={guardarLugar} className="private-fields"><label>Nombre<input required maxLength={120} value={lugar.nombre} onChange={e=>setLugar({...lugar,nombre:e.target.value})}/></label><label>Latitud<input required type="number" min="-90" max="90" step="0.000001" value={lugar.latitud} onChange={e=>setLugar({...lugar,latitud:e.target.value})}/></label><label>Longitud<input required type="number" min="-180" max="180" step="0.000001" value={lugar.longitud} onChange={e=>setLugar({...lugar,longitud:e.target.value})}/></label><button className="button primary">Guardar ubicación</button></form>{lugares.map(l=><p key={l.id}>{l.nombre} · {l.latitud}, {l.longitud}</p>)}</div>
      </>}</>}
    </section></main>;
}
