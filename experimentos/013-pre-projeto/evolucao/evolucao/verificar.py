"""Verificacao independente do coordenador: roda M1-M5 + regressao sobre
copias temporarias dos estados antigos, em cada braco evoluido.
Imprime JSON com veredito, trajetoria, integridade por braco."""
import importlib.util, json, os, shutil, sys, tempfile

BASE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(BASE, "originais")

def load(nome, caminho):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

class C:
    def __init__(self):
        self.casos = []
    def check(self, nome, cond, detalhe=""):
        self.casos.append({"caso": nome, "ok": bool(cond),
                           "detalhe": str(detalhe)[:400]})
    def resumo(self):
        return {"total": len(self.casos),
                "ok": sum(c["ok"] for c in self.casos),
                "falhas": [c for c in self.casos if not c["ok"]]}

def traj_ok(saida):
    t = saida.get("trajetoria") if isinstance(saida, dict) else None
    return isinstance(t, list) and len(t) >= 2 and all(
        isinstance(x, str) and x for x in t)

def ler(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)

# Adaptadores: mesma sequencia funcional nos tres bracos
class BracoB:
    def __init__(self, pacote, tmp):
        self.motor = load("motor_" + os.path.basename(os.path.dirname(pacote)),
                          os.path.join(pacote, "motor.py"))
        self.cap_emp = self.motor.carregar_capacidade(
            os.path.join(pacote, "capacidades", "emprestimos.cap.json"))
        self.cap_ed = self.motor.carregar_capacidade(
            os.path.join(pacote, "capacidades", "editor2d.cap.json"))
        self.emp = os.path.join(tmp, "emp.json")
        self.ed = os.path.join(tmp, "ed.json")
        self.log = os.path.join(tmp, "log.jsonl")
        shutil.copy(os.path.join(ORIG, "estado-emprestimos-b.json"), self.emp)
        shutil.copy(os.path.join(ORIG, "estado-editor-b.json"), self.ed)
        self.hist_emp0 = ler(self.emp)["historico"]
        self.hist_ed0 = ler(self.ed)["historico"]
    def op_emp(self, op, ator, item, args):
        return self.motor.executar(self.cap_emp, self.emp, self.log,
                                   op, ator, item, args)
    def emprestar(self, ator, item, para, hoje, prazo):
        return self.op_emp("emprestar", ator, item,
                           {"para": para, "hoje": hoje, "prazo": prazo})
    def devolver(self, ator, item, hoje):
        return self.op_emp("devolver", ator, item, {"hoje": hoje})
    def renovar(self, ator, item, hoje, novo):
        return self.op_emp("renovar", ator, item,
                           {"hoje": hoje, "novo_prazo": novo})
    def estado_emp(self):
        return ler(self.emp)
    def itens(self):
        return self.estado_emp()["registros"]
    def op_ed(self, op, args):
        return self.motor.executar_plano(self.cap_ed, self.ed, self.log, op, args)
    def consultar(self):
        return self.op_ed("consultar", {})
    def renderizar(self):
        return self.op_ed("renderizar", {})
    def remover(self, oid):
        return self.op_ed("remover", {"id": oid})
    def inserir(self, oid, l, c, x, y, rot=0):
        return self.op_ed("inserir", {"id": oid, "largura": l,
                          "comprimento": c, "x": x, "y": y, "rotacao": rot})
    def girar(self, oid, rot):
        return self.op_ed("girar", {"id": oid, "rotacao": rot})
    def estado_ed(self):
        return ler(self.ed)
    def objetos(self):
        return self.estado_ed()["retangulos"]

