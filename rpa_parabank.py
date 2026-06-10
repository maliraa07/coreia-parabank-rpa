"""
Módulo de automação web para o portal ParaBank usando Selenium.
"""

from datetime import datetime
from time import time

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

URL_REGISTRO = "https://parabank.parasoft.com/parabank/register.htm"
URL_LOGIN = "https://parabank.parasoft.com/parabank/index.htm"
URL_BILL_PAY = "https://parabank.parasoft.com/parabank/billpay.htm"

TEMPO_ESPERA_PADRAO = 15


def criar_driver() -> webdriver.Chrome:
    """Inicializa o Chrome em modo visível para acompanhar a automação."""
    opcoes_chrome = Options()
    opcoes_chrome.add_argument("--start-maximized")

    servico = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=servico, options=opcoes_chrome)
    driver.implicitly_wait(2)
    return driver


def criar_usuario(driver: webdriver.Chrome) -> tuple[str, str]:
    """
    Cria um novo usuário no portal ParaBank.

    O username precisa ser único porque o portal não permite cadastros duplicados;
    por isso usamos um sufixo com timestamp para evitar conflito entre execuções.
    """
    driver.get(URL_REGISTRO)
    espera = WebDriverWait(driver, TEMPO_ESPERA_PADRAO)

    sufixo_unico = str(int(time()))
    nome_usuario = f"rpa_user_{sufixo_unico}"
    senha_usuario = f"Senha@{sufixo_unico}"

    # Aguarda o formulário de registro carregar
    espera.until(EC.presence_of_element_located((By.NAME, "customer.firstName")))

    driver.find_element(By.NAME, "customer.firstName").send_keys("RPA")
    driver.find_element(By.NAME, "customer.lastName").send_keys("Automacao")
    driver.find_element(By.NAME, "customer.address.street").send_keys("123 Rua Teste")
    driver.find_element(By.NAME, "customer.address.city").send_keys("Sao Paulo")
    driver.find_element(By.NAME, "customer.address.state").send_keys("SP")
    driver.find_element(By.NAME, "customer.address.zipCode").send_keys("01001000")
    driver.find_element(By.NAME, "customer.phoneNumber").send_keys("11999999999")
    driver.find_element(By.NAME, "customer.ssn").send_keys("123-45-6789")
    driver.find_element(By.NAME, "customer.username").send_keys(nome_usuario)
    driver.find_element(By.NAME, "customer.password").send_keys(senha_usuario)
    driver.find_element(By.NAME, "repeatedPassword").send_keys(senha_usuario)

    driver.find_element(By.CSS_SELECTOR, "input[value='Register']").click()

    # Confirma que o cadastro foi concluído com sucesso
    espera.until(
        EC.text_to_be_present_in_element(
            (By.CSS_SELECTOR, "#rightPanel p"),
            "Your account was created successfully",
        )
    )

    return nome_usuario, senha_usuario


def _usuario_esta_logado(driver: webdriver.Chrome) -> bool:
    """
    Verifica se há uma sessão autenticada no portal.

    Quando logado, o ParaBank exibe o link 'Log Out' e oculta o formulário de login.
    """
    try:
        WebDriverWait(driver, 5).until(
            EC.any_of(
                EC.presence_of_element_located((By.LINK_TEXT, "Log Out")),
                EC.presence_of_element_located(
                    (By.XPATH, "//h1[contains(., 'Accounts Overview')]")
                ),
            )
        )
        return True
    except TimeoutException:
        return False


def fazer_login(driver: webdriver.Chrome, username: str, password: str) -> None:
    """Realiza login no portal e valida se a sessão foi aberta com sucesso."""
    # Após o cadastro, o ParaBank já autentica o usuário automaticamente
    if _usuario_esta_logado(driver):
        return

    driver.get(URL_LOGIN)
    espera = WebDriverWait(driver, TEMPO_ESPERA_PADRAO)

    if _usuario_esta_logado(driver):
        return

    campo_usuario = espera.until(EC.presence_of_element_located((By.NAME, "username")))
    campo_usuario.clear()
    campo_usuario.send_keys(username)

    campo_senha = driver.find_element(By.NAME, "password")
    campo_senha.clear()
    campo_senha.send_keys(password)

    driver.find_element(By.CSS_SELECTOR, "input[value='Log In']").click()

    if not _usuario_esta_logado(driver):
        raise RuntimeError(
            f"Falha no login para o usuário '{username}'. "
            "Verifique se as credenciais estão corretas."
        )


