"""Braco A, convencional: editor visual de ambientes 2D.
Aplicacao direta: ambiente retangular, objetos retangulares com
posicao e rotacao em multiplos de 90 graus, sobreposicao, fora dos
limites, area ocupada sem dupla contagem, SVG e persistencia JSON.
"""
import json
import os

ROTACOES = (0, 90, 180, 270)


def _efetivas(obj):
    if obj["rotacao"] % 180 == 90:
        return obj["comprimento"], obj["largura"]
    return obj["largura"], obj["comprimento"]


class Editor2D:
    def __init__(self, caminho_estado):
        self.caminho = caminho_estado
        self.ambiente = None
        self.objetos = {}
        self.historico = []
        if os.path.exists(caminho_estado):
            self.recuperar()

    def _persistir(self):
        with open(self.caminho, "w", encoding="utf-8") as f:
            json.dump({"ambiente": self.ambiente, "objetos": self.objetos,
                       "historico": self.historico}, f,
                      ensure_ascii=False, indent=2)

    def _fim(self, trajetoria, saida):
        if saida["resultado"] == "recusado":
            trajetoria.append(f"recusa: {saida['motivo']}")
        return {**saida, "trajetoria": trajetoria}

    def criar_ambiente(self, largura, comprimento):
        t = [f"criar_ambiente {largura}x{comprimento}"]
        if largura <= 0 or comprimento <= 0:
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 "dimensao do ambiente deve ser positiva"})
        if self.ambiente is not None:
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 "ambiente ja existe"})
        self.ambiente = {"largura": largura, "comprimento": comprimento}
        self.historico.append({"tipo": "ambiente_criado",
                                "largura": largura,
                                "comprimento": comprimento})
        self._persistir()
        t.append("ambiente criado e persistido")
        return self._fim(t, {"resultado": "ok"})

    def inserir(self, id, largura, comprimento, x, y, rotacao=0):
        t = [f"inserir {id} {largura}x{comprimento} em ({x},{y}) "
             f"rotacao {rotacao}"]
        if self.ambiente is None:
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 "ambiente inexistente"})
        if largura <= 0 or comprimento <= 0:
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 "dimensao do objeto deve ser positiva"})
        if rotacao not in ROTACOES:
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 "rotacao deve ser multiplo de 90 graus"})
        if id in self.objetos:
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 f"id duplicado: {id}"})
        obj = {"largura": largura, "comprimento": comprimento,
               "x": x, "y": y, "rotacao": rotacao}
        ew, eh = _efetivas(obj)
        if (ew > self.ambiente["largura"]
                or eh > self.ambiente["comprimento"]):
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 "objeto maior que o ambiente"})
        self.objetos[id] = obj
        self.historico.append({"tipo": "objeto_inserido", "id": id,
                                **obj})
        self._persistir()
        t.append("objeto inserido e persistido")
        return self._fim(t, {"resultado": "ok"})

    def mover(self, id, x, y):
        t = [f"mover {id} para ({x},{y})"]
        if id not in self.objetos:
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 f"objeto inexistente: {id}"})
        self.objetos[id]["x"] = x
        self.objetos[id]["y"] = y
        self.historico.append({"tipo": "objeto_movido", "id": id,
                                "x": x, "y": y})
        self._persistir()
        t.append("objeto movido e persistido")
        return self._fim(t, {"resultado": "ok"})

    def girar(self, id, rotacao):
        t = [f"girar {id} para {rotacao} graus"]
        if id not in self.objetos:
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 f"objeto inexistente: {id}"})
        if rotacao not in ROTACOES:
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 "rotacao deve ser multiplo de 90 graus"})
        self.objetos[id]["rotacao"] = rotacao
        self.historico.append({"tipo": "objeto_girado", "id": id,
                                "rotacao": rotacao})
        self._persistir()
        ew, eh = _efetivas(self.objetos[id])
        t.append(f"objeto girado, dimensoes efetivas {ew}x{eh}, persistido")
        return self._fim(t, {"resultado": "ok"})

    def remover(self, id):
        t = [f"remover {id}"]
        if id not in self.objetos:
            return self._fim(t, {"resultado": "recusado", "motivo":
                                 f"objeto inexistente: {id}"})
        del self.objetos[id]
        self.historico.append({"tipo": "objeto_removido", "id": id})
        self._persistir()
        t.append(f"remocao/remoção registrada: {id} removido e persistido")
        return self._fim(t, {"resultado": "ok"})

    def salvar(self):
        t = ["salvar"]
        self._persistir()
        t.append("estado salvo em arquivo")
        return self._fim(t, {"resultado": "ok"})

    def recuperar(self):
        t = ["recuperar"]
        with open(self.caminho, encoding="utf-8") as f:
            estado = json.load(f)
        self.ambiente = estado["ambiente"]
        self.objetos = estado["objetos"]
        self.historico = estado["historico"]
        t.append("ambiente recuperado do arquivo, editavel")
        return self._fim(t, {"resultado": "ok"})

    def _caixas(self):
        caixas = {}
        for id, obj in self.objetos.items():
            ew, eh = _efetivas(obj)
            caixas[id] = (obj["x"], obj["y"], ew, eh)
        return caixas

    def consultar(self):
        t = ["consultar"]
        largura = self.ambiente["largura"]
        comprimento = self.ambiente["comprimento"]
        caixas = self._caixas()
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
                elif (iw == 0 and ih > 0) or (ih == 0 and iw > 0):
                    # M3: encostados (trecho de borda comum) sao
                    # conflito com area 0; toque so de canto (iw=ih=0)
                    # nao e conflito. Area ocupada nao muda.
                    sobreposicoes.append([a, b, 0])
        fora = sorted(id for id, (x, y, w, h) in caixas.items()
                      if x < 0 or y < 0 or x + w > largura
                      or y + h > comprimento)
        # area da uniao recortada ao ambiente, compressao de coordenadas
        recortes = []
        for x, y, w, h in caixas.values():
            x1, y1 = max(x, 0), max(y, 0)
            x2, y2 = min(x + w, largura), min(y + h, comprimento)
            if x2 > x1 and y2 > y1:
                recortes.append((x1, y1, x2, y2))
        xs = sorted({r[0] for r in recortes} | {r[2] for r in recortes})
        ys = sorted({r[1] for r in recortes} | {r[3] for r in recortes})
        ocupada = 0
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
                if any(r[0] <= cx <= r[2] and r[1] <= cy <= r[3]
                       for r in recortes):
                    ocupada += (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j])
        total = largura * comprimento
        itens = {id: [c[0], c[1], c[2], c[3],
                      self.objetos[id]["rotacao"]]
                 for id, c in caixas.items()}
        t.append(f"sobreposicoes={sobreposicoes} fora={fora} "
                 f"ocupada={ocupada} disponivel={total - ocupada}")
        return self._fim(t, {
            "resultado": "ok", "area_total": total,
            "area_ocupada": ocupada, "area_disponivel": total - ocupada,
            "sobreposicoes": sobreposicoes, "fora_dos_limites": fora,
            "itens": itens})

    def renderizar(self):
        t = ["renderizar"]
        largura = self.ambiente["largura"]
        comprimento = self.ambiente["comprimento"]
        consulta = self.consultar()
        sobrepostos = {i for par in consulta["sobreposicoes"]
                       for i in par[:2]}
        fora = set(consulta["fora_dos_limites"])
        altura_px = round(600 * comprimento / largura)
        partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="600" '
                  f'height="{altura_px}" viewBox="0 0 {largura} '
                  f'{comprimento}">',
                  f'<rect data-id="ambiente" x="0" y="0" '
                  f'width="{largura}" height="{comprimento}" '
                  f'fill="white" stroke="black"/>']
        for id in sorted(self.objetos):
            x, y, w, h = self._caixas()[id]
            cor = ("red" if id in fora else
                   "orange" if id in sobrepostos else "lightblue")
            partes.append(
                f'<rect data-id="{id}" x="{x}" y="{y}" width="{w}" '
                f'height="{h}" fill="{cor}" stroke="black"/>'
                f'<text x="{x}" y="{y}" font-size="0.4">{id}</text>')
        partes.append("</svg>")
        t.append("SVG gerado com objetos posicionados e girados")
        return self._fim(t, {"resultado": "ok",
                             "svg": "".join(partes)})
