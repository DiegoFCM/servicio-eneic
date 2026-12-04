import json
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

bundle = joblib.load(Path(__file__).with_name("modelo_informalidad.joblib"))
pipeline = bundle["modelo"]
numericas = bundle["features_num"]
categoricas = bundle["features_cat"]
categorias = dict(zip(categoricas, pipeline["prep"].named_transformers_["cat"].categories_))
campos = {"edad", "escolaridad_codigo", "horas_trabajo_semana", "ingreso_laboral",
          "departamento_trabajo_codigo", *[c for c in categoricas if c != "depto_imp"]}

# Rangos de la actividad a 2 dígitos que corresponden a cada actividad a 1 dígito (ENEIC, CIIU Rev. 4).
# Verificado con los 86 pares observados en los seis trimestres de la ENEIC.
ACTIVIDAD_2D_POR_1D = {1: range(1, 4), 2: range(5, 40), 3: range(41, 44), 4: range(45, 57),
                       5: range(58, 64), 6: range(64, 67), 7: range(68, 69), 8: range(69, 83),
                       9: range(84, 89), 10: range(90, 100)}
EDAD_MIN, EDAD_MAX = 15, 99  # población ocupada de la ENEIC: 15 a 96 años en los seis trimestres


def preparar(datos):
    if not isinstance(datos, dict) or set(datos) != campos:
        raise ValueError("Se requieren exactamente estos campos: " + ", ".join(sorted(campos)))
    fila = dict(datos)
    for campo, valor in datos.items():
        if valor is None and campo in ("ingreso_laboral", "departamento_trabajo_codigo"):
            continue
        if type(valor) not in (float, int) or not math.isfinite(valor) or valor < 0:
            raise ValueError("Valor numérico inválido: " + campo)
        if campo not in ("ingreso_laboral", "horas_trabajo_semana") and valor != int(valor):
            raise ValueError("Se requiere un entero: " + campo)
    horas = fila["horas_trabajo_semana"]
    if horas > 168:
        raise ValueError("Las horas semanales deben estar entre 0 y 168.")
    if not EDAD_MIN <= fila["edad"] <= EDAD_MAX:
        raise ValueError(f"La edad debe estar entre {EDAD_MIN} y {EDAD_MAX} años.")
    fila["depto_imp"] = fila["departamento_trabajo_codigo"] or 0
    for campo, valores in categorias.items():
        if fila[campo] not in valores:
            raise ValueError("Código fuera del catálogo: " + campo)
    if fila["actividad_2d_codigo"] not in ACTIVIDAD_2D_POR_1D[fila["actividad_1d_codigo"]]:
        raise ValueError("La actividad a 2 dígitos no corresponde a la actividad a 1 dígito.")
    ingreso = fila["ingreso_laboral"]
    fila["ingreso_missing"] = int(ingreso is None)
    fila["ingreso_cero"] = int(ingreso == 0)
    if ingreso is None:
        act, esc, area = (fila[c] for c in ("actividad_1d_codigo", "escolaridad_codigo", "area_codigo"))
        candidatos = (bundle["med_3"].get((act, esc, area)), bundle["med_2"].get((act, esc)),
                      bundle["med_1"].get(act), bundle["med_0"])
        ingreso = next(v for v in candidatos if pd.notna(v))
    fila["log_ingreso"] = np.log1p(ingreso)
    fila["log_ingreso_hora"] = np.log1p(ingreso / ((horas or bundle["med_horas_train"]) * 4.33))
    return pd.DataFrame([fila], columns=numericas + categoricas)


def consultar(cuerpo):
    try:
        x = preparar(json.loads(cuerpo))
    except (ValueError, OverflowError) as exc:
        return {"success": False, "error": str(exc)}
    p = float(pipeline.predict_proba(x)[0, list(pipeline.classes_).index(1)])
    clase = "Informal" if p >= bundle["umbral"] else "Formal"
    return {"success": True, "modelo": "Regresion logistica",
            "probabilidad_informalidad": p, "version_modelo": bundle["version"],
            "umbral": bundle["umbral"], "clasificacion": clase,
            # Nombres que usa el tablero (mismos valores que probabilidad_informalidad y clasificacion)
            "prob_regresion_logistica": p, "pred_rl_corte_045": clase}


def salud():
    return {"estado": "activo", "version_modelo": bundle["version"], "umbral": bundle["umbral"]}
