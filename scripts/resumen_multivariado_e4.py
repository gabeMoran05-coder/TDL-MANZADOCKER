"""Resume la evidencia multivariada existente sin modificar capas de datos."""
import json
from pathlib import Path

import pandas as pd

from scripts.analisis_e3 import SOURCE, VARIABLES, calcular


def main():
    tabla, valores, vectores, _, _, distancias, resultado = calcular(pd.read_csv(SOURCE))
    evidencia = {
        'fuente': str(SOURCE.relative_to(SOURCE.parents[2])).replace('\\', '/'),
        'sha256_entrada': resultado['sha256_entrada'],
        'n': len(tabla), 'variables': VARIABLES,
        'media': tabla.mean().to_dict(), 'covarianza': resultado['covarianza'],
        'valores_propios': valores.tolist(), 'vectores_propios': vectores.tolist(),
        'distancia_mahalanobis_cuadrada_maxima': float(distancias.max()),
        'fecha_maxima': str(tabla.index[distancias.argmax()]),
        'convencion': 'Covarianza con divisor n para Mahalanobis, igual a Mardia en analisis_e3.',
    }
    ruta = Path('calidad/e3/resumen_multivariado_e4.json')
    ruta.write_text(json.dumps(evidencia, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
