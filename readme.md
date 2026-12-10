# baixarXMLBRprojCompararFiscal

Automação Python para consultar documentos fiscais de **entradas** no novo portal BRProj, baixar XMLs de **NF-e, CT-e e NFS-e** e atualizar incrementalmente a planilha `Base_Fiscal.xlsx` para conferência fiscal.

## Situação da migração

- Branch local: `main`.
- Última versão identificada: `v0.6.0`.
- Login, filtros, download, extração, parsers e mapeamento testados separadamente.
- Primeira execução completa no novo portal concluída localmente sem erros.
- Pendente: validar a segunda execução para confirmar a prevenção de duplicidades no Excel.
- Pendente: publicar a atualização no Git e validar a execução na VM.

## Objetivo

Automatizar a obtenção de documentos fiscais recebidos e serviços tomados no BRProj, mantendo uma base fiscal consolidada para conferência com os lançamentos do CIGAM.

O projeto contempla:

- Consulta automática dos documentos do dia anterior.
- Seleção de todas as empresas disponíveis.
- Download dos XMLs de NF-e, CT-e e NFS-e.
- Extração e armazenamento dos XMLs.
- Identificação de arquivos duplicados.
- Exclusão de eventos de cancelamento da extração.
- Processamento dos documentos fiscais.
- Mapeamento dos dados para o layout da Base Fiscal.
- Geração incremental da planilha `Base_Fiscal.xlsx`.
- Registro de logs e estatísticas.

## Fluxo de execução

O processamento segue esta sequência:

1. Acessa o novo portal BRProj.
2. Realiza autenticação utilizando as credenciais do `.env`.
3. Seleciona todas as empresas disponíveis, independentemente da quantidade.
4. Acessa a aba **Recebidos/Tomados**.
5. Seleciona o período **Ontem**.
6. Executa **Download > XML (.zip)**.
7. Salva o arquivo ZIP em `downloads/`.
8. Extrai os XMLs para `xmls/`.
9. Ignora eventos de cancelamento.
10. Identifica arquivos XML já existentes.
11. Processa NF-e, CT-e e NFS-e.
12. Executa o mapeamento fiscal.
13. Atualiza incrementalmente a `Base_Fiscal.xlsx`.
14. Registra logs e estatísticas.

### Novo portal BRProj

Endereço:

`https://appbrgde.brproj.com.br/login`

A consulta utiliza:

- Menu: **Recebidos/Tomados**
- Período: **Ontem**
- Empresas: todas as disponíveis
- Download: **XML (.zip)**

O período Ontem corresponde ao dia anterior à execução.

Exemplo:

- Execução: 10/12/2026
- Consulta: 09/12/2026

O nome do ZIP é determinado pelo BRProj e não deve ser utilizado isoladamente para identificar o período consultado.

### Download único

O novo portal permite baixar os documentos filtrados em um único arquivo ZIP.

O arquivo pode conter:

- NF-e
- CT-e
- NFS-e

Não é necessário realizar downloads separados por tipo de documento.

Também não é necessário utilizar a paginação do portal antigo.

O módulo `pagination.py` permanece como código legado, mas não é utilizado pelo novo `main.py`.

## Estrutura do projeto

```text
baixarXMLBRprojCompararFiscal/
|
|-- main.py
|-- .env
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- README.md
|
|-- modules/
|   |-- __init__.py
|   |-- config.py
|   |-- login.py
|   |-- filtros.py
|   |-- download.py
|   |-- extractor.py
|   |-- nfe_parser.py
|   |-- cte_parser.py
|   |-- nfse_parser.py
|   |-- fiscal_mapper.py
|   |-- excel_exporter.py
|   |-- logger.py
|   |-- statistics.py
|   |-- pagination.py
|
|-- downloads/
|-- xmls/
|-- outputs/
|-- logs/
|-- backups/
```

### Responsabilidades dos módulos

