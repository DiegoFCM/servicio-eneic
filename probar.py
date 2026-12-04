import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

casos = json.loads(Path(__file__).with_name("casos_prueba.json").read_text())
for n, fila in enumerate(casos, 1):
    esperado = fila.pop("prob_regresion_logistica")
    cuerpo = json.dumps(fila)
    if len(sys.argv) == 2:
        req = Request(sys.argv[1], data=cuerpo.encode(), headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=15) as respuesta:
            resultado = json.load(respuesta)
    else:
        from predictor import consultar
        resultado = consultar(cuerpo)
    real = resultado["probabilidad_informalidad"]
    if abs(real - esperado) > 1e-9:
        raise ValueError(f"Caso {n}: esperado {esperado}, recibido {real}")
    print(f"Caso {n}: OK ({real:.12f})")
