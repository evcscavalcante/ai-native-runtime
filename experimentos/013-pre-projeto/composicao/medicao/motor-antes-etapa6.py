"""Motor generico minimo do braco B. Nenhum nome de dominio aqui:
capacidades sao pacotes JSON versionados com atores, registros,
operacoes, guardas, efeitos e eventos. Execucao rotineira sem modelo:
instrumentacao registra model_calls=0 e rede bloqueada em runtime.
"""
import ast
import json
import operator
import os
import socket
from datetime import date, datetime, timezone

MOTOR_VERSAO = "1.1.0"
_chamadas_modelo = 0


def _bloquear_rede():
    def proibido(*args, **kwargs):
        raise RuntimeError("rede bloqueada no caminho rotineiro")
    socket.create_connection = proibido
    socket.socket.connect = proibido


def _instrumentar(caminho_log, registro):
    registro = {"ts": datetime.now(timezone.utc).isoformat(),
                "motor_versao": MOTOR_VERSAO,
                "model_calls": _chamadas_modelo,
                "network_calls": 0, **registro}
    with open(caminho_log, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")


def carregar_capacidade(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _resolver(valor, args, registro):
    if isinstance(valor, str) and valor.startswith("$"):
        nome = valor[1:]
        if nome in args:
            return args[nome]
        if nome.endswith("_registro"):
            return registro.get(nome[:-9])
        raise KeyError(f"argumento ausente: {nome}")
    return valor


def executar(capacidade, caminho_estado, caminho_log, operacao,
             ator, registro_id, args):
    _bloquear_rede()
    t = [f"capacidade={capacidade['id']} v{capacidade['versao']} "
         f"operacao={operacao} ator={ator} registro={registro_id}"]
    op = capacidade["operacoes"].get(operacao)
    if op is None:
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "recusado",
                     "motivo": f"operacao inexistente: {operacao}"})
    papel = capacidade["atores"].get(ator)
    if papel not in op.get("papeis", []):
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "recusado",
                     "motivo": f"sem permissao para {operacao}: {ator}"})
    t.append("permissao ok")
    if os.path.exists(caminho_estado):
        with open(caminho_estado, encoding="utf-8") as f:
            estado = json.load(f)
    else:
        estado = {"registros": json.loads(json.dumps(
            capacidade["registros_iniciais"])), "historico": []}
    registro = estado["registros"].get(registro_id)
    if registro is None:
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "recusado",
                     "motivo": f"registro inexistente: {registro_id}"})
    guarda = op.get("guarda")
    if guarda and registro.get(guarda["campo"]) != guarda["igual"]:
        motivo = guarda["motivo"].format(**registro)
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "recusado", "motivo": motivo})
    t.append("guarda ok")
    derivados = {}
    pendentes = dict(op.get("derivados", {}))
    while pendentes:
        progresso = False
        for nome, regra in list(pendentes.items()):
            if regra["tipo"] == "diferenca_datas":
                de = _resolver(regra["de"], args, registro)
                ate = _resolver(regra["ate"], args, registro)
                valor = (date.fromisoformat(ate)
                         - date.fromisoformat(de)).days
                derivados[nome] = max(valor, regra.get("minimo", valor))
            elif regra["tipo"] == "maior_que":
                if regra["campo"] not in derivados:
                    continue
                derivados[nome] = derivados[regra["campo"]] > regra["valor"]
            del pendentes[nome]
            progresso = True
        if not progresso:
            raise ValueError(f"derivados sem resolucao: {list(pendentes)}")
    if derivados:
        t.append(f"derivados calculados: {derivados}")
    evento = {k: _resolver(v, args, registro)
              for k, v in op.get("evento", {}).items()}
    evento.update({"registro": registro_id, "ator": ator, **derivados})
    for campo, valor in op.get("efeitos", {}).items():
        registro[campo] = _resolver(valor, args, registro)
    estado["historico"].append(evento)
    t.append("efeitos aplicados e evento registrado no historico")
    with open(caminho_estado, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2)
    t.append("persistido")
    return _fim(caminho_log, capacidade, operacao, t,
                {"resultado": "ok", **derivados})


