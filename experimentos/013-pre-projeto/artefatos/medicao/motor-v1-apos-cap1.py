"""Motor generico minimo do braco B. Nenhum nome de dominio aqui:
capacidades sao pacotes JSON versionados com atores, registros,
operacoes, guardas, efeitos e eventos. Execucao rotineira sem modelo:
instrumentacao registra model_calls=0 e rede bloqueada em runtime.
"""
import json
import os
import socket
from datetime import date, datetime, timezone

MOTOR_VERSAO = "1.0.0"
_chamadas_modelo = 0


def _bloquear_rede():
    def proibido(*args, **kwargs):
        raise RuntimeError("rede bloqueada no caminho rotineiro")
    socket.create_connection = proibido
    socket.socket.connect = proibido


def _instrumentar(caminho_log, registro):
    registro = {"ts": datetime.now(timezone.utc).isoformat(),
                "motor_versao": MOTOR_VERSAO,
                "model_calls": _chamadas_modelo,
                "network_calls": 0, **registro}
    with open(caminho_log, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")


def carregar_capacidade(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _resolver(valor, args, registro):
    if isinstance(valor, str) and valor.startswith("$"):
        nome = valor[1:]
        if nome in args:
            return args[nome]
        if nome.endswith("_registro"):
            return registro.get(nome[:-9])
        raise KeyError(f"argumento ausente: {nome}")
    return valor


def executar(capacidade, caminho_estado, caminho_log, operacao,
             ator, registro_id, args):
    _bloquear_rede()
    t = [f"capacidade={capacidade['id']} v{capacidade['versao']} "
         f"operacao={operacao} ator={ator} registro={registro_id}"]
    op = capacidade["operacoes"].get(operacao)
    if op is None:
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "recusado",
                     "motivo": f"operacao inexistente: {operacao}"})
    papel = capacidade["atores"].get(ator)
    if papel not in op.get("papeis", []):
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "recusado",
                     "motivo": f"sem permissao para {operacao}: {ator}"})
    t.append("permissao ok")
    if os.path.exists(caminho_estado):
        with open(caminho_estado, encoding="utf-8") as f:
            estado = json.load(f)
    else:
        estado = {"registros": json.loads(json.dumps(
            capacidade["registros_iniciais"])), "historico": []}
    registro = estado["registros"].get(registro_id)
    if registro is None:
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "recusado",
                     "motivo": f"registro inexistente: {registro_id}"})
    guarda = op.get("guarda")
    if guarda and registro.get(guarda["campo"]) != guarda["igual"]:
        motivo = guarda["motivo"].format(**registro)
        return _fim(caminho_log, capacidade, operacao, t,
                    {"resultado": "recusado", "motivo": motivo})
    t.append("guarda ok")
    derivados = {}
    for nome, regra in op.get("derivados", {}).items():
        if regra["tipo"] == "diferenca_datas":
            de = _resolver(regra["de"], args, registro)
            ate = _resolver(regra["ate"], args, registro)
            valor = (date.fromisoformat(ate)
                     - date.fromisoformat(de)).days
            derivados[nome] = max(valor, regra.get("minimo", valor))
        elif regra["tipo"] == "maior_que":
            derivados[nome] = derivados[regra["campo"]] > regra["valor"]
    if derivados:
        t.append(f"derivados calculados: {derivados}")
    evento = {k: _resolver(v, args, registro)
              for k, v in op.get("evento", {}).items()}
    evento.update({"registro": registro_id, "ator": ator, **derivados})
    for campo, valor in op.get("efeitos", {}).items():
        registro[campo] = _resolver(valor, args, registro)
    estado["historico"].append(evento)
    t.append("efeitos aplicados e evento registrado no historico")
    with open(caminho_estado, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2)
    t.append("persistido")
    return _fim(caminho_log, capacidade, operacao, t,
                {"resultado": "ok", **derivados})


def _fim(caminho_log, capacidade, operacao, trajetoria, saida):
    if saida["resultado"] == "recusado":
        trajetoria.append(f"recusa: {saida['motivo']}")
    saida = {**saida, "trajetoria": trajetoria}
    _instrumentar(caminho_log, {"capacidade": capacidade["id"],
                                "capacidade_versao": capacidade["versao"],
                                "operacao": operacao,
                                "resultado": saida["resultado"]})
    return saida


def resumo(caminho_estado):
    with open(caminho_estado, encoding="utf-8") as f:
        return json.load(f)
