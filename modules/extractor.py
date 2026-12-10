from pathlib import Path
from zipfile import ZipFile, is_zipfile
import shutil


XML_DIR = Path("xmls")

XML_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def arquivo_cancelado(nome_arquivo):
    """
    Identifica XMLs de eventos de cancelamento.
    """

    caminho = Path(nome_arquivo.replace("\\", "/"))

    # Verifica se pertence a uma pasta Canceladas
    if any(
        parte.lower() == "canceladas"
        for parte in caminho.parts
    ):
        return True

    # Verifica o sufixo do arquivo
    if caminho.name.lower().endswith("-cancelamento.xml"):
        return True

    return False


def processar_arquivo(caminho_arquivo):
    """
    Identifica o tipo de arquivo recebido
    e encaminha para o processamento adequado.
    """

    caminho_arquivo = Path(caminho_arquivo)

    if not caminho_arquivo.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {caminho_arquivo}"
        )

    extensao = caminho_arquivo.suffix.lower()

    if extensao == ".zip":
        return extrair_zip(caminho_arquivo)

    if extensao == ".xml":
        return mover_xml(caminho_arquivo)

    print(
        f"Arquivo ignorado: {caminho_arquivo.name}"
    )

    return {
        "novos": 0,
        "duplicados": 0,
        "ignorados": 1
    }


def extrair_zip(caminho_zip):
    """
    Extrai XMLs do ZIP, ignorando eventos
    de cancelamento e arquivos duplicados.
    """

    caminho_zip = Path(caminho_zip)

    print(f"Extraindo ZIP: {caminho_zip.name}")

    if not is_zipfile(caminho_zip):
        raise ValueError(
            f"Arquivo ZIP inválido: {caminho_zip}"
        )

    novos = 0
    duplicados = 0
    ignorados = 0

    with ZipFile(caminho_zip, "r") as zip_file:

        for arquivo in zip_file.infolist():

            # Ignora diretórios
            if arquivo.is_dir():
                continue

            nome_interno = arquivo.filename

            nome_original = Path(
                nome_interno.replace("\\", "/")
            ).name

            # Ignora arquivos que não são XML
            if not nome_original.lower().endswith(".xml"):

                print(
                    f"Arquivo não XML ignorado: {nome_interno}"
                )

                ignorados += 1
                continue

            # Ignora eventos de cancelamento
            if arquivo_cancelado(nome_interno):

                print(
                    f"Cancelamento ignorado: {nome_interno}"
                )

                ignorados += 1
                continue

            # Mantém o nome original
            destino = XML_DIR / nome_original

            # Verifica duplicidade
            if destino.exists():

                print(
                    f"XML já existe: {nome_original}"
                )

                duplicados += 1
                continue

            # Extrai diretamente para a pasta XML
            with zip_file.open(arquivo) as origem:

                with open(destino, "wb") as saida:

                    shutil.copyfileobj(
                        origem,
                        saida
                    )

            print(
                f"XML extraído: {nome_original}"
            )

            novos += 1

    print("\nResumo da extração:")

    print(f"XMLs novos: {novos}")
    print(f"XMLs duplicados: {duplicados}")
    print(f"Arquivos ignorados: {ignorados}")

    return {
        "novos": novos,
        "duplicados": duplicados,
        "ignorados": ignorados
    }


def mover_xml(caminho_xml):
    """
    Move um XML individual para a pasta xmls,
    preservando o nome original.
    """

    caminho_xml = Path(caminho_xml)

    if arquivo_cancelado(caminho_xml.name):

        print(
            f"Cancelamento ignorado: {caminho_xml.name}"
        )

        return {
            "novos": 0,
            "duplicados": 0,
            "ignorados": 1
        }

    destino = XML_DIR / caminho_xml.name

    # Evita mover o arquivo para ele mesmo
    if caminho_xml.resolve() == destino.resolve():

        print(
            f"XML já está na pasta de destino: {destino.name}"
        )

        return {
            "novos": 0,
            "duplicados": 1,
            "ignorados": 0
        }

    if destino.exists():

        print(
            f"XML já existe: {destino.name}"
        )

        return {
            "novos": 0,
            "duplicados": 1,
            "ignorados": 0
        }

    shutil.move(
        str(caminho_xml),
        str(destino)
    )

    print(
        f"XML movido: {destino.name}"
    )

    return {
        "novos": 1,
        "duplicados": 0,
        "ignorados": 0
    }