def _capturar_mensagem_bill_pay(driver: webdriver.Chrome, espera: WebDriverWait) -> str:
    """Captura a mensagem de sucesso ou erro exibida após o envio do pagamento."""

    def resultado_disponivel(navegador: webdriver.Chrome) -> str | bool:
        painel = navegador.find_element(By.ID, "rightPanel")

        for paragrafo in painel.find_elements(By.TAG_NAME, "p"):
            texto_paragrafo = paragrafo.text.strip()
            if "successful" in texto_paragrafo.lower():
                return texto_paragrafo

        for elemento_erro in painel.find_elements(By.CLASS_NAME, "error"):
            texto_erro = elemento_erro.text.strip()
            if texto_erro:
                return texto_erro

        return False

    try:
        return espera.until(resultado_disponivel)
    except TimeoutException:
        return "Não foi possível capturar a mensagem de retorno do portal."


def processar_pagamento(driver: webdriver.Chrome, pagamento: dict) -> dict:
    """
    Preenche o formulário Bill Pay com os dados de um pagamento
    e retorna o resultado do processamento.
    """
    data_processamento = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    payee_name = pagamento["payee_name"]
    valor_pagamento = pagamento["amount"]

    driver.get(URL_BILL_PAY)
    espera = WebDriverWait(driver, TEMPO_ESPERA_PADRAO)

    # Aguarda o formulário de pagamento ficar disponível
    espera.until(EC.presence_of_element_located((By.NAME, "payee.name")))

    driver.find_element(By.NAME, "payee.name").clear()
    driver.find_element(By.NAME, "payee.name").send_keys(pagamento["payee_name"])
    driver.find_element(By.NAME, "payee.address.street").clear()
    driver.find_element(By.NAME, "payee.address.street").send_keys(pagamento["address"])
    driver.find_element(By.NAME, "payee.address.city").clear()
    driver.find_element(By.NAME, "payee.address.city").send_keys(pagamento["city"])
    driver.find_element(By.NAME, "payee.address.state").clear()
    driver.find_element(By.NAME, "payee.address.state").send_keys(pagamento["state"])
    driver.find_element(By.NAME, "payee.address.zipCode").clear()
    driver.find_element(By.NAME, "payee.address.zipCode").send_keys(pagamento["zip_code"])
    driver.find_element(By.NAME, "payee.phoneNumber").clear()
    driver.find_element(By.NAME, "payee.phoneNumber").send_keys(pagamento["phone"])
    driver.find_element(By.NAME, "payee.accountNumber").clear()
    driver.find_element(By.NAME, "payee.accountNumber").send_keys(pagamento["account"])
    driver.find_element(By.NAME, "verifyAccount").clear()
    driver.find_element(By.NAME, "verifyAccount").send_keys(pagamento["verify_account"])
    driver.find_element(By.NAME, "amount").clear()
    driver.find_element(By.NAME, "amount").send_keys(pagamento["amount"])

    # Seleciona a primeira conta de origem disponível
    select_conta_origem = Select(driver.find_element(By.NAME, "fromAccountId"))
    if len(select_conta_origem.options) > 0:
        select_conta_origem.select_by_index(0)

    driver.find_element(By.CSS_SELECTOR, "input[value='Send Payment']").click()

    mensagem_portal = _capturar_mensagem_bill_pay(driver, espera)
    status = "SUCESSO" if "successful" in mensagem_portal.lower() else "ERRO"

    return {
        "payee_name": payee_name,
        "amount": valor_pagamento,
        "status": status,
        "mensagem": mensagem_portal,
        "data_processamento": data_processamento,
    }
