from pathlib import Path
from playwright.sync_api import Page


DOWNLOADS_DIR = Path("downloads")

DOWNLOADS_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def baixar_xmls(page: Page):

    print("Iniciando download dos XMLs...")

    # Localiza o botão de download
    botao_download = page.locator(
        'button[title="Baixa todos os resultados do filtro atual"]'
    )

    botao_download.wait_for(
        state="visible",
        timeout=30000
    )

    # Abre o menu
    botao_download.click()

    print("Menu Download aberto.")

    # Localiza a opção XML (.zip)
    opcao_xml = page.get_by_text(
        "XML (.zip)",
        exact=True
    )

    opcao_xml.wait_for(
        state="visible",
        timeout=10000
    )

    print("Selecionando XML (.zip)...")

    # Aguarda o download
    with page.expect_download(timeout=120000) as download_info:

        opcao_xml.click()

    download = download_info.value

    # Obtém o nome original
    nome_arquivo = download.suggested_filename

    destino = DOWNLOADS_DIR / nome_arquivo

    # Salva o ZIP
    download.save_as(destino)

    print(f"Download concluído: {destino}")

    return destino