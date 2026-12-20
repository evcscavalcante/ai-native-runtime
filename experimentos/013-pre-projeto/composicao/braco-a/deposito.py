"""Braco A, aplicacao convencional: planejador de ocupacao de deposito
com custo. Geometria, estados, permissoes, historico, custo por
responsavel e SVG num programa direto. Dados ficticios."""
import json
import os

ATORES = {"ana": "responsavel", "bruno": "responsavel", "carla": "admin"}
ROTACOES = (0, 90, 180, 270)


def _efetivas(obj):
    if obj["rotacao"] % 180 == 90:
        return obj["comprimento"], obj["largura"]
    return obj["largura"], obj["comprimento"]


class Deposito:
    def __init__(self, caminho_estado, convencao="sobreposicao"):
        self.caminho = caminho_estado
        self.convencao = convencao
        if os.path.exists(caminho_estado):
            with open(caminho_estado, encoding="utf-8") as f:
                self.estado = json.load(f)
        else:
            self.estado = {"ambiente": None, "preco_m2": None,
                           "objetos": {}, "historico": []}

    def _salvar(self):
        with open(self.caminho, "w", encoding="utf-8") as f:
            json.dump(self.estado, f, ensure_ascii=False, indent=2)

    def _fim(self, trajetoria, saida):
        if saida["resultado"] == "recusado":
            trajetoria.append(f"recusa: {saida['motivo']}")
        return {**saida, "trajetoria": trajetoria}

    def _permissao(self, ator, responsavel):
        papel = ATORES.get(ator)
        return papel == "admin" or (papel is not None
                                    and ator == responsavel)

    def criar(self, largura, comprimento, preco_m2):
        t = [f"criar deposito {largura}x{comprimento} preco_m2={preco_m2}"]
        if largura <= 0 or comprimento <= 0:
            return self._fim(t, {"resultado": "recusado",
                                 "motivo": "dimensao do ambiente deve "
                                           "ser positiva"})
        if preco_m2 < 0:
            return self._fim(t, {"resultado": "recusado",
                                 "motivo": "preco_m2 nao pode ser "
                                           "negativo"})
        if self.estado["ambiente"] is not None:
            return self._fim(t, {"resultado": "recusado",
                                 "motivo": "ambiente ja existe"})
        self.estado["ambiente"] = {"largura": largura,
                                   "comprimento": comprimento}
        self.estado["preco_m2"] = preco_m2
        self.estado["historico"].append(
            {"tipo": "ambiente_criado", "largura": largura,
             "comprimento": comprimento, "preco_m2": preco_m2})
        self._salvar()
        t.append("ambiente criado e persistido")
        return self._fim(t, {"resultado": "ok"})

    def inserir(self, ator, id, largura, comprimento, x, y, rotacao,
                responsavel):
        t = [f"inserir {id} ator={ator} responsavel={responsavel}"]
        if self.estado["ambiente"] is None:
            return self._fim(t, {"resultado": "recusado",
                                 "motivo": "ambiente inexistente"})
        if not self._permissao(ator, responsavel):
            return self._fim(t, {"resultado": "recusado",
                                 "motivo": f"sem permissao para inserir "
                                           f"para {responsavel}: {ator}"})
        t.append("permissao ok")
        if largura <= 0 or comprimento <= 0:
            return self._fim(t, {"resultado": "recusado",
                                 "motivo": "dimensao do objeto deve "
                                           "ser positiva"})
        if rotacao not in ROTACOES:
            return self._fim(t, {"resultado": "recusado",
                                 "motivo": "rotacao nao permitida"})
        if id in self.estado["objetos"]:
            return self._fim(t, {"resultado": "recusado",
                                 "motivo": f"id duplicado: {id}"})
        obj = {"largura": largura, "comprimento": comprimento, "x": x,
               "y": y, "rotacao": rotacao, "responsavel": responsavel,
               "estado": "ativo"}
        ew, eh = _efetivas(obj)
        amb = self.estado["ambiente"]
        if ew > amb["largura"] or eh > amb["comprimento"]:
            return self._fim(t, {"resultado": "recusado",
                                 "motivo": "objeto maior que o ambiente"})
        self.estado["objetos"][id] = obj
        self.estado["historico"].append(
            {"tipo": "objeto_inserido", "id": id, "ator": ator,
             "responsavel": responsavel})
        self._salvar()
        t.append("objeto inserido ativo e persistido")
        return self._fim(t, {"resultado": "ok"})

    def _objeto_mutavel(self, t, ator, id, acao):
        obj = self.estado["objetos"].get(id)
        if obj is None:
            return None, self._fim(t, {"resultado": "recusado",
                                       "motivo": f"objeto inexistente: "
                                                 f"{id}"})
        if not self._permissao(ator, obj["responsavel"]):
            return None, self._fim(
                t, {"resultado": "recusado",
                    "motivo": f"sem permissao para {acao} objeto de "
                              f"{obj['responsavel']}: {ator}"})
        t.append("permissao ok")
        if obj["estado"] == "liberado":
            return None, self._fim(t, {"resultado": "recusado",
                                       "motivo": f"objeto liberado nao "
                                                 f"pode {acao}: {id}"})
        return obj, None

    def mover(self, ator, id, x, y):
        t = [f"mover {id} ator={ator} para ({x},{y})"]
        obj, erro = self._objeto_mutavel(t, ator, id, "mover")
        if erro:
            return erro
        obj["x"], obj["y"] = x, y
        self.estado["historico"].append(
            {"tipo": "objeto_movido", "id": id, "ator": ator,
             "x": x, "y": y})
        self._salvar()
        t.append("objeto movido e persistido")
        return self._fim(t, {"resultado": "ok"})

    def girar(self, ator, id, rotacao):
        t = [f"girar {id} ator={ator} rotacao={rotacao}"]
        obj, erro = self._objeto_mutavel(t, ator, id, "girar")
        if erro:
            return erro
        if rotacao not in ROTACOES:
            return self._fim(t, {"resultado": "recusado",
                                 "motivo": "rotacao nao permitida"})
        obj["rotacao"] = rotacao
        ew, eh = _efetivas(obj)
        self.estado["historico"].append(
            {"tipo": "objeto_girado", "id": id, "ator": ator,
             "rotacao": rotacao})
        self._salvar()
        t.append(f"objeto girado, dimensoes efetivas {ew}x{eh}, "
                 f"persistido")
        return self._fim(t, {"resultado": "ok"})

    def liberar(self, ator, id):
        t = [f"liberar {id} ator={ator}"]
        obj, erro = self._objeto_mutavel(t, ator, id, "liberar")
        if erro:
            return erro
        obj["estado"] = "liberado"
        self.estado["historico"].append(
            {"tipo": "objeto_liberado", "id": id, "ator": ator,
             "responsavel": obj["responsavel"]})
        self._salvar()
        t.append("objeto liberado, fora da ocupacao e do custo, "
                 "persistido")
        return self._fim(t, {"resultado": "ok"})

    def salvar(self):
        self._salvar()
        return self._fim(["estado salvo em arquivo"],
                         {"resultado": "ok"})

    def recuperar(self):
        with open(self.caminho, encoding="utf-8") as f:
            self.estado = json.load(f)
        return self._fim(["deposito recuperado do arquivo, editavel, "
                          "responsavel estado e historico preservados"],
                         {"resultado": "ok"})

    def _analise(self):
        amb = self.estado["ambiente"]
        largura, comprimento = amb["largura"], amb["comprimento"]
        ativos = {id: o for id, o in self.estado["objetos"].items()
                  if o["estado"] == "ativo"}
        caixas = {}
        for id, obj in ativos.items():
            ew, eh = _efetivas(obj)
            caixas[id] = (obj["x"], obj["y"], ew, eh)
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
        conflitos = [[a, b] for a, b, _ in sobreposicoes]
        if self.convencao == "encostado_conflito":
            for i, a in enumerate(ids):
                for b in ids[i + 1:]:
                    ax, ay, aw, ah = caixas[a]
                    bx, by, bw, bh = caixas[b]
                    encosta_x = (ax + aw == bx or bx + bw == ax) and \
                        min(ay + ah, by + bh) - max(ay, by) > 0
                    encosta_y = (ay + ah == by or by + bh == ay) and \
                        min(ax + aw, bx + bw) - max(ax, bx) > 0
                    if encosta_x or encosta_y:
                        conflitos.append([a, b])
            conflitos.sort()
        fora = sorted(id for id, (x, y, w, h) in caixas.items()
                      if x < 0 or y < 0 or x + w > largura
                      or y + h > comprimento)
        recortes = {}
        for id, (x, y, w, h) in caixas.items():
            x1, y1 = max(x, 0), max(y, 0)
            x2, y2 = min(x + w, largura), min(y + h, comprimento)
            if x2 > x1 and y2 > y1:
                recortes[id] = (x1, y1, x2, y2)
        xs = sorted({r[0] for r in recortes.values()}
                    | {r[2] for r in recortes.values()})
        ys = sorted({r[1] for r in recortes.values()}
                    | {r[3] for r in recortes.values()})
        ocupada = 0
        area_resp = {}
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                cx = (xs[i] + xs[i + 1]) / 2
                cy = (ys[j] + ys[j + 1]) / 2
                donos = {ativos[id]["responsavel"]
                         for id, r in recortes.items()
                         if r[0] <= cx <= r[2] and r[1] <= cy <= r[3]}
                if not donos:
                    continue
                celula = (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j])
                ocupada += celula
                for dono in donos:
                    area_resp[dono] = (area_resp.get(dono, 0)
                                       + celula / len(donos))
        total = largura * comprimento
        preco = self.estado["preco_m2"]
        por_resp = {r: {"area": _num(a), "custo": _num(a * preco)}
                    for r, a in sorted(area_resp.items())}
        objetos = {}
        for id, obj in sorted(self.estado["objetos"].items()):
            ew, eh = _efetivas(obj)
            objetos[id] = [obj["x"], obj["y"], ew, eh, obj["rotacao"],
                           obj["responsavel"], obj["estado"]]
        return {"area_total": _num(total), "area_ocupada": _num(ocupada),
                "area_livre": _num(total - ocupada),
                "custo_total": _num(ocupada * preco),
                "sobreposicoes": sobreposicoes,
                "conflitos": conflitos,
                "fora_dos_limites": fora, "por_responsavel": por_resp,
                "objetos": objetos,
                "historico_tipos": [e["tipo"] for e in
                                    self.estado["historico"]]}

    def consultar(self):
        analise = self._analise()
        t = [f"consulta: area ocupada {analise['area_ocupada']} "
             f"area livre {analise['area_livre']} "
             f"custo total {analise['custo_total']} "
             f"por responsavel {analise['por_responsavel']} "
             f"conflitos {analise['conflitos']} "
             f"fora {analise['fora_dos_limites']}"]
        return self._fim(t, {"resultado": "ok", **analise})

    def renderizar(self):
        analise = self._analise()
        amb = self.estado["ambiente"]
        largura, comprimento = amb["largura"], amb["comprimento"]
        em_conflito = {i for par in analise["conflitos"] for i in par}
        fora = set(analise["fora_dos_limites"])
        altura_px = round(600 * comprimento / largura)
        partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="600" '
                  f'height="{altura_px}" viewBox="0 0 {largura} '
                  f'{comprimento}">',
                  f'<rect data-id="ambiente" x="0" y="0" '
                  f'width="{largura}" height="{comprimento}" '
                  f'fill="white" stroke="black"/>']
        for id, obj in sorted(self.estado["objetos"].items()):
            if obj["estado"] != "ativo":
                continue
            ew, eh = _efetivas(obj)
            cor = ("red" if id in fora else
                   "orange" if id in em_conflito else "lightblue")
            partes.append(
                f'<rect data-id="{id}" x="{obj["x"]}" y="{obj["y"]}" '
                f'width="{ew}" height="{eh}" fill="{cor}" '
                f'stroke="black"/>'
                f'<text x="{obj["x"]}" y="{obj["y"]}" '
                f'font-size="0.4">{id}</text>')
        partes.append("</svg>")
        t = ["SVG gerado com objetos ativos posicionados e girados, "
             "conflito e fora dos limites em cores distintas"]
        return self._fim(t, {"resultado": "ok", "svg": "".join(partes)})


def _num(valor):
    return int(valor) if float(valor) == int(valor) else valor
