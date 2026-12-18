"""Teste das 20 regras — experimento 002. Dados 100% sintéticos, data fixa.

Cada regra é testada isolada: variante do modelo contendo só a regra em
questão (regras estruturais R04/R05 usam o modelo sem regras), provando
que a expressão declarativa aceita o caso válido e bloqueia o inválido.
Ao final, um caminho feliz com o modelo completo (todas as regras juntas).
"""
import copy, json, os, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nucleo import Kernel, Refused

BASE = os.path.dirname(os.path.abspath(__file__))
HOJE = "2026-12-18"
MODELO = json.load(open(f"{BASE}/modelo-20-regras.json", encoding="utf-8"))
RESULTADOS = []
t0 = time.time()

def kernel_com_regras(ids, strip_override=False):
    modelo = copy.deepcopy(MODELO)
    modelo["rules"] = [r for r in modelo["rules"] if r["id"] in ids]
    if strip_override:
        for r in modelo["rules"]:
            r.pop("override", None)
    tmp = tempfile.mkdtemp()
    mp, sp = f"{tmp}/modelo.json", f"{tmp}/loja.json"
    json.dump(modelo, open(mp, "w", encoding="utf-8"), ensure_ascii=False)
    return Kernel(mp, sp, today=HOJE)

def cenario(k, *, calib_validade="2027-06-30", treino_validade="2027-06-30",
            coleta="2026-12-15", equip_ativo=True, **ensaio_kw):
    eq = k.create("equipamento", {"nome": "Prensa fictícia", "serial": "EQ-001"}, "laboratorista")
    if not equip_ativo:
        k.transition(eq["id"], "inativo", "laboratorista")
    k.create("calibracao", {"equipamento_id": eq["id"], "validade": calib_validade}, "laboratorista")
    op = k.create("operador", {"nome": "Ana Fictícia"}, "encarregado")
    k.create("treinamento", {"operador_id": op["id"], "validade": treino_validade}, "encarregado")
    am = k.create("amostra", {"codigo": "AM-1", "obra": "Obra Fictícia", "data_coleta": coleta}, "laboratorista")
    campos = {"amostra_id": am["id"], "equipamento_id": eq["id"], "operador_id": op["id"],
              "resultado": 100, "temperatura": 22, "ocorrencia": False, "justificativa": "",
              "executado_por": "ana", "massa_umida": 110.0, "massa_seca": 100.0,
              "massa": 1800.0, "volume": 1000.0}
    campos.update(ensaio_kw)
    ensaio = k.create("ensaio", campos, "laboratorista")
    return eq, op, am, ensaio

def espera_bloqueio(fn):
    try:
        fn()
        return None
    except Refused as e:
        return str(e)

def registra(num, classe, nome, ok, detalhe):
    RESULTADOS.append((num, classe, nome, ok, detalhe))
    print(f"R{num:02d} [{classe}] {'PASS' if ok else 'FAIL'} {nome} :: {detalhe}")

# R01 A — calibração vigente (primitiva original, sem override)
k = kernel_com_regras(["r01-calibracao-vigente"], strip_override=True)
_, _, _, e_ok = cenario(k)
k.transition(e_ok["id"], "executado", "laboratorista")
k = kernel_com_regras(["r01-calibracao-vigente"], strip_override=True)
_, _, _, e_bad = cenario(k, calib_validade="2026-01-31")
msg = espera_bloqueio(lambda: k.transition(e_bad["id"], "executado", "laboratorista"))
registra(1, "A", "calibração vigente para executar", msg is not None, f"válido executou; vencida bloqueou: {msg}")

# R02 A — treinamento do operador vigente (mesma primitiva, outra entidade)
k = kernel_com_regras(["r02-treinamento-vigente"])
_, _, _, e_ok = cenario(k)
k.transition(e_ok["id"], "executado", "laboratorista")
k = kernel_com_regras(["r02-treinamento-vigente"])
_, _, _, e_bad = cenario(k, treino_validade="2026-01-31")
msg = espera_bloqueio(lambda: k.transition(e_bad["id"], "executado", "laboratorista"))
registra(2, "A", "treinamento do operador vigente", msg is not None, f"válido executou; vencido bloqueou: {msg}")

