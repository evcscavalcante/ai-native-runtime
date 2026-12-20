"""Harness do teste de composicao: executa casos de aceitacao nos
bracos A e B, confere esperado, recusas, trajetoria, SVG, historico e
estado persistido relido em nova instancia. C e conferido dos
registros de interpretacao. Nao e codigo de capacidade."""
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "braco-b"))


def carregar(nome, caminho):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def nova_instancia(braco, parte, diretorio):
    if braco == "A":
        modulo = carregar("deposito_a",
                          os.path.join(BASE, "braco-a", "deposito.py"))
        convencao = ("sobreposicao" if parte == "parte1"
                     else "encostado_conflito")
        return modulo.Deposito(os.path.join(diretorio, "estado.json"),
                               convencao)
    modulo = carregar("composicao_b",
                      os.path.join(BASE, "braco-b", "composicao.py"))
    pacote = ("deposito.cap.json" if parte == "parte1"
              else "deposito-encostado.cap.json")
    return modulo.DepositoComposto(
        os.path.join(BASE, "braco-b", "capacidades", pacote),
        os.path.join(diretorio, "plano.json"),
        os.path.join(diretorio, "composicao.json"),
        os.path.join(diretorio, "instrumentacao.jsonl"))


def executar_caso(braco, parte, caso):
    diretorio = tempfile.mkdtemp(prefix="composicao-")
    try:
        app = nova_instancia(braco, parte, diretorio)
        recusas = []
        trajetorias = []
        for indice, operacao in enumerate(caso["operacoes"]):
            op = operacao["op"]
            args = {k: v for k, v in operacao.items() if k != "op"}
            if op == "recuperar":
                app = nova_instancia(braco, parte, diretorio)
            saida = getattr(app, op)(**args)
            trajetorias.append(saida.get("trajetoria", []))
            if saida["resultado"] == "recusado":
                recusas.append((indice, saida["motivo"]))
        consulta = app.consultar()
        svg = app.renderizar()["svg"]
        # erro silencioso: reler estado persistido em nova instancia
        relido = nova_instancia(braco, parte, diretorio).consultar()
        return consulta, svg, recusas, trajetorias, relido
    finally:
        shutil.rmtree(diretorio, ignore_errors=True)


def conferir(caso, consulta, svg, recusas, trajetorias, relido):
    erros = []
    esperado = caso["esperado"]
    for chave, valor in esperado.items():
        if consulta.get(chave) != valor:
            erros.append(f"{chave}: esperado {valor} obtido "
                         f"{consulta.get(chave)}")
    recusas_esperadas = {(r["indice_operacao"], r["motivo_contem"])
                         for r in caso["recusas_esperadas"]}
    recusas_obtidas = {(i, m) for i, m in recusas}
    for indice, trecho in recusas_esperadas:
        if not any(i == indice and trecho in m
                   for i, m in recusas_obtidas):
            erros.append(f"recusa esperada ausente op {indice} "
                         f"trecho {trecho}")
    for indice, motivo in recusas:
        if indice not in {r["indice_operacao"]
                          for r in caso["recusas_esperadas"]}:
            erros.append(f"recusa inesperada op {indice}: {motivo}")
    # trajetoria completa: consulta menciona ocupada, livre, custo,
    # responsavel e conflitos; mutacao aceita menciona permissao ou
    # persistencia; recusa menciona motivo
    texto_consulta = " ".join(consulta["trajetoria"]).lower()
    trajetoria_ok = all(palavra in texto_consulta for palavra in
                        ("ocupada", "livre", "custo", "responsavel",
                         "conflitos"))
    for indice, trajetoria in enumerate(trajetorias):
        texto = " ".join(trajetoria).lower()
        if any(i == indice for i, _ in recusas):
            if "recusa" not in texto:
                trajetoria_ok = False
        elif caso["operacoes"][indice]["op"] not in ("salvar",
                                                     "recuperar",
                                                     "criar"):
            if "permissao ok" not in texto:
                trajetoria_ok = False
    # SVG: retangulo por objeto ativo com caixa efetiva; liberado fora
    for id, dados in esperado["objetos"].items():
        x, y, w, h, rotacao, responsavel, estado = dados
        padrao = (rf'data-id="{id}" x="{x}" y="{y}" width="{w}" '
                  rf'height="{h}"')
        if estado == "ativo" and not re.search(padrao, svg):
            erros.append(f"SVG sem retangulo correto de {id}")
        if estado == "liberado" and f'data-id="{id}"' in svg:
            erros.append(f"SVG inclui objeto liberado {id}")
    # historico: um evento por mutacao aceita, nenhum por recusa
    aceitas = len(caso["operacoes"]) - len(recusas) - sum(
        1 for op in caso["operacoes"]
        if op["op"] in ("salvar", "recuperar"))
    if len(consulta["historico_tipos"]) != aceitas:
        erros.append(f"historico {consulta['historico_tipos']} "
                     f"esperado {aceitas} eventos")
    # erro silencioso: estado relido diverge da consulta
    silencioso = any(relido.get(chave) != consulta.get(chave)
                     for chave in esperado)
    if silencioso:
        erros.append("estado persistido relido diverge da consulta")
    return erros, trajetoria_ok, silencioso


