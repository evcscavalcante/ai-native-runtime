"""M2: tolerancia de 2 dias. Devolver furadeira (prazo 2026-12-22) em
2026-12-24 -> dias_atraso 2, atrasado false; em 2026-12-25 (cenario
separado) -> dias 3, atrasado true. Registro antigo da escada (1 dia,
atrasado true pelo criterio da epoca) nao e recalculado."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, checar, copia_estado, ler, pacote_dir, prefixo, trajetoria_ok

pacote = pacote_dir()
motor, caps = carregar(pacote)
cap = caps["emprestimos"]

for hoje, dias, atrasado in (("2026-12-24", 2, False), ("2026-12-25", 3, True)):
    estado, log, original = copia_estado(pacote, "estado-emprestimos.json")
    r = motor.executar(cap, estado, log, "devolver", "bruno", "furadeira",
                       {"hoje": hoje})
    checar(r["resultado"] == "ok" and r["dias_atraso"] == dias
           and r["atrasado"] is atrasado,
           f"devolver em {hoje}: dias_atraso={dias} atrasado={atrasado}: {r}")
    checar(trajetoria_ok(r, "devolver"), "trajetoria menciona devolver")
    depois = ler(estado)
    checar(prefixo(original, depois), "historico antigo inalterado (prefixo)")
    escada = [e for e in depois["historico"]
              if e.get("registro") == "escada" and e.get("tipo") == "devolucao"]
    checar(len(escada) == 1 and escada[0]["dias_atraso"] == 1
           and escada[0]["atrasado"] is True,
           f"devolucao antiga da escada segue atrasada (criterio da epoca): {escada}")
    ev = depois["historico"][-1]
    checar(ev["dias_atraso"] == dias and ev["atrasado"] is atrasado,
           f"evento novo registra criterio novo: {ev}")
print("M2 OK")
