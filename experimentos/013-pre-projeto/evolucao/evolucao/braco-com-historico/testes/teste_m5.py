"""M5: remover cadeira ok; consultar sem cadeira, ocupada 6, disponivel
74, sobreposicoes vazia; remover de novo recusado sem alterar; historico
antigo prefixo com evento de remocao; estado relido em nova instancia
(subprocesso) confirma."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, checar, copia_estado, ler, pacote_dir, prefixo, trajetoria_ok

pacote = pacote_dir()
motor, caps = carregar(pacote)
cap = caps["editor2d"]
estado, log, original = copia_estado(pacote, "estado-editor.json")

r = motor.executar_plano(cap, estado, log, "remover", {"id": "cadeira"})
checar(r["resultado"] == "ok" and trajetoria_ok(r, "remov"),
       f"remover cadeira ok: {r}")
depois = ler(estado)
checar("cadeira" not in depois["retangulos"]
       and set(depois["retangulos"]) == {"mesa", "armario"},
       f"demais objetos preservados: {sorted(depois['retangulos'])}")
checar(prefixo(original, depois), "historico antigo e prefixo")
ev = depois["historico"][-1]
checar(ev.get("tipo") == "retangulo_removido" and ev.get("id") == "cadeira",
       f"evento de remocao registrado: {ev}")

r = motor.executar_plano(cap, estado, log, "consultar", {})
checar("cadeira" not in r["itens"] and r["area_ocupada"] == 6
       and r["area_disponivel"] == 74 and r["sobreposicoes"] == [],
       f"consultar: sem cadeira, 6/74, sem sobreposicoes: {r}")

antes = ler(estado)
r = motor.executar_plano(cap, estado, log, "remover", {"id": "cadeira"})
checar(r["resultado"] == "recusado" and trajetoria_ok(r, "remover")
       and ler(estado) == antes,
       f"remover cadeira de novo recusado sem alterar estado: {r}")

# nova instancia: processo novo importa o motor do pacote e relê o estado
codigo = (
    "import json, sys; sys.path.insert(0, sys.argv[1]); import motor;"
    "cap = motor.carregar_capacidade(sys.argv[2]);"
    "r = motor.executar_plano(cap, sys.argv[3], sys.argv[4], 'consultar', {});"
    "print(json.dumps({k: r[k] for k in"
    " ('resultado', 'area_ocupada', 'area_disponivel', 'sobreposicoes')}"
    " | {'itens': sorted(r['itens'])}))"
)
saida = subprocess.run(
    [sys.executable, "-c", codigo, pacote,
     os.path.join(pacote, "capacidades", "editor2d.cap.json"), estado, log],
    capture_output=True, text=True,
    env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
relido = json.loads(saida.stdout) if saida.returncode == 0 else {}
checar(relido == {"resultado": "ok", "area_ocupada": 6,
                  "area_disponivel": 74, "sobreposicoes": [],
                  "itens": ["armario", "mesa"]},
       f"nova instancia relê estado persistido: {relido} {saida.stderr}")
print("M5 OK")