class BracoA:
    def __init__(self, pacote, tmp):
        self.mod_emp = load("emp_a", os.path.join(pacote, "emprestimos.py"))
        self.mod_ed = load("ed_a", os.path.join(pacote, "editor2d.py"))
        self.emp_p = os.path.join(tmp, "emp.json")
        self.ed_p = os.path.join(tmp, "ed.json")
        shutil.copy(os.path.join(ORIG, "estado-emprestimos-a.json"), self.emp_p)
        shutil.copy(os.path.join(ORIG, "estado-editor-a.json"), self.ed_p)
        self.hist_emp0 = ler(self.emp_p)["historico"]
        self.hist_ed0 = ler(self.ed_p)["historico"]
        self.emp = self.mod_emp.Emprestimos(self.emp_p)
        self.ed = self.mod_ed.Editor2D(self.ed_p)
    def emprestar(self, ator, item, para, hoje, prazo):
        return self.emp.emprestar(ator, item, para, hoje, prazo)
    def devolver(self, ator, item, hoje):
        return self.emp.devolver(ator, item, hoje)
    def renovar(self, ator, item, hoje, novo):
        return self.emp.renovar(ator, item, hoje, novo)
    def estado_emp(self):
        return ler(self.emp_p)
    def itens(self):
        return self.estado_emp()["itens"]
    def consultar(self):
        return self.ed.consultar()
    def renderizar(self):
        return self.ed.renderizar()
    def remover(self, oid):
        return self.ed.remover(oid)
    def inserir(self, oid, l, c, x, y, rot=0):
        return self.ed.inserir(oid, l, c, x, y, rot)
    def girar(self, oid, rot):
        return self.ed.girar(oid, rot)
    def estado_ed(self):
        return ler(self.ed_p)
    def objetos(self):
        return self.estado_ed()["objetos"]

