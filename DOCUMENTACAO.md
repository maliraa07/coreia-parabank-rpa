# Documentação do Processo Automatizado — ParaBank Bill Pay

## Objetivo

Automatizar o processamento de pagamentos no portal demo [ParaBank](https://parabank.parasoft.com/parabank/), lendo os dados de uma planilha Excel, preenchendo o formulário **Bill Pay** e registrando o resultado de cada operação.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|------------|------------|
| Python 3.10+ | Linguagem principal |
| Selenium | Automação do navegador Chrome |
| webdriver-manager | Gerenciamento automático do ChromeDriver |
| pandas / openpyxl | Leitura e gravação de planilhas Excel |

## Passo a passo do processo automatizado

### 1. Leitura da planilha de entrada

- O script `main.py` chama `ler_planilha()` em `utils.py`.
- A planilha `pagamentos_parabank_teste_rpa.xlsx` é lida linha a linha.
- Cada linha vira um dicionário com os campos: `payee_name`, `address`, `city`, `state`, `zip_code`, `phone`, `account`, `verify_account` e `amount`.

### 2. Inicialização do navegador

- A função `criar_driver()` abre o Google Chrome em modo visível.
- O `webdriver-manager` baixa automaticamente a versão compatível do ChromeDriver.

### 3. Cadastro de usuário

- A automação acessa `register.htm`.
- Preenche o formulário de registro com dados fixos.
- O **username** é gerado com sufixo único (`rpa_user_` + timestamp) para evitar conflito com cadastros anteriores.
- Aguarda a mensagem *"Your account was created successfully"* para confirmar o cadastro.

### 4. Login

- A função `fazer_login()` valida se a sessão já está ativa (o ParaBank autentica automaticamente após o cadastro).
- Se necessário, preenche usuário e senha em `index.htm` e confirma o acesso pelo link **Log Out** ou pelo título **Accounts Overview**.

### 5. Processamento dos pagamentos

Para cada linha da planilha, a função `processar_pagamento()`:

1. Navega até `billpay.htm`.
2. Preenche os campos do beneficiário, endereço, telefone, contas e valor.
3. Seleciona a primeira conta de origem disponível em `fromAccountId`.
4. Clica em **Send Payment**.
5. Aguarda a mensagem de retorno do portal:
   - Sucesso: texto contendo *"was successful"*.
   - Erro: texto como *"The account numbers do not match."*.
6. Registra `status` (`SUCESSO` ou `ERRO`), `mensagem` e `data_processamento`.

### 6. Geração do relatório

- A lista de resultados é salva em `resultado_execucao.xlsx` pela função `salvar_resultado()`.
- O arquivo contém: `payee_name`, `amount`, `status`, `mensagem` e `data_processamento`.
- Mesmo em caso de falha parcial, os resultados já processados são gravados.

### 7. Encerramento

- O navegador é fechado no bloco `finally` de `main.py`.
- Um resumo é exibido no console com total processado, sucessos e erros.

## Fluxograma simplificado

```
[Ler planilha]
      ↓
[Abrir Chrome]
      ↓
[Criar usuário] → [Login / validar sessão]
      ↓
[Para cada pagamento]
      ↓
[Preencher Bill Pay] → [Enviar] → [Capturar mensagem]
      ↓
[Salvar resultado_execucao.xlsx]
      ↓
[Exibir resumo] → [Fechar navegador]
```

## Tratamento de erros

| Situação | Comportamento da automação |
|----------|----------------------------|
| Contas diferentes (`account` ≠ `verify_account`) | Captura mensagem de erro do portal e registra status `ERRO` |
| Falha inesperada durante a execução | Salva resultados parciais, registra log e encerra o navegador |
| Timeout ao aguardar elementos | Exceção tratada em `main.py` com mensagem no console |

## Resultado esperado da execução de teste

Com a planilha fornecida no teste técnico:

| Pagamento | Resultado esperado |
|-----------|-------------------|
| North Telecom | SUCESSO |
| West Energy Services | SUCESSO |
| Blue Water Supply | SUCESSO |
| Metro Internet Group | SUCESSO |
| Central Office Rent | ERRO (contas divergentes de propósito) |

## Evidências

Os logs de execução estão disponíveis em `evidencias/log_execucao.txt`.
