
# services.py

# Aqui fica a lógica de cadastro, listagem e busca (o "CRUD" do sistema).
# Cada função aqui sabe conversar com storage.py para persistir os dados,
# e usa models.py para criar/validar os registros.


import storage
import models


# ---------------------------------------------------------------------------
# PACIENTES
# ---------------------------------------------------------------------------

def cadastrar_paciente(nome, cpf, convenio="Nenhum"):
    # Cadastra um novo paciente e retorna o registro criado (ou None se erro).
    if not nome.strip():
        print("[ERRO] Nome do paciente não pode ser vazio.")
        return None

    config = storage.carregar_config()
    novo_id = config["proximo_id_paciente"]

    paciente = models.novo_paciente(novo_id, nome.strip(), cpf.strip(), convenio.strip())

    pacientes = storage.carregar_csv("pacientes")
    pacientes.append(paciente)
    storage.salvar_csv("pacientes", pacientes)

    config["proximo_id_paciente"] += 1
    storage.salvar_config(config)

    return paciente


def listar_pacientes():
    # Retorna a lista de todos os pacientes cadastrados.
    return storage.carregar_csv("pacientes")


def buscar_paciente(termo):
    # Busca pacientes por nome, CPF ou ID.
    # Busca pacientes por nome, CPF ou ID.
    # A busca por nome é parcial e ignora maiúsculas/minúsculas.

    pacientes = storage.carregar_csv("pacientes")
    termo = termo.strip().lower()
    resultados = []

    for paciente in pacientes:
        if (
            termo in paciente["nome"].lower()
            or termo == paciente["cpf"].lower()
            or termo == str(paciente["id"])
        ):
            resultados.append(paciente)

    return resultados


# ---------------------------------------------------------------------------
# PROFISSIONAIS
# ---------------------------------------------------------------------------

def cadastrar_profissional(nome, especialidade, registro=""):
    # Cadastra um novo profissional de saúde.
    if not nome.strip():
        print("[ERRO] Nome do profissional não pode ser vazio.")
        return None

    config = storage.carregar_config()
    novo_id = config["proximo_id_profissional"]

    profissional = models.novo_profissional(novo_id, nome.strip(), especialidade.strip(), registro.strip())

    profissionais = storage.carregar_csv("profissionais")
    profissionais.append(profissional)
    storage.salvar_csv("profissionais", profissionais)

    config["proximo_id_profissional"] += 1
    storage.salvar_config(config)

    return profissional


def listar_profissionais():
    # Retorna a lista de todos os profissionais cadastrados.
    return storage.carregar_csv("profissionais")


def buscar_profissional(termo):
    # Busca profissionais por nome, especialidade ou ID.
    profissionais = storage.carregar_csv("profissionais")
    termo = termo.strip().lower()
    resultados = []

    for profissional in profissionais:
        if (
            termo in profissional["nome"].lower()
            or termo in profissional["especialidade"].lower()
            or termo == str(profissional["id"])
        ):
            resultados.append(profissional)

    return resultados


# ---------------------------------------------------------------------------
# CONSULTAS
# ---------------------------------------------------------------------------

def cadastrar_consulta(id_paciente, id_profissional, tipo, data, status="Agendada"):
    
    # Cadastra uma nova consulta.
    # Valida o tipo, status e formato de data antes de salvar (regra de negócio).
    
    if not models.validar_tipo_consulta(tipo):
        print(f"[ERRO] Tipo de consulta inválido: {tipo}. Use um de {models.TIPOS_CONSULTA}.")
        return None

    if not models.validar_status_consulta(status):
        print(f"[ERRO] Status inválido: {status}. Use um de {models.STATUS_CONSULTA}.")
        return None

    if not models.validar_data(data):
        print(f"[ERRO] Data inválida: {data}. Use o formato DD/MM/AAAA.")
        return None

    pacientes_existentes = [p["id"] for p in storage.carregar_csv("pacientes")]
    profissionais_existentes = [p["id"] for p in storage.carregar_csv("profissionais")]

    if str(id_paciente) not in pacientes_existentes:
        print(f"[ERRO] Paciente com ID {id_paciente} não encontrado.")
        return None

    if str(id_profissional) not in profissionais_existentes:
        print(f"[ERRO] Profissional com ID {id_profissional} não encontrado.")
        return None

    config = storage.carregar_config()
    novo_id = config["proximo_id_consulta"]

    consulta = models.nova_consulta(novo_id, id_paciente, id_profissional, tipo, data, status)

    consultas = storage.carregar_csv("consultas")
    consultas.append(consulta)
    storage.salvar_csv("consultas", consultas)

    config["proximo_id_consulta"] += 1
    storage.salvar_config(config)

    return consulta


