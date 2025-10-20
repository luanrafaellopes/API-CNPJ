import requests
import pandas as pd
import sys

# --- FUNÇÕES DE PARSE (Extração de Dados) ---


def _parse_brasilapi_data(data: dict) -> dict:
    """Extrai e organiza dados da BrasilAPI."""
    return {
        "CNPJ": data.get("cnpj"),
        "razao_social": data.get("razao_social"),
        "UF": data.get("uf"),
        "bairro": data.get("bairro"),
        "numero": data.get("numero"),
        "municipio": data.get("municipio"),
        "logradouro": data.get("logradouro"),
        "codigo_municipio": data.get("codigo_municipio"),
        "fonte_api": "BrasilAPI"
    }


def _parse_minhareceita_data(data: dict) -> dict:
    """Extrai e organiza dados da Minha Receita API."""
    return {
        "CNPJ": data.get("cnpj"),
        "razao_social": data.get("razao_social"),
        "UF": data.get("uf"),
        "bairro": data.get("bairro"),
        "numero": data.get("numero"),
        "municipio": data.get("municipio"),
        "logradouro": data.get("logradouro"),
        "codigo_municipio": data.get("codigo_municipio"),
        "fonte_api": "MinhaReceitaAPI"
    }

# Função de parse para a OpenCNPJ API ---


def _parse_opencnpj_data(data: dict) -> dict:
    """Extrai e organiza dados da OpenCNPJ API."""
    return {
        "CNPJ": data.get("cnpj"),
        "razao_social": data.get("razao_social"),
        "UF": data.get("uf"),
        "bairro": data.get("bairro"),
        "numero": data.get("numero"),
        "municipio": data.get("municipio"),
        "logradouro": data.get("logradouro"),
        # <--- Este campo não existe na API, então definimos como Nulo/Vazio
        "codigo_municipio": None,
        "fonte_api": "OpenCNPJAPI"
    }
# --- FIM DAS FUNÇÕES DE PARSE ---


def consultar_cnpjs_em_cascata(lista_de_cnpjs: list) -> pd.DataFrame:
    """
    Consulta uma lista de CNPJs usando três APIs em cascata para máxima robustez.
    """
    # URLs das APIs em ordem de prioridade
    apis = [
        {"nome": "BrasilAPI", "url": "https://brasilapi.com.br/api/cnpj/v1/",
            "parser": _parse_brasilapi_data},
        {"nome": "MinhaReceitaAPI", "url": "https://minhareceita.org/api/cnpj/",
            "parser": _parse_minhareceita_data},
        {"nome": "OpenCNPJAPI", "url": "https://api.opencnpj.org/",
            "parser": _parse_opencnpj_data}  # <--- NOVO
    ]

    dados_coletados = []
    colunas = [
        "CNPJ", "razao_social", "UF", "bairro", "numero", "municipio",
        "logradouro", "codigo_municipio", "fonte_api"
    ]

    print(
        f"\nIniciando a consulta de {len(lista_de_cnpjs)} CNPJs com 3 fontes de API...")

    for cnpj in lista_de_cnpjs:
        sucesso = False
        for api in apis:
            try:
                url = f"{api['url']}{cnpj}"
                response = requests.get(url, timeout=15)

                if response.status_code == 200:
                    dados_coletados.append(api['parser'](response.json()))
                    print(
                        f"✅ ({api['nome']}) Sucesso ao consultar o CNPJ: {cnpj}")
                    sucesso = True
                    break  # Se obteve sucesso, interrompe o loop e vai para o próximo CNPJ
                else:
                    print(
                        f"⚠️ ({api['nome']}) Falhou para o CNPJ: {cnpj} - Status: {response.status_code}.")

            except requests.exceptions.RequestException as e:
                print(
                    f"⚠️ ({api['nome']}) Erro de conexão para o CNPJ: {cnpj} - Erro: {e}.")

        if not sucesso:
            print(
                f"❌ (Todas as APIs) Falharam para o CNPJ: {cnpj}. Nenhum dado foi coletado.")

        # Adiciona um "espaçamento" no log para facilitar a leitura
        print("-" * 20)

    df = pd.DataFrame(dados_coletados, columns=colunas)
    return df

# --- INÍCIO DO PROGRAMA ---


nome_arquivo_entrada = 'cnpjs.txt'
cnpjs_para_consultar = []

try:
    with open(nome_arquivo_entrada, 'r', encoding='utf-8') as f:
        cnpjs_para_consultar = [line.strip() for line in f if line.strip()]

    print(
        f"ℹ️ Arquivo '{nome_arquivo_entrada}' lido com sucesso. {len(cnpjs_para_consultar)} CNPJs encontrados.")

    if not cnpjs_para_consultar:
        print(f"⚠️ Atenção: O arquivo '{nome_arquivo_entrada}' está vazio.")
        sys.exit()

except FileNotFoundError:
    print(f"❌ ERRO: O arquivo '{nome_arquivo_entrada}' não foi encontrado.")
    print("Por favor, crie este arquivo na mesma pasta do script e adicione os CNPJs, um por linha.")
    sys.exit()

# Chama a nova função com a lógica de cascata
tabela_resultados = consultar_cnpjs_em_cascata(cnpjs_para_consultar)

if not tabela_resultados.empty:
    print("\n--- Tabela de Resultados ---")
    print(tabela_resultados)

    tabela_resultados.to_csv("resultados_cnpj.csv",
                             index=False, sep=';', encoding='utf-8-sig')
    tabela_resultados.to_excel("resultados_cnpj.xlsx", index=False)
    print("\nOs resultados foram salvos em 'resultados_cnpj.csv' e 'resultados_cnpj.xlsx'")
else:
    print("\nNenhuma consulta foi bem-sucedida. Nenhum arquivo de resultado foi gerado.")
