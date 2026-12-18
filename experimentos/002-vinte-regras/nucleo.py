"""Núcleo determinístico genérico — experimento 002 (20 regras).

Base: nucleo.py do experimento 001 (154 linhas), sem lógica de domínio.
Primitivas de regra originais:
- require_related_record_not_expired, require_related_date_not_future,
  immutable_in_state.
Primitivas genéricas adicionadas no experimento 002 (sem nome de domínio):
- require_expression: predicado booleano sobre campos do registro, do
  registro relacionado (rel_<campo>_<atributo> e rel_<campo>_state),
  actor_id, today e funções days_between/non_empty/abs/min/max/round.
  Avaliador AST com lista branca; variável ausente = recusa (fail-closed).
- derived_field: campo calculado por expressão aritmética na criação/edição.
- unique_field: unicidade de campo, opcionalmente dentro de escopo.
- require_related_aggregate: count/avg/min/max/sum de registros que
  apontam para este, com limites mínimo/máximo.
- override (meta-regra): regra bloqueante pode declarar papéis que a
  liberam com justificativa obrigatória; a liberação entra no evento.
Persistência: arquivo JSON com registros + eventos encadeados por hash.
"""
import ast, hashlib, json, os, re, uuid
from datetime import date

class Refused(Exception):
    pass

