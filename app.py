"""
app.py
------
Interface web do Dashboard de Gestão em Saúde.

IMPORTANTE: Este arquivo substitui APENAS o main.py e o dashboard.py.
Os módulos de back-end (models, storage, services, rules) não foram
modificados em nenhuma linha — são importados e consumidos diretamente.

Para rodar o projeto:
    cd dashboard_saude
    streamlit run app.py

Autor: gerado com auxílio de IA com base no projeto do 1º semestre.
"""

import streamlit as st
import pandas as pd
from datetime import date

# ── Importa os módulos de back-end sem alterar NADA neles ─────────────────────
# O Streamlit simplesmente os chama, assim como o main.py fazia antes.
import services
import rules
import models

# ══════════════════════════════════════════════════════════════════════════════
# 1. CONFIGURAÇÃO GLOBAL DA PÁGINA
#    set_page_config DEVE ser a primeira chamada Streamlit do arquivo.
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Dashboard Gestão em Saúde",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════════════
# 2. CSS PERSONALIZADO (leve, sem alterar o tema Streamlit)
# ══════════════════════════════════════════════════════════════════════════════
st.markdown(
    """
    <style>
        /* Cabeçalho da sidebar */
        [data-testid="stSidebar"] h1 { font-size: 1.3rem; }

        /* Cartões de métricas com borda sutil */
        [data-testid="metric-container"] {
            background-color: rgba(28, 131, 225, 0.05);
            border: 1px solid rgba(28, 131, 225, 0.2);
            border-radius: 8px;
            padding: 10px 16px;
        }

        /* Destaque nos labels dos formulários */
        label { font-weight: 500; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ══════════════════════════════════════════════════════════════════════════════
# 3. MENU LATERAL (Sidebar)
#    st.sidebar.radio retorna a string da opção selecionada.
#    O resto do código usa essa string como chave para renderizar a página certa.
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.title("🏥 Gestão em Saúde")
    st.caption("Dashboard — 1º Semestre")
    st.markdown("---")

    pagina = st.radio(
        "Navegação",
        options=[
            "📊 Dashboard Analítico",
            "📋 Cadastros",
            "👥 Pacientes & Profissionais",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.caption(
        "💡 **Dica:** Cadastre pacientes e profissionais antes de criar consultas."
    )


# ══════════════════════════════════════════════════════════════════════════════
# 4. PÁGINA: DASHBOARD ANALÍTICO
#    Consome: rules.saldo_financeiro(), rules.taxa_cancelamento_glosa(),
#             rules.total_consultas_por_tipo(), rules.total_consultas_por_status(),
#             rules.receita_por_tipo_consulta(), rules.ticket_medio_por_tipo(),
#             rules.identificar_gargalos()
# ══════════════════════════════════════════════════════════════════════════════
if pagina == "📊 Dashboard Analítico":

    st.title("📊 Dashboard Analítico")
    st.caption("Visão geral financeira e operacional da clínica em tempo real.")
    st.markdown("---")

    # ── 4.1 Busca os dados do back-end UMA VEZ ──────────────────────────────
    # Cada função aqui corresponde exatamente ao que o dashboard.py antigo
    # imprimia no terminal. Streamlit apenas exibe de forma visual.
    saldo    = rules.saldo_financeiro()         # receita, custo_estimado, saldo
    taxas    = rules.taxa_cancelamento_glosa()  # cancelamento, glosa, total_consultas
    dist     = rules.total_consultas_por_tipo() # {SUS: N, Particular: N, Convenio: N}
    status_c = rules.total_consultas_por_status()
    rec_tipo = rules.receita_por_tipo_consulta()
    ticket   = rules.ticket_medio_por_tipo()
    gargalos = rules.identificar_gargalos()

    # ── 4.2 Linha de KPIs com st.metric() ───────────────────────────────────
    # st.metric(label, value, delta) — "delta" mostra seta para cima/baixo
    st.subheader("💰 Indicadores Financeiros")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Receita Total Recebida",
            value=f"R$ {saldo['receita']:,.2f}",
        )
    with col2:
        st.metric(
            label="Custo Administrativo Estimado",
            value=f"R$ {saldo['custo_estimado']:,.2f}",
            help="R$ 25,00 por consulta cancelada ou glosada (conforme definido em rules.py).",
        )
    with col3:
        # delta_color="normal" → verde se positivo, vermelho se negativo
        st.metric(
            label="Saldo Financeiro Estimado",
            value=f"R$ {saldo['saldo']:,.2f}",
            delta=f"{'▲' if saldo['saldo'] >= 0 else '▼'} R$ {abs(saldo['saldo']):.2f}",
            delta_color="normal" if saldo["saldo"] >= 0 else "inverse",
        )

    st.markdown("")

    col4, col5, col6 = st.columns(3)
    with col4:
        st.metric(
            label="Total de Consultas",
            value=taxas["total_consultas"],
        )
    with col5:
        # delta_color="inverse" → vermelho se valor alto (situação ruim)
        st.metric(
            label="❌ Taxa de Cancelamento",
            value=f"{taxas['cancelamento']:.1f}%",
            delta=f"{taxas['cancelamento']:.1f}% das consultas",
            delta_color="inverse",
        )
    with col6:
        st.metric(
            label="⚠️ Taxa de Glosa",
            value=f"{taxas['glosa']:.1f}%",
            delta=f"{taxas['glosa']:.1f}% das consultas",
            delta_color="inverse",
        )

    st.markdown("---")

    # ── 4.3 Gráficos com st.bar_chart() ─────────────────────────────────────
    # st.bar_chart() aceita um DataFrame pandas com o índice como eixo X.
    # Isso substitui os gráficos de "#" do dashboard.py original.

    col_grafico1, col_grafico2 = st.columns(2)

    with col_grafico1:
        st.subheader("📈 Volume por Tipo de Consulta")
        if dist:
            # Garante que todos os tipos apareçam, mesmo que com zero
            todos_tipos = {t: dist.get(t, 0) for t in models.TIPOS_CONSULTA}
            df_tipo = pd.DataFrame(
                list(todos_tipos.items()), columns=["Tipo", "Quantidade"]
            ).set_index("Tipo")
            st.bar_chart(df_tipo, color="#1c83e1")
        else:
            st.info("Nenhuma consulta cadastrada ainda.")

    with col_grafico2:
        st.subheader("📊 Consultas por Status")
        if status_c:
            df_status = pd.DataFrame(
                list(status_c.items()), columns=["Status", "Quantidade"]
            ).set_index("Status")
            st.bar_chart(df_status, color="#0e9e6b")
        else:
            st.info("Nenhuma consulta cadastrada ainda.")

    st.markdown("---")

    # ── 4.4 Receita e Ticket Médio por Tipo ─────────────────────────────────
    st.subheader("💵 Receita e Ticket Médio por Tipo")

    tem_receita = any(v > 0 for v in rec_tipo.values())
    if tem_receita:
        col_a, col_b = st.columns([2, 1])
        with col_a:
            df_receita = pd.DataFrame(
                list(rec_tipo.items()), columns=["Tipo", "Receita (R$)"]
            ).set_index("Tipo")
            st.bar_chart(df_receita, color="#f4b942")
        with col_b:
            st.markdown("**Detalhamento por tipo:**")
            rows = [
                {
                    "Tipo": tipo,
                    "Receita": f"R$ {rec_tipo[tipo]:,.2f}",
                    "Ticket Médio": f"R$ {ticket[tipo]:,.2f}",
                }
                for tipo in models.TIPOS_CONSULTA
            ]
            st.dataframe(
                pd.DataFrame(rows).set_index("Tipo"),
                use_container_width=True,
            )
    else:
        st.info(
            "Nenhum pagamento registrado ainda. "
            "Vá em **Cadastros → Pagamento** para registrar receitas."
        )

    st.markdown("---")

    # ── 4.5 Relatório de Gargalos com st.warning() / st.success() ───────────
    # Substitui o gerar_relatorio_gargalos() do dashboard.py antigo.
    # Usa st.warning() para alertas e st.success() / st.info() quando ok.
    st.subheader("🔍 Análise de Gargalos Administrativos")

    for gargalo in gargalos:
        sem_problema = (
            "Nenhum gargalo" in gargalo or "Não há consultas" in gargalo
        )
        if sem_problema:
            st.success(f"✅ {gargalo}")
        else:
            st.warning(f"⚠️ {gargalo}")


# ══════════════════════════════════════════════════════════════════════════════
# 5. PÁGINA: CADASTROS
#    Consome: services.cadastrar_paciente(), services.cadastrar_profissional(),
#             services.cadastrar_consulta(), services.cadastrar_pagamento(),
#             services.listar_pacientes(), services.listar_profissionais(),
#             services.listar_consultas(), services.atualizar_status_consulta()
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "📋 Cadastros":

    st.title("📋 Cadastros")
    st.caption("Use as abas abaixo para cadastrar ou gerenciar registros.")
    st.markdown("---")

    # st.tabs() cria abas horizontais — cada uma é uma "tela" dentro da página.
    aba_pac, aba_prof, aba_cons, aba_pag, aba_lista = st.tabs([
        "➕ Paciente",
        "➕ Profissional",
        "➕ Consulta",
        "💳 Pagamento",
        "📋 Listar & Atualizar",
    ])

    # ── 5.1 ABA: Novo Paciente ───────────────────────────────────────────────
    with aba_pac:
        st.subheader("Cadastrar Novo Paciente")
        st.markdown(
            "Preencha os dados abaixo. "
            "Apenas o **nome** é obrigatório — CPF e convênio são opcionais."
        )

        # st.form() agrupa inputs e só dispara o back-end no clique de submit.
        # Isso evita que o Streamlit reexecute o script a cada tecla digitada.
        with st.form("form_paciente", clear_on_submit=True):
            nome_pac     = st.text_input("Nome do Paciente *")
            cpf_pac      = st.text_input("CPF", placeholder="000.000.000-00")
            convenio_pac = st.text_input("Convênio", value="Nenhum")
            submit_pac   = st.form_submit_button("💾 Cadastrar Paciente", use_container_width=True)

        # Validação e chamada ao services.py APÓS o submit
        if submit_pac:
            if not nome_pac.strip():
                st.error("❌ O nome do paciente é obrigatório.")
            else:
                resultado = services.cadastrar_paciente(nome_pac, cpf_pac, convenio_pac)
                if resultado:
                    st.success(
                        f"✅ Paciente **{resultado['nome']}** cadastrado com ID **{resultado['id']}**!"
                    )
                else:
                    st.error("Erro ao cadastrar paciente. Verifique os dados e tente novamente.")

    # ── 5.2 ABA: Novo Profissional ───────────────────────────────────────────
    with aba_prof:
        st.subheader("Cadastrar Novo Profissional de Saúde")
        st.markdown("Nome e especialidade são obrigatórios. O registro (CRM/COREN) é opcional.")

        with st.form("form_profissional", clear_on_submit=True):
            nome_prof        = st.text_input("Nome do Profissional *")
            especialidade_pf = st.text_input("Especialidade *", placeholder="Ex: Cardiologia, Enfermagem...")
            registro_pf      = st.text_input("CRM / COREN", placeholder="Ex: CRM-SP 123456")
            submit_prof      = st.form_submit_button("💾 Cadastrar Profissional", use_container_width=True)

        if submit_prof:
            if not nome_prof.strip():
                st.error("❌ O nome do profissional é obrigatório.")
            elif not especialidade_pf.strip():
                st.error("❌ A especialidade é obrigatória.")
            else:
                resultado = services.cadastrar_profissional(nome_prof, especialidade_pf, registro_pf)
                if resultado:
                    st.success(
                        f"✅ Profissional **{resultado['nome']}** cadastrado com ID **{resultado['id']}**!"
                    )
                else:
                    st.error("Erro ao cadastrar profissional. Verifique os dados.")

    # ── 5.3 ABA: Nova Consulta ───────────────────────────────────────────────
    with aba_cons:
        st.subheader("Cadastrar Nova Consulta")

        # Carrega as listas ANTES do formulário para popular os selectboxes
        pacientes_lista      = services.listar_pacientes()
        profissionais_lista  = services.listar_profissionais()

        if not pacientes_lista:
            st.warning("⚠️ Nenhum paciente cadastrado. Vá para a aba **Paciente** primeiro.")
        elif not profissionais_lista:
            st.warning("⚠️ Nenhum profissional cadastrado. Vá para a aba **Profissional** primeiro.")
        else:
            # Monta dicionários {texto exibido: id} para os selectboxes
            opc_pac  = {f"[ID {p['id']}] {p['nome']}": p["id"] for p in pacientes_lista}
            opc_prof = {
                f"[ID {p['id']}] {p['nome']} — {p['especialidade']}": p["id"]
                for p in profissionais_lista
            }

            with st.form("form_consulta", clear_on_submit=True):
                sel_pac    = st.selectbox("Paciente *", options=list(opc_pac.keys()))
                sel_prof   = st.selectbox("Profissional *", options=list(opc_prof.keys()))

                col_tipo, col_status = st.columns(2)
                with col_tipo:
                    tipo_cons = st.selectbox(
                        "Tipo de Consulta *",
                        options=models.TIPOS_CONSULTA,  # ["SUS", "Particular", "Convenio"]
                    )
                with col_status:
                    status_cons = st.selectbox(
                        "Status Inicial",
                        options=models.STATUS_CONSULTA,  # ["Realizada", "Cancelada", "Glosada", "Agendada"]
                        index=3,  # "Agendada" é o padrão (índice 3 na lista do models.py)
                    )

                # st.date_input retorna um objeto datetime.date
                # services.py espera string "DD/MM/AAAA" → convertemos com strftime
                data_cons  = st.date_input("Data da Consulta *", value=date.today())
                submit_c   = st.form_submit_button("💾 Cadastrar Consulta", use_container_width=True)

            if submit_c:
                id_pac_sel   = opc_pac[sel_pac]
                id_prof_sel  = opc_prof[sel_prof]
                data_fmt     = data_cons.strftime("%d/%m/%Y")  # converte para o formato do back-end

                resultado = services.cadastrar_consulta(
                    id_pac_sel, id_prof_sel, tipo_cons, data_fmt, status_cons
                )
                if resultado:
                    st.success(f"✅ Consulta **#{resultado['id']}** cadastrada com sucesso!")
                    with st.expander("Ver detalhes do registro criado"):
                        st.json(resultado)
                else:
                    st.error("Erro ao cadastrar consulta. Verifique os dados.")

    # ── 5.4 ABA: Novo Pagamento ──────────────────────────────────────────────
    with aba_pag:
        st.subheader("Registrar Pagamento")

        consultas_pag = services.listar_consultas()
        if not consultas_pag:
            st.warning("⚠️ Nenhuma consulta cadastrada. Cadastre uma consulta primeiro.")
        else:
            # Formata as opções do selectbox de forma legível
            opc_cons = {
                f"[#{c['id']}] Pac.{c['id_paciente']} | {c['tipo']} | {c['data']} | {c['status']}": c["id"]
                for c in consultas_pag
            }

            with st.form("form_pagamento", clear_on_submit=True):
                sel_cons    = st.selectbox("Consulta vinculada *", options=list(opc_cons.keys()))
                valor_pag   = st.number_input(
                    "Valor (R$) *",
                    min_value=0.0,
                    step=10.0,
                    format="%.2f",
                )
                forma_pag   = st.selectbox(
                    "Forma de Pagamento *",
                    options=["Dinheiro", "Cartão de Débito", "Cartão de Crédito", "PIX", "Convênio"],
                )
                data_pag    = st.date_input("Data do Pagamento *", value=date.today())
                submit_pag  = st.form_submit_button("💾 Registrar Pagamento", use_container_width=True)

            if submit_pag:
                if valor_pag <= 0:
                    st.error("❌ O valor do pagamento deve ser maior que zero.")
                else:
                    id_cons_sel = opc_cons[sel_cons]
                    data_pag_fmt = data_pag.strftime("%d/%m/%Y")

                    resultado = services.cadastrar_pagamento(
                        id_cons_sel, valor_pag, forma_pag, data_pag_fmt
                    )
                    if resultado:
                        st.success(
                            f"✅ Pagamento de **R$ {float(resultado['valor']):.2f}** "
                            f"via {forma_pag} registrado!"
                        )
                    else:
                        st.error("Erro ao registrar pagamento. Verifique os dados.")

    # ── 5.5 ABA: Listar Consultas & Atualizar Status ─────────────────────────
    with aba_lista:
        st.subheader("Consultas Cadastradas")
        st.markdown("Filtre, visualize e atualize o status das consultas.")

        # Filtros acima da tabela
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            filtro_tipo = st.selectbox(
                "Filtrar por Tipo",
                options=["Todos"] + models.TIPOS_CONSULTA,
                key="filtro_tipo_lista",
            )
        with col_f2:
            filtro_status = st.selectbox(
                "Filtrar por Status",
                options=["Todos"] + models.STATUS_CONSULTA,
                key="filtro_status_lista",
            )

        tipo_p   = None if filtro_tipo   == "Todos" else filtro_tipo
        status_p = None if filtro_status == "Todos" else filtro_status

        # Chama services.listar_consultas() com os filtros escolhidos pelo usuário
        consultas_filtradas = services.listar_consultas(tipo=tipo_p, status=status_p)

        if consultas_filtradas:
            # st.dataframe() renderiza a lista de dicionários como tabela interativa
            df_cons = pd.DataFrame(consultas_filtradas)
            df_cons.columns = ["ID", "ID Paciente", "ID Profissional", "Tipo", "Data", "Status"]
            st.dataframe(df_cons, use_container_width=True, hide_index=True)
            st.caption(f"🔎 {len(consultas_filtradas)} consulta(s) encontrada(s).")

            # ── Atualizar Status ──────────────────────────────────────────────
            st.markdown("---")
            st.subheader("🔄 Atualizar Status de Consulta")

            ids_disp = [str(c["id"]) for c in consultas_filtradas]
            with st.form("form_atualizar_status"):
                col_id, col_ns = st.columns(2)
                with col_id:
                    id_upd = st.selectbox("ID da Consulta", options=ids_disp)
                with col_ns:
                    novo_status = st.selectbox("Novo Status", options=models.STATUS_CONSULTA)
                submit_upd = st.form_submit_button("🔄 Atualizar Status", use_container_width=True)

            if submit_upd:
                ok = services.atualizar_status_consulta(id_upd, novo_status)
                if ok:
                    st.success(
                        f"✅ Status da consulta **#{id_upd}** atualizado para **{novo_status}**!"
                    )
                    # st.rerun() força o Streamlit a reexecutar o script,
                    # atualizando a tabela imediatamente na tela.
                    st.rerun()
                else:
                    st.error("Erro ao atualizar o status. Consulta não encontrada.")
        else:
            st.info("Nenhuma consulta encontrada para o filtro selecionado.")


# ══════════════════════════════════════════════════════════════════════════════
# 6. PÁGINA: PACIENTES & PROFISSIONAIS
#    Consome: services.listar_pacientes(), services.listar_profissionais(),
#             services.buscar_paciente(), services.buscar_profissional()
# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "👥 Pacientes & Profissionais":

    st.title("👥 Pacientes & Profissionais")
    st.caption("Consulte e pesquise os cadastros do sistema.")
    st.markdown("---")

    aba_pacs, aba_profs, aba_pgtos = st.tabs([
        "🧑 Pacientes",
        "👨‍⚕️ Profissionais",
        "💳 Pagamentos",
    ])

    # ── 6.1 ABA: Pacientes ───────────────────────────────────────────────────
    with aba_pacs:
        st.subheader("Pacientes Cadastrados")
        pacientes_all = services.listar_pacientes()

        if pacientes_all:
            df_pac = pd.DataFrame(pacientes_all)
            df_pac.columns = ["ID", "Nome", "CPF", "Convênio"]
            st.dataframe(df_pac, use_container_width=True, hide_index=True)
            st.caption(f"Total: **{len(pacientes_all)}** paciente(s) cadastrado(s).")

            st.markdown("---")
            st.subheader("🔍 Buscar Paciente")
            st.markdown("A busca aceita nome (parcial), CPF exato ou ID.")

            termo_pac = st.text_input(
                "Digite nome, CPF ou ID do paciente",
                placeholder="Ex: Maria, 123.456.789-00 ou 3",
                key="busca_paciente",
            )
            # A busca é acionada a cada caractere digitado (comportamento
            # live do Streamlit, sem necessidade de botão "Pesquisar").
            if termo_pac.strip():
                resultados_pac = services.buscar_paciente(termo_pac)
                if resultados_pac:
                    st.success(f"{len(resultados_pac)} resultado(s) encontrado(s):")
                    st.dataframe(
                        pd.DataFrame(resultados_pac),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.info("Nenhum paciente encontrado para esse termo.")
        else:
            st.info(
                "Nenhum paciente cadastrado ainda. "
                "Vá em **Cadastros → Paciente** para começar."
            )

    # ── 6.2 ABA: Profissionais ───────────────────────────────────────────────
    with aba_profs:
        st.subheader("Profissionais Cadastrados")
        profissionais_all = services.listar_profissionais()

        if profissionais_all:
            df_prof = pd.DataFrame(profissionais_all)
            df_prof.columns = ["ID", "Nome", "Especialidade", "Registro"]
            st.dataframe(df_prof, use_container_width=True, hide_index=True)
            st.caption(f"Total: **{len(profissionais_all)}** profissional(is) cadastrado(s).")

            st.markdown("---")
            st.subheader("🔍 Buscar Profissional")
            termo_prof = st.text_input(
                "Digite nome, especialidade ou ID",
                placeholder="Ex: Silva, Cardiologia ou 2",
                key="busca_profissional",
            )
            if termo_prof.strip():
                resultados_prof = services.buscar_profissional(termo_prof)
                if resultados_prof:
                    st.success(f"{len(resultados_prof)} resultado(s) encontrado(s):")
                    st.dataframe(
                        pd.DataFrame(resultados_prof),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.info("Nenhum profissional encontrado para esse termo.")
        else:
            st.info(
                "Nenhum profissional cadastrado ainda. "
                "Vá em **Cadastros → Profissional** para começar."
            )

    # ── 6.3 ABA: Pagamentos ──────────────────────────────────────────────────
    with aba_pgtos:
        st.subheader("Pagamentos Registrados")
        pagamentos_all = services.listar_pagamentos()

        if pagamentos_all:
            df_pag = pd.DataFrame(pagamentos_all)
            df_pag.columns = ["ID", "ID Consulta", "Valor (R$)", "Forma", "Data Pagamento"]
            # Converte coluna de valor para float para exibição mais legível
            df_pag["Valor (R$)"] = df_pag["Valor (R$)"].astype(float)
            st.dataframe(df_pag, use_container_width=True, hide_index=True)

            total_pago = sum(float(p["valor"]) for p in pagamentos_all)
            st.caption(
                f"Total: **{len(pagamentos_all)}** pagamento(s) | "
                f"Soma: **R$ {total_pago:,.2f}**"
            )
        else:
            st.info(
                "Nenhum pagamento registrado ainda. "
                "Vá em **Cadastros → Pagamento** para registrar."
            )
