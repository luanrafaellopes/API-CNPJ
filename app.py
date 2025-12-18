import streamlit as st
import pandas as pd
import requests

# --- DICIONÁRIO DE MAPEAMENTO (UX: Nomes amigáveis vs Chaves Técnicas) ---
OPCOES_COLUNAS = {
    "Razão Social": "razao_social",
    "Nome Fantasia": "nome_fantasia",
    "Situação Cadastral": "situacao_cadastral",
    "Data Início Atividade": "data_inicio",
    "CNAE Principal": "cnae_codigo",
    "CNAE Descrição": "cnae_desc",
    "Sócios (QSA)": "socios",
    "Capital Social": "capital_social",
    "E-mail": "email",
    "Telefone": "telefone",
    "Natureza Jurídica": "natureza_juridica",
    "Porte": "porte",
    "Logradouro": "logradouro",
    "Número": "numero",
    "Complemento": "complemento",
    "Bairro": "bairro",
    "Município": "municipio",
    "UF": "uf",
    "CEP": "cep",
    "Código IBGE (Município)": "ibge",
    "Optante Simples": "is_simples",
    "Optante MEI": "is_mei",
    "Fonte da API": "fonte_api"
}

# --- FUNÇÕES DE PROCESSAMENTO (Parsers) ---


def _formatar_socios(qsa_list):
    """Transforma a lista de sócios em uma string separada por ponto e vírgula."""
    if not qsa_list:
        return ""
    return "; ".join([socio.get("nome_socio", "") for socio in qsa_list if socio.get("nome_socio")])


def _parse_brasilapi_data(data: dict) -> dict:
    return {
        "cnpj": data.get("cnpj"),
        "razao_social": data.get("razao_social"),
        "nome_fantasia": data.get("nome_fantasia"),
        "situacao_cadastral": data.get("descricao_situacao_cadastral"),
        "data_inicio": data.get("data_inicio_atividade"),
        "cnae_codigo": data.get("cnae_fiscal"),
        "cnae_desc": data.get("cnae_fiscal_descricao"),
        "socios": _formatar_socios(data.get("qsa")),
        "capital_social": data.get("capital_social"),
        "email": data.get("email"),
        "telefone": f"({data.get('ddd_telefone_1', '')[:2]}) {data.get('ddd_telefone_1', '')[2:]}" if data.get('ddd_telefone_1') else "",
        "natureza_juridica": data.get("natureza_juridica"),
        "porte": data.get("porte"),
        "logradouro": data.get("logradouro"),
        "numero": data.get("numero"),
        "complemento": data.get("complemento"),
        "bairro": data.get("bairro"),
        "municipio": data.get("municipio"),
        "uf": data.get("uf"),
        "cep": data.get("cep"),
        "ibge": data.get("codigo_municipio_ibge"),
        "is_simples": data.get("opcao_pelo_simples"),
        "is_mei": data.get("opcao_pelo_mei"),
        "fonte_api": "BrasilAPI"
    }


def _parse_minhareceita_data(data: dict) -> dict:
    return {
        "cnpj": data.get("cnpj"),
        "razao_social": data.get("razao_social"),
        "nome_fantasia": data.get("nome_fantasia"),
        "situacao_cadastral": data.get("descricao_situacao_cadastral"),
        "data_inicio": data.get("data_inicio_atividade"),
        "cnae_codigo": data.get("cnae_fiscal"),
        "cnae_desc": data.get("cnae_fiscal_descricao"),
        "socios": _formatar_socios(data.get("qsa")),
        "capital_social": data.get("capital_social"),
        "email": data.get("email"),  # MinhaReceita costuma ter chave similar
        "telefone": data.get("ddd_telefone_1"),
        "natureza_juridica": data.get("natureza_juridica"),
        "porte": data.get("porte"),
        "logradouro": data.get("logradouro"),
        "numero": data.get("numero"),
        "complemento": data.get("complemento"),
        "bairro": data.get("bairro"),
        "municipio": data.get("municipio"),
        "uf": data.get("uf"),
        "cep": data.get("cep"),
        "ibge": data.get("codigo_municipio_ibge"),
        "is_simples": data.get("opcao_pelo_simples"),
        "is_mei": data.get("opcao_pelo_mei"),
        "fonte_api": "MinhaReceitaAPI"
    }