| Arquivo | Responsabilidade |
|---|---|
| `main.py` | Orquestra a execução completa |
| `config.py` | Carrega e valida configurações |
| `login.py` | Autentica no BRProj |
| `filtros.py` | Seleciona empresas, aba e período |
| `download.py` | Realiza o download único dos XMLs |
| `extractor.py` | Extrai XMLs e trata duplicidades |
| `nfe_parser.py` | Processa documentos NF-e |
| `cte_parser.py` | Processa documentos CT-e |
| `nfse_parser.py` | Processa documentos NFS-e |
| `fiscal_mapper.py` | Converte documentos para o layout fiscal |
| `excel_exporter.py` | Gera e atualiza a Base Fiscal |
| `logger.py` | Registra eventos da execução |
| `statistics.py` | Consolida estatísticas |
| `pagination.py` | Módulo legado do portal anterior |

## Configuração do ambiente

### Pré-requisitos

- Windows ou Windows Server.
- Python instalado.
- Dependências Python do projeto.
- Playwright com Chromium instalado.
- Acesso ao portal BRProj.

### Instalação das dependências

Na raiz do projeto, executar:

```powershell
py -m pip install -r requirements.txt
```

Instalar o Chromium:

```powershell
py -m playwright install chromium
```

### Arquivo .env

Criar o arquivo `.env` na raiz do projeto:

```dotenv
BRPROJ_USUARIO=
BRPROJ_SENHA=

BRPROJ_URL=https://appbrgde.brproj.com.br/login

DOWNLOAD_DIR=downloads
XML_DIR=xmls
LOG_DIR=logs
OUTPUT_DIR=outputs
```

Preencher usuário e senha com as credenciais autorizadas.

O arquivo `.env` contém informações sensíveis e não deve ser versionado.

O `.env.example` deve conter somente exemplos, sem credenciais reais.

## Seleção das empresas

O módulo `filtros.py` seleciona todas as empresas disponíveis no portal.

A quantidade de empresas não é fixa.

No teste realizado em 10/12/2026, o portal apresentava 22 empresas.

O processo deve continuar funcionando caso novas empresas sejam adicionadas ou removidas.

## Download e extração dos XMLs

### Estrutura do ZIP

O arquivo ZIP disponibilizado pelo portal pode conter:

```text
xmls-documentos-2026-12-10.zip
|
|-- CTe/
|   |-- documento.xml
|
|-- NFe/
|   |-- documento.xml
|   |-- Canceladas/
|       |-- documento-cancelamento.xml
|
|-- NFSe/
|   |-- documento.xml
|   |-- Canceladas/
|       |-- documento.xml
```

### Regras de extração

O módulo `extractor.py`:

- Percorre as pastas internas do ZIP.
- Identifica arquivos XML.
- Extrai os documentos diretamente para `xmls/`.
- Preserva os nomes originais.
- Não sobrescreve arquivos existentes.
- Ignora eventos de cancelamento conforme a regra atual.
- Registra a quantidade de arquivos novos, duplicados e ignorados.

O ZIP original permanece em `downloads/`.

### Atenção aos cancelamentos

Ignorar um evento de cancelamento durante a extração não significa necessariamente remover da Base Fiscal um documento anteriormente processado.

Esse comportamento exige validação fiscal específica e não foi alterado durante a migração.

## Processamento fiscal

O projeto processa três tipos de documentos.

### NF-e

Responsável por:

- Identificar emitente e destinatário.
- Extrair informações dos produtos.
- Identificar CFOP e CST.
- Extrair bases e valores de tributos.
- Gerar registros fiscais por item, conforme as regras existentes.

### CT-e

Responsável por:

- Identificar emitente.
- Identificar remetente e destinatário.
- Identificar o tomador do transporte.
- Extrair valores do serviço.
- Extrair informações tributárias.
- Gerar registros fiscais conforme o mapeamento existente.

### NFS-e

Responsável por:

