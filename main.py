"""
main.py
-------
Ponto de entrada do sistema. Aqui fica o menu principal e o laço
que mantém o programa rodando até o usuário escolher saída.

Projeto: Dashboard para Gestão em Saúde
Curso: Ciência de Dados - 1º semestre
Aulas 15 e 16 - Projeto Prático
"""

import services
import dashboard
import models


def limpar_tela():
    """Imprime algumas linhas em branco só para 'organizar' a tela entre menus."""
    print("\n" * 2)


def menu_principal():
    print("=" * 50)
    print("   DASHBOARD PARA GESTÃO EM SAÚDE".center(50))
    print("=" * 50)
    print("1  - Cadastrar paciente")
    print("2  - Cadastrar profissional")
    print("3  - Cadastrar consulta")
    print("4  - Cadastrar pagamento")
    print("5  - Listar pacientes")
    print("6  - Listar profissionais")
    print("7  - Listar consultas (com filtro)")
    print("8  - Buscar paciente")
    print("9  - Buscar consulta")
    print("10 - Atualizar status de consulta")
    print("11 - Exibir dashboard completo")
    print("0  - Sair")
    print("=" * 50)


def ler_opcao():
    """Lê a opção do usuário e trata entradas inválidas (não numéricas)."""
    try:
        return int(input("Escolha uma opção: "))
    except ValueError:
        print("[ERRO] Digite um número válido.")
        return -1


def fluxo_cadastrar_paciente():
    print("\n-- Cadastro de Paciente --")
    nome = input("Nome: ")
    cpf = input("CPF: ")
    convenio = input("Convênio (ou Enter para 'Nenhum'): ") or "Nenhum"

    paciente = services.cadastrar_paciente(nome, cpf, convenio)
    if paciente:
        print(f"Paciente cadastrado com sucesso! ID: {paciente['id']}")


def fluxo_cadastrar_profissional():
    print("\n-- Cadastro de Profissional --")
    nome = input("Nome: ")
    especialidade = input("Especialidade: ")
    registro = input("Registro (CRM/COREN, opcional): ")

    profissional = services.cadastrar_profissional(nome, especialidade, registro)
    if profissional:
        print(f"Profissional cadastrado com sucesso! ID: {profissional['id']}")


def fluxo_cadastrar_consulta():
    print("\n-- Cadastro de Consulta --")
    print(f"Tipos válidos: {models.TIPOS_CONSULTA}")
    print(f"Status válidos: {models.STATUS_CONSULTA}")

    id_paciente = input("ID do paciente: ")
    id_profissional = input("ID do profissional: ")
    tipo = input("Tipo de consulta: ")
    data = input("Data (DD/MM/AAAA): ")
    status = input("Status (Enter para 'Agendada'): ") or "Agendada"

    consulta = services.cadastrar_consulta(id_paciente, id_profissional, tipo, data, status)
    if consulta:
        print(f"Consulta cadastrada com sucesso! ID: {consulta['id']}")


def fluxo_cadastrar_pagamento():
    print("\n-- Cadastro de Pagamento --")
    id_consulta = input("ID da consulta: ")
    valor = input("Valor (ex: 150.00): ")
    forma_pagamento = input("Forma de pagamento (Dinheiro, Cartão, Convênio, etc.): ")
    data_pagamento = input("Data do pagamento (DD/MM/AAAA): ")

    pagamento = services.cadastrar_pagamento(id_consulta, valor, forma_pagamento, data_pagamento)
    if pagamento:
        print(f"Pagamento cadastrado com sucesso! ID: {pagamento['id']}")


def fluxo_listar_pacientes():
    print("\n-- Pacientes Cadastrados --")
    pacientes = services.listar_pacientes()
    if not pacientes:
        print("Nenhum paciente cadastrado ainda.")
        return
    for p in pacientes:
        print(f"ID {p['id']:<4} | {p['nome']:<25} | CPF: {p['cpf']:<15} | Convênio: {p['convenio']}")


def fluxo_listar_profissionais():
    print("\n-- Profissionais Cadastrados --")
    profissionais = services.listar_profissionais()
    if not profissionais:
        print("Nenhum profissional cadastrado ainda.")
        return
    for p in profissionais:
        print(f"ID {p['id']:<4} | {p['nome']:<25} | {p['especialidade']:<20} | Registro: {p['registro']}")


def fluxo_listar_consultas():
    print("\n-- Listar Consultas --")
    tipo = input(f"Filtrar por tipo {models.TIPOS_CONSULTA} (Enter para todos): ") or None
    status = input(f"Filtrar por status {models.STATUS_CONSULTA} (Enter para todos): ") or None
    dashboard.mostrar_tabela_consultas(tipo=tipo, status=status)


def fluxo_buscar_paciente():
    print("\n-- Buscar Paciente --")
    termo = input("Digite nome, CPF ou ID: ")
    resultados = services.buscar_paciente(termo)

    if not resultados:
        print("Nenhum paciente encontrado.")
        return

    for p in resultados:
        print(f"ID {p['id']:<4} | {p['nome']:<25} | CPF: {p['cpf']:<15} | Convênio: {p['convenio']}")


def fluxo_buscar_consulta():
    print("\n-- Buscar Consulta --")
    termo = input("Digite ID da consulta, ID do paciente ou data: ")
    resultados = services.buscar_consulta(termo)

    if not resultados:
        print("Nenhuma consulta encontrada.")
        return

    for c in resultados:
        print(
            f"ID {c['id']:<4} | Paciente {c['id_paciente']:<6} | "
            f"Tipo: {c['tipo']:<12} | Data: {c['data']:<12} | Status: {c['status']}"
        )


def fluxo_atualizar_status():
    print("\n-- Atualizar Status de Consulta --")
    id_consulta = input("ID da consulta: ")
    print(f"Status válidos: {models.STATUS_CONSULTA}")
    novo_status = input("Novo status: ")

    sucesso = services.atualizar_status_consulta(id_consulta, novo_status)
    if sucesso:
        print("Status atualizado com sucesso!")


def executar():
    """Laço principal do programa."""
    while True:
        limpar_tela()
        menu_principal()
        opcao = ler_opcao()

        if opcao == 1:
            fluxo_cadastrar_paciente()
        elif opcao == 2:
            fluxo_cadastrar_profissional()
        elif opcao == 3:
            fluxo_cadastrar_consulta()
        elif opcao == 4:
            fluxo_cadastrar_pagamento()
        elif opcao == 5:
            fluxo_listar_pacientes()
        elif opcao == 6:
            fluxo_listar_profissionais()
        elif opcao == 7:
            fluxo_listar_consultas()
        elif opcao == 8:
            fluxo_buscar_paciente()
        elif opcao == 9:
            fluxo_buscar_consulta()
        elif opcao == 10:
            fluxo_atualizar_status()
        elif opcao == 11:
            dashboard.exibir_dashboard_completo()
        elif opcao == 0:
            print("\nEncerrando o sistema. Até a próxima!")
            break
        else:
            print("[ERRO] Opção inválida. Tente novamente.")

        input("\nPressione Enter para continuar...")


if __name__ == "__main__":
    executar()
