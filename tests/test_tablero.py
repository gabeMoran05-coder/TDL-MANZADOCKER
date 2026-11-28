"""Prueba funcional del tablero y escenario sintético, sin enviar datos a servicios."""

import json
import re
from pathlib import Path

from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parents[1]


def test_tablero_con_entradas_propias_y_mapa():
    app = AppTest.from_file(str(RAIZ / "tablero/app.py"), default_timeout=30).run()
    assert not app.exception
    assert len([n for n in app.number_input if n.key and n.key.startswith("negocio_")]) == 8
    entradas = {
        "Servicios solicitados en el mes": 100,
        "Capacidad mensual en servicios": 80,
        "Ingreso cobrado por servicio (MXN, sin IVA)": 1000.0,
        "Costo variable por servicio, sin esperas (MXN)": 600.0,
        "Horas de espera por servicio": 2.0,
        "Costo por hora de espera (MXN)": 100.0,
        "Costos fijos mensuales asignados (MXN)": 1000.0,
        "Costo mensual de la app a evaluar (MXN)": 500.0,
    }
    for campo in app.number_input:
        if campo.label not in entradas:
            continue
        assert campo.value is None
        campo.set_value(entradas[campo.label])
    app.run()
    assert not app.exception
    metricas = {m.label: m.value for m in app.metric}
    assert metricas["Servicios atendibles"] == "80"
    assert metricas["Costo de esperas estimado"] == "$16,000.00"
    assert metricas["Resultado operativo estimado"] == "$14,500.00"
    assert any("celda" in d.value.columns for d in app.dataframe)
    # Las entradas del usuario no se deben guardar: solo este caso sintético de QA.
    evidencia = RAIZ / "calidad/e2/validacion_tablero.json"
    if evidencia.parent.exists():
        evidencia.write_text(json.dumps({
            "estado": "ok", "tipo": "prueba sintética automática, no datos de un cliente",
            "excepciones": 0, "entradas": entradas,
            "resultado_operativo_esperado": 14500, "resultado_observado": metricas,
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def test_mapa_transfiere_costos_sin_duplicar_espera():
    app = AppTest.from_file(str(RAIZ / "tablero/app.py"), default_timeout=30).run()
    next(r for r in app.radio if r.label == "Distancia para el cálculo").set_value("Ingresar km validados")
    app.run()
    valores = {"Kilómetros totales del servicio validado": 10.0,
               "Costo variable por kilómetro (MXN, sin esperas)": 20.0,
               "Otros costos del servicio (MXN)": 50.0,
               "Horas de espera por servicio": 2.0, "Costo por hora de espera (MXN)": 100.0,
               "Ingreso cobrado por servicio (MXN, sin IVA)": 1000.0}
    for campo in app.number_input:
        if campo.label in valores:
            campo.set_value(valores[campo.label])
    app.run()
    next(b for b in app.button if b.label.startswith("Usar este costo sin esperas")).click()
    app.run()
    assert not app.exception
    assert next(n for n in app.number_input if n.key == "negocio_costo_variable").value == 250
    assert next(n for n in app.number_input if n.key == "negocio_horas").value == 2
    assert next(n for n in app.number_input if n.key == "negocio_costo_hora").value == 100


def test_mapa_sigue_disponible_si_falla_el_motor(monkeypatch):
    import tablero.logistica as logistica

    def fallo(*args, **kwargs):
        raise RuntimeError("servicio temporalmente indisponible")

    monkeypatch.setattr(logistica, "ruta_vial", fallo)
    app = AppTest.from_file(str(RAIZ / "tablero/app.py"), default_timeout=30).run()
    next(b for b in app.button if b.label == "Consultar recorridos").click()
    app.run()
    assert not app.exception
    assert any("No se obtuvo recorrido" in w.value for w in app.warning)


def test_seccion_terminales_muestra_perfil_y_resultado():
    app = AppTest.from_file(str(RAIZ / "tablero/app.py"), default_timeout=30).run()
    assert not app.exception
    assert "¿Todas las terminales mueven lo mismo?" in [s.value for s in app.subheader]
    leyendas = " ".join(c.value for c in app.caption)
    assert "Pillai" in leyendas and "pendientes de datos" not in leyendas
    textos = leyendas + " ".join(m.value for m in app.markdown)
    assert not re.search(r"[a-zA-Z]\?[a-zA-Z]", textos), "acento dañado visible en el tablero"


def test_perfil_terminales_suma_cien_por_terminal():
    import pandas as pd

    from tablero.app import perfil_terminales
    perfil = perfil_terminales(pd.read_csv(RAIZ / "data/plata/terminal_trafico_anual.csv"))
    assert set(perfil.terminal) == {"SSA", "CONTECON", "OCUPA", "TIMSA"}
    assert (perfil.groupby("terminal").pct.sum().round(6) == 100).all()
    ssa = perfil[(perfil.terminal == "SSA") & (perfil.trafico == "Transbordo")].pct.iloc[0]
    assert round(ssa, 1) == 28.2
