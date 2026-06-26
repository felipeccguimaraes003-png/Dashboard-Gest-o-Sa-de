"""
dashboard.py
------------
Responsável por "desenhar" o dashboard no terminal: tabelas, KPIs
e gráficos de barra simples feitos só com texto (caracteres "#").

Não usei nenhuma biblioteca de gráficos (como matplotlib) de propósito,
para manter o projeto dentro do que aprendemos até agora no curso
(estruturas de dados, strings e laços de repetição).
"""

import rules
import services
import storage


LARGURA_LINHA = 60


def _linha(caractere="-"):
    print(caractere * LARGURA_LINHA)


def _titulo(texto):
    _linha("=")
    print(texto.center(LARGURA_LINHA))
    _linha("=")


def _grafico_barra(rotulo, valor, valor_maximo, tamanho_max_barra=30):
    """Desenha uma barra horizontal simples proporcional ao valor."""
    if valor_maximo == 0:
        tamanho_barra = 0
    else:
        tamanho_barra = int((valor / valor_maximo) * tamanho_max_barra)

    barra = "#" * tamanho_barra
    print(f"{rotulo:<12} | {barra} {valor}")


def mostrar_kpis_principais():
    """Mostra os KPIs principais do sistema: volume, receita, taxas e saldo."""
    _titulo("KPIs PRINCIPAIS")

    distribuicao = rules.total_consultas_por_tipo()
    receita_tipo = rules.receita_por_tipo_consulta()
    ticket = rules.ticket_medio_por_tipo()
    taxas = rules.taxa_cancelamento_glosa()
    saldo = rules.saldo_financeiro()

    print(f"\nTotal de consultas cadastradas: {taxas['total_consultas']}")
    print(f"Receita total: R$ {saldo['receita']:.2f}")
    print(f"Custo administrativo estimado: R$ {saldo['custo_estimado']:.2f}")
    print(f"Saldo financeiro estimado: R$ {saldo['saldo']:.2f}")

    print("\n--- Volume de consultas por tipo ---")
    if distribuicao:
        maior_valor = max(distribuicao.values())
        for tipo in ["SUS", "Particular", "Convenio"]:
            qtd = distribuicao.get(tipo, 0)
            _grafico_barra(tipo, qtd, maior_valor)
    else:
        print("Nenhuma consulta cadastrada ainda.")

    print("\n--- Receita por tipo de consulta ---")
    for tipo, valor in receita_tipo.items():
        print(f"{tipo:<12}: R$ {valor:.2f}  (ticket médio: R$ {ticket[tipo]:.2f})")

    print("\n--- Taxa de cancelamento / glosa ---")
    print(f"Cancelamento: {taxas['cancelamento']:.1f}%")
    print(f"Glosa: {taxas['glosa']:.1f}%")
    _linha()


def mostrar_tabela_consultas(tipo=None, status=None):
    """Mostra uma tabela filtrável de consultas, conforme pedido no escopo do projeto."""
    _titulo("CONSULTAS CADASTRADAS")

    consultas = services.listar_consultas(tipo=tipo, status=status)

    if not consultas:
        print("\nNenhuma consulta encontrada para o filtro informado.")
        _linha()
        return

    cabecalho = f"{'ID':<4}{'Paciente':<10}{'Profissional':<14}{'Tipo':<12}{'Data':<12}{'Status':<10}"
    print("\n" + cabecalho)
    _linha()

    for consulta in consultas:
        linha = (
            f"{consulta['id']:<4}"
            f"{consulta['id_paciente']:<10}"
            f"{consulta['id_profissional']:<14}"
            f"{consulta['tipo']:<12}"
            f"{consulta['data']:<12}"
            f"{consulta['status']:<10}"
        )
        print(linha)

    _linha()
    print(f"Total filtrado: {len(consultas)} consulta(s).")
    _linha()


def mostrar_comparativo_status():
    """Mostra um gráfico de barras simples comparando os status das consultas."""
    _titulo("COMPARATIVO POR STATUS")

    status_contagem = rules.total_consultas_por_status()

    if not status_contagem:
        print("\nNenhuma consulta cadastrada ainda.")
        _linha()
        return

    maior_valor = max(status_contagem.values())
    print()
    for status, qtd in status_contagem.items():
        _grafico_barra(status, qtd, maior_valor)

    _linha()


def gerar_relatorio_gargalos():
    """
    Gera o relatório de análise de gargalos pedido na entrega esperada do
    projeto, mostra na tela e exporta para um arquivo .txt em data/.
    """
    _titulo("RELATÓRIO DE ANÁLISE DE GARGALOS")

    gargalos = rules.identificar_gargalos()
    taxas = rules.taxa_cancelamento_glosa()
    saldo = rules.saldo_financeiro()

    linhas_relatorio = []
    linhas_relatorio.append("RELATÓRIO DE ANÁLISE DE GARGALOS - DASHBOARD GESTÃO EM SAÚDE")
    linhas_relatorio.append("=" * 60)
    linhas_relatorio.append(f"Total de consultas analisadas: {taxas['total_consultas']}")
    linhas_relatorio.append(f"Taxa de cancelamento: {taxas['cancelamento']:.1f}%")
    linhas_relatorio.append(f"Taxa de glosa: {taxas['glosa']:.1f}%")
    linhas_relatorio.append(f"Saldo financeiro estimado: R$ {saldo['saldo']:.2f}")
    linhas_relatorio.append("")
    linhas_relatorio.append("Gargalos identificados:")

    print()
    for i, gargalo in enumerate(gargalos, start=1):
        texto = f"{i}. {gargalo}"
        print(texto)
        linhas_relatorio.append(texto)

    conteudo_final = "\n".join(linhas_relatorio)
    caminho_salvo = storage.exportar_relatorio_txt("relatorio_gargalos.txt", conteudo_final)

    _linha()
    if caminho_salvo:
        print(f"Relatório exportado em: {caminho_salvo}")
    _linha()


def exibir_dashboard_completo():
    """Atalho que mostra o dashboard completo de uma vez (todas as seções)."""
    mostrar_kpis_principais()
    print()
    mostrar_comparativo_status()
    print()
    gerar_relatorio_gargalos()
