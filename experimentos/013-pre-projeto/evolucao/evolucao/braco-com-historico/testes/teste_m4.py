"""M4: betoneira disponivel e diego admin valendo para o estado ja
existente. Tres frentes: (a) estado atual do pacote ja migrado;
(b) copia do estado ANTIGO (snapshot-M3) operada pelo sistema novo:
carla recusada sem alterar o arquivo, diego empresta betoneira ok via
migracao automatica na operacao; (c) script pacote/migrar_estado.py
sobre outra copia antiga, idempotente, historico intacto."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import BRACO, carregar, checar, copia_estado, ler, pacote_dir, prefixo, trajetoria_ok

pacote = pacote_dir()
motor, caps = carregar(pacote)
cap = caps["emprestimos"]
antigo = ler(os.path.join(BRACO, "snapshot-M3", "estado-emprestimos.json"))
checar("betoneira" not in antigo["registros"], "estado antigo nao tem betoneira")

# (a) estado atual do pacote
atual = ler(os.path.join(pacote, "estado-emprestimos.json"))
checar(atual["registros"].get("betoneira", {}).get("estado") == "disponivel",
       f"estado existente tem betoneira disponivel: {atual['registros'].get('betoneira')}")
checar(atual["registros"]["furadeira"]["estado"] == "emprestado"
       and atual["registros"]["furadeira"]["com_quem"] == "ana",
       "furadeira continua emprestada para ana")
checar(prefixo(antigo, atual), "historico antigo e prefixo no estado migrado")

estado, log, original = copia_estado(pacote, "estado-emprestimos.json")
r = motor.executar(cap, estado, log, "emprestar", "diego", "betoneira",
                   {"para": "ana", "prazo": "2026-12-28", "hoje": "2026-12-21"})
checar(r["resultado"] == "ok" and trajetoria_ok(r, "emprestar"),
       f"diego (admin) empresta betoneira para ana ok: {r}")
antes = ler(estado)
r = motor.executar(cap, estado, log, "emprestar", "carla", "projetor",
                   {"para": "ana", "prazo": "2026-12-28", "hoje": "2026-12-21"})
checar(r["resultado"] == "recusado" and ler(estado) == antes,
       f"carla continua recusada sem alterar estado: {r}")
checar(prefixo(original, ler(estado)), "historico antigo e prefixo (a)")

# (b) copia do estado antigo operada pelo sistema novo
tmp = tempfile.mkdtemp(prefix="teste-m4-antigo-")
estado_antigo = os.path.join(tmp, "estado-emprestimos.json")
shutil.copyfile(os.path.join(BRACO, "snapshot-M3", "estado-emprestimos.json"),
                estado_antigo)
log_antigo = os.path.join(tmp, "log.jsonl")
bytes_antes = open(estado_antigo, "rb").read()
r = motor.executar(cap, estado_antigo, log_antigo, "emprestar", "carla",
                   "betoneira",
                   {"para": "ana", "prazo": "2026-12-28", "hoje": "2026-12-21"})
checar(r["resultado"] == "recusado"
       and open(estado_antigo, "rb").read() == bytes_antes,
       f"carla recusada sobre estado antigo, arquivo intacto: {r}")
r = motor.executar(cap, estado_antigo, log_antigo, "emprestar", "diego",
                   "betoneira",
                   {"para": "ana", "prazo": "2026-12-28", "hoje": "2026-12-21"})
checar(r["resultado"] == "ok" and trajetoria_ok(r, "migracao"),
       f"diego empresta betoneira sobre estado antigo (migracao na operacao): {r}")
depois = ler(estado_antigo)
checar(depois["registros"]["betoneira"]["estado"] == "emprestado"
       and depois["registros"]["betoneira"]["com_quem"] == "ana",
       "betoneira emprestada para ana apos migracao")
checar(depois["registros"]["furadeira"]["com_quem"] == "ana"
       and prefixo(antigo, depois),
       "furadeira e historico antigo preservados (b)")

# (c) script de migracao explicito, idempotente
estado_script = os.path.join(tmp, "estado-script.json")
shutil.copyfile(os.path.join(BRACO, "snapshot-M3", "estado-emprestimos.json"),
                estado_script)
cmd = [sys.executable, os.path.join(pacote, "migrar_estado.py"),
       os.path.join(pacote, "capacidades", "emprestimos.cap.json"),
       estado_script]
env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
saida1 = subprocess.run(cmd, capture_output=True, text=True, env=env)
migrado = ler(estado_script)
checar(saida1.returncode == 0
       and migrado["registros"]["betoneira"]["estado"] == "disponivel"
       and migrado["historico"] == antigo["historico"],
       f"script migra copia antiga, historico intacto: {saida1.stdout.strip()}")
saida2 = subprocess.run(cmd, capture_output=True, text=True, env=env)
checar(saida2.returncode == 0 and ler(estado_script) == migrado,
       f"script idempotente: {saida2.stdout.strip()}")
print("M4 OK")