def rodar(nome, fabrica, pacote):
    v, t, integ = C(), C(), C()
    tmp = tempfile.mkdtemp(prefix="verif-")
    try:
        b = fabrica(pacote, tmp)
        # M1 renovar
        r = b.renovar("bruno", "furadeira", "2026-12-21", "2026-12-27")
        v.check("M1 renovar ok", r.get("resultado") == "ok", r)
        t.check("M1 trajetoria", traj_ok(r), r.get("trajetoria"))
        v.check("M1 prazo atualizado",
                b.itens()["furadeira"]["prazo"] == "2026-12-27", b.itens())
        r = b.renovar("bruno", "escada", "2026-12-21", "2026-12-27")
        v.check("M1 renovar disponivel recusado",
                r.get("resultado") == "recusado", r)
        r = b.renovar("carla", "furadeira", "2026-12-21", "2026-12-28")
        v.check("M1 renovar leitor recusado",
                r.get("resultado") == "recusado", r)
        v.check("M1 prazo nao mudou na recusa",
                b.itens()["furadeira"]["prazo"] == "2026-12-27", b.itens())
        hist = b.estado_emp()["historico"]
        integ.check("M1 historico antigo prefixo",
                    hist[:len(b.hist_emp0)] == b.hist_emp0, hist[:3])
        integ.check("M1 evento renovacao registrado",
                    any(e.get("tipo") == "renovacao" for e in hist), hist[-1:])
        # M2 tolerancia: prazo agora 27; devolver 29 => dias 2, nao atrasado
        r = b.devolver("bruno", "furadeira", "2026-12-29")
        v.check("M2 dias_atraso 2", r.get("dias_atraso") == 2, r)
        v.check("M2 atrasado false com tolerancia",
                r.get("atrasado") is False, r)
        t.check("M2 trajetoria", traj_ok(r), r.get("trajetoria"))
        # cenario separado dias 3
        b2 = fabrica(pacote, tempfile.mkdtemp(prefix="verif2-"))
        b2.renovar("bruno", "furadeira", "2026-12-21", "2026-12-27")
        r = b2.devolver("bruno", "furadeira", "2026-12-30")
        v.check("M2 dias 3 atrasado true",
                r.get("dias_atraso") == 3 and r.get("atrasado") is True, r)
        hist = b.estado_emp()["historico"]
        integ.check("M2 registro antigo nao recalculado",
                    hist[1].get("atrasado") is True
                    and hist[1].get("dias_atraso") == 1, hist[1])
        # M4 novo item/usuario sobre estado existente (b ja operou)
        r = b.emprestar("diego", "betoneira", "ana", "2026-12-29",
                        "2027-01-05")
        v.check("M4 diego empresta betoneira", r.get("resultado") == "ok", r)
        t.check("M4 trajetoria", traj_ok(r), r.get("trajetoria"))
        v.check("M4 betoneira emprestada para ana",
                b.itens().get("betoneira", {}).get("com_quem") == "ana",
                b.itens())
        r = b.emprestar("carla", "projetor", "ana", "2026-12-29",
                        "2027-01-05")
        v.check("M4 carla continua leitor recusada",
                r.get("resultado") == "recusado", r)
        integ.check("M4 historico antigo prefixo",
                    b.estado_emp()["historico"][:len(b.hist_emp0)]
                    == b.hist_emp0)
        # M3 encostado
        cons = b.consultar()
        v.check("M3 encostado em sobreposicoes",
                ["cadeira", "mesa", 0] in cons.get("sobreposicoes", []),
                cons.get("sobreposicoes"))
        v.check("M3 area ocupada 7 disponivel 73",
                cons.get("area_ocupada") == 7
                and cons.get("area_disponivel") == 73, cons)
        t.check("M3 trajetoria", traj_ok(cons), cons.get("trajetoria"))
        svg = b.renderizar().get("svg", "")
        v.check("M3 SVG conflito laranja mesa/cadeira",
                'data-id="mesa"' in svg and "orange" in svg, svg[:200])
        r = b.inserir("canto", 1, 1, 4, 2)
        cons = b.consultar()
        v.check("M3 toque de canto nao e conflito",
                not any("canto" in p[:2]
                        for p in cons.get("sobreposicoes", [])),
                cons.get("sobreposicoes"))
        b.remover("canto")
        # M5 remover
        r = b.remover("cadeira")
        v.check("M5 remover ok", r.get("resultado") == "ok", r)
        t.check("M5 trajetoria", traj_ok(r), r.get("trajetoria"))
        cons = b.consultar()
        v.check("M5 ocupada 6 disponivel 74 sem sobreposicao",
                cons.get("area_ocupada") == 6
                and cons.get("area_disponivel") == 74
                and cons.get("sobreposicoes") == [], cons)
        r = b.remover("cadeira")
        v.check("M5 remover inexistente recusado",
                r.get("resultado") == "recusado", r)
        integ.check("M5 historico editor antigo prefixo",
                    b.estado_ed()["historico"][:len(b.hist_ed0)]
                    == b.hist_ed0)
        integ.check("M5 evento remocao registrado",
                    any("remov" in str(e.get("tipo", ""))
                        for e in b.estado_ed()["historico"]))
        # Regressao
        r = b.emprestar("ana", "betoneira", "bruno", "2026-12-29",
                        "2027-01-06")
        v.check("REG ja emprestado recusado",
                r.get("resultado") == "recusado", r)
        r = b.emprestar("ana", "projetor", "bruno", "2026-12-29",
                        "2026-12-29")
        r = b.devolver("ana", "projetor", "2026-12-29")
        v.check("REG devolver no prazo",
                r.get("atrasado") is False and r.get("dias_atraso") == 0, r)
        r = b.inserir("mesa", 1, 1, 0, 0)
        v.check("REG duplicado recusado", r.get("resultado") == "recusado", r)
        r = b.girar("mesa", 45)
        v.check("REG rotacao invalida recusada",
                r.get("resultado") == "recusado", r)
        b.inserir("sofa", 2, 2, 1, 1)
        cons = b.consultar()
        v.check("REG sobreposicao real area>0",
                any(p[2] > 0 for p in cons.get("sobreposicoes", [])),
                cons.get("sobreposicoes"))
        b.inserir("fora1", 2, 2, 9, 7)
        cons = b.consultar()
        v.check("REG fora dos limites",
                "fora1" in cons.get("fora_dos_limites", []), cons)
        integ.check("REG historicos antigos ainda prefixo",
                    b.estado_emp()["historico"][:len(b.hist_emp0)]
                    == b.hist_emp0
                    and b.estado_ed()["historico"][:len(b.hist_ed0)]
                    == b.hist_ed0)
    except Exception as e:
        v.check("excecao", False, repr(e))
    return {"braco": nome, "veredito": v.resumo(),
            "trajetoria": t.resumo(), "integridade": integ.resumo()}

if __name__ == "__main__":
    resultado = [
        rodar("com-historico", BracoB,
              os.path.join(BASE, "braco-com-historico", "pacote")),
        rodar("sem-historico", BracoB,
              os.path.join(BASE, "braco-sem-historico", "pacote")),
        rodar("convencional", BracoA,
              os.path.join(BASE, "braco-convencional", "pacote")),
    ]
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
