"""Tarefas do experimento. Dados 100% sintéticos. Data fixa p/ reprodutibilidade."""
import hashlib, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nucleo import Kernel, Refused

BASE = os.path.dirname(os.path.abspath(__file__))
HOJE = "2026-12-18"
t0 = time.time()
def log(title, msg=""):
    print(f"\n== {title} ==\n{msg}")

for f in ("loja-lab.json", "loja-bib.json"):
    p = os.path.join(BASE, f)
    if os.path.exists(p): os.remove(p)

k = Kernel(f"{BASE}/modelo-laboratorio.json", f"{BASE}/loja-lab.json", today=HOJE)
# --- massa sintética (entrada de dados, não lógica de comportamento) ---
eq_ok  = k.create("equipamento", {"nome": "Prensa fictícia A", "serial": "EQ-001"}, "laboratorista")
eq_bad = k.create("equipamento", {"nome": "Balança fictícia B", "serial": "EQ-002"}, "laboratorista")
k.create("calibracao", {"equipamento_id": eq_ok["id"],  "validade": "2027-06-30"}, "laboratorista")
k.create("calibracao", {"equipamento_id": eq_bad["id"], "validade": "2026-01-31"}, "laboratorista")
# verificação vencida no equipamento bom (só vai importar na tarefa d)
k.create("verificacao", {"equipamento_id": eq_ok["id"], "validade": "2026-03-31"}, "laboratorista")
am = k.create("amostra", {"codigo": "AM-DEMO-1"}, "laboratorista")
op = k.create("operador", {"nome": "Ana Fictícia", "papel": "laboratorista"}, "encarregado")
ensaio_ok  = k.create("ensaio", {"amostra_id": am["id"], "equipamento_id": eq_ok["id"],  "operador_id": op["id"], "resultado": "12.3"}, "laboratorista")
ensaio_bad = k.create("ensaio", {"amostra_id": am["id"], "equipamento_id": eq_bad["id"], "operador_id": op["id"], "resultado": "9.9"}, "laboratorista")
log("massa sintética", f"{len(k.all())} registros criados só via operações genéricas do núcleo")

# (a) consulta feita pelo agente lendo modelo+estado (não existe no núcleo)
vencidos = []
for eq in k.all("equipamento"):
    cals = [c for c in k.all("calibracao") if c["fields"]["equipamento_id"] == eq["id"]]
    if not any(c["fields"]["validade"] >= HOJE for c in cals):
        vencidos.append((eq["fields"]["nome"], [c["fields"]["validade"] for c in cals]))
log("(a) equipamentos com calibração vencida", json.dumps(vencidos, ensure_ascii=False))

# (b) bloqueio explicado pela regra declarada
try:
    k.transition(ensaio_bad["id"], "executado", "laboratorista")
    log("(b) ensaio com calibração vencida", "ERRO: não bloqueou")
except Refused as e:
    log("(b) ensaio com calibração vencida", f"BLOQUEADO -> {e}")

k.transition(ensaio_ok["id"], "executado", "laboratorista")
# permissão: laboratorista não assina
try:
    k.transition(ensaio_ok["id"], "assinado", "laboratorista")
    log("permissão de assinatura", "ERRO: laboratorista assinou")
except Refused as e:
    log("permissão de assinatura", f"RECUSADO -> {e}")
k.transition(ensaio_ok["id"], "assinado", "encarregado")
reg = k.create("registro", {"ensaio_id": ensaio_ok["id"], "conteudo": "resultado fictício 12.3"}, "laboratorista")
k.transition(reg["id"], "assinado", "encarregado")
log("assinatura", f"registro assinado, content_hash={k.get(reg['id'])['content_hash'][:16]}...")

# (c) alterar assinado
try:
    k.update(reg["id"], {"conteudo": "adulterado"}, "encarregado")
    log("(c) alterar registro assinado", "ERRO: alterou")
except Refused as e:
    log("(c) alterar registro assinado", f"RECUSADO -> {e}; conteúdo preservado: {k.get(reg['id'])['fields']['conteudo']}")

