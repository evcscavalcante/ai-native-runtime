"""Migracao explicita de um estado existente para a capacidade atual:
incorpora registros iniciais declarados na capacidade que ainda nao
existem no estado, sem tocar registros existentes nem o historico.
Idempotente. A mesma migracao tambem acontece automaticamente quando
motor.executar opera sobre um estado antigo e a operacao conclui;
este script existe para migrar sem precisar operar.

Uso: python3 migrar_estado.py <capacidade.cap.json> <estado.json>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    capacidade = motor.carregar_capacidade(argv[1])
    adicionados = motor.migrar_estado(capacidade, argv[2])
    print(f"registros incorporados: {adicionados}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
