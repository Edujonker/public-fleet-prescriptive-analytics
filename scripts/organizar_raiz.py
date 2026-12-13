#!/usr/bin/env python3
"""Organiza os arquivos soltos na raiz do projeto em pastas.

Uso:
    python scripts/organizar_raiz.py             # simulação (não move nada)
    python scripts/organizar_raiz.py --aplicar   # move os arquivos

Nada é apagado. Move com `git mv` quando o arquivo é versionado, senão `mv`.
Grava o mapa antigo -> novo em logs/organizar_raiz_mapa.tsv e lista os
arquivos de código que citam o nome antigo (para ajuste manual).
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MANTER = {"README.md", "requirements.txt", "pytest.ini"}

DESTINOS_EXATOS = {
    "executar_todos_os_scripts.py": "scripts",
    "executar_tudo.sh": "scripts",
    "credenciais_api.bin": "cofre_senhas",
    "registro_comunicacao.pdf": "registros",
    "package-lock.json": "backup_arquivos_desatualizados/raiz",
}

# Relatórios gerados pelo projeto (reconstruídos a partir dos resultados).
RELATORIOS = {
    "PBS.pdf", "auditoria.pdf", "conciliacao_teorico_pratica.pdf",
    "dissertacao.pdf", "dissertacao_versao_revisada.pdf",
    "documentacao_gestao_de_frotas.pdf", "espanhol.pdf", "ingles.pdf",
    "livro de frotas.pdf", "mapeamento_bpm_projeto.pdf",
    "mapeamento_de_pesquisa.pdf", "mep.pdf", "qualificacao_de_pesquisa.pdf",
    "relatorio.biblionow.docx", "relatorio.biblionow.pdf",
    "relatorio_figuras_memoria_calculo.pdf", "relatorio_loa_pca_2026.pdf",
    "relatorioartigos.pdf", "tcc_eduardo.pdf", "vieses.pdf",
    "declaracao_de_uso_de_ia.pdf", "declaração de uso de ia.pdf",
    "declaraçãode uso de ia.pdf",
}

SUFIXOS_INSTALADOR = (".deb", ".tar.gz", ".AppImage", ".rpm")


def destino(p: Path):
    n = p.name
    if n in MANTER or n.startswith("."):
        return None
    if n in DESTINOS_EXATOS:
        return Path(DESTINOS_EXATOS[n])
    low = n.lower()
    if low.endswith(".csv"):
        return Path("data_CSV")
    if low.endswith(".log"):
        return Path("logs")
    if low.endswith(SUFIXOS_INSTALADOR):
        return Path("instaladores")
    if low.endswith((".png", ".jpg", ".jpeg", ".svg")):
        return Path("relatorios/figuras")
    if n in RELATORIOS:
        return Path("relatorios/principais")
    # demais PDFs, DOCX, XLSX: documentos recebidos / material de apoio
    if low.endswith((".pdf", ".docx", ".xlsx", ".doc", ".xls", ".pptx")):
        return Path("documentos_recebidos")
    return Path("documentos_recebidos/outros")


def versionado(p: Path) -> bool:
    r = subprocess.run(["git", "ls-files", "--error-unmatch", str(p.relative_to(RAIZ))],
                       cwd=RAIZ, capture_output=True)
    return r.returncode == 0


def citacoes(nome: str):
    r = subprocess.run(
        ["grep", "-rIl", "--include=*.py", "--include=*.sh", "--include=*.md",
         "--exclude-dir=.venv", "--exclude-dir=.git", "--exclude-dir=node_modules",
         "--exclude-dir=backup_arquivos_desatualizados", "-F", nome, "."],
        cwd=RAIZ, capture_output=True, text=True)
    return [x for x in r.stdout.splitlines() if x]


EXCLUIR_REESCRITA = ("public-fleet-prescriptive-analytics", ".venv", ".git", "node_modules",
                     "backup_arquivos_desatualizados", "logs", "scripts/organizar_raiz.py")


def reescrever(mapa, aplicar):
    """Troca literais entre aspas ("nome.pdf") pelo novo caminho relativo à raiz."""
    import re
    total = 0
    arquivos = []
    import os
    for dirpath, dirnames, filenames in os.walk(RAIZ):
        reld = Path(dirpath).relative_to(RAIZ).as_posix()
        dirnames[:] = [d for d in dirnames if not any((reld + "/" + d).lstrip("./") == e for e in EXCLUIR_REESCRITA)]
        arquivos += [Path(dirpath) / f for f in filenames if f.endswith((".py", ".sh"))]
    for f in sorted(arquivos):
        rel = f.relative_to(RAIZ).as_posix()
        if any(rel == e or rel.startswith(e + "/") for e in EXCLUIR_REESCRITA):
            continue
        try:
            txt = f.read_text(encoding="utf-8")
        except Exception:
            continue
        if not any(src.name in txt for src, _ in mapa):
            continue
        # linhas de cópias espelho (outras pastas) não são alteradas
        espelho = re.compile(r"PDF_DIR|DOCS_DIR|Documentos|relatorios_pdf")
        novos = {src.name: dst.relative_to(RAIZ).as_posix() for src, dst in mapa}
        pad = re.compile(r"(?<=[\"'])(" + "|".join(re.escape(n) for n in sorted(novos, key=len, reverse=True)) + r")(?=[\"'])")
        saida = []
        for linha in txt.splitlines(keepends=True):
            if not espelho.search(linha):
                linha = pad.sub(lambda m: novos[m.group(1)], linha)
            saida.append(linha)
        novo = "".join(saida)
        if novo != txt:
            n = sum(1 for a, b in zip(txt.splitlines(), novo.splitlines()) if a != b)
            total += n
            print(f"  reescreve {rel} ({n} linhas)")
            if aplicar:
                f.write_text(novo, encoding="utf-8")
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args()

    mapa = []
    for p in sorted(RAIZ.iterdir()):
        if not p.is_file():
            continue
        d = destino(p)
        if d is None:
            continue
        mapa.append((p, RAIZ / d / p.name))

    print(f"{'APLICANDO' if a.aplicar else 'SIMULAÇÃO'}: {len(mapa)} arquivos soltos na raiz\n")
    for src, dst in mapa:
        print(f"{src.name}  ->  {dst.parent.relative_to(RAIZ)}/")
        refs = citacoes(src.name) if not a.aplicar and src.suffix in {".py", ".sh", ".pdf", ".docx", ".png", ".log", ".bin", ".json"} else []
        if refs:
            print(f"    citado em {len(refs)} arquivo(s) de código: {', '.join(refs[:4])}{' ...' if len(refs) > 4 else ''}")
    print("\nReescrita de caminhos:")
    reescrever(mapa, a.aplicar)
    if not a.aplicar:
        print("\nNada foi movido. Use --aplicar para executar.")
        return 0

    (RAIZ / "logs").mkdir(exist_ok=True)
    linhas = []
    for src, dst in mapa:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            alvo = dst.with_name(f"{dst.stem}__raiz{dst.suffix}")
            print(f"AVISO: {dst.name} já existe no destino; gravando como {alvo.name}")
            dst = alvo
        if versionado(src):
            subprocess.run(["git", "mv", str(src), str(dst)], cwd=RAIZ, check=True)
        else:
            shutil.move(str(src), str(dst))
        linhas.append(f"{src.relative_to(RAIZ)}\t{dst.relative_to(RAIZ)}")
    mapa_tsv = RAIZ / "logs" / "organizar_raiz_mapa.tsv"
    mapa_tsv.write_text("antigo\tnovo\n" + "\n".join(linhas) + "\n", encoding="utf-8")
    print(f"\nMapa gravado em {mapa_tsv.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