def _hash(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def _coerce(value):
    if isinstance(value, str) and _DATE_RE.match(value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            return value
    return value

class Kernel:
    def __init__(self, model_path, store_path, today=None):
        self.model = json.load(open(model_path, encoding="utf-8"))
        self.store_path = store_path
        self.today = today or date.today().isoformat()
        self._overrides = []
        if os.path.exists(store_path):
            self.store = json.load(open(store_path, encoding="utf-8"))
        else:
            self.store = {"records": {}, "events": []}
            self._save()

    # ---------- infra ----------
    def _save(self):
        tmp = self.store_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.store, f, ensure_ascii=False, indent=1)
        os.replace(tmp, self.store_path)

    def _event(self, kind, entity, rid, actor, detail):
        prev = self.store["events"][-1]["hash"] if self.store["events"] else "GENESIS"
        ev = {"seq": len(self.store["events"]) + 1, "kind": kind, "entity": entity,
              "id": rid, "actor": actor, "date": self.today, "detail": detail, "prev": prev}
        ev["hash"] = _hash(ev)
        self.store["events"].append(ev)

    def verify_chain(self):
        prev = "GENESIS"
        for ev in self.store["events"]:
            if ev["prev"] != prev:
                return False
            body = {k: v for k, v in ev.items() if k != "hash"}
            if _hash(body) != ev["hash"]:
                return False
            prev = ev["hash"]
        return True

    # ---------- expressões (primitiva genérica) ----------
    def _env(self, entity, fields, actor_id=None):
        env = {k: _coerce(v) for k, v in fields.items()}
        for fk in self._spec(entity).get("relations", {}):
            rel = self.store["records"].get(fields.get(fk, ""))
            if rel:
                env[f"rel_{fk}_state"] = rel["state"]
                for rk, rv in rel["fields"].items():
                    env[f"rel_{fk}_{rk}"] = _coerce(rv)
        env["actor_id"] = actor_id
        env["today"] = date.fromisoformat(self.today)
        env["days_between"] = lambda a, b: (b - a).days
        env["non_empty"] = lambda x: x not in (None, "", False)
        env["abs"], env["min"], env["max"], env["round"] = abs, min, max, round
        return env

    def _eval(self, expr, env):
        try:
            tree = ast.parse(expr, mode="eval")
        except SyntaxError as e:
            raise Refused(f"Expressão inválida no modelo: {expr!r} ({e})")
        return self._eval_node(tree.body, env, expr)

    def _eval_node(self, node, env, expr):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            if node.id not in env:
                raise Refused(f"Variável ausente na expressão {expr!r}: {node.id}")
            return env[node.id]
        if isinstance(node, ast.BoolOp):
            values = [self._eval_node(v, env, expr) for v in node.values]
            return all(values) if isinstance(node.op, ast.And) else any(values)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.Not, ast.USub)):
            v = self._eval_node(node.operand, env, expr)
            return (not v) if isinstance(node.op, ast.Not) else -v
        if isinstance(node, ast.BinOp) and isinstance(
                node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow)):
            a = self._eval_node(node.left, env, expr)
            b = self._eval_node(node.right, env, expr)
            try:
                if isinstance(node.op, ast.Add): return a + b
                if isinstance(node.op, ast.Sub): return a - b
                if isinstance(node.op, ast.Mult): return a * b
                if isinstance(node.op, ast.Div): return a / b
                if isinstance(node.op, ast.Mod): return a % b
                return a ** b
            except (TypeError, ZeroDivisionError) as e:
                raise Refused(f"Erro aritmético na expressão {expr!r}: {e}")
        if isinstance(node, ast.Compare):
            left = self._eval_node(node.left, env, expr)
            for op, comp in zip(node.ops, node.comparators):
                right = self._eval_node(comp, env, expr)
                try:
                    if isinstance(op, ast.Eq): ok = left == right
                    elif isinstance(op, ast.NotEq): ok = left != right
                    elif isinstance(op, ast.Lt): ok = left < right
                    elif isinstance(op, ast.LtE): ok = left <= right
                    elif isinstance(op, ast.Gt): ok = left > right
                    elif isinstance(op, ast.GtE): ok = left >= right
                    elif isinstance(op, ast.In): ok = left in right
                    elif isinstance(op, ast.NotIn): ok = left not in right
                    else: raise Refused(f"Operador não permitido na expressão: {expr!r}")
                except TypeError as e:
                    raise Refused(f"Comparação inválida na expressão {expr!r}: {e}")
                if not ok:
                    return False
                left = right
            return True
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id in ("days_between", "non_empty", "abs", "min", "max", "round") \
                and not node.keywords:
            return env[node.func.id](*[self._eval_node(a, env, expr) for a in node.args])
        if isinstance(node, ast.IfExp):
            branch = node.body if self._eval_node(node.test, env, expr) else node.orelse
            return self._eval_node(branch, env, expr)
        raise Refused(f"Construção não permitida na expressão: {expr!r}")

    # ---------- validações genéricas ----------
    def _spec(self, entity):
        if entity not in self.model["entities"]:
            raise Refused(f"Entidade desconhecida no modelo: {entity}")
        return self.model["entities"][entity]

    def _check_permission(self, action, role):
        allowed = self.model.get("permissions", {}).get(action)
        if allowed is not None and role not in allowed:
            raise Refused(f"Papel '{role}' sem permissão para '{action}'. Permitidos: {allowed}")

    def _check_immutable(self, entity, record):
        for rule in self.model.get("rules", []):
            if rule["type"] == "immutable_in_state" and rule["entity"] == entity \
               and record["state"] == rule["state"]:
                raise Refused(rule["message"] + f" (regra {rule['id']})")

    def _apply_rule(self, rule, entity, record, actor_id):
        t = rule["type"]
        fields = record["fields"]
        if t == "require_related_record_not_expired":
            target_id = fields.get(rule["via_field"])
            ok = any(r["entity"] == rule["related_entity"]
                     and r["fields"].get(rule["related_fk"]) == target_id
                     and r["fields"].get(rule["date_field"], "") >= self.today
                     for r in self.store["records"].values())
            if not ok:
                raise Refused(rule["message"] + f" (regra {rule['id']})")
        elif t == "require_related_date_not_future":
            rel = self.store["records"].get(fields.get(rule["via_field"], ""))
            if rel and rel["fields"].get(rule["date_field"], "") > self.today:
                raise Refused(rule["message"] + f" (regra {rule['id']})")
        elif t == "require_expression":
            env = self._env(entity, fields, actor_id)
            if self._eval(rule["expression"], env) is not True:
                raise Refused(rule["message"] + f" (regra {rule['id']})")
        elif t == "unique_field":
            value = fields.get(rule["field"])
            if value is None:
                return
            scope = rule.get("scope", [])
            for other in self.store["records"].values():
                if other["entity"] != entity or other["id"] == record.get("id"):
                    continue
                if other["fields"].get(rule["field"]) == value and all(
                        other["fields"].get(s) == fields.get(s) for s in scope):
                    raise Refused(rule["message"] + f" (regra {rule['id']})")
        elif t == "require_related_aggregate":
            rels = [r for r in self.store["records"].values()
                    if r["entity"] == rule["related_entity"]
                    and r["fields"].get(rule["related_fk"]) == record.get("id")]
            metric = rule["metric"]
            if metric == "count":
                value = len(rels)
            else:
                nums = [r["fields"][rule["field"]] for r in rels
                        if isinstance(r["fields"].get(rule["field"]), (int, float))]
                if not nums:
                    raise Refused(rule["message"] + f" (regra {rule['id']})")
                value = {"avg": sum(nums) / len(nums), "sum": sum(nums),
                         "min": min(nums), "max": max(nums)}[metric]
            if ("min_value" in rule and value < rule["min_value"]) or \
               ("max_value" in rule and value > rule["max_value"]):
                raise Refused(rule["message"] + f" (regra {rule['id']})")
        elif t == "derived_field":
            return  # aplicada em _apply_derived, não é bloqueio
        else:
            raise Refused(f"Tipo de regra desconhecido pelo núcleo: {t}")

    def _check_rules(self, moment, entity, record, to_state=None,
                     actor_id=None, role=None, justification=None):
        self._overrides = []
        for rule in self.model.get("rules", []):
            if rule.get("on") != moment or rule.get("entity") != entity:
                continue
            if moment == "transition" and rule.get("to_state") not in (None, to_state):
                continue
            try:
                self._apply_rule(rule, entity, record, actor_id)
            except Refused:
                ov = rule.get("override")
                if ov and role in ov.get("roles", []) and justification:
                    self._overrides.append({"rule": rule["id"], "by_role": role,
                                            "justification": justification})
                    continue
                raise

    def _apply_derived(self, entity, fields):
        for rule in self.model.get("rules", []):
            if rule["type"] == "derived_field" and rule.get("entity") == entity:
                env = self._env(entity, fields)
                fields[rule["field"]] = self._eval(rule["expression"], env)

    def _validate_fields(self, entity, fields):
        spec = self._spec(entity)
        unknown = set(fields) - set(spec["fields"])
        if unknown:
            raise Refused(f"Campos fora do modelo em {entity}: {sorted(unknown)}")
        for fk, target in spec.get("relations", {}).items():
            if fk in fields:
                rel = self.store["records"].get(fields[fk])
                if not rel or rel["entity"] != target:
                    raise Refused(f"Relação inválida: {entity}.{fk} -> {target} inexistente")

    # ---------- operações genéricas ----------
    def create(self, entity, fields, role):
        self._check_permission("create", role)
        self._validate_fields(entity, fields)
        fields = dict(fields)
        self._apply_derived(entity, fields)
        rec = {"id": uuid.uuid4().hex[:12], "entity": entity,
               "state": self._spec(entity)["initial_state"], "fields": fields}
        self._check_rules("create", entity, rec, role=role)
        self.store["records"][rec["id"]] = rec
        self._event("create", entity, rec["id"], role, {"state": rec["state"]})
        self._save()
        return rec

    def update(self, rid, fields, role):
        self._check_permission("update", role)
        rec = self.store["records"].get(rid)
        if not rec:
            raise Refused(f"Registro inexistente: {rid}")
        self._check_immutable(rec["entity"], rec)
        merged = {**rec["fields"], **fields}
        self._validate_fields(rec["entity"], merged)
        self._apply_derived(rec["entity"], merged)
        probe = {**rec, "fields": merged}
        self._check_rules("update", rec["entity"], probe, role=role)
        rec["fields"] = merged
        self._event("update", rec["entity"], rid, role, {"fields": sorted(fields)})
        self._save()
        return rec

    def transition(self, rid, to_state, role, actor_id=None, justification=None):
        rec = self.store["records"].get(rid)
        if not rec:
            raise Refused(f"Registro inexistente: {rid}")
        self._check_permission(f"transition:{rec['entity']}:{to_state}", role)
        allowed = self._spec(rec["entity"])["transitions"].get(rec["state"], [])
        if to_state not in allowed:
            raise Refused(f"Transição {rec['state']} -> {to_state} não permitida em {rec['entity']}. Permitidas: {allowed}")
        self._check_rules("transition", rec["entity"], rec, to_state,
                          actor_id=actor_id, role=role, justification=justification)
        rec["state"] = to_state
        rec["content_hash"] = _hash({"entity": rec["entity"], "fields": rec["fields"], "state": to_state})
        detail = {"to_state": to_state, "content_hash": rec["content_hash"]}
        if actor_id:
            detail["actor_id"] = actor_id
        if self._overrides:
            detail["overrides"] = list(self._overrides)
        self._event("transition", rec["entity"], rid, role, detail)
        self._save()
        return rec

    def get(self, rid):
        return self.store["records"].get(rid)

    def all(self, entity=None):
        return [r for r in self.store["records"].values()
                if entity is None or r["entity"] == entity]
