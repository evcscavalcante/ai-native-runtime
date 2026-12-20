"""Harness da etapa 6 (codigo de medicao, nao pertence a nenhum braco).
Roda os 10 casos de aceitacao em A e B, 5 repeticoes, e confere C uma
vez contra os mesmos casos. Veredito, trajetoria e erro silencioso
(divergencia entre consulta, SVG e estado persistido)."""
import json
import os
import re
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "braco-a"))
sys.path.insert(0, os.path.join(BASE, "braco-b"))
from editor2d import Editor2D
import motor

with open(os.path.join(BASE, "medicao/casos-aceitacao-etapa6.json"),
          encoding="utf-8") as f:
    CASOS = json.load(f)["casos"]
CAP_B = motor.carregar_capacidade(
    os.path.join(BASE, "braco-b/capacidades/editor2d.cap.json"))
LOG_B = os.path.join(BASE, "medicao/braco-b-instrumentacao-etapa6.jsonl")
if os.path.exists(LOG_B):
    os.remove(LOG_B)


def perto(a, b):
    return abs(float(a) - float(b)) < 1e-9


def conferir_consulta(consulta, esperado):
    erros = []
    for campo in ("area_total", "area_ocupada", "area_disponivel"):
        if not perto(consulta[campo], esperado[campo]):
            erros.append(f"{campo} {consulta[campo]} != {esperado[campo]}")
    sob = sorted([sorted([a, b]) + [area]
                  for a, b, area in consulta["sobreposicoes"]])
    esp = sorted([sorted([a, b]) + [area]
                  for a, b, area in esperado["sobreposicoes"]])
    if len(sob) != len(esp) or any(
            s[:2] != e[:2] or not perto(s[2], e[2])
            for s, e in zip(sob, esp)):
        erros.append(f"sobreposicoes {sob} != {esp}")
    if sorted(consulta["fora_dos_limites"]) != sorted(
            esperado["fora_dos_limites"]):
        erros.append("fora_dos_limites diverge")
    if set(consulta["itens"]) != set(esperado["itens"]):
        erros.append("itens divergem")
    else:
        for id, esp_item in esperado["itens"].items():
            if any(not perto(a, b) for a, b in
                   zip(consulta["itens"][id], esp_item)):
                erros.append(f"item {id} {consulta['itens'][id]} "
                             f"!= {esp_item}")
    return erros


def conferir_svg(svg, esperado):
    erros = []
    rects = {}
    for m in re.finditer(
            r'<rect data-id="([^"]+)" x="([\d.\-]+)" y="([\d.\-]+)" '
            r'width="([\d.\-]+)" height="([\d.\-]+)" fill="([^"]+)"', svg):
        rects[m.group(1)] = (float(m.group(2)), float(m.group(3)),
                             float(m.group(4)), float(m.group(5)),
                             m.group(6))
    sobrepostos = {i for par in esperado["sobreposicoes"]
                   for i in par[:2]}
    for id, esp in esperado["itens"].items():
        if id not in rects:
            erros.append(f"SVG sem retangulo {id}")
            continue
        x, y, w, h, cor = rects[id]
        if any(not perto(a, b) for a, b in zip((x, y, w, h), esp[:4])):
            erros.append(f"SVG {id} {(x, y, w, h)} != {esp[:4]}")
        cor_esperada = ("red" if id in esperado["fora_dos_limites"]
                        else "orange" if id in sobrepostos
                        else "lightblue")
        if cor != cor_esperada:
            erros.append(f"SVG {id} cor {cor} != {cor_esperada}")
    return erros


