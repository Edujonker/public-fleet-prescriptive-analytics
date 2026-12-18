#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera README.pdf (e cópias espelho em relatorios_pdf/README.pdf e Documentos/README.pdf)
a partir do README.md oficial atualizado, contendo toda a arquitetura, métricas auditadas,
catálogo de entregáveis e o histórico completo de versões e modificações (v1.0 -> v6.0)
desde o início do programa.

Autor: Eduardo Lopes Jonker (PPGCAP / CCT / UDESC)
"""
from __future__ import annotations

import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

import markdown
import weasyprint

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import uso_etico_ia
uso_etico_ia.ativar()

ROOT = SCRIPT_DIR.parent
README_MD = ROOT / "README.md"
SAIDA_PDF = ROOT / "README.pdf"
SAIDA_HTML = ROOT / "relatorios" / "README.html"


def limpar_para_pdf(md_text: str) -> str:
    """Limpa elementos específicos de GitHub Markdown para renderização impecável em PDF."""
    # 1. Remove o bloco inline de uso ético de IA (uso_etico_ia.ativar() insere limpo sem duplicar)
    md_text = re.sub(
        r"<!-- inicio-uso-etico-ia -->.*?<!-- fim-uso-etico-ia -->",
        "",
        md_text,
        flags=re.S,
    )

    # 2. Expande <details><summary>...</summary>...</details> em seção visível no PDF
    def _expand_details(m: re.Match) -> str:
        inner = m.group(1)
        inner = re.sub(r"<summary>(.*?)</summary>", r"\n### \1\n", inner, flags=re.S)
        inner = re.sub(r"</?b>", "", inner)
        return "\n" + inner.strip() + "\n"

    md_text = re.sub(r"<details>(.*?)</details>", _expand_details, md_text, flags=re.S)

    # 3. Remove links file:// absolutos enormes mantendo texto clicável/legível
    md_text = re.sub(r"\[([^\]]+)\]\(file:///[^)]+\)", r"\1", md_text)

    # 4. Converte notação LaTeX inline comum ($...$) para Unicode/HTML limpo
    latex_map = [
        (r"\$y_\{i,\s*t\+1\}\s*\\in\s*\\\{0,\s*1\\\}\$", "<i>y</i><sub>i,t+1</sub> ∈ {0, 1}"),
        (r"\$y_\{i,\s*t\+1\}\s*\\in\s*\\mathbb\{R\}_\{\\ge 0\}\$", "<i>y</i><sub>i,t+1</sub> ∈ ℝ<sub>≥0</sub>"),
        (r"\$s\s*\\in\s*\\\{42,\s*123,\s*999\\\}\$", "<i>s</i> ∈ {42, 123, 999}"),
        (r"\$3,17\s*\\times\s*10\^\{-10\}\$", "3,17 × 10⁻¹⁰"),
        (r"\$1,06\s*\\times\s*10\^\{-10\}\$", "1,06 × 10⁻¹⁰"),
        (r"\$8,15\s*\\times\s*10\^\{-06\}\$", "8,15 × 10⁻⁶"),
        (r"\$1,63\s*\\times\s*10\^\{-05\}\$", "1,63 × 10⁻⁵"),
        (r"\$1,05\s*\\times\s*10\^\{-05\}\$", "1,05 × 10⁻⁵"),
        (r"\$<\s*4,5\s*\\times\s*10\^\{-15\}\$", "< 4,5 × 10⁻¹⁵"),
        (r"\$4,50\s*\\times\s*10\^\{-15\}\$", "4,50 × 10⁻¹⁵"),
        (r"\$4,5\s*\\times\s*10\^\{-15\}\$", "4,5 × 10⁻¹⁵"),
        (r"\$4,37\s*\\times\s*10\^\{-6\}\$", "4,37 × 10⁻⁶"),
        (r"\$p\s*<\s*10\^\{-15\}\$", "<i>p</i> < 10⁻¹⁵"),
        (r"\$p\s*<\s*0,001\$", "<i>p</i> < 0,001"),
        (r"\$p\s*=\s*0,000426\$", "<i>p</i> = 0,000426"),
        (r"\$t\s*=\s*3,52\$", "<i>t</i> = 3,52"),
        (r"\$Q\s*=\s*0,5646\$", "<i>Q</i> = 0,5646"),
        (r"\$R\^2\s*=\s*0,243\s*<\s*0,50\$", "<i>R</i>² = 0,243 < 0,50"),
        (r"\$R\^2\s*=\s*0,243\$", "<i>R</i>² = 0,243"),
        (r"\$R\^2\$", "<i>R</i>²"),
        (r"\$\\nu\s*=\s*0,0085\$", "ν = 0,0085"),
        (r"\$\\nu\$", "ν"),
        (r"\$\\Delta\$", "Δ"),
        (r"\$\\rho\$", "ρ"),
        (r"\$t\+1\$", "<i>t</i>+1"),
        (r"\$M\+P\$", "<i>M+P</i>"),
        (r"\$M\$", "<i>M</i>"),
        (r"\$B_t\$", "<i>B</i><sub>t</sub>"),
        (r"\$H_t\$", "<i>H</i><sub>t</sub>"),
        (r"\$J\$", "<i>J</i>"),
        (r"\$W\$", "<i>W</i>"),
        (r"\$Q\$", "<i>Q</i>"),
    ]
    for pat, rep in latex_map:
        md_text = re.sub(pat, rep, md_text)

    # 4b. Conversor genérico de qualquer LaTeX inline restante ($...$, excluindo moeda R$ ... R$)
    def _conv_math(m: re.Match) -> str:
        expr = m.group(1)
        # Ignora faixas que pareçam valores em reais ou variáveis shell
        if expr.startswith(" ") or expr.endswith(" ") or len(expr) > 70:
            return m.group(0)
        expr = expr.replace(r"\times", "×").replace(r"\chi", "χ").replace(r"\epsilon", "ε")
        expr = expr.replace(r"\nu", "ν").replace(r"\Delta", "Δ").replace(r"\rho", "ρ")
        expr = expr.replace(r"\tau", "τ").replace(r"\le", "≤").replace(r"\ge", "≥")
        expr = expr.replace(r"\approx", "≈").replace(r"\in", "∈")
        expr = re.sub(r"\^\{([^}]+)\}", r"<sup>\1</sup>", expr)
        expr = re.sub(r"\^([0-9a-zA-Z+-])", r"<sup>\1</sup>", expr)
        expr = re.sub(r"_\{([^}]+)\}", r"<sub>\1</sub>", expr)
        return expr

    md_text = re.sub(r"(?<!R)\$([^$\n]{1,65})\$", _conv_math, md_text)

    # 5. Substitui emojis por rótulos/símbolos limpos suportados por DejaVu Sans (evita quadros vazios)
    emoji_map = {
        "✅": "[OK]",
        "⚠️": "[PARCIAL]",
        "❌": "[NÃO]",
        "🏆": "★",
        "📌 ": "",
        "🕰️ ": "",
        "📚 ": "",
        "📄 ": "",
        "🔍 ": "",
        "📊 ": "",
        "📈 ": "",
        "🔬 ": "",
        "🛠️ ": "",
        "🔐 ": "",
        "🤖 ": "",
        "🖥️ ": "",
        "🗂️ ": "",
        "🏗️ ": "",
        "⚙️ ": "",
        "💾 ": "",
        "🧪 ": "",
        "🚀 ": "",
        "📦 ": "",
        "🔄 ": "",
        "📖 ": "",
        "🗺️ ": "",
        "📬 ": "",
    }
    for k, v in emoji_map.items():
        md_text = md_text.replace(k, v)

    # 6. Remove o H1 inicial do markdown (pois já temos capa executiva)
    md_text = re.sub(r"^#\s+[^\n]+\n+", "", md_text, count=1)

    return md_text.strip()


CSS = """
@page {
    size: A4 portrait;
    margin: 16mm 13mm 16mm 13mm;
    @top-left {
        content: "README Oficial v6.0 · Analítica Prescritiva & XAI (SEA/SC · PPGCAP/UDESC)";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.1pt;
        color: #64748b;
    }
    @top-right {
        content: "Eduardo Lopes Jonker";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.1pt;
        color: #64748b;
    }
    @bottom-left {
        content: "Documentação Técnica e Histórico Completo de Versões (v1.0 → v6.0)";
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.1pt;
        color: #64748b;
    }
    @bottom-right {
        content: "Página " counter(page) " de " counter(pages);
        font-family: 'DejaVu Sans', sans-serif;
        font-size: 7.3pt;
        font-weight: bold;
        color: #0f385a;
    }
}
@page :first {
    margin: 0;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-left { content: none; }
    @bottom-right { content: none; }
}
body {
    font-family: 'DejaVu Sans', sans-serif;
    font-size: 8.3pt;
    line-height: 1.44;
    color: #1e293b;
    margin: 0;
}
.capa {
    page-break-after: always;
    background: linear-gradient(155deg, #0f385a 0%, #004d2c 55%, #00693e 100%);
    color: #ffffff;
    min-height: 297mm;
    padding: 24mm 18mm 18mm 18mm;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.capa-tag {
    display: inline-block;
    background: rgba(255,255,255,0.16);
    border: 1pt solid rgba(255,255,255,0.45);
    padding: 3.5pt 11pt;
    border-radius: 12pt;
    font-size: 8.3pt;
    font-weight: bold;
    letter-spacing: 0.6pt;
    text-transform: uppercase;
    color: #ffe082;
    margin-bottom: 6mm;
}
.capa h1 {
    font-size: 22.5pt;
    line-height: 1.24;
    margin: 0 0 5mm 0;
    color: #ffffff;
    border: none;
    padding: 0;
}
.capa h2 {
    font-size: 11pt;
    font-weight: normal;
    line-height: 1.5;
    color: #e6f4ee;
    margin: 0 0 8mm 0;
    border: none;
}
.capa-stats {
    display: flex;
    gap: 8pt;
    margin: 6mm 0;
}
.capa-stat {
    flex: 1;
    background: rgba(255,255,255,0.12);
    border: 0.8pt solid rgba(255,255,255,0.3);
    border-radius: 4pt;
    padding: 7.5pt 9pt;
}
.capa-stat b {
    display: block;
    font-size: 13.5pt;
    color: #ffe082;
}
.capa-stat span {
    font-size: 7.5pt;
    color: #f0fdf4;
}
.capa-timeline {
    background: rgba(255,255,255,0.10);
    border: 0.8pt solid rgba(255,255,255,0.28);
    border-radius: 4pt;
    padding: 8pt 11pt;
    margin: 4mm 0;
    font-size: 8.2pt;
    line-height: 1.55;
    color: #f1f5f9;
}
.capa-timeline b { color: #ffe082; }
.capa-box {
    background: rgba(0,0,0,0.26);
    border-left: 3.5pt solid #ffe082;
    padding: 10pt 13pt;
    border-radius: 0 4pt 4pt 0;
    font-size: 8.8pt;
    line-height: 1.58;
}
h1 {
    font-size: 13pt;
    color: #004d2c;
    border-bottom: 1.6pt solid #00693e;
    padding-bottom: 3pt;
    margin: 12pt 0 6pt 0;
    page-break-after: avoid;
}
h2 {
    font-size: 11pt;
    color: #0f385a;
    border-bottom: 1pt solid #cbd5e1;
    padding-bottom: 2.5pt;
    margin: 11pt 0 5pt 0;
    page-break-after: avoid;
}
h3 {
    font-size: 9.4pt;
    color: #00693e;
    margin: 8pt 0 3.5pt 0;
    page-break-after: avoid;
}
h4 {
    font-size: 8.6pt;
    color: #0f385a;
    margin: 6pt 0 2.5pt 0;
    page-break-after: avoid;
}
p {
    margin: 0 0 5pt 0;
    text-align: justify;
}
ul, ol {
    margin: 3pt 0 6pt 0;
    padding-left: 16pt;
}
li {
    margin-bottom: 2.2pt;
}
hr {
    border: none;
    border-top: 0.7pt solid #cbd5e1;
    margin: 9pt 0;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 5pt 0 8pt 0;
    font-size: 7.4pt;
    table-layout: auto;
}
th {
    background: #0f385a;
    color: #ffffff;
    text-align: left;
    padding: 4pt 5pt;
    border: 0.5pt solid #0c2d48;
    font-weight: bold;
}
td {
    border: 0.5pt solid #cbd5e1;
    padding: 3.5pt 5pt;
    vertical-align: top;
    word-wrap: break-word;
    overflow-wrap: break-word;
}
tr:nth-child(even) td {
    background: #f8fafc;
}
blockquote {
    background: #f0fdf4;
    border-left: 3pt solid #00693e;
    padding: 6pt 9pt;
    margin: 6pt 0;
    font-size: 8pt;
    border-radius: 0 3pt 3pt 0;
}
code {
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 7.1pt;
    background: #eef3f0;
    padding: 0.5pt 2.5pt;
    border-radius: 2pt;
    color: #0f3d29;
    word-break: break-word;
}
pre {
    background: #f1f5f9;
    border: 0.7pt solid #cbd5e1;
    border-left: 3pt solid #0f385a;
    border-radius: 3pt;
    padding: 6pt 8pt;
    margin: 5pt 0 8pt 0;
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 6.5pt;
    line-height: 1.35;
    white-space: pre-wrap;
    word-break: break-word;
    page-break-inside: avoid;
}
pre code {
    background: transparent;
    padding: 0;
    color: #0f172a;
    font-size: 6.5pt;
}
a {
    color: #0f385a;
    text-decoration: none;
}
"""


def main():
    print("=" * 76)
    print("GERAÇÃO DO README.pdf OFICIAL (v6.0 · Eduardo Lopes Jonker)")
    print("=" * 76)
    hoje = datetime.now().strftime("%d/%m/%Y")
    md_raw = README_MD.read_text(encoding="utf-8")
    md_clean = limpar_para_pdf(md_raw)

    body_html = markdown.markdown(
        md_clean,
        extensions=["tables", "fenced_code", "sane_lists", "nl2br"],
    )

    full_html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>README Oficial (v6.0) — Eduardo Lopes Jonker · PPGCAP/UDESC</title>
<style>{CSS}</style>
</head>
<body>

<section class="capa">
  <div>
    <div class="capa-tag">Documentação Técnica Oficial · Versão v6.0 · Histórico Completo</div>
    <h1>Analítica Prescritiva e Inteligência Artificial Explicável para a Gestão de Frota Veicular no Setor Público</h1>
    <h2>Manual de referência do repositório, resultados científicos auditados, arquitetura de software e linha do tempo integral de versões e modificações (<code>v1.0</code> a <code>v6.0</code>) desde o início do programa.</h2>

    <div class="capa-stats">
      <div class="capa-stat"><b>v1.0 → v6.0</b><span>26 commits rastreados + entregas de 14/12/2026</span></div>
      <div class="capa-stat"><b>216 scripts</b><span>81.573 linhas (.py/.R/.sh) · 112 rotas FastAPI</span></div>
      <div class="capa-stat"><b>77.867 OSs</b><span>350.737 itens · R$ 198,81M orçados (SEA/SC)</span></div>
      <div class="capa-stat"><b>20/20 testes</b><span>Pytest + Robustez 1.000× + 100% LGPD</span></div>
    </div>

    <div class="capa-timeline">
      <b>Evolução do Programa:</b><br>
      <b>v1.0 (01/11/2026):</b> Núcleo científico 01–09, 4 artigos SBC, FastAPI e homologação Linux×Windows.<br>
      <b>v2.0 (14–18/11/2026):</b> PRISMA 2020, Neo4j, hipóteses pré-registradas, robustez 1.000×, Biblio-Now e SIGMA.<br>
      <b>v3.0 (23–25/11/2026):</b> TCO quinquenal, PCA 2025/2026, BPM 100%, Qualificação e API Elsevier/Scopus.<br>
      <b>v4.0 (03–07/12/2026):</b> Livro + EPUB, tradução PT-BR local, modelo matemático PBS/PICOC e Vieses NIST SP 1270.<br>
      <b>v5.0 (12–13/12/2026):</b> Obras seminais OpenAlex, DeLong exato, PRISMA 5.330→245 e Pacote dos Orientadores.<br>
      <b>v6.0 (13–14/12/2026):</b> Apresentação Didática de Anomalias (22 slides + 6 casos LGPD), Manual e README PDF.
    </div>
  </div>

  <div class="capa-box">
    <b>Autor / Mestrando:</b> Eduardo Lopes Jonker<br>
    <b>Orientadores:</b> Profa. Dra. Vivian Kremer Kalempa e Prof. Dr. Yuri Kaszubowski Lopes<br>
    <b>Programa:</b> Mestrado em Computação Aplicada (PPGCAP / CCT / UDESC) · Linha MTC<br>
    <b>Base Empírica:</b> Secretaria de Estado da Administração de Santa Catarina (SEA/SC · 2020–2026)<br>
    <b>Data de Emissão:</b> {hoje} · <b>Fonte Sincronizada:</b> <code>README.md</code>
  </div>
</section>

{body_html}

</body>
</html>
"""

    SAIDA_HTML.parent.mkdir(parents=True, exist_ok=True)
    SAIDA_HTML.write_text(full_html, encoding="utf-8")
    print(f"✓ HTML salvo em: {SAIDA_HTML}")

    print("1. Renderizando README.pdf com WeasyPrint (+ Declaração de Uso Ético de IA)...")
    weasyprint.HTML(string=full_html, base_url=str(ROOT)).write_pdf(SAIDA_PDF)
    print(f"✓ PDF gerado: {SAIDA_PDF} ({SAIDA_PDF.stat().st_size / (1024*1024):.2f} MB)")

    destinos = [
        ROOT / "relatorios_pdf" / "README.pdf",
        ROOT / "Documentos" / "README.pdf",
    ]
    for dst in destinos:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SAIDA_PDF, dst)
        print(f"✓ Cópia espelhada: {dst}")

    print("=" * 76)
    print("README.pdf GERADO E ESPELHADO COM SUCESSO!")
    print("=" * 76)


if __name__ == "__main__":
    main()