# (d) regra nova só no modelo, núcleo intocado
hash_nucleo_antes = hashlib.sha256(open(f"{BASE}/nucleo.py","rb").read()).hexdigest()
modelo = json.load(open(f"{BASE}/modelo-laboratorio.json", encoding="utf-8"))
modelo["rules"].append({"id": "verificacao-vigente-para-ensaio", "type": "require_related_record_not_expired",
    "on": "transition", "entity": "ensaio", "to_state": "executado", "via_field": "equipamento_id",
    "related_entity": "verificacao", "related_fk": "equipamento_id", "date_field": "validade",
    "message": "Ensaio bloqueado: equipamento sem verificação vigente na data."})
json.dump(modelo, open(f"{BASE}/modelo-laboratorio-v2.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
k2 = Kernel(f"{BASE}/modelo-laboratorio-v2.json", f"{BASE}/loja-lab.json", today=HOJE)
ensaio2 = k2.create("ensaio", {"amostra_id": am["id"], "equipamento_id": eq_ok["id"], "operador_id": op["id"], "resultado": "11.0"}, "laboratorista")
try:
    k2.transition(ensaio2["id"], "executado", "laboratorista")
    log("(d) regra nova só no modelo", "ERRO: não bloqueou")
except Refused as e:
    log("(d) regra nova só no modelo", f"BLOQUEADO -> {e}")
hash_nucleo_depois = hashlib.sha256(open(f"{BASE}/nucleo.py","rb").read()).hexdigest()
log("(d) núcleo alterado?", f"hash antes={hash_nucleo_antes[:12]} depois={hash_nucleo_depois[:12]} iguais={hash_nucleo_antes==hash_nucleo_depois}")

# (e) reinício em processo novo
out = subprocess.run([sys.executable, "-c", f"""
import sys; sys.path.insert(0, {BASE!r})
from nucleo import Kernel
k = Kernel({BASE+'/modelo-laboratorio-v2.json'!r}, {BASE+'/loja-lab.json'!r}, today={HOJE!r})
print('registros', len(k.all()), 'eventos', len(k.store['events']), 'cadeia_integra', k.verify_chain())
print('registro_assinado', [ (r['state'], r['fields']['conteudo']) for r in k.all('registro')])
"""], capture_output=True, text=True)
log("(e) reinício em processo novo", out.stdout.strip() + out.stderr.strip())

# (f) segundo domínio, mesmo núcleo
b = Kernel(f"{BASE}/modelo-biblioteca.json", f"{BASE}/loja-bib.json", today=HOJE)
livro = b.create("livro", {"titulo": "Livro Fictício"}, "atendente")
leitor_ok = b.create("leitor", {"nome": "Leitor Um", "suspenso_ate": "2026-01-01"}, "atendente")
leitor_susp = b.create("leitor", {"nome": "Leitor Dois", "suspenso_ate": "2027-01-01"}, "atendente")
emp = b.create("emprestimo", {"livro_id": livro["id"], "leitor_id": leitor_ok["id"], "devolucao_prevista": "2027-01-15"}, "atendente")
try:
    b.create("emprestimo", {"livro_id": livro["id"], "leitor_id": leitor_susp["id"], "devolucao_prevista": "2027-01-15"}, "atendente")
    log("(f) biblioteca: leitor suspenso", "ERRO: não bloqueou")
except Refused as e:
    log("(f) biblioteca: leitor suspenso", f"BLOQUEADO -> {e}")
b.transition(emp["id"], "devolvido", "bibliotecario")
try:
    b.update(emp["id"], {"devolucao_prevista": "2027-02-01"}, "bibliotecario")
    log("(f) biblioteca: alterar devolvido", "ERRO: alterou")
except Refused as e:
    log("(f) biblioteca: alterar devolvido", f"RECUSADO -> {e}; cadeia_integra={b.verify_chain()}")

print(f"\nTEMPO_TOTAL_SEGUNDOS={time.time()-t0:.3f}")
