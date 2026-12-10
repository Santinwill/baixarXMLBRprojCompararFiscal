from playwright.sync_api import Page


def selecionar_todas_empresas(page: Page):

    print("Verificando seleção das empresas...")

    # Aguarda a página Recebidos/Tomados carregar
    page.locator('a[title="Recebidos/Tomados"][href="/"]').wait_for(
        state="visible",
        timeout=30000
    )

    # Localiza o botão de seleção das empresas
    botao_empresas = page.locator(
        'header button[aria-haspopup="dialog"]'
    )

    # Aguarda o botão ficar disponível
    botao_empresas.wait_for(
        state="visible",
        timeout=30000
    )

    # Abre o seletor
    botao_empresas.click()

    print("Seletor de empresas aberto.")

    # Localiza a opção Todas
    checkbox_todas = page.get_by_role(
        "checkbox",
        name="Todas",
        exact=False
    )

    # Marca todas, caso necessário
    if checkbox_todas.get_attribute("data-state") != "checked":
        checkbox_todas.click()

    # Confirma a seleção
    page.get_by_role(
        "button",
        name="Aplicar"
    ).click()

    print("Todas as empresas selecionadas.")


def configurar_filtros(page: Page):

    selecionar_todas_empresas(page)

    print("Acessando documentos recebidos/tomados...")

    page.locator(
        'a[title="Recebidos/Tomados"][href="/"]'
    ).click()

    print("Selecionando período: Ontem...")

    page.get_by_role(
        "button",
        name="Ontem",
        exact=True
    ).click()

    print("Filtros configurados com sucesso.")