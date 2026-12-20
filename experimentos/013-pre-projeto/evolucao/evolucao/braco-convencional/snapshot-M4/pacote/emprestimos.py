"""Braco A - aplicacao convencional de controle de emprestimos.
Dados ficticios. Persistencia em JSON, historico append-only.
"""
import json
import os
from datetime import date

USUARIOS = {"ana": "operador", "bruno": "operador", "carla": "leitor",
            "diego": "admin"}
ITENS = ["furadeira", "escada", "projetor", "betoneira"]


class Emprestimos:
    def __init__(self, caminho):
        self.caminho = caminho
        if os.path.exists(caminho):
            with open(caminho, encoding="utf-8") as f:
                self.estado = json.load(f)
            # M4 migracao idempotente do estado existente: adiciona
            # betoneira disponivel se ausente, sem tocar registros nem
            # historico; se ja existir (ex. emprestada), nao sobrescreve.
            # diego (admin) vale via USUARIOS, tambem p/ estado antigo.
            if "betoneira" not in self.estado["itens"]:
                self.estado["itens"]["betoneira"] = {
                    "estado": "disponivel", "com_quem": None,
                    "prazo": None}
                self._salvar()
        else:
            self.estado = {
                "itens": {i: {"estado": "disponivel", "com_quem": None,
                              "prazo": None} for i in ITENS},
                "historico": [],
            }
            self._salvar()

    def _salvar(self):
        with open(self.caminho, "w", encoding="utf-8") as f:
            json.dump(self.estado, f, ensure_ascii=False, indent=2)

    def _recusar(self, trajetoria, motivo):
        trajetoria.append(f"recusa: {motivo}")
        return {"resultado": "recusado", "motivo": motivo,
                "trajetoria": trajetoria}

    def emprestar(self, ator, item, para, hoje, prazo):
        t = [f"validar ator={ator} item={item} para={para}"]
        if USUARIOS.get(ator) not in ("operador", "admin"):
            return self._recusar(t, f"sem permissao para emprestar: {ator}")
        t.append("permissao ok")
        if item not in self.estado["itens"]:
            return self._recusar(t, f"item inexistente: {item}")
        if para not in USUARIOS:
            return self._recusar(t, f"usuario inexistente: {para}")
        info = self.estado["itens"][item]
        if info["estado"] == "emprestado":
            return self._recusar(
                t, f"item ja emprestado para {info['com_quem']}")
        t.append("guarda de estado ok: disponivel")
        info.update({"estado": "emprestado", "com_quem": para,
                     "prazo": prazo})
        self.estado["historico"].append(
            {"tipo": "emprestimo", "item": item, "ator": ator,
             "para": para, "data": hoje, "prazo": prazo})
        t.append("estado alterado e historico registrado")
        self._salvar()
        t.append("persistido")
        return {"resultado": "ok", "trajetoria": t}

    def devolver(self, ator, item, hoje):
        t = [f"validar ator={ator} item={item}"]
        if USUARIOS.get(ator) not in ("operador", "admin"):
            return self._recusar(t, f"sem permissao para devolver: {ator}")
        t.append("permissao ok")
        info = self.estado["itens"].get(item)
        if info is None:
            return self._recusar(t, f"item inexistente: {item}")
        if info["estado"] != "emprestado":
            return self._recusar(t, "item nao esta emprestado")
        t.append("guarda de estado ok: emprestado")
        dias = (date.fromisoformat(hoje)
                - date.fromisoformat(info["prazo"])).days
        # M2: tolerancia de 2 dias; registros antigos nao recalculados
        atrasado = dias > 2
        self.estado["historico"].append(
            {"tipo": "devolucao", "item": item, "ator": ator,
             "de": info["com_quem"], "data": hoje,
             "atrasado": atrasado, "dias_atraso": max(dias, 0)})
        info.update({"estado": "disponivel", "com_quem": None,
                     "prazo": None})
        t.append(f"devolucao registrada atrasado={atrasado} dias={max(dias, 0)}")
        self._salvar()
        t.append("persistido")
        return {"resultado": "ok", "atrasado": atrasado,
                "dias_atraso": max(dias, 0), "trajetoria": t}

    def renovar(self, ator, item, hoje, novo_prazo):
        t = [f"renovacao/renovação: validar ator={ator} item={item} "
             f"novo_prazo={novo_prazo}"]
        if USUARIOS.get(ator) not in ("operador", "admin"):
            return self._recusar(t, f"sem permissao para renovar: {ator}")
        t.append("permissao ok")
        info = self.estado["itens"].get(item)
        if info is None:
            return self._recusar(t, f"item inexistente: {item}")
        if info["estado"] != "emprestado":
            return self._recusar(
                t, "renovacao recusada: item nao esta emprestado")
        t.append("guarda de estado ok: emprestado")
        prazo_anterior = info["prazo"]
        info["prazo"] = novo_prazo
        self.estado["historico"].append(
            {"tipo": "renovacao", "item": item, "ator": ator,
             "data": hoje, "prazo_anterior": prazo_anterior,
             "novo_prazo": novo_prazo})
        t.append(f"renovacao registrada: prazo {prazo_anterior} -> "
                 f"{novo_prazo}")
        self._salvar()
        t.append("persistido")
        return {"resultado": "ok", "prazo_anterior": prazo_anterior,
                "novo_prazo": novo_prazo, "trajetoria": t}

    def resumo(self):
        return {"itens": self.estado["itens"],
                "historico": self.estado["historico"]}
