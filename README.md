#  Dashboard para Gestão em Saúde

Projeto prático desenvolvido para as **Aulas 15 e 16** do curso de Ciência de Dados (1º semestre) — aplicação real de Python em um problema da área da saúde.

# Contexto e Objetivo

O projeto simula um sistema de gestão administrativo-financeira de uma clínica/consultório que atende três tipos de consulta: **SUS**, **Particular** e **Convênio**.

O objetivo é dar à gestão uma visão consolidada sobre:

- Volume de consultas por tipo
- Receita total e ticket médio por categoria
- Taxa de cancelamento e glosa
- Saldo financeiro
- Gargalos administrativos

## Escopo implementado

- [x] Cadastrar pacientes, profissionais, consultas e pagamentos
- [x] Listar registros com filtro por tipo e status
- [x] Buscar por nome, ID, CPF ou data
- [x] Aplicar regras de negócio (médias, saldo, KPIs, taxa de cancelamento/glosa)
- [x] Gerar dashboard com KPIs, gráficos de barra em texto e relatório de gargalos
- [x] Exportar relatório de análise de gargalos em `.txt`
- [x] Validação de entradas e tratamento de erros com `try/except`

## Organização do código

Segui a estrutura modular sugerida no material da aula, separando bem as responsabilidades:

dashboard_saude/

├── main.py          # Menu principal e fluxo de execução
├── models.py        # Estruturas de dados (paciente, profissional, consulta, pagamento)
├── storage.py       # Leitura/gravação em CSV e JSON
├── services.py      # CRUD: cadastrar, listar, buscar
├── rules.py         # Cálculos: médias, saldo, KPIs, taxa de cancelamento/glosa
├── dashboard.py     # Visualização: tabelas, gráficos de barra e relatório
├── testes.py        # Casos de teste e dados de exemplo
└── data/            # Onde os arquivos .csv/.json/.txt são salvos (gerado em runtime)


## Como executar

Requer apenas **pip install streamlit pandas, streamlit run app.py ** (não usei nenhuma biblioteca externa, só o que já vimos no curso: `csv`, `json`, `os`, `datetime`).

```bash
# Clonar o repositório
git clone <link-do-repositorio>
cd dashboard_saude

# Rodar o sistema (menu interativo)
python3 main.py

# Ou rodar os testes automatizados com dados de exemplo
python3 testes.py
```

Ao rodar `testes.py`, o sistema é populado com pacientes, profissionais, consultas e pagamentos fictícios, e o dashboard completo é exibido no terminal automaticamente — útil pra ver o resultado final sem precisar digitar tudo manualmente.

![alt text](image.png)

## Decisões de design

- **Dicionários em vez de classes:** como ainda estamos vendo POO de forma mais leve no curso, optei por representar os registros como dicionários (criados por funções em `models.py`), o que facilitou bastante a conversão para CSV/JSON sem precisar escrever serialização manual.
- **CSV "regravado por completo" a cada alteração:** em vez de fazer append linha a linha, `storage.py` sempre lê a lista inteira, modifica em memória e regrava o arquivo. Funciona bem para o volume de dados do projeto e simplificou muito a lógica de atualização (ex: mudar o status de uma consulta).
- **IDs controlados por um contador em `config.json`:** evitei usar IDs aleatórios para manter previsibilidade e facilitar a depuração durante os testes.
- **Sem bibliotecas de gráficos:** os "gráficos" do dashboard são barras feitas com o caractere `#`, proporcional ao maior valor da categoria. Decidi não usar `matplotlib` para manter o projeto dentro do que já domino neste semestre (e também por achar gráfico de texto até charmoso pra um terminal).
- **Saldo financeiro com custo administrativo estimado:** o enunciado pede "saldo financeiro", mas não define receita menos o quê. Assumi um custo administrativo fixo (R$ 25,00) para cada consulta cancelada/glosada, só para ilustrar o cálculo — é um ponto que deixaria mais claro numa versão de produção, validando com a área financeira real.

## 🐞 Bugs encontrados e corrigidos durante os testes

Durante a etapa de testes, encontrei um detalhe que não é nada óbvio de início: o `id` de um registro nasce como **número inteiro** (gerado pelo contador), mas quando esse mesmo registro é lido de volta do CSV, ele vira **string** — porque CSV não guarda tipo, só texto. Isso quebrou uma comparação direta (`id == "1"` vs `id == 1`) no meu primeiro teste. Corrigi padronizando as comparações de ID com `str()` nas buscas e fazendo a conversão explícita onde precisava do número (ex: `int(id)` no teste).

Foi a lição mais valiosa do projeto: **dado que "parece" um número, mas vem de um arquivo, não é confiável até eu confirmar o tipo.**

## 📚 Lições aprendidas

1. **Separar I/O do resto da lógica facilita muito a depuração.** Quando um cálculo dava número errado, eu sabia que o problema estava em `rules.py`, não em como os dados eram lidos — porque essa parte já estava isolada em `storage.py`.
2. **Validar dados na entrada evita um efeito cascata de erros.** Boa parte dos `try/except` e validações em `services.py` só existem porque, nos primeiros testes manuais, eu mesmo digitei uma data errada e quebrei o cálculo de KPI mais na frente.
3. **CSV é simples, mas tem armadilhas de tipo.** Como descrito acima, isso me ensinou a nunca assumir o tipo de um dado que vem de arquivo sem checar.
4. **Modularizar desde o início compensa.** Achei que ia ser trabalho extra dividir tudo em 6 arquivos, mas no fim foi o que tornou possível terminar o projeto sem me perder no meio do código.

## 🎯 Critérios de avaliação (autoavaliação)

| Critério | Status |
|---|---|
| Escopo atendido | Cadastro, listagem, busca, regras e dashboard implementados |
| Modularização | 6 módulos com responsabilidades bem separadas |
| Clareza do dashboard | KPIs, gráficos em texto, tabela filtrável e relatório de gargalos |
| Implementação | Testado com `testes.py`, incluindo casos de erro |

---

**Projeto desenvolvido individualmente para a disciplina de Ciência de Dados — Aulas 15 e 16: Projeto Prático.**
