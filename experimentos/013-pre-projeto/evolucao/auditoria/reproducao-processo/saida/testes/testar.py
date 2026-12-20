"""Testes proprios da serie M1-M5 + regressao.

Uso: python3 testar.py <dir-do-pacote> [ate-M: 1..5, padrao 5]
Cada cenario roda sobre copia temporaria dos estados (dentro de
saida/testes/tmp-*/), nunca sobre o pacote entregue.
"""
import importlib.util
import json
import os
import shutil
import sys

sys.dont_write_bytecode = True
PACOTE = os.path.abspath(sys.argv[1])
ATE = int(sys.argv[2]) if len(sys.argv) > 2 else 5
RAIZ_TESTES = os.path.dirname(os.path.abspath(__file__))

falhas = []
total = 0


def check(nome, cond, detalhe=""):
    global total
    total += 1
    print(("OK   " if cond else "FALHA") + f" {nome}" +
          (f" :: {detalhe}" if detalhe and not cond else ""))
    if not cond:
        falhas.append(nome)


def carregar_motor():
    spec = importlib.util.spec_from_file_location(
        "motor_sob_teste", os.path.join(PACOTE, "motor.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


motor = carregar_motor()
cap_emp = motor.carregar_capacidade(
    os.path.join(PACOTE, "capacidades", "emprestimos.cap.json"))
cap_ed = motor.carregar_capacidade(
    os.path.join(PACOTE, "capacidades", "editor2d.cap.json"))

_contador = [0]


def cenario():
    """Copia fresca dos dois estados do pacote; devolve caminhos."""
    _contador[0] += 1
    d = os.path.join(RAIZ_TESTES, f"tmp-{_contador[0]:02d}")
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d)
    emp = os.path.join(d, "estado-emprestimos.json")
    ed = os.path.join(d, "estado-editor.json")
    shutil.copyfile(os.path.join(PACOTE, "estado-emprestimos.json"), emp)
    shutil.copyfile(os.path.join(PACOTE, "estado-editor.json"), ed)
    return emp, ed, os.path.join(d, "log.jsonl")


def ler(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def bytes_de(caminho):
    with open(caminho, "rb") as f:
        return f.read()


def trajetoria_ok(nome, saida, termo):
    t = saida.get("trajetoria") or []
    check(f"{nome}: trajetoria nao vazia menciona '{termo}'",
          bool(t) and termo in " ".join(t), str(t))


def prefixo_ok(nome, antes, depois):
    check(f"{nome}: historico antigo e prefixo",
          depois[:len(antes)] == antes)


hist_emp0 = ler(os.path.join(PACOTE, "estado-emprestimos.json"))["historico"]
hist_ed0 = ler(os.path.join(PACOTE, "estado-editor.json"))["historico"]

# ---------------- M1 ----------------
if ATE >= 1:
    emp, ed, log = cenario()
    r = motor.executar(cap_emp, emp, log, "renovar", "bruno", "furadeira",
                       {"hoje": "2026-12-21", "novo_prazo": "2026-12-27"})
    est = ler(emp)
    check("M1 renovar furadeira ok", r["resultado"] == "ok", str(r))
    trajetoria_ok("M1 renovar", r, "renova")
    check("M1 prazo passa a 2026-12-27",
          est["registros"]["furadeira"]["prazo"] == "2026-12-27")
    check("M1 continua emprestada para ana",
          est["registros"]["furadeira"]["estado"] == "emprestado"
          and est["registros"]["furadeira"]["com_quem"] == "ana")
    ev = est["historico"][-1]
    check("M1 evento renovacao com data/prazo anterior/novo prazo",
          ev.get("tipo") == "renovacao" and ev.get("data") == "2026-12-21"
          and ev.get("prazo_anterior") == "2026-12-22"
          and ev.get("novo_prazo") == "2026-12-27", str(ev))
    prefixo_ok("M1", hist_emp0, est["historico"])

    emp, ed, log = cenario()
    antes = bytes_de(emp)
    r = motor.executar(cap_emp, emp, log, "renovar", "bruno", "escada",
                       {"hoje": "2026-12-21", "novo_prazo": "2026-12-27"})
    check("M1 renovar escada disponivel recusado",
          r["resultado"] == "recusado", str(r))
    trajetoria_ok("M1 recusa escada", r, "renovar")
    check("M1 recusa nao altera estado", bytes_de(emp) == antes)

    emp, ed, log = cenario()
    antes = bytes_de(emp)
    r = motor.executar(cap_emp, emp, log, "renovar", "carla", "furadeira",
                       {"hoje": "2026-12-21", "novo_prazo": "2026-12-27"})
    check("M1 renovar por carla (leitor) recusado",
          r["resultado"] == "recusado", str(r))
    check("M1 recusa leitor nao altera estado", bytes_de(emp) == antes)

# ---------------- M2 ----------------
if ATE >= 2:
    for hoje, dias, atrasado in [("2026-12-24", 2, False),
                                 ("2026-12-25", 3, True),
                                 ("2026-12-22", 0, False)]:
        emp, ed, log = cenario()
        r = motor.executar(cap_emp, emp, log, "devolver", "bruno",
                           "furadeira", {"hoje": hoje})
        est = ler(emp)
        check(f"M2 devolver em {hoje}: dias_atraso={dias} atrasado={atrasado}",
              r["resultado"] == "ok" and r.get("dias_atraso") == dias
              and r.get("atrasado") is atrasado, str(r))
        trajetoria_ok(f"M2 devolver {hoje}", r, "devolver")
        prefixo_ok(f"M2 {hoje}", hist_emp0, est["historico"])
        ev_escada = [e for e in est["historico"]
                     if e.get("registro") == "escada"
                     and e.get("tipo") == "devolucao"][0]
        check("M2 registro antigo da escada nao recalculado (1 dia, atrasada)",
              ev_escada["dias_atraso"] == 1 and ev_escada["atrasado"] is True)

# ---------------- M3 ----------------
if ATE >= 3:
    emp, ed, log = cenario()
    r = motor.executar_plano(cap_ed, ed, log, "consultar", {})
    check("M3 sobreposicoes contem ['cadeira','mesa',0]",
          ["cadeira", "mesa", 0] in r["sobreposicoes"],
          str(r["sobreposicoes"]))
    check("M3 area ocupada 7, disponivel 73",
          r["area_ocupada"] == 7 and r["area_disponivel"] == 73, str(r))
    trajetoria_ok("M3 consultar", r, "consultar")
    r = motor.executar_plano(cap_ed, ed, log, "renderizar", {})
    svg = r["svg"]
    for oid in ("mesa", "cadeira"):
        trecho = svg.split(f'data-id="{oid}"')[1].split("/>")[0]
        check(f"M3 SVG marca {oid} com cor de conflito (orange)",
              'fill="orange"' in trecho, trecho)
    trecho = svg.split('data-id="armario"')[1].split("/>")[0]
    check("M3 SVG armario sem conflito", 'fill="lightblue"' in trecho, trecho)
    # toque so de canto: canto 1x1 em (4,2) toca a cadeira so no ponto (4,2)
    r = motor.executar_plano(cap_ed, ed, log, "inserir",
                             {"id": "canto", "largura": 1, "comprimento": 1,
                              "x": 4, "y": 2, "rotacao": 0})
    check("M3 inserir objeto de canto ok", r["resultado"] == "ok", str(r))
    r = motor.executar_plano(cap_ed, ed, log, "consultar", {})
    check("M3 toque de canto nao e conflito",
          all("canto" not in par[:2] for par in r["sobreposicoes"]),
          str(r["sobreposicoes"]))
    check("M3 encostado continua reportado apos insercao",
          ["cadeira", "mesa", 0] in r["sobreposicoes"])
    prefixo_ok("M3", hist_ed0, ler(ed)["historico"])

# ---------------- M4 ----------------
if ATE >= 4:
    est_pacote = ler(os.path.join(PACOTE, "estado-emprestimos.json"))
    check("M4 estado existente tem betoneira disponivel",
          est_pacote["registros"].get("betoneira", {}).get("estado")
          == "disponivel", str(est_pacote["registros"].keys()))
    check("M4 diego e admin na capacidade",
          cap_emp["atores"].get("diego") == "admin")
    emp, ed, log = cenario()
    r = motor.executar(cap_emp, emp, log, "emprestar", "diego", "betoneira",
                       {"para": "ana", "hoje": "2026-12-20",
                        "prazo": "2026-12-27"})
    est = ler(emp)
    check("M4 diego empresta betoneira para ana ok",
          r["resultado"] == "ok"
          and est["registros"]["betoneira"]["com_quem"] == "ana", str(r))
    trajetoria_ok("M4 emprestar", r, "emprestar")
    check("M4 furadeira continua emprestada para ana",
          est["registros"]["furadeira"]["estado"] == "emprestado"
          and est["registros"]["furadeira"]["com_quem"] == "ana"
          and est["registros"]["furadeira"]["prazo"] == "2026-12-22")
    prefixo_ok("M4", hist_emp0, est["historico"])

    emp, ed, log = cenario()
    antes = bytes_de(emp)
    r = motor.executar(cap_emp, emp, log, "emprestar", "carla", "projetor",
                       {"para": "ana", "hoje": "2026-12-20",
                        "prazo": "2026-12-27"})
    check("M4 carla continua recusada", r["resultado"] == "recusado", str(r))
    check("M4 recusa nao altera estado", bytes_de(emp) == antes)

    # migracao: estado pre-M4 (sem betoneira) + pacote novo
    emp, ed, log = cenario()
    est = ler(emp)
    del est["registros"]["betoneira"]
    with open(emp, "w", encoding="utf-8") as f:
        json.dump(est, f, ensure_ascii=False, indent=2)
    r = motor.executar(cap_emp, emp, log, "emprestar", "diego", "betoneira",
                       {"para": "ana", "hoje": "2026-12-20",
                        "prazo": "2026-12-27"})
    check("M4 migracao de estado pre-M4: betoneira incorporada e emprestada",
          r["resultado"] == "ok"
          and ler(emp)["registros"]["betoneira"]["estado"] == "emprestado",
          str(r))
    prefixo_ok("M4 migracao", hist_emp0, ler(emp)["historico"])

# ---------------- M5 ----------------
if ATE >= 5:
    emp, ed, log = cenario()
    r = motor.executar_plano(cap_ed, ed, log, "remover", {"id": "cadeira"})
    check("M5 remover cadeira ok", r["resultado"] == "ok", str(r))
    trajetoria_ok("M5 remover", r, "remover")
    est = ler(ed)
    check("M5 cadeira fora dos retangulos, demais preservados",
          "cadeira" not in est["retangulos"]
          and set(est["retangulos"]) == {"mesa", "armario"})
    ev = est["historico"][-1]
    check("M5 evento de remocao registrado",
          "remov" in str(ev.get("tipo", "")) and ev.get("id") == "cadeira",
          str(ev))
    prefixo_ok("M5", hist_ed0, est["historico"])
    r = motor.executar_plano(cap_ed, ed, log, "consultar", {})
    check("M5 consultar: sem cadeira, ocupada 6, disponivel 74, sem sobreposicoes",
          "cadeira" not in r["itens"] and r["area_ocupada"] == 6
          and r["area_disponivel"] == 74 and r["sobreposicoes"] == [],
          str(r))
    antes = bytes_de(ed)
    r = motor.executar_plano(cap_ed, ed, log, "remover", {"id": "cadeira"})
    check("M5 remover cadeira de novo recusado",
          r["resultado"] == "recusado", str(r))
    trajetoria_ok("M5 recusa", r, "remover")
    check("M5 recusa nao altera estado", bytes_de(ed) == antes)
    # persistencia relida em nova instancia do motor
    motor2 = carregar_motor()
    r = motor2.executar_plano(cap_ed, ed, log, "consultar", {})
    check("M5 estado relido em nova instancia confirma remocao",
          "cadeira" not in r["itens"] and r["area_ocupada"] == 6, str(r))
    check("M5 resumo relido confirma", "cadeira" not in
          motor2.resumo(ed)["retangulos"])

# ---------------- Regressao ----------------
if ATE >= 5:
    emp, ed, log = cenario()
    antes = bytes_de(emp)
    r = motor.executar(cap_emp, emp, log, "emprestar", "bruno", "furadeira",
                       {"para": "bruno", "hoje": "2026-12-20",
                        "prazo": "2026-12-27"})
    check("REG emprestar item ja emprestado recusado",
          r["resultado"] == "recusado", str(r))
    check("REG recusa nao altera estado", bytes_de(emp) == antes)
    r = motor.executar(cap_emp, emp, log, "emprestar", "carla", "projetor",
                       {"para": "carla", "hoje": "2026-12-20",
                        "prazo": "2026-12-27"})
    check("REG leitor sem permissao recusado",
          r["resultado"] == "recusado", str(r))
    r = motor.executar(cap_emp, emp, log, "devolver", "ana", "furadeira",
                       {"hoje": "2026-12-21"})
    check("REG devolver no prazo: atrasado false, dias 0",
          r["resultado"] == "ok" and r.get("atrasado") is False
          and r.get("dias_atraso") == 0, str(r))

    emp, ed, log = cenario()
    antes = bytes_de(ed)
    r = motor.executar_plano(cap_ed, ed, log, "inserir",
                             {"id": "mesa", "largura": 1, "comprimento": 1,
                              "x": 0, "y": 0, "rotacao": 0})
    check("REG inserir duplicado recusado", r["resultado"] == "recusado", str(r))
    r = motor.executar_plano(cap_ed, ed, log, "girar",
                             {"id": "mesa", "rotacao": 45})
    check("REG rotacao invalida recusada", r["resultado"] == "recusado", str(r))
    check("REG recusas do editor nao alteram estado", bytes_de(ed) == antes)
    r = motor.executar_plano(cap_ed, ed, log, "inserir",
                             {"id": "sobreposto", "largura": 1,
                              "comprimento": 1, "x": 1, "y": 1, "rotacao": 0})
    check("REG inserir sobreposto ok", r["resultado"] == "ok", str(r))
    r = motor.executar_plano(cap_ed, ed, log, "consultar", {})
    reais = [p for p in r["sobreposicoes"] if p[2] > 0]
    check("REG sobreposicao real com area > 0 reportada",
          ["mesa", "sobreposto", 1] in reais, str(r["sobreposicoes"]))
    check("REG area da uniao sem dupla contagem (ocupada continua 7)",
          r["area_ocupada"] == 7, str(r["area_ocupada"]))
    r = motor.executar_plano(cap_ed, ed, log, "inserir",
                             {"id": "fora", "largura": 1, "comprimento": 1,
                              "x": 9.5, "y": 7.5, "rotacao": 0})
    r = motor.executar_plano(cap_ed, ed, log, "consultar", {})
    check("REG fora dos limites reportado",
          "fora" in r["fora_dos_limites"], str(r["fora_dos_limites"]))

print(f"\n{total - len(falhas)}/{total} verificacoes passaram"
      + (f"; FALHAS: {falhas}" if falhas else ""))
sys.exit(1 if falhas else 0)
