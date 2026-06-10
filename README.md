# Automação RPA — ParaBank Bill Pay

Automação web em Python que lê pagamentos de uma planilha Excel, registra um usuário no portal demo [ParaBank](https://parabank.parasoft.com/parabank/), realiza login e processa cada pagamento via **Bill Pay**, gerando um relatório de execução.

**Teste técnico:** Desenvolvedor(a) RPA Júnior Python — Core AI Consultoria

---

## Autora

| | |
|---|---|
| **Nome** | Maria Fernanda Lira |
| **E-mail** | mariafernandalira072020@gmail.com |

---

## Pré-requisitos

- Python 3.10 ou superior
- Google Chrome instalado
- Conexão com a internet

---

## Instalação

```bash
# 1. Acesse a pasta do projeto
cd parabank-rpa

# 2. Crie o ambiente virtual
python -m venv venv

# 3. Instale as dependências (Windows — sem precisar ativar o venv)
venv\Scripts\python.exe -m pip install -r requirements.txt
```

> **Windows (PowerShell):** se `venv\Scripts\activate` der erro de política de execução, use sempre `venv\Scripts\python.exe` nos comandos abaixo, ou execute antes:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
> venv\Scripts\activate
> ```

---

## Como executar

```bash
# Windows (recomendado)
venv\Scripts\python.exe main.py

# Linux / Mac (com venv ativado)
python main.py
```

---

## Arquivos gerados

Ao final da execução, o arquivo `resultado_execucao.xlsx` é criado na raiz do projeto com o status de cada pagamento, incluindo mensagem retornada pelo portal e data/hora do processamento.

---

## Observação sobre a última linha da planilha

A última linha da planilha de entrada (`Central Office Rent`) possui propositalmente valores diferentes nos campos `account` e `verify_account` (`500600` e `999999`). Isso permite validar se a automação trata corretamente erros de validação do formulário Bill Pay.

**Resultado esperado:** 4 pagamentos com `SUCESSO` e 1 com `ERRO`.

---

## Estrutura do projeto

```
parabank-rpa/
├── main.py                              # Script principal (orquestração)
├── rpa_parabank.py                      # Automação Selenium (cadastro, login, pagamentos)
├── utils.py                             # Leitura de planilha, logs e saída
├── pagamentos_parabank_teste_rpa.xlsx   # Planilha de entrada
├── resultado_execucao.xlsx                # Relatório gerado após execução
├── requirements.txt                     # Dependências Python
├── DOCUMENTACAO.md                      # Passo a passo do processo automatizado
├── evidencias/
│   └── log_execucao.txt                 # Log de execução (evidência)
└── README.md                            # Este arquivo
```

---

## Entregáveis do teste técnico

| Item | Arquivo / pasta |
|------|-----------------|
| Código fonte | `main.py`, `rpa_parabank.py`, `utils.py` |
| Planilha de entrada | `pagamentos_parabank_teste_rpa.xlsx` |
| Planilha de saída | `resultado_execucao.xlsx` |
| Instruções de execução | `README.md` |
| Documentação do processo | `DOCUMENTACAO.md` |
| Evidências | `evidencias/log_execucao.txt` |

---

## Dependências

```
selenium
webdriver-manager
openpyxl
pandas
```

---

## Como enviar o teste

Compacte a pasta `parabank-rpa` em um arquivo `.zip` **sem** a pasta `venv/` (ela é recriada na instalação). O pacote deve conter:

- Código fonte (`.py`)
- `pagamentos_parabank_teste_rpa.xlsx` e `resultado_execucao.xlsx`
- `README.md`, `DOCUMENTACAO.md` e `evidencias/log_execucao.txt`
- `requirements.txt`
