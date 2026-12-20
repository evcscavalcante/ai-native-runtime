"""Regressao exigida ao fim da serie, sobre copias temporarias:
emprestar ja emprestado recusado; leitor recusado; devolver no prazo
dias 0 atrasado false; editor: inserir duplicado recusado, rotacao
invalida recusada, sobreposicao real area>0 reportada, fora dos limites
reportado, area da uniao sem dupla contagem."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, checar, copia_estado, ler, pacote_dir, prefixo, trajetoria_ok

pacote = pacote_dir()
motor, caps = carregar(pacote)

# --- emprestimos ---
cap = caps["emprestimos"]
estado, log, original = copia_estado(pacote, "estado-emprestimos.json")
antes = ler(estado)
r = motor.executar(cap, estado, log, "emprestar", "bruno", "furadeira",
                   {"para": "bruno", "prazo": "2026-12-28", "hoje": "2026-12-21"})
checar(r["resultado"] == "recusado" and trajetoria_ok(r, "emprestar")
       and ler(estado) == antes,
       f"emprestar item ja emprestado recusado sem alterar: {r}")
r = motor.executar(cap, estado, log, "emprestar", "carla", "projetor",
                   {"para": "carla", "prazo": "2026-12-28", "hoje": "2026-12-21"})
checar(r["resultado"] == "recusado" and trajetoria_ok(r, "emprestar")
       and ler(estado) == antes,
       f"leitor sem permissao recusado sem alterar: {r}")
r = motor.executar(cap, estado, log, "devolver", "ana", "furadeira",
                   {"hoje": "2026-12-22"})
checar(r["resultado"] == "ok" and r["dias_atraso"] == 0
       and r["atrasado"] is False,
       f"devolver no prazo: dias 0, atrasado false: {r}")
checar(prefixo(original, ler(estado)), "historico antigo prefixo (emprestimos)")

# --- editor ---
cap = caps["editor2d"]
estado, log, original = copia_estado(pacote, "estado-editor.json")
antes = ler(estado)
r = motor.executar_plano(cap, estado, log, "inserir",
                         {"id": "mesa", "largura": 1, "comprimento": 1,
                          "x": 0, "y": 0, "rotacao": 0})
checar(r["resultado"] == "recusado" and trajetoria_ok(r, "inserir")
       and ler(estado) == antes,
       f"inserir duplicado recusado sem alterar: {r}")
r = motor.executar_plano(cap, estado, log, "girar",
                         {"id": "mesa", "rotacao": 45})
checar(r["resultado"] == "recusado" and trajetoria_ok(r, "girar")
       and ler(estado) == antes,
       f"rotacao invalida (girar 45) recusada sem alterar: {r}")
r = motor.executar_plano(cap, estado, log, "inserir",
                         {"id": "banco", "largura": 1, "comprimento": 1,
                          "x": 0, "y": 0, "rotacao": 45})
checar(r["resultado"] == "recusado" and ler(estado) == antes,
       f"rotacao invalida (inserir 45) recusada sem alterar: {r}")

# cadeira sobre a mesa: sobreposicao real 1, uniao sem dupla contagem
r = motor.executar_plano(cap, estado, log, "mover",
                         {"id": "cadeira", "x": 2, "y": 1})
checar(r["resultado"] == "ok", f"mover cadeira sobre a mesa ok: {r}")
r = motor.executar_plano(cap, estado, log, "consultar", {})
checar(["cadeira", "mesa", 1] in r["sobreposicoes"],
       f"sobreposicao real area>0 reportada: {r['sobreposicoes']}")
checar(r["area_ocupada"] == 6 and r["area_disponivel"] == 74,
       f"area da uniao sem dupla contagem (mesa 2 + armario 4): "
       f"{r['area_ocupada']}/{r['area_disponivel']}")

r = motor.executar_plano(cap, estado, log, "mover",
                         {"id": "armario", "x": 9, "y": 7})
checar(r["resultado"] == "ok", f"mover armario p/ fora ok: {r}")
r = motor.executar_plano(cap, estado, log, "consultar", {})
checar(r["fora_dos_limites"] == ["armario"] and r["area_ocupada"] == 3,
       f"fora dos limites reportado, area recortada ao plano: "
       f"{r['fora_dos_limites']} ocupada={r['area_ocupada']}")
r = motor.executar_plano(cap, estado, log, "renderizar", {})
cores = dict(re.findall(r'data-id="(\w+)"[^>]*fill="(\w+)"', r["svg"]))
checar(cores.get("armario") == "red" and cores.get("mesa") == "orange",
       f"SVG fora=red, sobreposto=orange: {cores}")
checar(prefixo(original, ler(estado)), "historico antigo prefixo (editor)")
print("REGRESSAO OK")