# R03 A — registro assinado imutável
k = kernel_com_regras(["r03-registro-assinado-imutavel"])
_, _, _, e = cenario(k)
reg = k.create("registro", {"ensaio_id": e["id"], "conteudo": "x"}, "laboratorista")
k.update(reg["id"], {"conteudo": "y"}, "laboratorista")
k.transition(reg["id"], "assinado", "encarregado")
msg = espera_bloqueio(lambda: k.update(reg["id"], {"conteudo": "adulterado"}, "encarregado"))
registra(3, "A", "registro assinado imutável", msg is not None and k.get(reg["id"])["fields"]["conteudo"] == "y",
         f"editou aberto; assinado recusou: {msg}")

# R04 A — só encarregado assina (permissão estrutural do modelo)
k = kernel_com_regras([])
_, _, _, e = cenario(k)
k.transition(e["id"], "executado", "laboratorista")
k.transition(e["id"], "aprovado", "laboratorista", actor_id="bruno")
msg = espera_bloqueio(lambda: k.transition(e["id"], "assinado", "laboratorista"))
k.transition(e["id"], "assinado", "encarregado")
registra(4, "A", "só encarregado assina", msg is not None, f"laboratorista recusado: {msg}; encarregado assinou")

# R05 A — sequência de estados sem pular etapa (transições estruturais)
k = kernel_com_regras([])
_, _, _, e = cenario(k)
msg = espera_bloqueio(lambda: k.transition(e["id"], "assinado", "encarregado"))
k.transition(e["id"], "executado", "laboratorista")
registra(5, "A", "sequência rascunho→executado→aprovado→assinado sem pular", msg is not None,
         f"pulo recusado: {msg}")

# R06 B — equipamento ativo (require_expression, estado do relacionado)
k = kernel_com_regras(["r06-equipamento-ativo"])
_, _, _, e_ok = cenario(k)
k.transition(e_ok["id"], "executado", "laboratorista")
k = kernel_com_regras(["r06-equipamento-ativo"])
_, _, _, e_bad = cenario(k, equip_ativo=False)
msg = espera_bloqueio(lambda: k.transition(e_bad["id"], "executado", "laboratorista"))
registra(6, "B", "equipamento inativo não executa ensaio", msg is not None, f"ativo executou; inativo bloqueou: {msg}")

# R07 B — faixa de aceitação (require_expression)
def ate_aprovado(k, e, actor="bruno"):
    k.transition(e["id"], "executado", "laboratorista")
    return espera_bloqueio(lambda: k.transition(e["id"], "aprovado", "laboratorista", actor_id=actor))

k = kernel_com_regras(["r07-faixa-aceitacao"])
_, _, _, e_ok = cenario(k, resultado=100)
ok_msg = ate_aprovado(k, e_ok)
k = kernel_com_regras(["r07-faixa-aceitacao"])
_, _, _, e_bad = cenario(k, resultado=130)
msg = ate_aprovado(k, e_bad)
registra(7, "B", "resultado dentro da faixa 90–110 para aprovar", ok_msg is None and msg is not None,
         f"100 aprovou; 130 bloqueou: {msg}")

# R08 B — justificativa obrigatória condicional (require_expression)
def ate_assinado(k, e):
    k.transition(e["id"], "executado", "laboratorista")
    k.transition(e["id"], "aprovado", "laboratorista", actor_id="bruno")
    return espera_bloqueio(lambda: k.transition(e["id"], "assinado", "encarregado"))

k = kernel_com_regras(["r08-justificativa-ocorrencia"])
_, _, _, e_ok = cenario(k, ocorrencia=True, justificativa="chuva fictícia, recoleta feita")
ok_msg = ate_assinado(k, e_ok)
k = kernel_com_regras(["r08-justificativa-ocorrencia"])
_, _, _, e_bad = cenario(k, ocorrencia=True, justificativa="")
msg = ate_assinado(k, e_bad)
registra(8, "B", "ocorrência exige justificativa para assinar", ok_msg is None and msg is not None,
         f"com justificativa assinou; sem bloqueou: {msg}")

# R09 B — segregação de funções (require_expression com actor_id)
k = kernel_com_regras(["r09-segregacao"])
_, _, _, e_ok = cenario(k, executado_por="ana")
ok_msg = ate_aprovado(k, e_ok, actor="bruno")
k = kernel_com_regras(["r09-segregacao"])
_, _, _, e_bad = cenario(k, executado_por="ana")
msg = ate_aprovado(k, e_bad, actor="ana")
registra(9, "B", "quem executou não aprova", ok_msg is None and msg is not None,
         f"outro aprovou; executor bloqueou: {msg}")

