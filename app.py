import streamlit as st
import pandas as pd
import requests


def _parse_brasilapi_data(data: dict) -> dict:
    """Extrai e organiza dados da BrasilAPI."""
    return {
        "CNPJ": data.get("cnpj"), "razao_social": data.get("razao_social"), "UF": data.get("uf"),
        "bairro": data.get("bairro"), "numero": data.get("numero"), "municipio": data.get("municipio"),
        "logradouro": data.get("logradouro"), "codigo_municipio": data.get("codigo_municipio"),
        "fonte_api": "BrasilAPI"
    }


def _parse_minhareceita_data(data: dict) -> dict:
    """Extrai e organiza dados da Minha Receita API."""
    return {
        "CNPJ": data.get("cnpj"), "razao_social": data.get("razao_social"), "UF": data.get("uf"),
        "bairro": data.get("bairro"), "numero": data.get("numero"), "municipio": data.get("municipio"),
        "logradouro": data.get("logradouro"), "codigo_municipio": data.get("codigo_municipio"),
        "fonte_api": "MinhaReceitaAPI"
    }


def _parse_opencnpj_data(data: dict) -> dict:
    """Extrai e organiza dados da OpenCNPJ API."""
    return {
        "CNPJ": data.get("cnpj"), "razao_social": data.get("razao_social"), "UF": data.get("uf"),
        "bairro": data.get("bairro"), "numero": data.get("numero"), "municipio": data.get("municipio"),
        "logradouro": data.get("logradouro"), "codigo_municipio": None,
        "fonte_api": "OpenCNPJAPI"
    }


def consultar_cnpjs_em_cascata(lista_de_cnpjs: list) -> pd.DataFrame:
    """Consulta uma lista de CNPJs usando três APIs em cascata."""
    apis = [
        {"nome": "BrasilAPI", "url": "https://brasilapi.com.br/api/cnpj/v1/",
            "parser": _parse_brasilapi_data},
        {"nome": "MinhaReceitaAPI", "url": "https://minhareceita.org/api/cnpj/",
            "parser": _parse_minhareceita_data},
        {"nome": "OpenCNPJAPI", "url": "https://api.opencnpj.org/",
            "parser": _parse_opencnpj_data}
    ]
    dados_coletados = []
    colunas = [
        "CNPJ", "razao_social", "UF", "bairro", "numero", "municipio",
        "logradouro", "codigo_municipio", "fonte_api"
    ]

    progress_bar = st.progress(0)
    total_cnpjs = len(lista_de_cnpjs)

    for i, cnpj in enumerate(lista_de_cnpjs):
        for api in apis:
            try:
                url = f"{api['url']}{cnpj}"
                response = requests.get(url, timeout=15)
                if response.status_code == 200:
                    dados_coletados.append(api['parser'](response.json()))
                    break
            except requests.exceptions.RequestException:
                continue
        progress_bar.progress((i + 1) / total_cnpjs)

    return pd.DataFrame(dados_coletados, columns=colunas)


st.set_page_config(page_title="Consultor de CNPJs", page_icon="🏢")

st.title("🏢 Consultor de CNPJs em Massa")
st.markdown(
    "Cole uma lista de CNPJs (um por linha) para consultar os dados e baixar o resultado em formato CSV.")

st.markdown("### 1. Insira os CNPJs")
cnpjs_input = st.text_area(
    "Cole os CNPJs aqui (apenas números, um por linha):",
    height=250,
    placeholder="17747932000103\n00000000000191\n05333159000102"
)

st.markdown("### 2. Inicie a Consulta")
if st.button("Consultar CNPJs", type="primary"):
    cnpjs_para_consultar = [line.strip()
                            for line in cnpjs_input.split('\n') if line.strip()]

    if not cnpjs_para_consultar:
        st.warning("Por favor, insira pelo menos um CNPJ na área de texto.")
    else:
        with st.spinner(f"Consultando {len(cnpjs_para_consultar)} CNPJs... Isso pode levar um tempo."):
            tabela_resultados = consultar_cnpjs_em_cascata(
                cnpjs_para_consultar)

        if not tabela_resultados.empty:
            st.success("Consulta finalizada com sucesso!")

            st.markdown("### 3. Visualize os Resultados")
            st.dataframe(tabela_resultados)

            st.markdown("### 4. Baixe o Arquivo")

            csv = tabela_resultados.to_csv(
                index=False, sep=';', encoding='utf-8-sig').encode('utf-8')

            st.download_button(
                label="📥 Baixar resultados em CSV",
                data=csv,
                file_name='resultados_cnpj.csv',
                mime='text/csv',
            )
            st.info(
                "Nota: O arquivo será salvo na sua pasta de 'Downloads' padrão do navegador.")
        else:
            st.error(
                "Nenhum dado foi encontrado para os CNPJs informados. Verifique os números e tente novamente.")


st.divider()
st.markdown(
    "Desenvolvido por: [Luan R.](https://www.linkedin.com/in/luanrafaellopes/)"
)