- Identificar prestador e tomador.
- Extrair informações do serviço.
- Identificar valores e informações tributárias disponíveis.
- Gerar registros fiscais conforme as regras existentes.

### Preservação das regras fiscais

A migração para o novo portal não alterou:

- `nfe_parser.py`
- `cte_parser.py`
- `nfse_parser.py`
- `fiscal_mapper.py`
- `excel_exporter.py`

Nenhuma nova regra de CFOP, CST, impostos, unidade de negócio ou preenchimento de campos ausentes foi introduzida.

## Geração da Base Fiscal

O arquivo gerado é:

```text
outputs/Base_Fiscal.xlsx
```

A planilha utiliza a aba:

```text
Export
```

### Geração incremental

O módulo `excel_exporter.py` implementa o controle incremental.

Quando a planilha não existe:

1. Cria o arquivo.
2. Cria a aba Export.
3. Insere o cabeçalho.
4. Adiciona os registros fiscais.

Quando a planilha já existe:

1. Abre o arquivo existente.
2. Valida o cabeçalho.
3. Identifica as chaves já registradas.
4. Acrescenta somente registros novos.
5. Preserva os registros anteriores.

### Controle de duplicidades

A identificação de registros utiliza o campo:

```text
CHAVE_ITEM
```

O exportador evita:

- Duplicidades dentro da execução atual.
- Inclusão de registros cuja chave já existe na planilha.

O processamento considera os XMLs armazenados em `xmls/`, inclusive documentos de execuções anteriores.

### Persistência dos dados

As pastas abaixo contêm dados operacionais:

```text
downloads/
xmls/
outputs/
logs/
backups/
```

Essas pastas não devem ser apagadas indiscriminadamente durante a atualização na VM.

Especialmente:

```text
outputs/Base_Fiscal.xlsx
```

deve ser preservada para manter o histórico incremental.

## Testes realizados

### Teste de autenticação

Resultado:

- Login automático realizado.
- Redirecionamento correto.
- Página Recebidos/Tomados carregada.

### Teste de filtros

Resultado:

- Seleção de todas as empresas.
- Acesso à aba Recebidos/Tomados.
- Seleção do período Ontem.
- Carregamento da listagem.

### Teste de download

Resultado:

- Download único concluído.
- ZIP salvo em `downloads/`.
- NF-e, CT-e e NFS-e disponíveis no arquivo.

### Teste de extração

Resultado:

| Indicador | Quantidade |
|---|---:|
| XMLs encontrados | 34 |
| XMLs novos | 32 |
| Duplicados | 0 |
| Cancelamentos ignorados | 2 |

### Teste dos parsers

Resultado:

| Documento | Quantidade |
|---|---:|
| NF-e | 16 |
| CT-e | 12 |
| NFS-e | 4 |
| Total | 32 |

### Teste do mapeamento fiscal

Resultado:

- Documentos processados: 32
- Registros fiscais gerados: 46
- Erros apresentados: 0

### Primeira execução completa

Data: 10/12/2026.

Resultado:

| Indicador | Quantidade |
|---|---:|
| Downloads realizados | 1 |
| XMLs novos | 0 |
| XMLs duplicados | 32 |
| Cancelamentos ignorados | 2 |
| NF-e processadas | 16 |
| CT-e processados | 12 |
| NFS-e processadas | 4 |
| Registros fiscais gerados | 46 |
| Registros adicionados ao Excel | 46 |
| Erros | 0 |
| Tempo de execução | 9 segundos |

A primeira execução completa foi concluída com sucesso.

Os XMLs já estavam armazenados em `xmls/` devido aos testes anteriores.

A planilha oficial local foi criada em:

```text
outputs/Base_Fiscal.xlsx
```

### Validação incremental pendente

Ainda precisamos confirmar a segunda execução completa.

Utilizando os mesmos documentos, o resultado esperado é:

```text
Registros recebidos: 46
Registros novos adicionados: 0
Registros duplicados ignorados: 46
Total de linhas na base: 46
```

