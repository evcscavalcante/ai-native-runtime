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

MOTOR_VERSAO = "1.5.0"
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


def _incorporar_registros_iniciais(capacidade, estado):
    """Migracao generica: registros declarados na capacidade que ainda
    nao existem no estado sao incorporados com seus valores iniciais,
    sem tocar registros existentes nem o historico. Devolve os ids
    adicionados. Idempotente."""
    adicionados = []
    for id, registro in capacidade.get("registros_iniciais", {}).items():
        if id not in estado["registros"]:
            estado["registros"][id] = json.loads(json.dumps(registro))
            adicionados.append(id)
    return adicionados


def migrar_estado(capacidade, caminho_estado):
    """Aplica a migracao de registros iniciais a um arquivo de estado
    existente e persiste somente se algo foi adicionado. Historico
    antigo nunca e reescrito. Devolve os ids adicionados."""
    with open(caminho_estado, encoding="utf-8") as f:
        estado = json.load(f)
    adicionados = _incorporar_registros_iniciais(capacidade, estado)
    if adicionados:
        with open(caminho_estado, "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=2)
    return adicionados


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
    adicionados = _incorporar_registros_iniciais(capacidade, estado)
    if adicionados:
        # so persiste se a operacao concluir; recusa nao altera o arquivo
        t.append(f"migracao: registros iniciais incorporados ao estado "
                 f"existente: {adicionados}")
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
    t.append(f"efeitos aplicados e evento registrado no historico: "
             f"tipo={evento.get('tipo')}")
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


def _dimensoes_efetivas(retangulo):
    if retangulo["rotacao"] % 180 == 90:
        return retangulo["comprimento"], retangulo["largura"]
    return retangulo["largura"], retangulo["comprimento"]


def _caixas(retangulos):
    caixas = {}
    for id, ret in retangulos.items():
        ew, eh = _dimensoes_efetivas(ret)
        caixas[id] = (ret["x"], ret["y"], ew, eh)
    return caixas


def _analise_plano(plano, retangulos, encostado_conflito=False):
    """Geometria generica de retangulos num plano: sobreposicoes com
    area de intersecao, fora dos limites e area da uniao recortada ao
    plano, sem dupla contagem. Se a capacidade declara
    encostado_conflito, retangulos que compartilham um trecho de borda
    entram em sobreposicoes com area 0 (toque so de canto nao entra);
    a area ocupada nao muda. Nenhum nome de dominio."""
    largura, comprimento = plano["largura"], plano["comprimento"]
    caixas = _caixas(retangulos)
    sobreposicoes = []
    ids = sorted(caixas)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ax, ay, aw, ah = caixas[a]
            bx, by, bw, bh = caixas[b]
            iw = min(ax + aw, bx + bw) - max(ax, bx)
            ih = min(ay + ah, by + bh) - max(ay, by)
            if iw > 0 and ih > 0:
                sobreposicoes.append([a, b, iw * ih])
            elif encostado_conflito and iw >= 0 and ih >= 0 \
                    and iw + ih > 0:
                # borda compartilhada (um eixo 0, outro positivo);
                # iw == ih == 0 e toque de canto, nao conflito
                sobreposicoes.append([a, b, 0])
    fora = sorted(id for id, (x, y, w, h) in caixas.items()
                  if x < 0 or y < 0 or x + w > largura
                  or y + h > comprimento)
    recortes = []
    for x, y, w, h in caixas.values():
        x1, y1 = max(x, 0), max(y, 0)
        x2, y2 = min(x + w, largura), min(y + h, comprimento)
        if x2 > x1 and y2 > y1:
            recortes.append((x1, y1, x2, y2))
    xs = sorted({r[0] for r in recortes} | {r[2] for r in recortes})
    ys = sorted({r[1] for r in recortes} | {r[3] for r in recortes})
    coberta = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(r[0] <= cx <= r[2] and r[1] <= cy <= r[3]
                   for r in recortes):
                coberta += (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j])
    total = largura * comprimento
    return {"area_total": total, "area_ocupada": coberta,
            "area_disponivel": total - coberta,
            "sobreposicoes": sobreposicoes, "fora_dos_limites": fora,
            "itens": {id: [c[0], c[1], c[2], c[3],
                           retangulos[id]["rotacao"]]
                      for id, c in caixas.items()}}


def _svg_plano(plano, retangulos, analise):
    largura, comprimento = plano["largura"], plano["comprimento"]
    sobrepostos = {i for par in analise["sobreposicoes"] for i in par[:2]}
    fora = set(analise["fora_dos_limites"])
    altura_px = round(600 * comprimento / largura)
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="600" '
              f'height="{altura_px}" viewBox="0 0 {largura} '
              f'{comprimento}">',
              f'<rect data-id="plano" x="0" y="0" width="{largura}" '
              f'height="{comprimento}" fill="white" stroke="black"/>']
    for id in sorted(retangulos):
        x, y, w, h = _caixas(retangulos)[id]
        cor = ("red" if id in fora else
               "orange" if id in sobrepostos else "lightblue")
        partes.append(
            f'<rect data-id="{id}" x="{x}" y="{y}" width="{w}" '
            f'height="{h}" fill="{cor}" stroke="black"/>'
            f'<text x="{x}" y="{y}" font-size="0.4">{id}</text>')
    partes.append("</svg>")
    return "".join(partes)


