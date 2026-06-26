"""
rules.py
--------
Aqui ficam os cálculos e regras de negócio do projeto:
médias, ticket médio, saldo financeiro, taxa de cancelamento/glosa,
e a identificação de "gargalos" administrativos.

A ideia é que dashboard.py só "mostre" os números, e quem calcula
de fato é este módulo.
"""

import services


def total_consultas_por_tipo():
    """
    Retorna um dicionário no formato {tipo: quantidade}.
    Ex: {"SUS": 10, "Particular": 5, "Convenio": 3}
    """
    consultas = services.listar_consultas()
    contagem = {}

    for consulta in consultas:
        tipo = consulta["tipo"]
        if tipo in contagem:
            contagem[tipo] += 1
        else:
            contagem[tipo] = 1

    return contagem


def total_consultas_por_status():
    """Retorna um dicionário {status: quantidade}."""
    consultas = services.listar_consultas()
    contagem = {}

    for consulta in consultas:
        status = consulta["status"]
        contagem[status] = contagem.get(status, 0) + 1

    return contagem


def receita_total():
    """Soma o valor de todos os pagamentos registrados no sistema."""
    pagamentos = services.listar_pagamentos()
    total = 0.0

    for pagamento in pagamentos:
        total += float(pagamento["valor"])

    return total


def receita_por_tipo_consulta():
    """
    Calcula a receita total agrupada por tipo de consulta (SUS, Particular, Convenio).
    Faz isso cruzando pagamentos -> consulta -> tipo.
    """
    consultas = services.listar_consultas()
    pagamentos = services.listar_pagamentos()

    # Mapa rápido id_consulta -> tipo, pra não ficar varrendo a lista de consultas
    # toda vez dentro do laço de pagamentos.
    mapa_tipo_por_consulta = {}
    for consulta in consultas:
        mapa_tipo_por_consulta[str(consulta["id"])] = consulta["tipo"]

    receita = {"SUS": 0.0, "Particular": 0.0, "Convenio": 0.0}

    for pagamento in pagamentos:
        id_consulta = str(pagamento["id_consulta"])
        tipo = mapa_tipo_por_consulta.get(id_consulta)
        if tipo in receita:
            receita[tipo] += float(pagamento["valor"])

    return receita


def ticket_medio_por_tipo():
    """
    Calcula o ticket médio (receita média por consulta paga) para cada tipo.
    Se não houver pagamentos de um tipo, o ticket médio é 0.0.
    """
    receita = receita_por_tipo_consulta()
    consultas = services.listar_consultas()
    pagamentos = services.listar_pagamentos()

    mapa_tipo_por_consulta = {}
    for consulta in consultas:
        mapa_tipo_por_consulta[str(consulta["id"])] = consulta["tipo"]

    qtd_pagamentos_por_tipo = {"SUS": 0, "Particular": 0, "Convenio": 0}
    for pagamento in pagamentos:
        tipo = mapa_tipo_por_consulta.get(str(pagamento["id_consulta"]))
        if tipo in qtd_pagamentos_por_tipo:
            qtd_pagamentos_por_tipo[tipo] += 1

    ticket_medio = {}
    for tipo in receita:
        qtd = qtd_pagamentos_por_tipo[tipo]
        ticket_medio[tipo] = receita[tipo] / qtd if qtd > 0 else 0.0

    return ticket_medio


def taxa_cancelamento_glosa():
    """
    Calcula a taxa (%) de consultas Canceladas e Glosadas em relação ao total
    de consultas cadastradas. Essa é uma das perguntas-chave do projeto.
    """
    consultas = services.listar_consultas()
    total = len(consultas)

    if total == 0:
        return {"cancelamento": 0.0, "glosa": 0.0, "total_consultas": 0}

    qtd_canceladas = len([c for c in consultas if c["status"] == "Cancelada"])
    qtd_glosadas = len([c for c in consultas if c["status"] == "Glosada"])

    return {
        "cancelamento": (qtd_canceladas / total) * 100,
        "glosa": (qtd_glosadas / total) * 100,
        "total_consultas": total,
    }


def saldo_financeiro():
    """
    Calcula o saldo financeiro simplificado do sistema:
    receita recebida menos o "custo estimado" das consultas canceladas/glosadas
    (que geram trabalho administrativo, mas não geram receita).

    Como o projeto não define um valor de custo fixo, assumi um custo
    administrativo estimado por consulta cancelada/glosada (R$ 25,00),
    só para ilustrar o cálculo de saldo pedido no enunciado.
    """
    CUSTO_ADMINISTRATIVO_ESTIMADO = 25.0

    receita = receita_total()
    taxas = taxa_cancelamento_glosa()
    consultas = services.listar_consultas()

    qtd_canceladas_glosadas = len(
        [c for c in consultas if c["status"] in ("Cancelada", "Glosada")]
    )

    custo_estimado = qtd_canceladas_glosadas * CUSTO_ADMINISTRATIVO_ESTIMADO
    saldo = receita - custo_estimado

    return {
        "receita": receita,
        "custo_estimado": custo_estimado,
        "saldo": saldo,
    }


def identificar_gargalos():
    """
    Aplica regras simples para identificar possíveis gargalos administrativos,
    com base nas taxas de cancelamento/glosa e no volume por tipo de consulta.

    Os limites (thresholds) abaixo foram definidos de forma exploratória,
    como ponto de partida para discussão -- não são um padrão oficial do setor.
    """
    gargalos = []
    taxas = taxa_cancelamento_glosa()
    distribuicao = total_consultas_por_tipo()

    if taxas["total_consultas"] == 0:
        gargalos.append("Não há consultas suficientes para análise de gargalos.")
        return gargalos

    if taxas["cancelamento"] > 15:
        gargalos.append(
            f"Taxa de cancelamento alta: {taxas['cancelamento']:.1f}% das consultas "
            f"foram canceladas. Pode indicar falha em confirmação/lembrete de agendamento."
        )

    if taxas["glosa"] > 10:
        gargalos.append(
            f"Taxa de glosa alta: {taxas['glosa']:.1f}% das consultas foram glosadas. "
            f"Pode indicar erro no preenchimento de guias ou documentação de convênio."
        )

    total_geral = sum(distribuicao.values())
    if total_geral > 0:
        for tipo, qtd in distribuicao.items():
            percentual = (qtd / total_geral) * 100
            if tipo == "SUS" and percentual > 70:
                gargalos.append(
                    f"Alta concentração em SUS ({percentual:.1f}%), o que pode "
                    f"pressionar o caixa por conta de prazos de repasse mais longos."
                )

    if not gargalos:
        gargalos.append("Nenhum gargalo crítico identificado com os dados atuais.")

    return gargalos
