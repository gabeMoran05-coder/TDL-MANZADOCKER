"""Calcula costos, punto de equilibrio y escenarios del modelo de negocio E4.

Cada entrada lleva su origen: 'medido' (repositorio o API de GitHub), 'fuente' (precio
público citado en docs/E4/modelo-negocio.md) o 'supuesto' (decisión del equipo, sin fuente).
Montos en MXN al mes, sin IVA. Uso: python -m scripts.modelo_negocio_e4
"""
import csv
import json
import math
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / 'calidad' / 'e4' / 'modelo_negocio.json'
MES_FIX = '2026-11-01'


def tipo_cambio():
    """FIX promedio de noviembre de 2026 capturado por el propio pipeline."""
    with open(RAIZ / 'data' / 'plata' / 'banxico_mensual.csv', encoding='utf-8') as archivo:
        for fila in csv.DictReader(archivo):
            if fila['fecha'] == MES_FIX:
                return float(fila['fix_promedio_mxn_usd'])
    raise ValueError(f'No hay FIX para {MES_FIX}')


def entradas(fix):
    servidor_usd = 12.0 * 1.20  # Droplet 2 GB + respaldo semanal (20 % del Droplet)
    return {
        'precio_mensual': {'valor': 1490.0, 'origen': 'supuesto',
                           'nota': 'Precio propuesto; ningún cliente lo ha aceptado'},
        'tipo_cambio_mxn_usd': {'valor': round(fix, 4), 'origen': 'medido',
                                'nota': f'FIX promedio {MES_FIX[:7]}, data/plata/banxico_mensual.csv'},
        'servidor': {'valor': round(servidor_usd * fix, 2), 'origen': 'fuente',
                     'nota': 'DigitalOcean Basic 2 GB, 12 USD + 20 % respaldo semanal'},
        'dominio': {'valor': round(612.99 / 12, 2), 'origen': 'fuente',
                    'nota': 'Dominio .com.mx, renovación 612.99 MXN al año (Hostinger)'},
        'tablero_publico_y_ci': {'valor': 0.0, 'origen': 'medido',
                                 'nota': 'Streamlit Community Cloud y GitHub Actions gratuitos'},
        'contabilidad': {'valor': 1000.0, 'origen': 'supuesto',
                         'nota': 'Honorarios de contador; sin cotización'},
        'horas_operacion': {'valor': 4.5, 'origen': 'supuesto',
                            'nota': 'Revisión diaria e incidentes, base en lo observado 9/11-3/12'},
        'horas_reporte_mensual': {'valor': 3.0, 'origen': 'supuesto',
                                  'nota': 'Regenerar, revisar y redactar el reporte del mes'},
        'horas_venta': {'valor': 6.0, 'origen': 'supuesto',
                        'nota': 'Buscar y atender prospectos'},
        'horas_soporte_por_cliente': {'valor': 1.0, 'origen': 'supuesto',
                                      'nota': 'Dudas y carga de datos del cliente'},
        'comision_porcentaje': {'valor': 0.036, 'origen': 'fuente',
                                'nota': 'Stripe México, tarjeta nacional'},
        'comision_fija': {'valor': 3.0, 'origen': 'fuente', 'nota': 'Stripe México, por cobro'},
        'iva_sobre_comision': {'valor': 0.16, 'origen': 'fuente', 'nota': 'IVA sobre la comisión'},
    }


def escenario(e, valor_hora, clientes):
    v = {k: d['valor'] for k, d in e.items()}
    infraestructura = v['servidor'] + v['dominio'] + v['tablero_publico_y_ci']
    horas_fijas = v['horas_operacion'] + v['horas_reporte_mensual'] + v['horas_venta']
    fijo = infraestructura + v['contabilidad'] + horas_fijas * valor_hora
    comision = (v['precio_mensual'] * v['comision_porcentaje'] + v['comision_fija']) * (
        1 + v['iva_sobre_comision'])
    variable = v['horas_soporte_por_cliente'] * valor_hora + comision
    contribucion = v['precio_mensual'] - variable
    ingreso = clientes * v['precio_mensual']
    costo = fijo + clientes * variable
    return {
        'valor_hora': valor_hora, 'clientes': clientes,
        'costo_fijo': round(fijo, 2), 'costo_variable_por_cliente': round(variable, 2),
        'ingreso': round(ingreso, 2), 'costo_total': round(costo, 2),
        'resultado': round(ingreso - costo, 2),
        'costo_por_cliente': round(costo / clientes, 2),
        'clientes_equilibrio': math.ceil(fijo / contribucion) if contribucion > 0 else None,
    }


def main():
    e = entradas(tipo_cambio())
    escenarios = [escenario(e, h, c) for h in (150, 250, 400) for c in (3, 5, 10)]
    evidencia = {
        'descripcion': 'Modelo de negocio E4: MXN al mes, sin IVA, antes de impuestos.',
        'entradas': e,
        'horas_fijas_mes': sum(e[k]['valor'] for k in
                               ('horas_operacion', 'horas_reporte_mensual', 'horas_venta')),
        'escenarios': escenarios,
    }
    SALIDA.write_text(json.dumps(evidencia, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for s in escenarios:
        print(s)


if __name__ == '__main__':
    main()
