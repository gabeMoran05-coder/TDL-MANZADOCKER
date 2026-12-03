# Reporte técnico final · Trusted Data Lab

## Arquitectura

Pendiente: Emilio.

## Fuentes y limitaciones

Pendiente: Emilio. Insumo disponible: [fuentes y limitaciones](E3/fuentes-limitaciones.md).

## Limpieza y transformaciones

Pendiente: Emilio.

## Análisis estadístico

### Pronóstico mensual

Se compararon SES, Holt, Holt-Winters y SARIMA con 64 meses de entrenamiento y seis meses de prueba (mayo a octubre de 2026). La regla elegida previamente prioriza MAPE: SES obtuvo 6.4824 %, frente a 6.5107 % de Holt-Winters; este último obtuvo el menor MAE y SARIMA el menor RMSE. Una prueba de seis meses no demuestra superioridad futura. La tabla completa y el notebook están en [pronóstico E1](E1/pronostico.md).

SES reentrenado con 70 meses dio para noviembre de 2026 344,909 TEU y un intervalo nominal individual del 95 % de 307,550 a 382,269. Es un intervalo condicional al modelo, no una garantía ni demanda de una transportista. Ljung-Box para residuos dio p=0.08368, 0.37389 y 0.31651 en rezagos 6, 12 y 24. No rechazar no demuestra independencia; tampoco se acreditó cobertura futura del intervalo. Los valores, diagnósticos y cortes se conservan en [métricas](../data/oro/pronostico_metricas.json).

### Experimento factorial

El factorial 2³ con aleatorización y réplicas figura como pendiente en [E2](E2/ENTREGA.md). No hay resultados disponibles para estimar interacciones, ANOVA o una combinación ganadora. Los ensayos de H7 y el simulador financiero no lo sustituyen.

### Resumen multivariado y PCA

El análisis usa 34 meses completos, enero de 2024 a octubre de 2026, para TEU total, toneladas contenerizadas, buques contenerizados, importación y exportación. Se excluyeron imputaciones y se estandarizaron las variables. El vector de medias en ese orden es aproximadamente (332392.91; 1908002.97; 95.97; 143169.85; 140124.68). La matriz de covarianzas en unidades originales y su orden están en [resumen reproducible](../calidad/e3/resumen_multivariado_e4.json); mezclar sus unidades exige cautela.

Los valores propios de la matriz de correlación son 3.4243, 0.8741, 0.3746, 0.2986 y 0.0284. PC1 explica 68.49 % y PC2 17.48 %: juntos 85.97 %. Los vectores propios aproximados en el orden anterior son PC1=(0.5198, 0.4151, 0.4573, 0.4068, 0.4277) y PC2=(0.1655, -0.4907, 0.1970, -0.5701, 0.6067). PC1 resume actividad conjunta; PC2 contrapone principalmente exportación e importación. El signo de un vector propio es arbitrario. [Cargas y diagnósticos](../calidad/e3/pca.json) y [código](../scripts/analisis_e3.py).

La distancia de Mahalanobis compara cada vector con la media teniendo en cuenta la covarianza. La mayor distancia cuadrada fue 10.0091 en junio de 2025, usando la convención de Mardia con divisor n; no acredita por sí sola un error o una causa. Reproducir media, matriz, vectores y distancia con `python -m scripts.resumen_multivariado_e4`. Mardia dio p=0.9922 para asimetría y p=0.0621 para curtosis: no rechazar normalidad multivariada no la demuestra. Meses consecutivos pueden ser dependientes; el PCA es descriptivo.

### MANOVA

Se analizaron 28 registros terminal-año de CONTECON, OCUPA, SSA y TIMSA, para 2020–2026, con tres respuestas transformadas y año como bloque. Lambda de Wilks=0.001131, F=66.205 y p≈7.29×10⁻²¹; traza de Pillai=1.9180 y p≈2.87×10⁻⁹. La prueba de permutación dentro de año produjo p=0.0001 con 9,999 permutaciones. Son diferencias descriptivas de perfiles, no evidencia de causalidad.

En residuos, Mardia no rechazó asimetría ni curtosis (p=0.243 y 0.968); Box M dio p=0.223. No rechazar no garantiza los supuestos: solo hay siete observaciones por grupo, las mismas terminales se repiten y persiste correlación serial; los valores p pueden ser optimistas. 2026 es un periodo parcial y no equivale a un año completo. Véase [evidencia y supuestos](../calidad/e3/manova.json).

## Sistema de calidad y auditoría

Pendiente: Emilio.

## Reproducción y operación

Pendiente: Emilio.

## Lecciones aprendidas

Pendiente: Emilio.
