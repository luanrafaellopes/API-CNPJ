# 🚀 Consultor de CNPJs em Massa 🏢

Uma aplicação web desenvolvida com Streamlit para consultar dados de múltiplos CNPJs de forma rápida e robusta, utilizando um sistema de cascata com as principais APIs públicas do Brasil.

O objetivo desta ferramenta é simplificar o processo de enriquecimento de dados cadastrais, permitindo que o usuário cole uma lista de CNPJs e obtenha um arquivo CSV estruturado como resultado.

## ✨ Funcionalidades

* **Interface Web Intuitiva:** Interface limpa e amigável criada com Streamlit. Não é necessário usar o terminal para as consultas.
* **Consulta em Massa:** Permite colar uma lista de CNPJs, um por linha, para processamento em lote.
* **Sistema de Fallback Robusto:** Utiliza três APIs em cascata. Se a primeira falhar ou não encontrar o dado, o sistema tenta automaticamente a segunda, e depois a terceira, garantindo a maior taxa de sucesso possível.
* **Feedback em Tempo Real:** Uma barra de progresso informa o status da consulta, ideal para listas longas.
* **Visualização e Download:** Os resultados são exibidos em uma tabela na própria página e podem ser baixados com um único clique em formato `.csv`.

---

## 🛠️ Tecnologias Utilizadas

* **Python 3**
* **Streamlit:** Para a criação da interface web interativa.
* **Pandas:** Para a manipulação dos dados e estruturação da tabela final.
* **Requests:** Para realizar as chamadas HTTP para as APIs.
* **APIs de Dados:**
    1.  [BrasilAPI](https://brasilapi.com.br/)
    2.  [Minha Receita API](https://minhareceita.org/)
    3.  [OpenCNPJ API](https://www.opencnpj.org/)

---

## ⚙️ Como Executar o Projeto

Siga os passos abaixo para executar a aplicação em sua máquina local.

### Pré-requisitos

* [Python 3.8+](https://www.python.org/downloads/) instalado.
* `pip` (gerenciador de pacotes do Python).

### Passos para Instalação

1.  **Clone o repositório:**
    ```bash
    git clone [https://github.com/seu-usuario/seu-repositorio.git](https://github.com/seu-usuario/seu-repositorio.git)
    ```

2.  **Navegue até a pasta do projeto:**
    ```bash
    cd seu-repositorio
    ```

3.  **Crie e ative um ambiente virtual (altamente recomendado):**
    ```bash
    # Para Windows
    python -m venv venv
    .\venv\Scripts\activate

    # Para macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

4.  **Instale as dependências necessárias:**
    ```bash
    pip install -r requirements.txt
    ```

5.  **Execute a aplicação Streamlit:**
    ```bash
    streamlit run app.py
    ```

Após executar o último comando, uma nova aba será aberta em seu navegador com a aplicação pronta para uso!

---

## 👤 Desenvolvido por
* **[Luan R.](https://www.linkedin.com/in/luanrafaellopes/)**