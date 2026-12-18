"""Replay auditável de apresentação e submissão HTML via HTTP.
Não chama um LLM: o agente publica a apresentação entre fases.
"""
import argparse
import json
import subprocess
import sys
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import urlencode

class FormParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.action = None
        self.method = None
        self.names = []
        self.options = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form":
            self.action, self.method = attrs["action"], attrs["method"]
        elif tag in ("input", "select"):
            self.names.append(attrs["name"])
        elif tag == "option" and attrs.get("value"):
            self.options.append(attrs["value"])

def main():
    p = argparse.ArgumentParser()
    p.add_argument("view")
    p.add_argument("values")
    args = p.parse_args()
    base = Path(__file__).resolve().parent
    port = 18767
    endpoint = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen([sys.executable, str(base/"runtime.py"), "--store", str(base/"estado.json"), "--port", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    def req(path, data=None, kind=None):
        headers = {"Content-Type":kind} if kind else {}
        return urlopen(Request(endpoint+path, data=data, headers=headers), timeout=3).read().decode("utf-8")
    try:
        for i in range(50):
            try:
                initial = json.loads(req("/state"))
                break
            except OSError:
                time.sleep(.05)
        else:
            raise RuntimeError("Servidor não respondeu.")
        assert "Sem apresentação" in req("/")
        print("REINÍCIO: apresentação ausente; memória legível.")
        assert json.loads(req("/view", Path(args.view).read_bytes(), "application/json"))["accepted"]
        html = req("/")
        parser = FormParser()
        parser.feed(html)
        values = json.loads(args.values)
        assert parser.method == "post" and parser.action
        assert set(parser.names) == set(values), (parser.names, values)
        assert all(v in parser.options for k,v in values.items() if k.startswith("link:"))
        print("FORMULÁRIO HTML REAL:", parser.action, parser.names)
        assert "Salvo:" in req(parser.action, urlencode(values).encode(), "application/x-www-form-urlencoded")
        final = json.loads(req("/state"))
        assert final["records"][:-1] == initial["records"]
        assert len(final["records"]) == len(initial["records"])+1
        assert final["types"]==initial["types"]
        disk = json.loads((base/"estado.json").read_text())
        assert final == disk
        assert "view" not in disk
        print("NOVO REGISTRO:", json.dumps(final["records"][-1], ensure_ascii=False))
        print("PERSISTÊNCIA: HTTP = disco; registros anteriores preservados; sem tela persistida.")
    finally:
        proc.terminate()
        proc.wait(timeout=3)

if __name__ == "__main__":
    main()
