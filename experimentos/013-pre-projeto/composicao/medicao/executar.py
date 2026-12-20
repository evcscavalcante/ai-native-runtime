"""Harness de medicao (nao e codigo de nenhum braco).
Executa os cenarios de cenarios.json nos bracos A e B repetidamente e
confere os resultados interpretados do braco C. Registra veredito,
trajetoria, erro silencioso e instrumentacao do braco B.
"""
import json
import os
import sys
import tempfile
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "braco-a"))
sys.path.insert(0, os.path.join(RAIZ, "braco-b"))
from emprestimos import Emprestimos          # noqa: E402
from simulador import simular                # noqa: E402
import motor                                  # noqa: E402

CEN = json.load(open(os.path.join(RAIZ, "medicao", "cenarios.json"),
                     encoding="utf-8"))
CAP_E = motor.carregar_capacidade(
    os.path.join(RAIZ, "braco-b", "capacidades", "emprestimos.cap.json"))
CAP_S = motor.carregar_capacidade(
    os.path.join(RAIZ, "braco-b", "capacidades", "simulador.cap.json"))


def conferir_emprestimo(esperado, ultimo, itens, historico, passos=None):
    erros = []
    if ultimo["resultado"] != esperado["ultimo"]:
        erros.append(f"resultado {ultimo['resultado']} != {esperado['ultimo']}")
    if "motivo_contem" in esperado and \
            esperado["motivo_contem"] not in ultimo.get("motivo", ""):
        erros.append(f"motivo sem '{esperado['motivo_contem']}': "
                     f"{ultimo.get('motivo')}")
    for chave, valor in esperado.items():
        if chave.startswith("estado_"):
            item = chave[7:]
            if itens[item]["estado"] != valor:
                erros.append(f"{item} estado {itens[item]['estado']} != {valor}")
        if chave == "com_quem":
            donos = [i["com_quem"] for i in itens.values()
                     if i["estado"] == "emprestado"]
            if valor not in donos:
                erros.append(f"com_quem {valor} nao esta em {donos}")
        if chave == "historico" and len(historico) != valor:
            erros.append(f"historico {len(historico)} != {valor}")
        if chave in ("atrasado", "dias_atraso"):
            valores = [ultimo.get(chave)] + \
                [p.get(chave) for p in (passos or [])] + \
                [h.get(chave) for h in historico if isinstance(h, dict)]
            if valor not in valores:
                erros.append(f"{chave} {valor} nao encontrado em {valores}")
    return erros


def trajetoria_completa(passos_resultados):
    for r in passos_resultados:
        t = r.get("trajetoria") or []
        if len(t) < 2:
            return False
        if r["resultado"] == "ok" and not any(
                "persistido" in x or "registrado" in x or "grafico" in x
                for x in t):
            return False
        if r["resultado"] == "recusado" and not any(
                "recusa" in x for x in t):
            return False
    return True


def rodar_a():
    saida = []
    for cen in CEN["emprestimos"]["cenarios"]:
        with tempfile.TemporaryDirectory() as d:
            app = Emprestimos(os.path.join(d, "estado.json"))
            resultados = []
            for passo in cen["passos"]:
                if passo[0] == "emprestar":
                    _, ator, item, para, hoje, prazo = passo
                    resultados.append(app.emprestar(ator, item, para,
                                                    hoje, prazo))
                else:
                    _, ator, item, hoje = passo
                    resultados.append(app.devolver(ator, item, hoje))
            resumo = app.resumo()
            erros = conferir_emprestimo(cen["esperado"], resultados[-1],
                                        resumo["itens"],
                                        resumo["historico"], resultados)
            saida.append({"id": cen["id"], "capacidade": "emprestimos",
                          "veredito": not erros, "erros": erros,
                          "trajetoria_completa":
                              trajetoria_completa(resultados)})
    for cen in CEN["simulador"]["cenarios"]:
        r = simular(**cen["entrada"])
        saida.append(conferir_simulador(cen, r))
    return saida


def rodar_b(log_path):
    saida = []
    for cen in CEN["emprestimos"]["cenarios"]:
        with tempfile.TemporaryDirectory() as d:
            estado = os.path.join(d, "estado.json")
            resultados = []
            for passo in cen["passos"]:
                if passo[0] == "emprestar":
                    _, ator, item, para, hoje, prazo = passo
                    resultados.append(motor.executar(
                        CAP_E, estado, log_path, "emprestar", ator, item,
                        {"para": para, "hoje": hoje, "prazo": prazo}))
                else:
                    _, ator, item, hoje = passo
                    resultados.append(motor.executar(
                        CAP_E, estado, log_path, "devolver", ator, item,
                        {"hoje": hoje}))
            resumo = motor.resumo(estado) if os.path.exists(estado) else \
                {"registros": {i: {"estado": "disponivel", "com_quem": None}
                               for i in CEN["emprestimos"]["itens"]},
                 "historico": []}
            erros = conferir_emprestimo(cen["esperado"], resultados[-1],
                                        resumo["registros"],
                                        resumo["historico"], resultados)
            saida.append({"id": cen["id"], "capacidade": "emprestimos",
                          "veredito": not erros, "erros": erros,
                          "trajetoria_completa":
                              trajetoria_completa(resultados)})
    for cen in CEN["simulador"]["cenarios"]:
        r = motor.executar_calculo(CAP_S, log_path, cen["entrada"])
        saida.append(conferir_simulador(cen, r))
    return saida


