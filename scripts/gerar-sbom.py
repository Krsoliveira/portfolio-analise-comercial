"""Gera o SBOM (CycloneDX 1.5, JSON) do projeto em docs/sbom.cyclonedx.json.

Uso: python scripts/gerar-sbom.py <raiz do repositório>

A saída é determinística (mesmo conteúdo, mesmo arquivo): o número de série deriva do hash das bases
e não há data de geração, para o diff do git mostrar só mudanças reais.
"""
import hashlib
import json
import sys
import uuid
from pathlib import Path

NOME_PROJETO = "portfolio-analise-comercial"
VERSAO_DESKTOP = "2.161"  # Power BI Desktop com que o relatório foi aberto e validado
FORMATOS = [
    ("Formato PBIP (projeto do Power BI)", "AnaliseComercial.pbip"),
    ("Modelo semântico em TMDL", "AnaliseComercial.SemanticModel/definition.pbism"),
    ("Relatório em PBIR", "AnaliseComercial.Report/definition.pbir"),
]


def sha256(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def componente_de_dados(raiz: Path, caminho: Path) -> dict:
    relativo = caminho.relative_to(raiz).as_posix()
    return {
        "type": "data",
        "bom-ref": f"data:{relativo}",
        "name": relativo,
        "hashes": [{"alg": "SHA-256", "content": sha256(caminho)}],
        "properties": [{"name": "papel", "value": "base de dados lida pelo Power Query (Folder.Files)"}],
    }


def componente_de_arquivo(nome: str, caminho: str) -> dict:
    # Sem hash: arquivo de texto muda de byte conforme o fim de linha do checkout (CRLF no Windows, LF no Linux).
    return {
        "type": "file",
        "bom-ref": f"file:{caminho}",
        "name": nome,
        "description": caminho,
    }


def montar_sbom(raiz: Path) -> dict:
    dados = [componente_de_dados(raiz, c) for c in sorted((raiz / "data").iterdir()) if c.is_file()]
    arquivos = [componente_de_arquivo(nome, caminho) for nome, caminho in FORMATOS]
    scripts = [componente_de_arquivo(c.name, f"scripts/{c.name}")
               for c in sorted((raiz / "scripts").glob("*")) if c.name != "gerar-sbom.py"]
    ferramentas = [
        {"type": "application", "bom-ref": "tool:power-bi-desktop", "name": "Power BI Desktop",
         "version": VERSAO_DESKTOP, "supplier": {"name": "Microsoft"}},
        {"type": "application", "bom-ref": "tool:python", "name": "Python",
         "description": "Gera o relatório (gerar-relatorio.py) e este SBOM; só biblioteca padrão, sem pacotes externos."},
        {"type": "application", "bom-ref": "tool:excel", "name": "Microsoft Excel",
         "description": "Usado via COM por anonimizar-bases.ps1 para ler as bases originais."},
    ]
    serie = uuid.uuid5(uuid.NAMESPACE_URL, "|".join(c["hashes"][0]["content"] for c in dados))
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{serie}",
        "version": 1,
        "metadata": {
            "component": {"type": "application", "bom-ref": "projeto", "name": NOME_PROJETO,
                          "description": "Relatório Power BI de análise comercial (dados de estudo, empresa fictícia)."},
            "properties": [
                {"name": "limite", "value": "O Power BI Desktop e o serviço de publicação ficam fora do controle do repositório."},
                {"name": "dados-pessoais", "value": "clientes.csv e lojas.csv já saem sem nome, e-mail, documento e gerente."},
            ],
        },
        "components": ferramentas + arquivos + scripts + dados,
        "dependencies": [{"ref": "projeto", "dependsOn": [c["bom-ref"] for c in ferramentas + arquivos + scripts + dados]}],
    }


def main() -> None:
    raiz = Path(sys.argv[1]).resolve()
    saida = raiz / "docs" / "sbom.cyclonedx.json"
    saida.parent.mkdir(exist_ok=True)
    saida.write_text(json.dumps(montar_sbom(raiz), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"SBOM gravado em {saida}")


if __name__ == "__main__":
    main()
