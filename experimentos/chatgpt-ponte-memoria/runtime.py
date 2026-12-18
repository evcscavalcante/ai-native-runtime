"""Ponte experimental, loopback e dados sintéticos. Só biblioteca padrão.
O modelo publica uma apresentação temporária; a memória não a contém.
Sem autenticação, concorrência ou sincronização: não usar em produção.
"""
import argparse
import json
import uuid
from html import escape
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs

def esc(value):
    return escape(str(value), quote=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--store", type=Path, required=True)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    view = None

    def read():
        return json.loads(args.store.read_text(encoding="utf-8"))

    def save(data):
        temp = args.store.with_suffix(".tmp")
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(args.store)

    def render(message=""):
        if view is None:
            return "<h1>Sem apresentação</h1><p>Aguardando interpretação.</p>"
        parts = [f"<h1>{esc(view['title'])}</h1>"]
        for section in view.get("sections", []):
            parts.append(f"<h2>{esc(section['title'])}</h2><ul>")
            parts.extend(f"<li>{esc(line)}</li>" for line in section["lines"])
            parts.append("</ul>")
        if message:
            parts.append(f'<p role="status">{esc(message)}</p>')
        form = view.get("form")
        if form:
            parts.append(f'<h2>{esc(form["title"])}</h2><form action="/submit" method="post">')
            for field in form.get("fields", []):
                name = esc(field["key"])
                parts.append(f'<label for="{name}">{esc(field["label"])}</label>')
                parts.append(f'<input name="{name}" id="{name}" required>')
            for field in form.get("links", []):
                name = esc("link:" + field["relation"])
                parts.append(f'<label for="{name}">{esc(field["label"])}</label><select id="{name}" name="{name}" required>')
                parts.append('<option value="">Selecione</option>')
                parts.extend(f'<option value="{esc(item["id"])}">{esc(item["label"])}</option>' for item in field["options"])
                parts.append("</select>")
            parts.append('<button type="submit">Salvar</button></form>')
        return "".join(parts)

    def add(form, values):
        state = read()
        field_names = {field["key"] for field in form.get("fields", [])}
        link_names = {"link:" + field["relation"] for field in form.get("links", [])}
        if set(values) != field_names | link_names:
            raise ValueError("Campos não correspondem à apresentação vigente.")
        if any(len(v) != 1 or not v[0].strip() for v in values.values()):
            raise ValueError("Campos vazios ou ambíguos.")
        if form["type"] not in state["types"]:
            raise ValueError("Tipo indefinido.")
        record = {"id": str(uuid.uuid4()), "type": form["type"],
                  "data": {key: values[key][0] for key in field_names}, "links": []}
        for field in form.get("links", []):
            target = values["link:" + field["relation"]][0]
            if target not in {item["id"] for item in field["options"]}:
                raise ValueError("Seleção inválida.")
            if target not in {item["id"] for item in state["records"]}:
                raise ValueError("Destino não existe.")
            record["links"].append({"relation": field["relation"], "target": target})
        state["records"].append(record)
        save(state)
        return record

    class Handler(BaseHTTPRequestHandler):
        def respond(self, content, kind="text/html; charset=utf-8", status=200):
            if kind.startswith("text/html"):
                content = ('<!doctype html><html lang="pt-BR"><meta charset="utf-8">'
                           '<meta name="viewport" content="width=device-width,initial-scale=1">'
                           '<style>body{font:17px system-ui;max-width:700px;margin:40px auto;padding:16px}'
                           'label,input,select,button{display:block;margin:10px 0}input,select{width:95%;padding:12px}'
                           'button{padding:12px 24px}li{margin:8px 0}</style><main>'
                           + content + "</main></html>")
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))

        def do_GET(self):
            if self.path == "/state":
                return self.respond(json.dumps(read(), ensure_ascii=False), "application/json")
            if self.path == "/":
                return self.respond(render())
            self.respond("Não encontrado", status=404)

        def do_POST(self):
            nonlocal view
            try:
                body = self.rfile.read(int(self.headers.get("Content-Length", "0"))).decode("utf-8")
                if self.path == "/view":
                    candidate = json.loads(body)
                    if not isinstance(candidate, dict) or not isinstance(candidate.get("title"), str):
                        raise ValueError("Apresentação inválida.")
                    view = candidate
                    return self.respond('{"accepted":true}', "application/json")
                if self.path == "/submit" and view and view.get("form"):
                    record = add(view["form"], parse_qs(body, keep_blank_values=True))
                    return self.respond(render("Salvo: " + record["id"]))
                self.respond("Operação inexistente", status=404)
            except (ValueError, KeyError, TypeError) as exc:
                self.respond(esc(exc), status=400)

    HTTPServer(("127.0.0.1", args.port), Handler).serve_forever()

if __name__ == "__main__":
    main()