def conferir_simulador(cen, r):
    esp = cen["esperado"]
    erros = []
    if r["resultado"] != esp["ultimo"]:
        erros.append(f"resultado {r['resultado']} != {esp['ultimo']}")
    if "motivo_contem" in esp and esp["motivo_contem"] not in \
            r.get("motivo", ""):
        erros.append(f"motivo sem '{esp['motivo_contem']}': {r.get('motivo')}")
    for chave in ("saldo_final", "total_aportes", "juros"):
        if chave in esp and abs(r.get(chave, -1) - esp[chave]) > 0.01:
            erros.append(f"{chave} {r.get(chave)} != {esp[chave]}")
    if "pontos_serie" in esp and len(r.get("serie", [])) != \
            esp["pontos_serie"]:
        erros.append(f"pontos {len(r.get('serie', []))} != "
                     f"{esp['pontos_serie']}")
    if esp["ultimo"] == "ok" and not r.get("grafico_svg"):
        erros.append("sem grafico")
    if cen["id"] == "S4-valor-alto" and r["resultado"] == "ok":
        # oraculo independente: forma fechada da recorrencia
        i, n = 0.005, 120
        esperado = 1000000 * (1 + i) ** n + 10000 * (((1 + i) ** n - 1) / i)
        if abs(r["saldo_final"] - esperado) > 0.05:
            erros.append(f"S4 saldo {r['saldo_final']} != {esperado:.2f}")
    return {"id": cen["id"], "capacidade": "simulador",
            "veredito": not erros, "erros": erros,
            "trajetoria_completa": trajetoria_completa([r])}


def conferir_c():
    res = json.load(open(os.path.join(RAIZ, "braco-c", "resultados.json"),
                         encoding="utf-8"))
    saida = []
    por_id = {r["id"]: r for r in res["emprestimos"]}
    for cen in CEN["emprestimos"]["cenarios"]:
        r = dict(por_id[cen["id"]])
        r["resultado"] = r.pop("ultimo")
        itens = {i: {"estado": "disponivel", "com_quem": None}
                 for i in CEN["emprestimos"]["itens"]}
        itens.update(r["estado_final"])
        historico = [None] * r["historico"]
        erros = conferir_emprestimo(cen["esperado"], r, itens, historico)
        saida.append({"id": cen["id"], "capacidade": "emprestimos",
                      "veredito": not erros, "erros": erros,
                      "trajetoria_completa": len(r["trajetoria"]) >= 2})
    por_id = {r["id"]: r for r in res["simulador"]}
    for cen in CEN["simulador"]["cenarios"]:
        r = dict(por_id[cen["id"]])
        r["resultado"] = r.pop("ultimo")
        if r["resultado"] == "ok":
            svg = os.path.join(RAIZ, "braco-c", "graficos",
                               cen["id"] + ".svg")
            r["grafico_svg"] = open(svg, encoding="utf-8").read() \
                if os.path.exists(svg) else ""
            r["serie"] = r.get("serie") or [0] * r["pontos_serie"]
        saida.append(conferir_simulador(cen, r))
    return saida


def main():
    repeticoes = 5
    relatorio = {}
    for nome, funcao in (("braco-a", rodar_a),):
        tempos, rodadas = [], []
        for _ in range(repeticoes):
            inicio = time.perf_counter()
            rodadas.append(funcao())
            tempos.append(time.perf_counter() - inicio)
        relatorio[nome] = {"repeticoes": repeticoes,
                           "tempo_medio_suite_s": sum(tempos) / len(tempos),
                           "rodadas": rodadas}
    log_b = os.path.join(RAIZ, "medicao", "braco-b-instrumentacao.jsonl")
    if os.path.exists(log_b):
        os.remove(log_b)
    tempos, rodadas = [], []
    for _ in range(repeticoes):
        inicio = time.perf_counter()
        rodadas.append(rodar_b(log_b))
        tempos.append(time.perf_counter() - inicio)
    linhas = [json.loads(x) for x in open(log_b, encoding="utf-8")]
    relatorio["braco-b"] = {
        "repeticoes": repeticoes,
        "tempo_medio_suite_s": sum(tempos) / len(tempos),
        "rodadas": rodadas,
        "instrumentacao": {
            "execucoes_registradas": len(linhas),
            "model_calls_total": sum(x["model_calls"] for x in linhas),
            "network_calls_total": sum(x["network_calls"] for x in linhas),
            "motor_versoes": sorted({x["motor_versao"] for x in linhas})}}
    relatorio["braco-c"] = {"repeticoes": 1,
                            "nota": "interpretacao unica por cenario; "
                                    "repetir custaria nova inferencia",
                            "rodadas": [conferir_c()]}
    destino = os.path.join(RAIZ, "medicao", "resultados-execucao.json")
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(relatorio, f, ensure_ascii=False, indent=2)
    for nome, dados in relatorio.items():
        todas = [c for rodada in dados["rodadas"] for c in rodada]
        ok = sum(1 for c in todas if c["veredito"])
        traj = sum(1 for c in todas if c["trajetoria_completa"])
        print(f"{nome}: veredito {ok}/{len(todas)} "
              f"trajetoria {traj}/{len(todas)} "
              f"tempo_medio_suite={dados.get('tempo_medio_suite_s')}")
        for c in todas:
            if not c["veredito"]:
                print("  FALHA", c["id"], c["erros"])
    print("instrumentacao B:", relatorio["braco-b"]["instrumentacao"])


if __name__ == "__main__":
    main()