# R10 B — prazo da amostra (require_expression com days_between)
k = kernel_com_regras(["r10-prazo-amostra"], strip_override=True)
_, _, _, e_ok = cenario(k, coleta="2026-12-15")
k.transition(e_ok["id"], "executado", "laboratorista")
k = kernel_com_regras(["r10-prazo-amostra"], strip_override=True)
_, _, _, e_bad = cenario(k, coleta="2026-12-01")
msg = espera_bloqueio(lambda: k.transition(e_bad["id"], "executado", "laboratorista"))
registra(10, "B", "amostra ensaiada em até 7 dias da coleta", msg is not None,
         f"3 dias executou; 17 dias bloqueou: {msg}")

# R11 B — temperatura ambiente na faixa (require_expression)
k = kernel_com_regras(["r11-temperatura-ambiente"])
_, _, _, e_ok = cenario(k, temperatura=22)
k.transition(e_ok["id"], "executado", "laboratorista")
k = kernel_com_regras(["r11-temperatura-ambiente"])
_, _, _, e_bad = cenario(k, temperatura=38)
msg = espera_bloqueio(lambda: k.transition(e_bad["id"], "executado", "laboratorista"))
registra(11, "B", "temperatura ambiente entre 15 e 30 °C", msg is not None,
         f"22 °C executou; 38 °C bloqueou: {msg}")

# R12 B — umidade derivada (derived_field)
k = kernel_com_regras(["r12-umidade-derivada"])
_, _, _, e = cenario(k, massa_umida=110.0, massa_seca=100.0)
u1 = k.get(e["id"])["fields"]["umidade"]
k.update(e["id"], {"massa_umida": 105.0}, "laboratorista")
u2 = k.get(e["id"])["fields"]["umidade"]
registra(12, "B", "umidade calculada das massas", abs(u1 - 10.0) < 1e-9 and abs(u2 - 5.0) < 1e-9,
         f"criação umidade={u1}; após editar massa umidade={u2} (recalculou)")

# R13 B — densidade derivada (derived_field)
k = kernel_com_regras(["r13-densidade-derivada"])
_, _, _, e = cenario(k, massa=1800.0, volume=1000.0)
d = k.get(e["id"])["fields"]["densidade"]
registra(13, "B", "densidade calculada de massa/volume", abs(d - 1.8) < 1e-9, f"densidade={d}")

# R14 B — unicidade de código por obra (unique_field com escopo)
k = kernel_com_regras(["r14-unicidade-codigo-amostra"])
k.create("amostra", {"codigo": "AM-1", "obra": "Obra A", "data_coleta": "2026-12-15"}, "laboratorista")
k.create("amostra", {"codigo": "AM-1", "obra": "Obra B", "data_coleta": "2026-12-15"}, "laboratorista")
msg = espera_bloqueio(lambda: k.create(
    "amostra", {"codigo": "AM-1", "obra": "Obra A", "data_coleta": "2026-12-16"}, "laboratorista"))
registra(14, "B", "código de amostra único por obra", msg is not None,
         f"mesmo código em outra obra aceito; duplicado na obra bloqueou: {msg}")

# R15 B — unicidade de serial (unique_field sem escopo)
k = kernel_com_regras(["r15-unicidade-serial"])
k.create("equipamento", {"nome": "A", "serial": "EQ-001"}, "laboratorista")
k.create("equipamento", {"nome": "B", "serial": "EQ-002"}, "laboratorista")
msg = espera_bloqueio(lambda: k.create(
    "equipamento", {"nome": "C", "serial": "EQ-001"}, "laboratorista"))
registra(15, "B", "serial de equipamento único", msg is not None, f"serial novo aceito; repetido bloqueou: {msg}")

# R16 B — mínimo de leituras (require_related_aggregate count)
k = kernel_com_regras(["r16-minimo-leituras"])
_, _, _, e_ok = cenario(k)
for v in (98, 100, 102):
    k.create("leitura", {"ensaio_id": e_ok["id"], "valor": v}, "laboratorista")
ok_msg = ate_aprovado(k, e_ok)
k = kernel_com_regras(["r16-minimo-leituras"])
_, _, _, e_bad = cenario(k)
for v in (98, 100):
    k.create("leitura", {"ensaio_id": e_bad["id"], "valor": v}, "laboratorista")
msg = ate_aprovado(k, e_bad)
registra(16, "B", "mínimo de 3 leituras para aprovar", ok_msg is None and msg is not None,
         f"3 leituras aprovou; 2 bloqueou: {msg}")

