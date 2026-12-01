'use client';
import {useState} from 'react';

const camposCamion=[['altura_cm','Altura (cm)'],['ancho_cm','Ancho (cm)'],['largo_cm','Largo (cm)'],['peso_kg','Peso actual (kg)'],['peso_bruto_kg','Peso bruto máximo (kg)'],['ejes','Número de ejes']];
const costos=[['costo_km_mxn','Costo por km sin espera (MXN)'],['casetas_mxn','Casetas manuales (MXN)'],['otros_costos_mxn','Otros costos sin casetas (MXN)'],['espera_horas','Espera manual (horas)'],['costo_hora_mxn','Costo por hora de espera (MXN)'],['precio_mxn','Precio del servicio (MXN)']];
const inicial={origen_nombre:'',origen_lat:'',origen_lon:'',destino_nombre:'',destino_lat:'',destino_lon:'',modo:'automovil',regreso:false,acepto:false};

export default function ComparadorCotizacion({empresa,token,lugares,onTransfer}) {
  const [datos,setDatos]=useState(inicial); const [vehiculo,setVehiculo]=useState({}); const [coste,setCoste]=useState({});
  const [resultado,setResultado]=useState(null); const [error,setError]=useState(''); const [cargando,setCargando]=useState(false);
  function cambiar(k,v){setDatos(x=>({...x,[k]:v}));setResultado(null);}
  function punto(k,id){const l=lugares.find(x=>String(x.id)===id);if(l){setDatos(x=>({...x,[`${k}_nombre`]:l.nombre,[`${k}_lat`]:l.latitud,[`${k}_lon`]:l.longitud,acepto:false}));setResultado(null);}}
  async function calcular(e){e.preventDefault();setError('');setResultado(null);setCargando(true);
    try{const cuerpo={origen:{lat:Number(datos.origen_lat),lon:Number(datos.origen_lon)},destino:{lat:Number(datos.destino_lat),lon:Number(datos.destino_lon)},modo:datos.modo,regreso:datos.regreso,acepto_envio:datos.acepto};
      if(datos.modo==='camion')cuerpo.vehiculo=Object.fromEntries(camposCamion.map(([k])=>[k,Number(vehiculo[k])]));
      const r=await fetch(`/api/v1/empresas/${empresa}/consulta-ruta/`,{method:'POST',headers:{'Content-Type':'application/json','X-CSRFToken':token},body:JSON.stringify(cuerpo)});
      const json=await r.json();if(!r.ok)throw new Error(json.detalle||'No se pudo consultar la ruta.');setResultado(json);
    }catch(e){setError(e.message);}finally{setCargando(false);}}
  function transferir(){const hoy=new Date();const fecha=`${hoy.getFullYear()}-${String(hoy.getMonth()+1).padStart(2,'0')}-${String(hoy.getDate()).padStart(2,'0')}`;
    onTransfer({fecha,origen:datos.origen_nombre,destino:datos.destino_nombre,distancia_km:String(resultado.distancia_km),proveedor:resultado.proveedor,perfil_vehiculo:resultado.perfil_vehiculo,fecha_consulta_utc:resultado.fecha_consulta_utc,procedencia_distancia:'proveedor',advertencias_ruta:resultado.avisos.join('; ').slice(0,2000),...Object.fromEntries(Object.entries(coste).filter(([,v])=>v!==''))});}
  return <div className="form-card saved-places"><h2>Calcular y transferir recorrido</h2><p>Introduce o selecciona coordenadas verificadas. El comparador envía únicamente coordenadas y, para camión, características del vehículo al proveedor. No envíes datos confidenciales. El mapa del observatorio permite buscar y revisar puntos.</p>
    <form onSubmit={calcular} className="private-fields">{['origen','destino'].map(k=><fieldset key={k}><legend>{k==='origen'?'Origen':'Destino'}</legend>{lugares.length>0&&<label>Usar ubicación guardada<select value="" onChange={e=>punto(k,e.target.value)}><option value="">Seleccionar</option>{lugares.map(l=><option key={l.id} value={l.id}>{l.nombre}</option>)}</select></label>}
      <label>Nombre o referencia<input required maxLength={200} value={datos[`${k}_nombre`]} onChange={e=>cambiar(`${k}_nombre`,e.target.value)}/></label>
      <label>Latitud<input required type="number" min="-90" max="90" step="0.000001" value={datos[`${k}_lat`]} onChange={e=>cambiar(`${k}_lat`,e.target.value)}/></label>
      <label>Longitud<input required type="number" min="-180" max="180" step="0.000001" value={datos[`${k}_lon`]} onChange={e=>cambiar(`${k}_lon`,e.target.value)}/></label></fieldset>)}
      <label>Perfil de ruta<select value={datos.modo} onChange={e=>cambiar('modo',e.target.value)}><option value="automovil">Automóvil · HeiGIT</option><option value="camion">Camión · HERE</option></select></label>
      {datos.modo==='camion'&&<fieldset><legend>Datos del camión</legend>{camposCamion.map(([k,l])=><label key={k}>{l}<input required type="number" min="1" step="1" value={vehiculo[k]??''} onChange={e=>{setVehiculo({...vehiculo,[k]:e.target.value});setResultado(null);}}/></label>)}</fieldset>}
      <label><input type="checkbox" checked={datos.regreso} onChange={e=>cambiar('regreso',e.target.checked)}/> Incluir regreso</label>
      <label><input type="checkbox" required checked={datos.acepto} onChange={e=>cambiar('acepto',e.target.checked)}/> Revisé ambos puntos y autorizo el envío al proveedor seleccionado.</label>
      <button className="button secondary" disabled={cargando}>{cargando?'Consultando…':'Calcular ruta'}</button>
    </form>{error&&<p className="error" role="alert">{error}</p>}{resultado&&<div className="result" aria-live="polite"><strong>{resultado.distancia_km} km</strong><p>{resultado.proveedor} · {resultado.perfil_vehiculo} · {resultado.fecha_consulta_utc}</p><p>Duración estimada: {resultado.duracion_min} min. No incluye espera ni casetas.</p>{resultado.avisos.map((a,i)=><p key={i}>{a}</p>)}
      <p>Opcional: captura importes manuales para transferirlos. No se consultan casetas ni esperas al proveedor.</p><div className="private-fields">{costos.map(([k,l])=><label key={k}>{l}<input type="number" min="0" step="0.01" value={coste[k]??''} onChange={e=>setCoste({...coste,[k]:e.target.value})}/></label>)}</div><button type="button" className="button primary" onClick={transferir}>Revisar en cotización</button></div>}
  </div>;
}