def _fim(caminho_log, capacidade, operacao, trajetoria, saida):
    if saida["resultado"] == "recusado":
        trajetoria.append(f"recusa: {saida['motivo']}")
    saida = {**saida, "trajetoria": trajetoria}
    _instrumentar(caminho_log, {"capacidade": capacidade["id"],
                                "capacidade_versao": capacidade["versao"],
                                "operacao": operacao,
                                "resultado": saida["resultado"]})
    return saida


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.USub: operator.neg}


def _avaliar(expressao, variaveis):
    """Avaliador seguro de expressao aritmetica declarada na capacidade."""
    def ev(no):
        if isinstance(no, ast.Expression):
            return ev(no.body)
        if isinstance(no, ast.Constant):
            return no.value
        if isinstance(no, ast.Name):
            return variaveis[no.id]
        if isinstance(no, ast.BinOp):
            return _OPS[type(no.op)](ev(no.left), ev(no.right))
        if isinstance(no, ast.UnaryOp):
            return _OPS[type(no.op)](ev(no.operand))
        raise ValueError(f"expressao nao permitida: {ast.dump(no)}")
    return ev(ast.parse(expressao, mode="eval"))


def _grafico_svg(serie, largura=600, altura=200):
    maximo, minimo = max(serie), min(serie)
    amplitude = (maximo - minimo) or 1.0
    if len(serie) == 1:
        pontos = f"{largura / 2},{altura / 2}"
    else:
        pontos = " ".join(
            f"{i * largura / (len(serie) - 1):.1f},"
            f"{altura - (v - minimo) / amplitude * (altura - 20) - 10:.1f}"
            for i, v in enumerate(serie))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
            f'height="{altura}"><polyline fill="none" stroke="black" '
            f'points="{pontos}"/></svg>')


def executar_calculo(capacidade, caminho_log, entradas):
    """Operacao generica de calculo: validacao de entradas, serie por
    recorrencia declarada, derivados por formula e grafico opcional.
    Nenhuma formula de dominio vive no motor."""
    _bloquear_rede()
    calc = capacidade["calculo"]
    t = [f"capacidade={capacidade['id']} v{capacidade['versao']} "
         f"calculo entradas={entradas}"]
    for nome, regra in calc["entradas"].items():
        valor = entradas.get(nome)
        if valor is None or valor < regra.get("minimo", float("-inf")):
            motivo = f"entrada negativa ou ausente nao aceita: {nome}={valor}"
            return _fim(caminho_log, capacidade, "calculo", t,
                        {"resultado": "recusado", "motivo": motivo})
        if regra.get("inteiro") and int(valor) != valor:
            motivo = f"entrada deve ser inteira: {nome}={valor}"
            return _fim(caminho_log, capacidade, "calculo", t,
                        {"resultado": "recusado", "motivo": motivo})
    t.append("validacao ok")
    variaveis = dict(entradas)
    valor = _avaliar(calc["inicial"], variaveis)
    serie = [round(float(valor), 2)]
    for _ in range(int(entradas[calc["passos"]])):
        variaveis["anterior"] = valor
        valor = _avaliar(calc["recorrencia"], variaveis)
        serie.append(round(float(valor), 2))
    t.append(f"serie calculada com {len(serie)} pontos")
    variaveis.update({"final": serie[-1]})
    derivados = {}
    pendentes = dict(calc.get("derivados", {}))
    while pendentes:
        progresso = False
        for nome, formula in list(pendentes.items()):
            try:
                derivados[nome] = round(
                    float(_avaliar(formula, variaveis)), 2)
            except KeyError:
                continue
            variaveis[nome] = derivados[nome]
            del pendentes[nome]
            progresso = True
        if not progresso:
            raise ValueError(f"derivados sem resolucao: {list(pendentes)}")
    saida = {"resultado": "ok", "serie": serie, **derivados}
    if calc.get("grafico"):
        saida["grafico_svg"] = _grafico_svg(serie)
        t.append("grafico gerado")
    return _fim(caminho_log, capacidade, "calculo", t, saida)


def resumo(caminho_estado):
    with open(caminho_estado, encoding="utf-8") as f:
        return json.load(f)