Essa validação deverá ser realizada antes da publicação da nova versão.

## Execução local

### Validar sintaxe

```powershell
py -m py_compile main.py
```

### Executar rotina

```powershell
py main.py
```

O navegador é iniciado em modo:

```python
headless=True
```

Portanto, a automação não apresenta uma janela visível durante a execução.

O funcionamento com a sessão da VM bloqueada deverá ser validado no ambiente de produção.

## Git

### Arquivos ignorados

O `.gitignore` deve contemplar:

```gitignore
# Variáveis sensíveis
.env

# Python
__pycache__/
*.pyc
*.pyo

# Ambientes virtuais
venv/
.venv/

# Logs
logs/
*.log

# Downloads
downloads/

# XMLs
xmls/

# Planilhas geradas
outputs/

# Backups
backups/

# Banco de dados
database/
*.db
*.sqlite3

# VS Code
.vscode/

# Sistema operacional
.DS_Store
Thumbs.db

# Scripts locais
*.bat

# Scripts de teste
teste_*.py

# Arquivos temporários
*.tmp
~$*
```

### Verificar alterações

```powershell
git status --short
```

### Verificar branch

```powershell
git branch --show-current
```

### Verificar versão

```powershell
git describe --tags --always
```

### Verificar diferenças

```powershell
git diff --check
```

A última versão identificada antes da migração foi:

```text
v0.6.0
```

A nova versão deverá ser definida após a homologação.

## Atualização na VM Windows Server

A atualização deve preservar a instalação existente.

### Antes da atualização

1. Identificar a pasta de instalação.
2. Verificar a branch e a versão atual.
3. Verificar alterações locais no Git.
4. Fazer backup do `.env`.
5. Fazer backup da `Base_Fiscal.xlsx`.
6. Preservar os XMLs históricos.
7. Verificar as configurações do Agendador de Tarefas.

### Atualização do código

Atualizar somente os arquivos versionados.

Não sobrescrever automaticamente:

```text
.env
downloads/
xmls/
outputs/
logs/
backups/
```

O Git não transporta arquivos ignorados pelo `.gitignore`.

### Dependências

Na VM, validar:

```powershell
py -m pip install -r requirements.txt
```

E, se necessário:

```powershell
py -m playwright install chromium
```

### Validação na VM

Após a atualização:

1. Validar o `.env`.
2. Confirmar o acesso ao novo portal.
3. Executar `main.py` manualmente.
4. Verificar os logs.
5. Conferir a planilha fiscal.
6. Confirmar a ausência de duplicidades.
7. Validar a execução pelo Agendador de Tarefas.
8. Testar a execução com a sessão bloqueada.

Não utilizar comandos destrutivos do Git sem verificar previamente os arquivos locais.

## Pontos fiscais pendentes

Os seguintes pontos foram identificados para avaliação futura:

### CT-e 534

Verificar o preenchimento do campo:

```text
CD_UNI_NEG
```

O documento apresenta a unidade de negócio vazia na planilha.

A regra fiscal não foi alterada durante a migração.

### NFS-e

Avaliar posteriormente:

- Representação dos municípios.
- Campos fiscais vazios.
- Informações tributárias disponíveis nos XMLs.

Essas avaliações devem ser realizadas separadamente da migração técnica.

## Segurança e manutenção

- Nunca versionar credenciais.
- Preservar XMLs e planilhas históricas.
- Manter backups antes de atualizações.
- Não alterar regras fiscais sem homologação.
- Validar novas versões localmente antes da instalação na VM.
- Preservar configurações específicas de cada ambiente.
- Registrar alterações relevantes no Git.

## Status do projeto

**Migração técnica para o novo BRProj:**

- Login: validado.
- Filtros: validados.
- Download: validado.
- Extração: validada.
- Parsers: validados.
- Mapeamento fiscal: validado.
- Primeira execução completa: validada.