def listar_consultas(tipo=None, status=None):
    
    # Lista consultas, podendo filtrar por tipo e/ou status.
    # Se os filtros não forem informados, retorna todas.
    
    consultas = storage.carregar_csv("consultas")

    if tipo:
        consultas = [c for c in consultas if c["tipo"].lower() == tipo.lower()]

    if status:
        consultas = [c for c in consultas if c["status"].lower() == status.lower()]

    return consultas


def buscar_consulta(termo):
    # Busca consultas por ID, ID de paciente ou data.
    consultas = storage.carregar_csv("consultas")
    termo = termo.strip().lower()
    resultados = []

    for consulta in consultas:
        if (
            termo == str(consulta["id"])
            or termo == str(consulta["id_paciente"])
            or termo in consulta["data"].lower()
        ):
            resultados.append(consulta)

    return resultados


def atualizar_status_consulta(id_consulta, novo_status):
    # Atualiza o status de uma consulta existente (ex: de Agendada para Realizada).
    if not models.validar_status_consulta(novo_status):
        print(f"[ERRO] Status inválido: {novo_status}.")
        return False

    consultas = storage.carregar_csv("consultas")
    encontrada = False

    for consulta in consultas:
        if str(consulta["id"]) == str(id_consulta):
            consulta["status"] = novo_status
            encontrada = True
            break

    if not encontrada:
        print(f"[ERRO] Consulta com ID {id_consulta} não encontrada.")
        return False

    storage.salvar_csv("consultas", consultas)
    return True


# ---------------------------------------------------------------------------
# PAGAMENTOS
# ---------------------------------------------------------------------------

def cadastrar_pagamento(id_consulta, valor, forma_pagamento, data_pagamento):
    # Cadastra um pagamento vinculado a uma consulta já existente.
    consultas_existentes = [c["id"] for c in storage.carregar_csv("consultas")]

    if str(id_consulta) not in consultas_existentes:
        print(f"[ERRO] Consulta com ID {id_consulta} não encontrada.")
        return None

    try:
        valor = float(valor)
        if valor < 0:
            print("[ERRO] Valor do pagamento não pode ser negativo.")
            return None
    except ValueError:
        print(f"[ERRO] Valor inválido: {valor}.")
        return None

    if not models.validar_data(data_pagamento):
        print(f"[ERRO] Data de pagamento inválida: {data_pagamento}.")
        return None

    config = storage.carregar_config()
    novo_id = config["proximo_id_pagamento"]

    pagamento = models.novo_pagamento(novo_id, id_consulta, valor, forma_pagamento.strip(), data_pagamento)

    pagamentos = storage.carregar_csv("pagamentos")
    pagamentos.append(pagamento)
    storage.salvar_csv("pagamentos", pagamentos)

    config["proximo_id_pagamento"] += 1
    storage.salvar_config(config)

    return pagamento


def listar_pagamentos():
    # Retorna a lista de todos os pagamentos cadastrados.
    return storage.carregar_csv("pagamentos")


def buscar_pagamentos_por_consulta(id_consulta):
    # Retorna todos os pagamentos vinculados a uma consulta específica.
    pagamentos = storage.carregar_csv("pagamentos")
    return [p for p in pagamentos if str(p["id_consulta"]) == str(id_consulta)]