def executar_plano(capacidade, caminho_estado, caminho_log, operacao,
                   args):
    """Operacao generica de plano: criar plano, inserir, mover, girar e
    remover retangulos, consultar geometria, renderizar SVG, salvar e
    recuperar. Validacao, persistencia e historico genericos; a
    capacidade declara unidade e rotacoes permitidas."""
    _bloquear_rede()
    config = capacidade["plano"]
    t = [f"capacidade={capacidade['id']} v{capacidade['versao']} "
         f"plano operacao={operacao} args={args}"]
    if os.path.exists(caminho_estado):
        with open(caminho_estado, encoding="utf-8") as f:
            estado = json.load(f)
    else:
        estado = {"plano": None, "retangulos": {}, "historico": []}
    plano, retangulos = estado["plano"], estado["retangulos"]

    def recusar(motivo):
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "recusado", "motivo": motivo})

    def concluir(saida, evento=None):
        if evento is not None:
            estado["historico"].append(evento)
        with open(caminho_estado, "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=2)
        t.append("persistido")
        return _fim(caminho_log, capacidade, operacao, t, saida)

    if operacao == "criar":
        if args["largura"] <= 0 or args["comprimento"] <= 0:
            return recusar("dimensao do plano deve ser positiva")
        if plano is not None:
            return recusar("plano ja existe")
        estado["plano"] = {"largura": args["largura"],
                           "comprimento": args["comprimento"]}
        t.append("plano criado")
        return concluir({"resultado": "ok"},
                        {"tipo": "plano_criado", **estado["plano"]})
    if plano is None:
        return recusar("plano inexistente")
    if operacao == "inserir":
        if args["largura"] <= 0 or args["comprimento"] <= 0:
            return recusar("dimensao do retangulo deve ser positiva")
        if args.get("rotacao", 0) not in config["rotacoes_permitidas"]:
            return recusar("rotacao nao permitida pela capacidade")
        if args["id"] in retangulos:
            return recusar(f"id duplicado: {args['id']}")
        ret = {"largura": args["largura"],
               "comprimento": args["comprimento"], "x": args["x"],
               "y": args["y"], "rotacao": args.get("rotacao", 0)}
        ew, eh = _dimensoes_efetivas(ret)
        if ew > plano["largura"] or eh > plano["comprimento"]:
            return recusar("retangulo maior que o plano")
        retangulos[args["id"]] = ret
        t.append("retangulo inserido")
        return concluir({"resultado": "ok"},
                        {"tipo": "retangulo_inserido",
                         "id": args["id"], **ret})
    if operacao in ("mover", "girar"):
        if args["id"] not in retangulos:
            return recusar(f"retangulo inexistente: {args['id']}")
        if operacao == "mover":
            retangulos[args["id"]]["x"] = args["x"]
            retangulos[args["id"]]["y"] = args["y"]
            t.append("retangulo movido")
            return concluir({"resultado": "ok"},
                            {"tipo": "retangulo_movido",
                             "id": args["id"], "x": args["x"],
                             "y": args["y"]})
        if args["rotacao"] not in config["rotacoes_permitidas"]:
            return recusar("rotacao nao permitida pela capacidade")
        retangulos[args["id"]]["rotacao"] = args["rotacao"]
        ew, eh = _dimensoes_efetivas(retangulos[args["id"]])
        t.append(f"retangulo girado, dimensoes efetivas {ew}x{eh}")
        return concluir({"resultado": "ok"},
                        {"tipo": "retangulo_girado", "id": args["id"],
                         "rotacao": args["rotacao"]})
    if operacao == "remover":
        if args["id"] not in retangulos:
            return recusar(f"retangulo inexistente: {args['id']}")
        del retangulos[args["id"]]
        t.append("retangulo removido")
        return concluir({"resultado": "ok"},
                        {"tipo": "retangulo_removido", "id": args["id"]})
    if operacao == "salvar":
        t.append("estado salvo em arquivo")
        return concluir({"resultado": "ok"})
    if operacao == "recuperar":
        t.append("plano recuperado do arquivo, editavel")
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "ok"})
    if operacao == "consultar":
        analise = _analise_plano(
            plano, retangulos,
            encostado_conflito=config.get("encostado_conflito", False))
        t.append(f"sobreposicoes={analise['sobreposicoes']} "
                 f"fora={analise['fora_dos_limites']} "
                 f"ocupada={analise['area_ocupada']} "
                 f"disponivel={analise['area_disponivel']}")
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "ok", **analise})
    if operacao == "renderizar" and config.get("renderizar"):
        analise = _analise_plano(
            plano, retangulos,
            encostado_conflito=config.get("encostado_conflito", False))
        t.append("SVG gerado com retangulos posicionados e girados")
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "ok",
                     "svg": _svg_plano(plano, retangulos, analise)})
    return recusar(f"operacao inexistente: {operacao}")