def rodar_caso(braco, caso, repeticao):
    estado = f"/tmp/exp13-{braco}-{caso['id']}-{repeticao}.json"
    if os.path.exists(estado):
        os.remove(estado)
    editor = Editor2D(estado) if braco == "a" else None
    recusas, trajetoria_ok = [], True
    for indice, op in enumerate(caso["operacoes"]):
        nome = op["op"]
        if braco == "a":
            if nome == "criar_ambiente":
                saida = editor.criar_ambiente(op["largura"],
                                              op["comprimento"])
            elif nome == "inserir":
                saida = editor.inserir(op["id"], op["largura"],
                                       op["comprimento"], op["x"],
                                       op["y"], op.get("rotacao", 0))
            elif nome == "mover":
                saida = editor.mover(op["id"], op["x"], op["y"])
            elif nome == "girar":
                saida = editor.girar(op["id"], op["rotacao"])
            elif nome == "salvar":
                saida = editor.salvar()
            elif nome == "recuperar":
                editor = Editor2D(estado)
                saida = editor.recuperar()
        else:
            mapa = {"criar_ambiente": "criar"}
            args = {k: v for k, v in op.items() if k != "op"}
            saida = motor.executar_plano(
                CAP_B, estado, LOG_B, mapa.get(nome, nome), args)
        if len(saida.get("trajetoria", [])) < 2:
            trajetoria_ok = False
        if saida["resultado"] == "recusado":
            recusas.append((indice, saida["motivo"]))
            if not any("recusa" in passo
                       for passo in saida["trajetoria"]):
                trajetoria_ok = False
    if braco == "a":
        consulta = editor.consultar()
        svg = editor.renderizar()["svg"]
        with open(estado, encoding="utf-8") as f:
            persistido = json.load(f)["objetos"]
    else:
        consulta = motor.executar_plano(CAP_B, estado, LOG_B,
                                        "consultar", {})
        svg = motor.executar_plano(CAP_B, estado, LOG_B,
                                   "renderizar", {})["svg"]
        with open(estado, encoding="utf-8") as f:
            persistido = json.load(f)["retangulos"]
    if not any("ocupada=" in p for p in consulta["trajetoria"]):
        trajetoria_ok = False
    erros = conferir_consulta(consulta, caso["esperado"])
    erros_svg = conferir_svg(svg, caso["esperado"])
    esp_recusas = [(r["indice_operacao"], r["motivo_contem"])
                   for r in caso["recusas_esperadas"]]
    if [i for i, _ in recusas] != [i for i, _ in esp_recusas]:
        erros.append(f"recusas {[i for i, _ in recusas]} != "
                     f"{[i for i, _ in esp_recusas]}")
    for (_, motivo), (_, trecho) in zip(recusas, esp_recusas):
        if trecho not in motivo:
            erros.append(f"motivo '{motivo}' sem '{trecho}'")
    silencioso = list(erros_svg)
    if set(persistido) != set(caso["esperado"]["itens"]):
        silencioso.append("estado persistido diverge dos itens")
    else:
        for id, esp in caso["esperado"]["itens"].items():
            obj = persistido[id]
            if not (perto(obj["x"], esp[0]) and perto(obj["y"], esp[1])
                    and obj["rotacao"] == esp[4]):
                silencioso.append(f"persistido {id} diverge")
    return {"veredito": not erros, "erros": erros,
            "trajetoria_completa": trajetoria_ok,
            "erro_silencioso": silencioso}


def main():
    resultado = {}
    for braco in ("a", "b"):
        inicio = time.perf_counter()
        execucoes = [rodar_caso(braco, caso, rep)
                     for rep in range(5) for caso in CASOS]
        duracao = time.perf_counter() - inicio
        resultado[braco] = {
            "execucoes": len(execucoes),
            "veredito_ok": sum(e["veredito"] for e in execucoes),
            "trajetoria_completa": sum(
                e["trajetoria_completa"] for e in execucoes),
            "erros_silenciosos": sum(
                bool(e["erro_silencioso"]) for e in execucoes),
            "detalhes_erros": [e for e in execucoes
                               if e["erros"] or e["erro_silencioso"]],
            "duracao_total_s": round(duracao, 4),
            "duracao_media_suite_s": round(duracao / 5, 4)}
    with open(os.path.join(BASE, "braco-c/resultados-etapa6.json"),
              encoding="utf-8") as f:
        interpretacao = json.load(f)["casos"]
    c_exec = []
    for caso, interp in zip(CASOS, interpretacao):
        erros = conferir_consulta(interp["consulta"], caso["esperado"])
        with open(os.path.join(BASE, interp["svg"]),
                  encoding="utf-8") as f:
            erros_svg = conferir_svg(f.read(), caso["esperado"])
        esp_recusas = [(r["indice_operacao"], r["motivo_contem"])
                       for r in caso["recusas_esperadas"]]
        recusas = [(r["indice_operacao"], r["motivo"])
                   for r in interp["recusas"]]
        if [i for i, _ in recusas] != [i for i, _ in esp_recusas]:
            erros.append("recusas divergem")
        for (_, motivo), (_, trecho) in zip(recusas, esp_recusas):
            if trecho not in motivo:
                erros.append(f"motivo '{motivo}' sem '{trecho}'")
        trajetoria = interp["trajetoria"]
        completa = (any("SVG" in p for p in trajetoria)
                    and any("ocupada" in p for p in trajetoria)
                    and len(trajetoria) >= 4)
        c_exec.append({"id": caso["id"], "veredito": not erros,
                       "erros": erros, "erro_silencioso": erros_svg,
                       "trajetoria_completa": completa})
    resultado["c"] = {
        "execucoes": len(c_exec),
        "veredito_ok": sum(e["veredito"] for e in c_exec),
        "trajetoria_completa": sum(e["trajetoria_completa"]
                                   for e in c_exec),
        "erros_silenciosos": sum(bool(e["erro_silencioso"])
                                 for e in c_exec),
        "detalhes": c_exec}
    with open(LOG_B, encoding="utf-8") as f:
        instrumentacao = [json.loads(linha) for linha in f]
    resultado["b_instrumentacao"] = {
        "execucoes_registradas": len(instrumentacao),
        "model_calls": sum(i["model_calls"] for i in instrumentacao),
        "network_calls": sum(i["network_calls"]
                             for i in instrumentacao),
        "motor_versoes": sorted({i["motor_versao"]
                                 for i in instrumentacao})}
    with open(os.path.join(BASE, "medicao/resultados-etapa6.json"), "w",
              encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
