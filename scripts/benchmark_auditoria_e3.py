"""Mide antes y después la recomendación H7 de la auditoría cruzada (sin pérdidas silenciosas).

Compara los extractores de `db0a7c7` (main antes del cierre de auditoría) contra los del
árbol de trabajo, con la tabla real de Bronce y fallas simuladas, sin red:

- asipona_completa: control; todos los EM disponibles (no debe cambiar nada).
- asipona_falta_un_anio: el descubrimiento no encuentra el EM de 2026.
- asipona_falla_al_escribir: la escritura del CSV se interrumpe a la mitad.
- banxico_sin_series: Banxico responde JSON sin `bmx.series`.

Cada caso corre en un proceso propio sobre una copia temporal del repositorio; los datos
del repositorio no se modifican. Resultado: calidad/e3/benchmark_auditoria.json.
Uso: python -m scripts.benchmark_auditoria_e3
"""
from __future__ import annotations

import hashlib
import io
import json
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ANTES = "db0a7c7"
SALIDA = RAIZ / "calidad" / "e3" / "benchmark_auditoria.json"
TABLAS = {
    "asipona": "data/bronce/asipona/em_mensual.csv",
    "banxico": "data/bronce/banxico/tipo_cambio_fix.csv",
}
CASOS = ["asipona_completa", "asipona_falta_un_anio", "asipona_falla_al_escribir",
         "banxico_sin_series"]

# Código que corre dentro de la copia temporal (proceso aparte, sin red).
HIJO = r'''
import csv, json, sys, time
from pathlib import Path
caso = sys.argv[1]
sys.path.insert(0, str(Path.cwd()))
from extractores import asipona, banxico, base

def objetivos_locales(ext):
    ultimos = {}
    with asipona.CAPTURAS.open(encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            anio, mes = int(fila["anio"]), int(fila["mes_reporte"])
            if mes >= ultimos.get(anio, (0, ""))[0]:
                ultimos[anio] = (mes, fila["url"])
    return [(a, m, u) for a, (m, u) in sorted(ultimos.items())]

def sin_red(*a, **k):
    raise RuntimeError("red deshabilitada en la medición")
base.ExtractorEtico.get = sin_red

if caso.startswith("asipona"):
    objetivos = objetivos_locales
    if caso == "asipona_falta_un_anio":
        objetivos = lambda ext: [o for o in objetivos_locales(ext) if o[0] != 2026]
    asipona.objetivos = objetivos
    if caso == "asipona_falla_al_escribir":
        original = csv.DictWriter._dict_to_list
        cuenta = {"n": 0}
        def falla_a_la_mitad(self, fila):
            cuenta["n"] += 1
            if cuenta["n"] > 300:
                raise OSError("escritura interrumpida (simulada)")
            return original(self, fila)
        csv.DictWriter._dict_to_list = falla_a_la_mitad
    funcion = asipona.ejecutar
else:
    import os
    os.environ["BANXICO_TOKEN"] = "token-de-prueba"
    class Respuesta:
        status_code = 200
        def json(self):
            return {"bmx": {}}
    base.ExtractorEtico.get = lambda self, url, **k: Respuesta()
    funcion = banxico.ejecutar

t0 = time.perf_counter()
try:
    funcion()
    resultado, error = "ok", ""
except Exception as e:
    resultado, error = "error", f"{type(e).__name__}: {e}"[:200]
print(json.dumps({"resultado": resultado, "error": error,
                  "segundos": round(time.perf_counter() - t0, 4)}))
'''


def huella(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest() if ruta.exists() else ""


def filas(ruta: Path) -> int:
    if not ruta.exists():
        return 0
    with ruta.open(encoding="utf-8", newline="") as f:
        return max(sum(1 for _ in f) - 1, 0)


def extraer_version(destino: Path, version: str) -> None:
    if version == "despues":
        shutil.copytree(RAIZ / "extractores", destino / "extractores",
                        ignore=shutil.ignore_patterns("__pycache__"))
        return
    tar = subprocess.run(["git", "archive", "--format=tar", ANTES, "extractores"],
                         cwd=RAIZ, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        t.extractall(destino, filter="data")


def correr(version: str, caso: str) -> dict:
    fuente = "asipona" if caso.startswith("asipona") else "banxico"
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        extraer_version(raiz, version)
        datos = raiz / "data" / "bronce" / fuente
        shutil.copytree(RAIZ / "data" / "bronce" / fuente, datos,
                        ignore=shutil.ignore_patterns("json"))
        tabla = raiz / TABLAS[fuente]
        antes = {"filas": filas(tabla), "sha256": huella(tabla)}
        (raiz / "_caso.py").write_text(HIJO, encoding="utf-8")
        proc = subprocess.run([sys.executable, "-I", "_caso.py", caso], cwd=raiz,
                              capture_output=True, text=True, timeout=600)
        if proc.returncode != 0:
            raise RuntimeError(f"{version}/{caso}: {proc.stderr[-500:]}")
        salida = json.loads(proc.stdout.strip().splitlines()[-1])
        despues = {"filas": filas(tabla), "sha256": huella(tabla)}
    perdidas = max(antes["filas"] - despues["filas"], 0)
    return {
        "version": version, "caso": caso, **salida,
        "filas_tabla_antes": antes["filas"], "filas_tabla_despues": despues["filas"],
        "filas_perdidas": perdidas,
        "tabla_intacta": antes["sha256"] == despues["sha256"],
        "falla_silenciosa": salida["resultado"] == "ok" and (
            perdidas > 0 or caso == "banxico_sin_series"),
    }


def main() -> dict:
    corridas = [correr(v, c) for c in CASOS for v in ("antes", "despues")]
    resumen = {}
    for v in ("antes", "despues"):
        sel = [c for c in corridas if c["version"] == v and c["caso"] != "asipona_completa"]
        resumen[v] = {
            "casos_con_falla": len(sel),
            "fallas_silenciosas": sum(c["falla_silenciosa"] for c in sel),
            "filas_perdidas": sum(c["filas_perdidas"] for c in sel),
            "tablas_alteradas": sum(not c["tabla_intacta"] for c in sel),
        }
    informe = {
        "generado_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "recomendacion": "Auditoría cruzada H7: escritura atómica y sin pérdidas silenciosas",
        "version_antes": ANTES,
        "version_despues": "árbol de trabajo (emilio/e3-auditoria)",
        "entradas": {k: {"ruta": r, "sha256": huella(RAIZ / r), "filas": filas(RAIZ / r)}
                     for k, r in TABLAS.items()},
        "entorno": {"python": platform.python_version(), "sistema": platform.platform()},
        "nota": ("Fallas simuladas sobre la tabla real de Bronce, sin red. Mide el "
                 "comportamiento ante la falla, no cuántas veces ocurre en operación."),
        "resumen": resumen,
        "corridas": corridas,
    }
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(informe, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return informe


if __name__ == "__main__":
    t = time.perf_counter()
    inf = main()
    for c in inf["corridas"]:
        print(f'{c["caso"]:<28}{c["version"]:<8}{c["resultado"]:<6} filas '
              f'{c["filas_tabla_antes"]}->{c["filas_tabla_despues"]} '
              f'intacta={c["tabla_intacta"]} silenciosa={c["falla_silenciosa"]} {c["segundos"]}s')
    print("resumen:", json.dumps(inf["resumen"], ensure_ascii=False))
    print(f"total {time.perf_counter() - t:.1f}s")
