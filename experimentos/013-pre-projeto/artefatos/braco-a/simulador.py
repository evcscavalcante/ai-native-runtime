"""Braco A - simulador financeiro convencional. Valores ficticios,
nenhuma recomendacao financeira. saldo_mes = saldo_anterior*(1+taxa)+mensal.
"""


def simular(inicial, mensal, taxa, meses):
    t = [f"validar inicial={inicial} mensal={mensal} taxa={taxa} meses={meses}"]
    for nome, valor in (("inicial", inicial), ("mensal", mensal),
                        ("taxa", taxa), ("meses", meses)):
        if valor < 0:
            motivo = f"entrada negativa nao aceita: {nome}={valor}"
            t.append(f"recusa: {motivo}")
            return {"resultado": "recusado", "motivo": motivo,
                    "trajetoria": t}
    if int(meses) != meses:
        motivo = "meses deve ser inteiro"
        t.append(f"recusa: {motivo}")
        return {"resultado": "recusado", "motivo": motivo, "trajetoria": t}
    meses = int(meses)
    t.append("validacao ok")
    serie = [round(float(inicial), 2)]
    saldo = float(inicial)
    for _ in range(meses):
        saldo = saldo * (1 + taxa) + mensal
        serie.append(round(saldo, 2))
    t.append(f"serie calculada com {len(serie)} pontos")
    total_aportes = round(inicial + mensal * meses, 2)
    saldo_final = serie[-1]
    juros = round(saldo_final - total_aportes, 2)
    grafico = grafico_svg(serie)
    t.append("grafico gerado")
    return {"resultado": "ok", "saldo_final": saldo_final,
            "total_aportes": total_aportes, "juros": juros,
            "serie": serie, "grafico_svg": grafico, "trajetoria": t}


def grafico_svg(serie, largura=600, altura=200):
    maximo = max(serie) if serie else 0
    minimo = min(serie) if serie else 0
    amplitude = (maximo - minimo) or 1.0
    if len(serie) == 1:
        pontos = f"{largura / 2},{altura / 2}"
    else:
        pontos = " ".join(
            f"{i * largura / (len(serie) - 1):.1f},"
            f"{altura - (v - minimo) / amplitude * (altura - 20) - 10:.1f}"
            for i, v in enumerate(serie))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
            f'height="{altura}"><polyline fill="none" stroke="black" '
            f'points="{pontos}"/></svg>')