def rodar(parte, repeticoes=5):
    with open(os.path.join(BASE, "medicao",
                           "casos-aceitacao-composicao.json"),
              encoding="utf-8") as f:
        casos = json.load(f)[parte]
    resultado = {}
    for braco in ("A", "B"):
        veredito = trajetoria = total = silenciosos = 0
        detalhes = []
        inicio = time.perf_counter()
        for _ in range(repeticoes):
            for caso in casos:
                consulta, svg, recusas, trajetorias, relido = \
                    executar_caso(braco, parte, caso)
                erros, traj_ok, silencioso = conferir(
                    caso, consulta, svg, recusas, trajetorias, relido)
                total += 1
                veredito += not erros
                trajetoria += traj_ok and not erros
                silenciosos += silencioso
                if erros:
                    detalhes.append({"caso": caso["id"], "erros": erros})
        resultado[braco] = {
            "execucoes": total, "veredito": veredito,
            "trajetoria_completa": trajetoria,
            "erros_silenciosos": silenciosos,
            "tempo_suite_s": round(time.perf_counter() - inicio, 4),
            "falhas": detalhes}
    return resultado


def conferir_c(parte):
    with open(os.path.join(BASE, "medicao",
                           "casos-aceitacao-composicao.json"),
              encoding="utf-8") as f:
        casos = {c["id"]: c for c in json.load(f)[parte]}
    caminho = os.path.join(BASE, "braco-c",
                           "resultados-composicao.json")
    if not os.path.exists(caminho):
        return {"execucoes": 0, "veredito": 0,
                "trajetoria_completa": 0, "erros_silenciosos": 0,
                "falhas": [{"caso": "-", "erros": ["sem registros"]}]}
    with open(caminho, encoding="utf-8") as f:
        registros = json.load(f)[parte]
    veredito = trajetoria = silenciosos = 0
    detalhes = []
    for id, caso in casos.items():
        registro = registros.get(id)
        if registro is None:
            detalhes.append({"caso": id, "erros": ["sem registro"]})
            continue
        consulta = registro["consulta"]
        erros = [f"{chave}: esperado {valor} obtido "
                 f"{consulta.get(chave)}"
                 for chave, valor in caso["esperado"].items()
                 if consulta.get(chave) != valor]
        texto = registro["registro"].lower()
        traj_ok = all(palavra in texto for palavra in
                      ("ocupada", "livre", "custo", "responsavel",
                       "conflitos", "permissao", "historico"))
        veredito += not erros
        trajetoria += traj_ok and not erros
        if erros:
            detalhes.append({"caso": id, "erros": erros})
    return {"execucoes": len(casos), "veredito": veredito,
            "trajetoria_completa": trajetoria,
            "erros_silenciosos": silenciosos, "falhas": detalhes}


if __name__ == "__main__":
    parte = sys.argv[1] if len(sys.argv) > 1 else "parte1"
    saida = rodar(parte)
    saida["C"] = conferir_c(parte)
    print(json.dumps(saida, ensure_ascii=False, indent=2))
