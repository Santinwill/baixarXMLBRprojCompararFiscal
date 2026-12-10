from datetime import datetime

from playwright.sync_api import sync_playwright

from modules.config import (
    USUARIO,
    SENHA,
    validar_config,
)

from modules.login import fazer_login
from modules.filtros import configurar_filtros
from modules.download import baixar_xmls
from modules.extractor import processar_arquivo

from modules.logger import logger
from modules.statistics import Statistics

from modules.nfe_parser import processar_pasta_xmls
from modules.cte_parser import processar_pasta_ctes
from modules.nfse_parser import processar_pasta_nfses

from modules.fiscal_mapper import mapear_documentos
from modules.excel_exporter import gerar_excel


def processar_consulta(page, stats):

    print("Iniciando download dos documentos recebidos/tomados...")
    logger.info("Iniciando download dos documentos recebidos/tomados")

    # Download único do novo portal
    arquivo_salvo = baixar_xmls(page)

    if not arquivo_salvo:
        raise RuntimeError(
            "O download não retornou um arquivo válido."
        )

    print(f"Arquivo baixado: {arquivo_salvo}")
    logger.info(f"Arquivo baixado: {arquivo_salvo}")

    stats.downloads_realizados += 1

    # Extração dos XMLs
    print("Iniciando extração dos XMLs...")
    logger.info("Iniciando extração dos XMLs")

    resultado = processar_arquivo(arquivo_salvo)

    stats.xmls_novos += resultado["novos"]
    stats.xmls_duplicados += resultado["duplicados"]

    # Uma consulta substitui a paginação antiga
    stats.paginas_processadas += 1

    print("Extração concluída.")
    print(f"XMLs novos: {resultado['novos']}")
    print(f"XMLs duplicados: {resultado['duplicados']}")
    print(f"Arquivos ignorados: {resultado['ignorados']}")

    logger.info(
        f"Extração concluída: "
        f"{resultado['novos']} novos, "
        f"{resultado['duplicados']} duplicados, "
        f"{resultado['ignorados']} ignorados"
    )


def processar_documentos_fiscais():

    print("\nIniciando processamento fiscal...")
    logger.info("Iniciando processamento fiscal")

    # NF-e
    print("Processando NF-e...")
    nfes = processar_pasta_xmls("xmls")

    # CT-e
    print("Processando CT-e...")
    ctes = processar_pasta_ctes("xmls")

    # NFS-e
    print("Processando NFS-e...")
    nfses = processar_pasta_nfses("xmls")

    # Consolidação
    documentos = []

    documentos.extend(nfes)
    documentos.extend(ctes)
    documentos.extend(nfses)

    print("\n========== DOCUMENTOS ==========")
    print(f"NF-e: {len(nfes)}")
    print(f"CT-e: {len(ctes)}")
    print(f"NFS-e: {len(nfses)}")
    print(f"Total: {len(documentos)}")
    print("===============================\n")

    logger.info(
        f"Documentos processados: "
        f"{len(nfes)} NF-e, "
        f"{len(ctes)} CT-e e "
        f"{len(nfses)} NFS-e"
    )

    # Mapeamento fiscal
    print("Executando mapeamento fiscal...")

    registros = mapear_documentos(documentos)

    print(f"Registros fiscais gerados: {len(registros)}")

    logger.info(
        f"Registros fiscais gerados: {len(registros)}"
    )

    # Geração incremental do Excel
    if registros:

        print("Atualizando Base_Fiscal.xlsx...")

        arquivo_excel = gerar_excel(registros)

        print(f"Excel gerado: {arquivo_excel}")

        logger.info(
            f"Excel gerado: {arquivo_excel}"
        )

    else:

        print("Nenhum registro fiscal encontrado.")

        logger.warning(
            "Nenhum registro fiscal encontrado."
        )


def main():

    stats = Statistics()

    inicio_execucao = datetime.now()

    logger.info("Iniciando processo BRProj - Entradas")

    try:

        # Validação das configurações
        validar_config()

        logger.info(
            "Configurações do ambiente validadas"
        )

        with sync_playwright() as p:

            browser = None

            try:

                # Navegador
                browser = p.chromium.launch(
                    headless=True
                )

                page = browser.new_page(
                    accept_downloads=True
                )

                # Login
                print("Realizando login no BRProj...")

                fazer_login(
                    page,
                    USUARIO,
                    SENHA
                )

                logger.info(
                    "Login realizado com sucesso"
                )

                # Configuração dos filtros
                print("Configurando filtros...")

                configurar_filtros(page)

                logger.info(
                    "Filtros configurados: "
                    "Recebidos/Tomados - Ontem"
                )

                # Download e extração
                processar_consulta(
                    page,
                    stats
                )

                # Processamento fiscal e Excel
                processar_documentos_fiscais()

                print("\nProcessamento concluído.")

                logger.info(
                    "Processamento concluído com sucesso"
                )

            finally:

                if browser is not None:

                    try:

                        browser.close()

                        logger.info(
                            "Navegador encerrado"
                        )

                    except Exception as erro_fechamento:

                        stats.erros += 1

                        logger.exception(
                            f"Erro ao encerrar navegador: "
                            f"{erro_fechamento}"
                        )

    except Exception as erro:

        stats.erros += 1

        print(
            f"Erro durante a execução: {erro}"
        )

        logger.exception(
            f"Erro durante a execução: {erro}"
        )

        raise

    finally:

        fim_execucao = datetime.now()

        tempo_total = (
            fim_execucao - inicio_execucao
        )

        stats.tempo_execucao = (
            str(tempo_total).split(".")[0]
        )

        resumo = stats.resumo()

        print(resumo)

        logger.info(resumo)

        logger.info(
            "Processo BRProj encerrado\n\n"
        )


if __name__ == "__main__":
    main()