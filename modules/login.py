from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from modules.config import URL


def fazer_login(page: Page, usuario: str, senha: str):

    print("Acessando BRProj...")

    page.goto(
        URL,
        wait_until="domcontentloaded",
        timeout=30000
    )

    print("Preenchendo usuário...")
    page.locator("#nome").fill(usuario)

    print("Preenchendo senha...")
    page.locator("#senha").fill(senha)

    print("Realizando login...")

    page.locator('button[type="submit"]').click()

    print("Aguardando autenticação...")

    try:
        # Aguarda a navegação para fora da tela de login
        page.wait_for_url(
            lambda url: "/login" not in url,
            timeout=30000
        )

        # Aguarda o menu Recebidos/Tomados aparecer
        page.locator('a[title="Recebidos/Tomados"][href="/"]').wait_for(
            state="visible",
            timeout=30000
        )

    except PlaywrightTimeoutError:

        print("ERRO: Login não foi concluído no tempo esperado.")
        print("URL atual:", page.url)

        raise Exception(
            "Não foi possível confirmar a autenticação no BRProj."
        )

    print("Login confirmado com sucesso!")
    print("URL após login:", page.url)