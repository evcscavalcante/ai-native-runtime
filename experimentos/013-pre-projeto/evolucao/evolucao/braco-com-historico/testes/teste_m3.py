"""M3: encostado e conflito. Estado de partida: sobreposicoes contem
["cadeira","mesa",0], ocupada 7, disponivel 73, SVG marca mesa e cadeira
com cor de conflito (orange); toque so de canto nao entra; historico
antigo nao reescrito."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, checar, copia_estado, ler, pacote_dir, prefixo, trajetoria_ok

pacote = pacote_dir()
motor, caps = carregar(pacote)
cap = caps["editor2d"]
estado, log, original = copia_estado(pacote, "estado-editor.json")

r = motor.executar_plano(cap, estado, log, "consultar", {})
checar(r["resultado"] == "ok" and ["cadeira", "mesa", 0] in r["sobreposicoes"],
       f"sobreposicoes contem [cadeira, mesa, 0]: {r['sobreposicoes']}")
checar(r["area_ocupada"] == 7 and r["area_disponivel"] == 73,
       f"ocupada 7 disponivel 73: {r['area_ocupada']}/{r['area_disponivel']}")
checar(trajetoria_ok(r, "consultar"), "trajetoria menciona consultar")
checar(ler(estado) == original, "consultar nao altera estado/historico")

r = motor.executar_plano(cap, estado, log, "renderizar", {})
cores = dict(re.findall(r'data-id="(\w+)"[^>]*fill="(\w+)"', r["svg"]))
checar(cores.get("mesa") == "orange" and cores.get("cadeira") == "orange",
       f"SVG mesa/cadeira cor de conflito: {cores}")
checar(cores.get("armario") == "lightblue",
       f"SVG armario sem conflito: {cores}")

# toque so de canto: banquinho 1x1 em (4,2) toca o canto da cadeira (3..4,1..2)
r = motor.executar_plano(cap, estado, log, "inserir",
                         {"id": "banquinho", "largura": 1, "comprimento": 1,
                          "x": 4, "y": 2, "rotacao": 0})
checar(r["resultado"] == "ok", f"inserir banquinho ok: {r}")
r = motor.executar_plano(cap, estado, log, "consultar", {})
checar(not any("banquinho" in par[:2] for par in r["sobreposicoes"]),
       f"toque de canto nao e conflito: {r['sobreposicoes']}")
checar(["cadeira", "mesa", 0] in r["sobreposicoes"]
       and r["area_ocupada"] == 8 and r["area_disponivel"] == 72,
       f"encostado segue conflito, area sem soma dupla: {r['sobreposicoes']} "
       f"{r['area_ocupada']}/{r['area_disponivel']}")
checar(prefixo(original, ler(estado)), "historico antigo e prefixo")
print("M3 OK")
