from playwright.sync_api import sync_playwright
from modules.config import (USUARIO,SENHA,validar_config)
from modules.login import fazer_login
from modules.filtros import configurar_filtros
from modules.pagination import (obter_total_paginas,ir_para_pagina)
from modules.download import (selecionar_todos,exportar_selecao)
from modules.extractor import processar_arquivo
from modules.logger import logger
from modules.statistics import Statistics
from modules.nfe_parser import processar_pasta_xmls
from modules.cte_parser import processar_pasta_ctes
from modules.nfse_parser import processar_pasta_nfses
from modules.fiscal_mapper import mapear_documentos
from modules.excel_exporter import gerar_excel
from datetime import datetime

def processar_consulta(page, stats):
    pagina_atual, total_paginas = obter_total_paginas(page)
    for pagina_atual in range(1, total_paginas + 1):
        mensagem = (f"Processando página {pagina_atual} de {total_paginas}")
        print(mensagem)
        print(page.title())
        print(page.url)
        selecionar_todos(page)
        arquivo_salvo = exportar_selecao(page,pagina_atual)
        resultado = processar_arquivo(arquivo_salvo)
        stats.xmls_novos += resultado["novos"]
        stats.xmls_duplicados += resultado["duplicados"]
        stats.paginas_processadas += 1
        stats.downloads_realizados += 1
        if pagina_atual < total_paginas:
            proxima_pagina = pagina_atual + 1
            ir_para_pagina(page,proxima_pagina)           

def main():
    stats = Statistics()
    inicio_execucao = datetime.now()
    logger.info("Iniciando processo BRProj")
    try:
        validar_config()
        logger.info("Configurações do ambiente validadas")
        with sync_playwright() as p:
            browser = None
            try:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page(accept_downloads=True)
                fazer_login(page,USUARIO,SENHA)
                page.wait_for_timeout(5000)
                logger.info("Login realizado com sucesso")
                print("Processando NFe e CTe")
                configurar_filtros(page,"documentos")
                processar_consulta(page,stats)
                page.wait_for_load_state("networkidle")
                configurar_filtros(page,"nfse")
                processar_consulta(page,stats)
                print("Todas as páginas foram processadas")
                logger.info("Todas as páginas foram processadas")
                print("Iniciando geração da planilha fiscal...")
                logger.info("Iniciando geração da planilha fiscal...")
                nfes = processar_pasta_xmls("xmls")
                ctes = processar_pasta_ctes("xmls")
                nfses = processar_pasta_nfses("xmls")
                documentos = []
                documentos.extend(nfes)
                documentos.extend(ctes)
                documentos.extend(nfses)
                print(f"NF-es encontradas: {len(nfes)}")
                print(f"CT-es encontrados: {len(ctes)}")
                print(f"NFSe encontradas: {len(nfses)}")
                print(f"Documentos totais: {len(documentos)}")
                logger.info(
                    f"Documentos processados: "
                    f"{len(nfes)} NF-e, "
                    f"{len(ctes)} CT-e e "
                    f"{len(nfses)} NFS-e"
                )
                registros = mapear_documentos(documentos)
                print(f"Registros encontrados: {len(registros)}")
                logger.info(f"Registros fiscais gerados: {len(registros)}")
                if registros:
                    arquivo_excel = gerar_excel(registros)
                    mensagem_excel = (f"Excel gerado: {arquivo_excel}")
                    logger.info(mensagem_excel)
                else:
                    logger.warning("Nenhum registro fiscal encontrado.")
            finally:
                if browser is not None:
                    try:
                        browser.close()
                        logger.info("Navegador encerrado")
                    except Exception as erro_fechamento:
                        stats.erros += 1
                        logger.exception("Erro ao encerrar navegador: "f"{erro_fechamento}")
    except Exception as erro:
        stats.erros += 1
        print(f"Erro durante a execução: {erro}")
        logger.exception(f"Erro durante a execução: {erro}")
        raise
    finally:
        fim_execucao = datetime.now()
        tempo_total = (fim_execucao - inicio_execucao)
        stats.tempo_execucao = (str(tempo_total).split(".")[0])
        resumo = stats.resumo()
        print(resumo)
        logger.info(resumo)
        logger.info("Processo BRProj encerrado\n\n")

if __name__ == "__main__":
    main()