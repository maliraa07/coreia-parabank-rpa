"""
Funções auxiliares para leitura de planilha, logs e gravação de resultados.
"""

from datetime import datetime

import pandas as pd


def ler_planilha(caminho: str) -> list[dict]:
    """
    Lê o arquivo Excel de pagamentos e retorna uma lista de dicionários,
    um para cada linha da planilha.
    """
    planilha = pd.read_excel(caminho, dtype=str)
    planilha = planilha.fillna("")

    pagamentos = []
    for _, linha in planilha.iterrows():
        pagamento = {
            "payee_name": str(linha["payee_name"]).strip(),
            "address": str(linha["address"]).strip(),
            "city": str(linha["city"]).strip(),
            "state": str(linha["state"]).strip(),
            "zip_code": str(linha["zip_code"]).strip(),
            "phone": str(linha["phone"]).strip(),
            "account": str(linha["account"]).strip(),
            "verify_account": str(linha["verify_account"]).strip(),
            "amount": str(linha["amount"]).strip(),
        }
        pagamentos.append(pagamento)

    return pagamentos


def salvar_resultado(lista_resultados: list[dict], caminho_saida: str) -> None:
    """
    Salva a lista de resultados do processamento em um arquivo Excel.
    Cada item deve conter: payee_name, amount, status, mensagem, data_processamento.
    """
    colunas = ["payee_name", "amount", "status", "mensagem", "data_processamento"]
    dataframe = pd.DataFrame(lista_resultados, columns=colunas)
    dataframe.to_excel(caminho_saida, index=False)


def log(mensagem: str) -> None:
    """Imprime mensagem no console com timestamp no formato [HH:MM:SS]."""
    horario = datetime.now().strftime("%H:%M:%S")
    print(f"[{horario}] {mensagem}")
