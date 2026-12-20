"""Codigo intermediario de composicao do braco B, contabilizado como
codigo especifico da capacidade. O motor congelado nao tem camada de
composicao: executar_plano conhece retangulos sem responsavel, estado
ou permissao; executar conhece registros fixos sem geometria;
executar_calculo conhece formulas sem registros nem plano. Esta cola
conecta as naturezas: reusa o motor para criar, inserir, mover, girar,
salvar e recuperar o plano com validacao, persistencia e
instrumentacao, e mantem por fora responsavel, estado, permissao,
preco, historico de composicao, area e custo por responsavel,
conflitos e SVG filtrado de objetos ativos.
"""
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor


def _num(valor):
    return int(valor) if float(valor) == int(valor) else valor


class DepositoComposto:
    def __init__(self, caminho_capacidade, caminho_estado_plano,
                 caminho_estado_comp, caminho_log):
        self.capacidade = motor.carregar_capacidade(caminho_capacidade)
        self.estado_plano = caminho_estado_plano
        self.estado_comp = caminho_estado_comp
        self.log = caminho_log
        if os.path.exists(caminho_estado_comp):
            with open(caminho_estado_comp, encoding="utf-8") as f:
                self.comp = json.load(f)
        else:
            self.comp = {"preco_m2": None, "objetos": {},
                         "historico": []}

    def _salvar_comp(self):
        with open(self.estado_comp, "w", encoding="utf-8") as f:
            json.dump(self.comp, f, ensure_ascii=False, indent=2)

    def _instrumentar(self, operacao, resultado):
        registro = {"ts": datetime.now(timezone.utc).isoformat(),
                    "motor_versao": motor.MOTOR_VERSAO,
                    "model_calls": 0, "network_calls": 0,
                    "capacidade": self.capacidade["id"],
                    "capacidade_versao": self.capacidade["versao"],
                    "operacao": operacao, "resultado": resultado,
                    "via": "composicao"}
        with open(self.log, "a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")

    def _fim(self, operacao, trajetoria, saida):
        if saida["resultado"] == "recusado":
            trajetoria.append(f"recusa: {saida['motivo']}")
        self._instrumentar(operacao, saida["resultado"])
        return {**saida, "trajetoria": trajetoria}

    def _permissao(self, ator, responsavel):
        papel = self.capacidade["atores"].get(ator)
        return papel == "admin" or (papel is not None
                                    and ator == responsavel)

    def _plano(self, operacao, args):
        return motor.executar_plano(self.capacidade, self.estado_plano,
                                    self.log, operacao, args)

    def criar(self, largura, comprimento, preco_m2):
        t = [f"criar deposito {largura}x{comprimento} "
             f"preco_m2={preco_m2} via motor plano"]
        if preco_m2 < 0:
            return self._fim("criar", t,
                             {"resultado": "recusado",
                              "motivo": "preco_m2 nao pode ser negativo"})
        saida = self._plano("criar", {"largura": largura,
                                      "comprimento": comprimento})
        t += saida["trajetoria"]
        if saida["resultado"] != "ok":
            return self._fim("criar", t, {"resultado": "recusado",
                                          "motivo": saida["motivo"]})
        self.comp["preco_m2"] = preco_m2
        self.comp["historico"].append(
            {"tipo": "ambiente_criado", "largura": largura,
             "comprimento": comprimento, "preco_m2": preco_m2})
        self._salvar_comp()
        t.append("preco e historico de composicao persistidos")
        return self._fim("criar", t, {"resultado": "ok"})

    def inserir(self, ator, id, largura, comprimento, x, y, rotacao,
                responsavel):
        t = [f"inserir {id} ator={ator} responsavel={responsavel}"]
        if not self._permissao(ator, responsavel):
            return self._fim("inserir", t,
                             {"resultado": "recusado",
                              "motivo": f"sem permissao para inserir "
                                        f"para {responsavel}: {ator}"})
        t.append("permissao ok (cola de composicao)")
        saida = self._plano("inserir",
                            {"id": id, "largura": largura,
                             "comprimento": comprimento, "x": x, "y": y,
                             "rotacao": rotacao})
        t += saida["trajetoria"]
        if saida["resultado"] != "ok":
            return self._fim("inserir", t,
                             {"resultado": "recusado",
                              "motivo": saida["motivo"]})
        self.comp["objetos"][id] = {"responsavel": responsavel,
                                    "estado": "ativo"}
        self.comp["historico"].append(
            {"tipo": "objeto_inserido", "id": id, "ator": ator,
             "responsavel": responsavel})
        self._salvar_comp()
        t.append("responsavel e estado ativo registrados na composicao")
        return self._fim("inserir", t, {"resultado": "ok"})

    def _mutavel(self, t, operacao, ator, id, acao):
        meta = self.comp["objetos"].get(id)
        if meta is None:
            return None, self._fim(operacao, t,
                                   {"resultado": "recusado",
                                    "motivo": f"objeto inexistente: {id}"})
        if not self._permissao(ator, meta["responsavel"]):
            return None, self._fim(
                operacao, t,
                {"resultado": "recusado",
                 "motivo": f"sem permissao para {acao} objeto de "
                           f"{meta['responsavel']}: {ator}"})
        t.append("permissao ok (cola de composicao)")
        if meta["estado"] == "liberado":
            return None, self._fim(operacao, t,
                                   {"resultado": "recusado",
                                    "motivo": f"objeto liberado nao "
                                              f"pode {acao}: {id}"})
        return meta, None

    def mover(self, ator, id, x, y):
        t = [f"mover {id} ator={ator} para ({x},{y})"]
        meta, erro = self._mutavel(t, "mover", ator, id, "mover")
        if erro:
            return erro
        saida = self._plano("mover", {"id": id, "x": x, "y": y})
        t += saida["trajetoria"]
        if saida["resultado"] != "ok":
            return self._fim("mover", t, {"resultado": "recusado",
                                          "motivo": saida["motivo"]})
        self.comp["historico"].append(
            {"tipo": "objeto_movido", "id": id, "ator": ator,
             "x": x, "y": y})
        self._salvar_comp()
        return self._fim("mover", t, {"resultado": "ok"})

    def girar(self, ator, id, rotacao):
        t = [f"girar {id} ator={ator} rotacao={rotacao}"]
        meta, erro = self._mutavel(t, "girar", ator, id, "girar")
        if erro:
            return erro
        saida = self._plano("girar", {"id": id, "rotacao": rotacao})
        t += saida["trajetoria"]
        if saida["resultado"] != "ok":
            return self._fim("girar", t, {"resultado": "recusado",
                                          "motivo": saida["motivo"]})
        self.comp["historico"].append(
            {"tipo": "objeto_girado", "id": id, "ator": ator,
             "rotacao": rotacao})
        self._salvar_comp()
        return self._fim("girar", t, {"resultado": "ok"})

    def liberar(self, ator, id):
        t = [f"liberar {id} ator={ator}"]
        meta, erro = self._mutavel(t, "liberar", ator, id, "liberar")
        if erro:
            return erro
        meta["estado"] = "liberado"
        self.comp["historico"].append(
            {"tipo": "objeto_liberado", "id": id, "ator": ator,
             "responsavel": meta["responsavel"]})
        self._salvar_comp()
        t.append("objeto liberado na composicao; retangulo permanece "
                 "no plano do motor, que nao tem operacao de remover, "
                 "e sai da ocupacao e do custo na consulta da cola")
        return self._fim("liberar", t, {"resultado": "ok"})

    def salvar(self):
        saida = self._plano("salvar", {})
        self._salvar_comp()
        t = saida["trajetoria"] + ["composicao salva em arquivo"]
        return self._fim("salvar", t, {"resultado": saida["resultado"]})

    def recuperar(self):
        saida = self._plano("recuperar", {})
        with open(self.estado_comp, encoding="utf-8") as f:
            self.comp = json.load(f)
        t = saida["trajetoria"] + ["composicao recuperada do arquivo, "
                                   "responsavel estado e historico "
                                   "preservados, editavel"]
        return self._fim("recuperar", t,
                         {"resultado": saida["resultado"]})

    def _analise(self):
        with open(self.estado_plano, encoding="utf-8") as f:
            estado = json.load(f)
        plano, retangulos = estado["plano"], estado["retangulos"]
        largura, comprimento = plano["largura"], plano["comprimento"]
        caixas = {}
        for id, ret in retangulos.items():
            if ret["rotacao"] % 180 == 90:
                ew, eh = ret["comprimento"], ret["largura"]
            else:
                ew, eh = ret["largura"], ret["comprimento"]
            caixas[id] = (ret["x"], ret["y"], ew, eh)
        ativos = {id: c for id, c in caixas.items()
                  if self.comp["objetos"][id]["estado"] == "ativo"}
        sobreposicoes = []
        ids = sorted(ativos)
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                ax, ay, aw, ah = ativos[a]
                bx, by, bw, bh = ativos[b]
                iw = min(ax + aw, bx + bw) - max(ax, bx)
                ih = min(ay + ah, by + bh) - max(ay, by)
                if iw > 0 and ih > 0:
                    sobreposicoes.append([a, b, iw * ih])
        conflitos = [[a, b] for a, b, _ in sobreposicoes]
        if self.capacidade.get("convencao") == "encostado_conflito":
            for i, a in enumerate(ids):
                for b in ids[i + 1:]:
                    ax, ay, aw, ah = ativos[a]
                    bx, by, bw, bh = ativos[b]
                    encosta_x = (ax + aw == bx or bx + bw == ax) and \
                        min(ay + ah, by + bh) - max(ay, by) > 0
                    encosta_y = (ay + ah == by or by + bh == ay) and \
                        min(ax + aw, bx + bw) - max(ax, bx) > 0
                    if encosta_x or encosta_y:
                        conflitos.append([a, b])
            conflitos.sort()
        fora = sorted(id for id, (x, y, w, h) in ativos.items()
                      if x < 0 or y < 0 or x + w > largura
                      or y + h > comprimento)
        recortes = {}
        for id, (x, y, w, h) in ativos.items():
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
                donos = {self.comp["objetos"][id]["responsavel"]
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
        preco = self.comp["preco_m2"]
        por_resp = {r: {"area": _num(a), "custo": _num(a * preco)}
                    for r, a in sorted(area_resp.items())}
        objetos = {}
        for id in sorted(caixas):
            x, y, ew, eh = caixas[id]
            meta = self.comp["objetos"][id]
            objetos[id] = [x, y, ew, eh, retangulos[id]["rotacao"],
                           meta["responsavel"], meta["estado"]]
        return {"area_total": _num(total), "area_ocupada": _num(ocupada),
                "area_livre": _num(total - ocupada),
                "custo_total": _num(ocupada * preco),
                "sobreposicoes": sobreposicoes,
                "conflitos": conflitos,
                "fora_dos_limites": fora, "por_responsavel": por_resp,
                "objetos": objetos,
                "historico_tipos": [e["tipo"] for e in
                                    self.comp["historico"]]}

    def consultar(self):
        analise = self._analise()
        t = [f"consulta da composicao: area ocupada "
             f"{analise['area_ocupada']} area livre "
             f"{analise['area_livre']} custo total "
             f"{analise['custo_total']} por responsavel "
             f"{analise['por_responsavel']} conflitos "
             f"{analise['conflitos']} fora "
             f"{analise['fora_dos_limites']}"]
        return self._fim("consultar", t, {"resultado": "ok", **analise})

    def renderizar(self):
        analise = self._analise()
        with open(self.estado_plano, encoding="utf-8") as f:
            plano = json.load(f)["plano"]
        largura, comprimento = plano["largura"], plano["comprimento"]
        em_conflito = {i for par in analise["conflitos"] for i in par}
        fora = set(analise["fora_dos_limites"])
        altura_px = round(600 * comprimento / largura)
        partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="600" '
                  f'height="{altura_px}" viewBox="0 0 {largura} '
                  f'{comprimento}">',
                  f'<rect data-id="ambiente" x="0" y="0" '
                  f'width="{largura}" height="{comprimento}" '
                  f'fill="white" stroke="black"/>']
        for id, dados in sorted(analise["objetos"].items()):
            x, y, ew, eh, rotacao, responsavel, estado = dados
            if estado != "ativo":
                continue
            cor = ("red" if id in fora else
                   "orange" if id in em_conflito else "lightblue")
            partes.append(
                f'<rect data-id="{id}" x="{x}" y="{y}" width="{ew}" '
                f'height="{eh}" fill="{cor}" stroke="black"/>'
                f'<text x="{x}" y="{y}" font-size="0.4">{id}</text>')
        partes.append("</svg>")
        t = ["SVG gerado pela cola com objetos ativos posicionados e "
             "girados, conflito e fora dos limites em cores distintas; "
             "SVG do motor incluiria liberados"]
        return self._fim("renderizar", t,
                         {"resultado": "ok", "svg": "".join(partes)})
