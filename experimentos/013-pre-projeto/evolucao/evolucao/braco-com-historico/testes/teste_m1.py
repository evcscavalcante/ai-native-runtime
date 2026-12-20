"""M1: renovar furadeira ok; escada disponivel recusado; carla recusada;
historico antigo e prefixo; recusas nao alteram estado."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, checar, copia_estado, ler, pacote_dir, prefixo, trajetoria_ok

pacote = pacote_dir()
motor, caps = carregar(pacote)
cap = caps["emprestimos"]
estado, log, original = copia_estado(pacote, "estado-emprestimos.json")

r = motor.executar(cap, estado, log, "renovar", "bruno", "furadeira",
                   {"hoje": "2026-12-21", "novo_prazo": "2026-12-27"})
checar(r["resultado"] == "ok", f"renovar furadeira ok: {r}")
checar(trajetoria_ok(r, "renova"), "trajetoria menciona renovacao")
depois = ler(estado)
checar(depois["registros"]["furadeira"]["prazo"] == "2026-12-27",
       "prazo da furadeira passa a 2026-12-27")
checar(depois["registros"]["furadeira"]["estado"] == "emprestado"
       and depois["registros"]["furadeira"]["com_quem"] == "ana",
       "furadeira continua emprestada para ana")
ev = depois["historico"][-1]
checar(ev.get("tipo") == "renovacao" and ev.get("data") == "2026-12-21"
       and ev.get("prazo_anterior") == "2026-12-22"
       and ev.get("novo_prazo") == "2026-12-27",
       f"evento renovacao com data/prazos: {ev}")
checar(prefixo(original, depois), "historico antigo e prefixo do novo")

antes = ler(estado)
r = motor.executar(cap, estado, log, "renovar", "bruno", "escada",
                   {"hoje": "2026-12-21", "novo_prazo": "2026-12-27"})
checar(r["resultado"] == "recusado" and trajetoria_ok(r, "renovar"),
       f"renovar escada disponivel recusado: {r}")
checar(ler(estado) == antes, "recusa (escada) nao altera estado")

r = motor.executar(cap, estado, log, "renovar", "carla", "furadeira",
                   {"hoje": "2026-12-21", "novo_prazo": "2026-12-30"})
checar(r["resultado"] == "recusado" and trajetoria_ok(r, "renovar"),
       f"renovar por carla (leitor) recusado: {r}")
checar(ler(estado) == antes, "recusa (carla) nao altera estado")
print("M1 OK")
