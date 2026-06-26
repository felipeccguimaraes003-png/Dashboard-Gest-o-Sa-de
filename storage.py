

import csv
import json
import os

PASTA_DADOS = "data"

ARQUIVOS = {
    "pacientes": os.path.join(PASTA_DADOS, "pacientes.csv"),
    "profissionais": os.path.join(PASTA_DADOS, "profissionais.csv"),
    "consultas": os.path.join(PASTA_DADOS, "consultas.csv"),
    "pagamentos": os.path.join(PASTA_DADOS, "pagamentos.csv"),
}

ARQUIVO_CONFIG = os.path.join(PASTA_DADOS, "config.json")

CAMPOS = {
    "pacientes": ["id", "nome", "cpf", "convenio"],
    "profissionais": ["id", "nome", "especialidade", "registro"],
    "consultas": ["id", "id_paciente", "id_profissional", "tipo", "data", "status"],
    "pagamentos": ["id", "id_consulta", "valor", "forma_pagamento", "data_pagamento"],
}


def garantir_pasta_dados():
    #Cria a pasta de dados se ela ainda não existir.
    if not os.path.exists(PASTA_DADOS):
        os.makedirs(PASTA_DADOS)


def carregar_csv(nome_entidade):
    
    # Lê um arquivo CSV e devolve uma lista de dicionários.
    # Se o arquivo não existir ainda, devolve lista vazia (não dá erro).
    
    caminho = ARQUIVOS[nome_entidade]
    registros = []

    if not os.path.exists(caminho):
        return registros

    try:
        with open(caminho, mode="r", encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            for linha in leitor:
                registros.append(linha)
    except Exception as erro:
        print(f"[ERRO] Não foi possível ler o arquivo {caminho}: {erro}")

    return registros


def salvar_csv(nome_entidade, lista_registros):
    
    # Recebe uma lista de dicionários e regrava o arquivo CSV inteiro.
    # Optei por regravar tudo a cada alteração, já que o volume de dados do projeto é pequeno (cadastro de clínica), o que simplifica bastante
    # o código e evita inconsistências.
    
    garantir_pasta_dados()
    caminho = ARQUIVOS[nome_entidade]
    campos = CAMPOS[nome_entidade]

    try:
        with open(caminho, mode="w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=campos)
            escritor.writeheader()
            for registro in lista_registros:
                escritor.writerow(registro)
        return True
    except Exception as erro:
        print(f"[ERRO] Não foi possível salvar o arquivo {caminho}: {erro}")
        return False


def carregar_config():
    # Lê configurações gerais do sistema (ex: próximos IDs) de um JSON.
    if not os.path.exists(ARQUIVO_CONFIG):
        return {
            "proximo_id_paciente": 1,
            "proximo_id_profissional": 1,
            "proximo_id_consulta": 1,
            "proximo_id_pagamento": 1,
        }

    try:
        with open(ARQUIVO_CONFIG, mode="r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except Exception as erro:
        print(f"[ERRO] Não foi possível ler config.json: {erro}")
        return {
            "proximo_id_paciente": 1,
            "proximo_id_profissional": 1,
            "proximo_id_consulta": 1,
            "proximo_id_pagamento": 1,
        }


def salvar_config(config):
    # Grava as configurações gerais (contadores de ID) em JSON.
    garantir_pasta_dados()
    try:
        with open(ARQUIVO_CONFIG, mode="w", encoding="utf-8") as arquivo:
            json.dump(config, arquivo, indent=4, ensure_ascii=False)
        return True
    except Exception as erro:
        print(f"[ERRO] Não foi possível salvar config.json: {erro}")
        return False


def exportar_relatorio_txt(nome_arquivo, conteudo):
    # Exporta um relatório simples em formato texto, dentro da pasta data/.
    # Usado pela tela de dashboard / relatório de gargalos.
    garantir_pasta_dados()
    caminho = os.path.join(PASTA_DADOS, nome_arquivo)
    try:
        with open(caminho, mode="w", encoding="utf-8") as arquivo:
            arquivo.write(conteudo)
        return caminho
    except Exception as erro:
        print(f"[ERRO] Não foi possível exportar o relatório: {erro}")
        return None
