"""Ajudante dos testes da serie M1-M5: carrega motor/capacidades de um
diretorio de pacote e prepara copias temporarias dos estados."""
import importlib.util
import json
import os
import shutil
import sys
import tempfile

BRACO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pacote_dir():
    return os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(BRACO, "pacote")


def carregar(pacote):
    spec = importlib.util.spec_from_file_location(
        "motor", os.path.join(pacote, "motor.py"))
    motor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(motor)
    caps = {}
    for nome in ("emprestimos", "editor2d"):
        caps[nome] = motor.carregar_capacidade(
            os.path.join(pacote, "capacidades", nome + ".cap.json"))
    return motor, caps


def copia_estado(pacote, nome_arquivo):
    """Copia temporaria de um estado; devolve (estado_path, log_path, original)."""
    tmp = tempfile.mkdtemp(prefix="teste-evolucao-")
    destino = os.path.join(tmp, nome_arquivo)
    shutil.copyfile(os.path.join(pacote, nome_arquivo), destino)
    with open(destino, encoding="utf-8") as f:
        original = json.load(f)
    return destino, os.path.join(tmp, "log.jsonl"), original


def ler(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def checar(condicao, mensagem):
    print(("PASS " if condicao else "FAIL ") + mensagem)
    if not condicao:
        raise AssertionError(mensagem)


def trajetoria_ok(saida, termo):
    t = saida.get("trajetoria") or []
    return bool(t) and termo.lower() in " ".join(t).lower()


def prefixo(original, novo):
    h = original["historico"]
    return novo["historico"][:len(h)] == h
