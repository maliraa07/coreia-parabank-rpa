"""
Script principal da automação RPA ParaBank Bill Pay.
"""

from pathlib import Path

from rpa_parabank import criar_driver, criar_usuario, fazer_login, processar_pagamento
from utils import ler_planilha, log, salvar_resultado

DIRETORIO_PROJETO = Path(__file__).resolve().parent
CAMINHO_PLANILHA = DIRETORIO_PROJETO / "pagamentos_parabank_teste_rpa.xlsx"
CAMINHO_RESULTADO = DIRETORIO_PROJETO / "resultado_execucao.xlsx"


def exibir_resumo_final(resultados: list[dict]) -> None:
    """Exibe no console o resumo da execução."""
    total_processado = len(resultados)
    total_sucesso = sum(1 for resultado in resultados if resultado["status"] == "SUCESSO")
    total_erro = sum(1 for resultado in resultados if resultado["status"] == "ERRO")

    log("=" * 50)
    log("RESUMO DA EXECUÇÃO")
    log(f"Total processado: {total_processado}")
    log(f"Total com sucesso: {total_sucesso}")
    log(f"Total com erro: {total_erro}")
    log("=" * 50)


def main() -> None:
    """Executa o fluxo completo da automação."""
    driver = None
    resultados_execucao: list[dict] = []

    try:
        # 1. Ler a planilha de pagamentos
        log(f"Lendo planilha: {CAMINHO_PLANILHA}")
        pagamentos = ler_planilha(str(CAMINHO_PLANILHA))
        log(f"{len(pagamentos)} pagamento(s) encontrado(s).")

        # 2. Inicializar o driver do Chrome (modo visível)
        log("Inicializando navegador Chrome...")
        driver = criar_driver()

        # 3. Criar novo usuário no portal
        log("Criando novo usuário no ParaBank...")
        nome_usuario, senha_usuario = criar_usuario(driver)
        log(f"Usuário criado: {nome_usuario}")

        # 4. Fazer login com o usuário criado
        log("Realizando login...")
        fazer_login(driver, nome_usuario, senha_usuario)
        log("Login realizado com sucesso.")

        # 5. Processar cada pagamento da planilha
        for indice, pagamento in enumerate(pagamentos, start=1):
            log(f"Processando pagamento {indice}/{len(pagamentos)}: {pagamento['payee_name']}")
            resultado = processar_pagamento(driver, pagamento)
            resultados_execucao.append(resultado)
            log(
                f"Resultado: {resultado['status']} | "
                f"{resultado['payee_name']} | {resultado['mensagem']}"
            )

        # 6. Salvar o arquivo de resultado
        salvar_resultado(resultados_execucao, str(CAMINHO_RESULTADO))
        log(f"Resultados salvos em: {CAMINHO_RESULTADO}")

        # 8. Exibir resumo final
        exibir_resumo_final(resultados_execucao)

    except Exception as erro:
        log(f"Erro durante a execução: {erro}")

        # Garante que o arquivo de saída seja gerado mesmo com falhas parciais
        if resultados_execucao:
            salvar_resultado(resultados_execucao, str(CAMINHO_RESULTADO))
            log(f"Resultados parciais salvos em: {CAMINHO_RESULTADO}")
            exibir_resumo_final(resultados_execucao)

        raise

    finally:
        # 7. Fechar o navegador
        if driver is not None:
            driver.quit()
            log("Navegador encerrado.")


if __name__ == "__main__":
    main()