def _parse_opencnpj_data(data: dict) -> dict:
    # Formatação de telefone específica para OpenCNPJ que envia lista
    tel_list = data.get("telefones", [])
    tel_str = f"({tel_list[0].get('ddd')}) {tel_list[0].get('numero')}" if tel_list else ""

    return {
        "cnpj": data.get("cnpj"),
        "razao_social": data.get("razao_social"),
        "nome_fantasia": data.get("nome_fantasia"),
        "situacao_cadastral": data.get("situacao_cadastral"),
        "data_inicio": data.get("data_inicio_atividade"),
        "cnae_codigo": data.get("cnae_principal"),
        "cnae_desc": "",  # Nem sempre disponível separadamente
        "socios": _formatar_socios(data.get("QSA")),
        "capital_social": data.get("capital_social"),
        "email": data.get("email"),
        "telefone": tel_str,
        "natureza_juridica": data.get("natureza_juridica"),
        "porte": data.get("porte_empresa"),
        "logradouro": data.get("logradouro"),
        "numero": data.get("numero"),
        "complemento": data.get("complemento"),
        "bairro": data.get("bairro"),
        "municipio": data.get("municipio"),
        "uf": data.get("uf"),
        "cep": data.get("cep"),
        "ibge": None,  # Não disponível no JSON exemplo
        "is_simples": data.get("opcao_simples"),
        "is_mei": data.get("opcao_mei"),
        "fonte_api": "OpenCNPJAPI"
    }

# --- LÓGICA DE EXECUÇÃO ---


def consultar_cnpjs_em_cascata(lista_de_cnpjs: list, colunas_selecionadas: list) -> pd.DataFrame:
    apis = [
        {"nome": "BrasilAPI", "url": "https://brasilapi.com.br/api/cnpj/v1/",
            "parser": _parse_brasilapi_data},
        {"nome": "MinhaReceitaAPI", "url": "https://minhareceita.org/api/cnpj/",
            "parser": _parse_minhareceita_data},
        {"nome": "OpenCNPJAPI", "url": "https://api.opencnpj.org/",
            "parser": _parse_opencnpj_data}
    ]

    dados_totais = []
    total_cnpjs = len(lista_de_cnpjs)
    progress_bar = st.progress(0)

    for i, cnpj in enumerate(lista_de_cnpjs):
        limpo_cnpj = "".join(filter(str.isdigit, cnpj))
        sucesso = False

        for api in apis:
            try:
                url = f"{api['url']}{limpo_cnpj}"
                response = requests.get(url, timeout=15)
                if response.status_code == 200:
                    dados_brutos = api['parser'](response.json())
                    # Filtra apenas o que o usuário escolheu
                    dados_filtrados = {"CNPJ": cnpj}
                    for label, chave_tecnica in OPCOES_COLUNAS.items():
                        if label in colunas_selecionadas:
                            dados_filtrados[label] = dados_brutos.get(
                                chave_tecnica)

                    dados_totais.append(dados_filtrados)
                    sucesso = True
                    break
            except Exception:
                continue
        progress_bar.progress((i + 1) / total_cnpjs)

    return pd.DataFrame(dados_totais)

# --- INTERFACE STREAMLIT ---


st.set_page_config(page_title="Consultor Pro CNPJ",
                   page_icon="🏢", layout="wide")

st.title("🚀 Consultor de CNPJs em Massa")
st.markdown("Customize seu relatório e exporte tudo para CSV em segundos.")

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### 1. Lista de CNPJs")
    cnpjs_input = st.text_area(
        "Insira um CNPJ por linha:", height=300, placeholder="17.747.932/0001-03")

with col2:
    st.markdown("### 2. Personalize seu Relatório")
    colunas_escolhidas = st.multiselect(
        "Selecione as colunas que deseja extrair:",
        options=list(OPCOES_COLUNAS.keys()),
        default=["Razão Social", "Situação Cadastral",
                 "Município", "UF", "Telefone"]
    )
    st.info("💡 Novas colunas disponíveis: Sócios (QSA), Capital Social, IBGE e Optante Simples/MEI.")

st.divider()

if st.button("🚀 Iniciar Consulta em Massa", type="primary"):
    cnpjs_para_consultar = [line.strip()
                            for line in cnpjs_input.split('\n') if line.strip()]

    if not cnpjs_para_consultar:
        st.warning("⚠️ Insira pelo menos um CNPJ.")
    elif not colunas_escolhidas:
        st.warning("⚠️ Selecione pelo menos uma coluna.")
    else:
        with st.spinner("Processando..."):
            df_final = consultar_cnpjs_em_cascata(
                cnpjs_para_consultar, colunas_escolhidas)

        if not df_final.empty:
            st.success(f"✅ Concluído! {len(df_final)} registros processados.")
            st.dataframe(df_final, use_container_width=True)

            csv = df_final.to_csv(index=False, sep=';',
                                  encoding='utf-8-sig').encode('utf-8')
            st.download_button(label="📥 Baixar Planilha CSV", data=csv,
                               file_name='relatorio_fornecedores.csv', mime='text/csv')
        else:
            st.error("❌ Nenhuma informação encontrada.")

st.divider()
st.markdown(
    "Desenvolvido por: [Luan R.](https://www.linkedin.com/in/luanrafaellopes/)")