# R17 B — média das leituras na faixa (require_related_aggregate avg)
k = kernel_com_regras(["r17-media-leituras"])
_, _, _, e_ok = cenario(k)
for v in (98, 100, 102):
    k.create("leitura", {"ensaio_id": e_ok["id"], "valor": v}, "laboratorista")
ok_msg = ate_aprovado(k, e_ok)
k = kernel_com_regras(["r17-media-leituras"])
_, _, _, e_bad = cenario(k)
for v in (120, 130, 140):
    k.create("leitura", {"ensaio_id": e_bad["id"], "valor": v}, "laboratorista")
msg = ate_aprovado(k, e_bad)
registra(17, "B", "média das leituras entre 90 e 110", ok_msg is None and msg is not None,
         f"média 100 aprovou; média 130 bloqueou: {msg}")

# R18 B — exceção com justificativa (override sobre R01 e R10)
k = kernel_com_regras(["r01-calibracao-vigente"])  # com override
_, _, _, e = cenario(k, calib_validade="2026-01-31")
sem_just = espera_bloqueio(lambda: k.transition(e["id"], "executado", "encarregado"))
papel_errado = espera_bloqueio(lambda: k.transition(
    e["id"], "executado", "laboratorista", justification="urgência fictícia"))
k.transition(e["id"], "executado", "encarregado", justification="equipamento reserva fictício indisponível")
ev = [x for x in k.store["events"] if x["kind"] == "transition"][-1]
k2 = kernel_com_regras(["r10-prazo-amostra"])  # override também no prazo
_, _, _, e2 = cenario(k2, coleta="2026-12-01")
k2.transition(e2["id"], "executado", "encarregado", justification="recoleta fictícia impossível")
registra(18, "B", "encarregado libera bloqueio com justificativa registrada",
         sem_just is not None and papel_errado is not None
         and ev["detail"].get("overrides", [{}])[0].get("rule") == "r01-calibracao-vigente",
         f"sem justificativa bloqueou; laboratorista bloqueou; encarregado liberou e evento registrou override={ev['detail'].get('overrides')}; idem no prazo R10")

# R19 C — retenção: não excluir registro antes de 5 anos
k = kernel_com_regras([])
tem_delete = hasattr(k, "delete")
registra(19, "C", "retenção: proibido excluir registro antes do prazo legal",
         not tem_delete,
         f"núcleo não tem operação de exclusão (hasattr delete={tem_delete}); regra exige operação nova + guarda temporal, não só primitiva de regra")

# R20 C — curva de compactação: ponto ótimo por ajuste sobre as leituras
modelo = copy.deepcopy(MODELO)
modelo["rules"] = [{"id": "r20-curva", "type": "derived_field", "entity": "ensaio",
                    "field": "umidade", "expression": "optimo_curva(leituras)"}]
tmp = tempfile.mkdtemp()
mp, sp = f"{tmp}/modelo.json", f"{tmp}/loja.json"
json.dump(modelo, open(mp, "w", encoding="utf-8"), ensure_ascii=False)
k = Kernel(mp, sp, today=HOJE)
msg = espera_bloqueio(lambda: cenario(k))
registra(20, "C", "umidade ótima por ajuste de curva sobre os pontos do ensaio",
         msg is not None,
         f"tentativa declarativa recusada pelo núcleo: {msg}; ajuste/regressão sobre conjunto relacionado não cabe nas primitivas")

# Integração: modelo completo, caminho feliz com todas as regras juntas
k = Kernel(f"{BASE}/modelo-20-regras.json", f"{tempfile.mkdtemp()}/loja.json", today=HOJE)
_, _, _, e = cenario(k)
for v in (98, 100, 102):
    k.create("leitura", {"ensaio_id": e["id"], "valor": v}, "laboratorista")
k.transition(e["id"], "executado", "laboratorista")
k.transition(e["id"], "aprovado", "laboratorista", actor_id="bruno")
k.transition(e["id"], "assinado", "encarregado")
print(f"\nINTEGRACAO modelo completo: estado={k.get(e['id'])['state']} "
      f"umidade={k.get(e['id'])['fields']['umidade']} densidade={k.get(e['id'])['fields']['densidade']} "
      f"cadeia_integra={k.verify_chain()}")

cont = {c: sum(1 for r in RESULTADOS if r[1] == c) for c in "ABC"}
falhas = [r for r in RESULTADOS if not r[3]]
print(f"\nRESUMO A={cont['A']} B={cont['B']} C={cont['C']} falhas={len(falhas)} "
      f"TEMPO_SEGUNDOS={time.time()-t0:.3f}")
sys.exit(1 if falhas else 0)
