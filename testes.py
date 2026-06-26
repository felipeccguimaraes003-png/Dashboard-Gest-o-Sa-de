"""
testes.py
---------
Script de testes e dados de exemplo, conforme pedido na etapa "03 Testes"
do projeto: casos de uso, dados de exemplo, correções e validações.

Rodar este arquivo popula o sistema com dados fictícios e testa as
principais funcionalidades sem precisar digitar tudo manualmente no menu.
"""

import os
import services
import rules
import dashboard
import storage

# Garante que os testes sempre começam "do zero"
for arquivo in storage.ARQUIVOS.values():
    if os.path.exists(arquivo):
        os.remove(arquivo)
if os.path.exists(storage.ARQUIVO_CONFIG):
    os.remove(storage.ARQUIVO_CONFIG)


print(">>> Cadastrando pacientes de teste...")
p1 = services.cadastrar_paciente("Ana Souza", "111.111.111-11", "Unimed")
p2 = services.cadastrar_paciente("Carlos Lima", "222.222.222-22", "Nenhum")
p3 = services.cadastrar_paciente("Maria Oliveira", "333.333.333-33", "Bradesco Saúde")
p4 = services.cadastrar_paciente("João Pereira", "444.444.444-44", "Nenhum")
# Observação: o ID nasce como int (gerado pelo contador em config.json),
# mas quando o registro é lido de volta do CSV ele vem como string,
# já que CSV não guarda tipos. Por isso comparamos com int(p1["id"]).
assert p1 and int(p1["id"]) == 1, "Falha ao cadastrar paciente 1"
print("OK - 4 pacientes cadastrados")

print("\n>>> Cadastrando profissionais de teste...")
prof1 = services.cadastrar_profissional("Dra. Fernanda Costa", "Clínico Geral", "CRM 12345")
prof2 = services.cadastrar_profissional("Dr. Ricardo Alves", "Cardiologia", "CRM 54321")
assert prof1 and prof2, "Falha ao cadastrar profissionais"
print("OK - 2 profissionais cadastrados")

print("\n>>> Cadastrando consultas de teste (cenários variados)...")
c1 = services.cadastrar_consulta(p1["id"], prof1["id"], "SUS", "05/06/2026", "Realizada")
c2 = services.cadastrar_consulta(p2["id"], prof1["id"], "Particular", "06/06/2026", "Realizada")
c3 = services.cadastrar_consulta(p3["id"], prof2["id"], "Convenio", "07/06/2026", "Realizada")
c4 = services.cadastrar_consulta(p4["id"], prof2["id"], "SUS", "08/06/2026", "Cancelada")
c5 = services.cadastrar_consulta(p1["id"], prof2["id"], "Convenio", "10/06/2026", "Glosada")
c6 = services.cadastrar_consulta(p2["id"], prof1["id"], "SUS", "11/06/2026", "Realizada")
c7 = services.cadastrar_consulta(p3["id"], prof1["id"], "SUS", "12/06/2026", "Agendada")
assert c1 and c2 and c3 and c4 and c5 and c6 and c7, "Falha ao cadastrar consultas"
print("OK - 7 consultas cadastradas (cenários: realizada, cancelada, glosada, agendada)")

print("\n>>> Testando validação de regras de negócio...")
falha_tipo = services.cadastrar_consulta(p1["id"], prof1["id"], "Tipo Inexistente", "01/01/2026")
assert falha_tipo is None, "Deveria ter rejeitado tipo inválido"
print("OK - tipo de consulta inválido foi rejeitado corretamente")

falha_data = services.cadastrar_consulta(p1["id"], prof1["id"], "SUS", "31/02/2026")
assert falha_data is None, "Deveria ter rejeitado data inválida"
print("OK - data inválida foi rejeitada corretamente")

falha_paciente = services.cadastrar_consulta("999", prof1["id"], "SUS", "01/01/2026")
assert falha_paciente is None, "Deveria ter rejeitado paciente inexistente"
print("OK - paciente inexistente foi rejeitado corretamente")

print("\n>>> Cadastrando pagamentos de teste...")
pag1 = services.cadastrar_pagamento(c1["id"], "0.00", "SUS", "05/06/2026")
pag2 = services.cadastrar_pagamento(c2["id"], "250.00", "Cartão", "06/06/2026")
pag3 = services.cadastrar_pagamento(c3["id"], "180.00", "Convênio", "07/06/2026")
pag4 = services.cadastrar_pagamento(c6["id"], "0.00", "SUS", "11/06/2026")
assert pag1 and pag2 and pag3 and pag4, "Falha ao cadastrar pagamentos"
print("OK - 4 pagamentos cadastrados")

print("\n>>> Testando validação de pagamento com valor inválido...")
falha_valor = services.cadastrar_pagamento(c1["id"], "abc", "Cartão", "05/06/2026")
assert falha_valor is None, "Deveria ter rejeitado valor não numérico"
print("OK - valor inválido foi rejeitado corretamente")

print("\n>>> Testando busca...")
resultado_busca = services.buscar_paciente("ana")
assert len(resultado_busca) == 1, "Busca por nome falhou"
print(f"OK - busca por 'ana' encontrou: {resultado_busca[0]['nome']}")

resultado_busca_id = services.buscar_paciente("2")
assert len(resultado_busca_id) == 1, "Busca por ID falhou"
print(f"OK - busca por ID '2' encontrou: {resultado_busca_id[0]['nome']}")

print("\n>>> Testando atualização de status...")
sucesso_update = services.atualizar_status_consulta(c7["id"], "Realizada")
assert sucesso_update, "Atualização de status falhou"
print(f"OK - status da consulta {c7['id']} atualizado para 'Realizada'")

print("\n>>> Testando regras de negócio (rules.py)...")
distribuicao = rules.total_consultas_por_tipo()
print(f"Distribuição por tipo: {distribuicao}")
assert sum(distribuicao.values()) == 7, "Soma da distribuição por tipo está errada"

taxas = rules.taxa_cancelamento_glosa()
print(f"Taxas de cancelamento/glosa: {taxas}")
assert taxas["total_consultas"] == 7

saldo = rules.saldo_financeiro()
print(f"Saldo financeiro: {saldo}")

print("\n>>> Todos os testes passaram! Exibindo o dashboard completo abaixo:\n")

dashboard.exibir_dashboard_completo()

print("\n>>> Testes finalizados com sucesso.")
