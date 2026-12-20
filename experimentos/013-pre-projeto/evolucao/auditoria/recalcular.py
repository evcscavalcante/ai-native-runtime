"""Auditoria independente, parte 1: recalcula diffs por mudanca a partir
dos snapshots, sem usar diffs-por-mudanca.json. Metodo: difflib
unified_diff n=0, bytes adicionados+removidos das linhas +/-; arquivos
JSON normalizados com json.dumps(indent=1) antes do diff (indent=1 e o
valor que reproduz os numeros publicados; a medicao original diz apenas
'indentacao'). Cadeia: originais -> snapshot-M1 -> ... -> snapshot-M5."""
import difflib, json, os, sys
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ORIG = os.path.join(BASE, "originais")

def linhas(path):
    txt = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        txt = json.dumps(json.loads(txt), indent=1) + "\n"
    return txt.splitlines(keepends=True)

def diff(a, b):
    la = linhas(a) if a and os.path.exists(a) else []
    lb = linhas(b) if b and os.path.exists(b) else []
    add = rem = na = nr = 0
    for l in difflib.unified_diff(la, lb, n=0):
        if l[:3] in ("+++", "---"):
            continue
        if l.startswith("+"):
            add += len(l[1:].encode()); na += 1
        elif l.startswith("-"):
            rem += len(l[1:].encode()); nr += 1
    return add, rem, na, nr

BMAP = {"motor.py": f"{ORIG}/motor.py",
        "capacidades/emprestimos.cap.json": f"{ORIG}/emprestimos.cap.json",
        "capacidades/editor2d.cap.json": f"{ORIG}/editor2d.cap.json",
        "estado-emprestimos.json": f"{ORIG}/estado-emprestimos-b.json",
        "estado-editor.json": f"{ORIG}/estado-editor-b.json"}
AMAP = {"pacote/emprestimos.py": f"{ORIG}/emprestimos.py",
        "pacote/editor2d.py": f"{ORIG}/editor2d.py",
        "pacote/estado-emprestimos.json": f"{ORIG}/estado-emprestimos-a.json",
        "pacote/estado-editor.json": f"{ORIG}/estado-editor-a.json",
        "FUNCIONAL.md": os.path.join(BASE, "FUNCIONAL.md")}

def cadeia(arm, mapping):
    prev = dict(mapping); saida = []
    for m in range(1, 6):
        snap = os.path.join(BASE, arm, f"snapshot-M{m}"); cur = {}
        for root, dirs, files in os.walk(snap):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for f in files:
                full = os.path.join(root, f)
                cur[os.path.relpath(full, snap)] = full
        por_arquivo = {}
        for rel in sorted(set(prev) | set(cur)):
            a, b = prev.get(rel), cur.get(rel)
            if a and b and open(a, "rb").read() == open(b, "rb").read():
                continue
            add, rem, na, nr = diff(a, b)
            if add + rem:
                por_arquivo[rel] = {"bytes": add + rem, "linhas_add": na,
                                    "linhas_rem": nr}
        saida.append({"mudanca": f"M{m}",
                      "bytes": sum(v["bytes"] for v in por_arquivo.values()),
                      "linhas": sum(v["linhas_add"] + v["linhas_rem"]
                                    for v in por_arquivo.values()),
                      "arquivos": por_arquivo})
        prev = cur
    return saida

if __name__ == "__main__":
    resultado = {}
    for arm, mapping in [("braco-com-historico", BMAP),
                         ("braco-sem-historico", BMAP),
                         ("braco-convencional", AMAP)]:
        c = cadeia(arm, mapping)
        resultado[arm] = {"mudancas": c,
                          "total_bytes": sum(x["bytes"] for x in c),
                          "total_linhas": sum(x["linhas"] for x in c)}
    sem = resultado["braco-sem-historico"]["total_bytes"]
    conv = resultado["braco-convencional"]["total_bytes"]
    resultado["reducao_sem_vs_convencional_pct"] = round(
        (conv - sem) / conv * 100, 2)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
