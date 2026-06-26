

# Aqui ficam as "formas" dos dados que o sistema usa.
# como um dicionário Python, e usar funções para criar esses dicionários
# de forma padronizada (em vez de criar classes completas).
# Isso facilita muito salvar/ler em CSV e JSON depois.


from datetime import datetime

# Tipos de consulta aceitos pelo sistema (regra de negócio fixada no projeto)
TIPOS_CONSULTA = ["SUS", "Particular", "Convenio"]

# Status possíveis de uma consulta
STATUS_CONSULTA = ["Realizada", "Cancelada", "Glosada", "Agendada"]


def novo_paciente(id_paciente, nome, cpf, convenio="Nenhum"):
    # Cria um dicionário representando um paciente.
    return {
        "id": id_paciente,
        "nome": nome,
        "cpf": cpf,
        "convenio": convenio,
    }


def novo_profissional(id_profissional, nome, especialidade, crm_coren=""):
    # Cria um dicionário representando um profissional de saúde.
    return {
        "id": id_profissional,
        "nome": nome,
        "especialidade": especialidade,
        "registro": crm_coren,
    }


def nova_consulta(id_consulta, id_paciente, id_profissional, tipo, data, status="Agendada"):
    
    # Cria um dicionário representando uma consulta.
    # tipo precisa ser um dos TIPOS_CONSULTA.
    # status precisa ser um dos STATUS_CONSULTA.
    
    return {
        "id": id_consulta,
        "id_paciente": id_paciente,
        "id_profissional": id_profissional,
        "tipo": tipo,
        "data": data,
        "status": status,
    }


def novo_pagamento(id_pagamento, id_consulta, valor, forma_pagamento, data_pagamento):
    # Cria um dicionário representando um pagamento ligado a uma consulta.
    return {
        "id": id_pagamento,
        "id_consulta": id_consulta,
        "valor": valor,
        "forma_pagamento": forma_pagamento,
        "data_pagamento": data_pagamento,
    }


def validar_tipo_consulta(tipo):
    # Retorna True se o tipo de consulta informado é válido.
    return tipo in TIPOS_CONSULTA


def validar_status_consulta(status):
    # Retorna True se o status informado é válido.
    return status in STATUS_CONSULTA


def validar_data(data_texto):
    
    # Verifica se a data está no formato DD/MM/AAAA (padrão usado no projeto).
    # Retorna True ou False.
    
    try:
        datetime.strptime(data_texto, "%d/%m/%Y")
        return True
    except ValueError:
        return False
