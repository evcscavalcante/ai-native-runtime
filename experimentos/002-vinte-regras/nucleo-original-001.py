"""Núcleo determinístico mínimo e genérico.

Não contém lógica de domínio, tela ou consulta específica.
Interpreta apenas primitivas declaradas no modelo:
- entidades, campos, estados e transições permitidas;
- permissões por papel (create/update/transition:<entidade>:<estado>);
- regras dos tipos conhecidos abaixo;
- assinatura = transição para estado declarado em SIGN_STATES? Não:
  qualquer transição grava hash do conteúdo; estados imutáveis
  vêm da regra immutable_in_state.
Persistência: arquivo JSON com registros + eventos encadeados por hash.
"""
import hashlib, json, os, uuid
from datetime import date

class Refused(Exception):
    pass

def _hash(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

class Kernel:
    def __init__(self, model_path, store_path, today=None):
        self.model = json.load(open(model_path, encoding="utf-8"))
        self.store_path = store_path
        self.today = today or date.today().isoformat()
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

    def _check_rules(self, moment, entity, record, to_state=None):
        for rule in self.model.get("rules", []):
            if rule.get("on") != moment or rule.get("entity") != entity:
                continue
            if moment == "transition" and rule.get("to_state") not in (None, to_state):
                continue
            t = rule["type"]
            if t == "require_related_record_not_expired":
                target_id = record["fields"].get(rule["via_field"])
                ok = any(r["entity"] == rule["related_entity"]
                         and r["fields"].get(rule["related_fk"]) == target_id
                         and r["fields"].get(rule["date_field"], "") >= self.today
                         for r in self.store["records"].values())
                if not ok:
                    raise Refused(rule["message"] + f" (regra {rule['id']})")
            elif t == "require_related_date_not_future":
                rel = self.store["records"].get(record["fields"].get(rule["via_field"], ""))
                if rel and rel["fields"].get(rule["date_field"], "") > self.today:
                    raise Refused(rule["message"] + f" (regra {rule['id']})")
            else:
                raise Refused(f"Tipo de regra desconhecido pelo núcleo: {t}")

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
        rec = {"id": uuid.uuid4().hex[:12], "entity": entity,
               "state": self._spec(entity)["initial_state"], "fields": dict(fields)}
        self._check_rules("create", entity, rec)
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
        rec["fields"] = merged
        self._event("update", rec["entity"], rid, role, {"fields": sorted(fields)})
        self._save()
        return rec

    def transition(self, rid, to_state, role):
        rec = self.store["records"].get(rid)
        if not rec:
            raise Refused(f"Registro inexistente: {rid}")
        self._check_permission(f"transition:{rec['entity']}:{to_state}", role)
        allowed = self._spec(rec["entity"])["transitions"].get(rec["state"], [])
        if to_state not in allowed:
            raise Refused(f"Transição {rec['state']} -> {to_state} não permitida em {rec['entity']}. Permitidas: {allowed}")
        self._check_rules("transition", rec["entity"], rec, to_state)
        rec["state"] = to_state
        rec["content_hash"] = _hash({"entity": rec["entity"], "fields": rec["fields"], "state": to_state})
        self._event("transition", rec["entity"], rid, role,
                    {"to_state": to_state, "content_hash": rec["content_hash"]})
        self._save()
        return rec

    def get(self, rid):
        return self.store["records"].get(rid)

    def all(self, entity=None):
        return [r for r in self.store["records"].values()
                if entity is None or r["entity"] == entity]
