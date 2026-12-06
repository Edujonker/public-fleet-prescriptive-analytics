# Tradução local dos artigos para o português

`traduzir_pt.py` traduz os artigos em PDF do projeto para o português (pt-BR) e grava, para cada um, uma cópia em **PDF** em `arquivos_traduzidos/pdf/` e outra em **EPUB** em `arquivos_traduzidos/epub/`. As duas pastas repetem as pastas de eixo temático de `artigos_por_eixo/` (o eixo vem de `artigos_por_eixo/INDICE.csv`).

```
arquivos_traduzidos/
├── pdf/<eixo>/[<domínio>/]<nome>_pt.pdf
├── epub/<eixo>/[<domínio>/]<nome>_pt.epub
└── manifesto.json
```

A tradução roda no computador. Nenhum texto é enviado a serviços externos. A ferramenta usa os modelos abertos do [Argos Translate](https://github.com/argosopentech/argos-translate) (OpenNMT), executados com `ctranslate2` e `sentencepiece`, sem PyTorch. Inglês e espanhol têm modelo direto para o português. Francês, alemão, italiano, chinês, japonês, russo e outros passam pelo inglês. Cada modelo tem cerca de 80 MB, é baixado uma vez e fica em `traducao/modelos/`.

## Instalação

```bash
.venv/bin/pip install -r traducao/requirements.txt
.venv/bin/python traducao/traduzir_pt.py modelos --baixar en es   # opcional: baixa na primeira tradução, se faltar
```

## Uso (a partir da raiz do projeto)

| Tarefa | Comando |
|---|---|
| Traduzir um artigo | `.venv/bin/python traducao/traduzir_pt.py traduzir artigos/<arquivo>.pdf` |
| Traduzir um eixo inteiro | `.venv/bin/python traducao/traduzir_pt.py traduzir artigos_por_eixo/04_Manutencao_Confiabilidade_e_Frotas` |
| Traduzir o acervo aos poucos | `.venv/bin/python traducao/traduzir_pt.py traduzir --acervo --limite 20` |
| Ver o que está desatualizado | `.venv/bin/python traducao/traduzir_pt.py verificar` |
| Refazer só o desatualizado | `.venv/bin/python traducao/traduzir_pt.py atualizar` |
| Traduzir um trecho | `.venv/bin/python traducao/traduzir_pt.py texto "Predictive maintenance reduces downtime."` |

Desempenho medido: um artigo de 19 páginas (310 frases) levou cerca de 25 s em CPU. A primeira tradução do acervo (1.312 PDFs) terminou em 05/12/2026 com 1.275 artigos traduzidos, 13 já em português e 9 sem texto extraível.

## Manutenção das cópias

- **Manifesto** (`arquivos_traduzidos/manifesto.json`): guarda, por original, o hash do arquivo, o idioma, o modelo, o hash do glossário e os caminhos do PDF e do EPUB. `verificar` compara tudo com o estado atual e lista o que mudou. Um lote interrompido continua de onde parou, porque o que já está atualizado é pulado.
- **Cache de frases** (`traducao/cache/segmentos.sqlite3`): cada frase traduzida fica guardada. Refazer um documento só envia ao modelo as frases novas.
- **Glossário** (`traducao/glossario.csv`): correções aplicadas depois da tradução, por expressão regular. Exemplos: "recordatório" vira "revocação", "ordens de trabalho" vira "ordens de serviço", e formas de Portugal viram as do Brasil. Ao mudar o glossário, `atualizar` regera as cópias usando o cache, sem retraduzir.
- Artigos já em português, PDFs sem texto (imagem escaneada) e idiomas sem modelo ficam registrados no manifesto e não são reprocessados.

## O que a ferramenta faz com o PDF

A ferramenta extrai o texto por blocos e remove cabeçalhos e rodapés repetidos. Reconstrói a ordem de leitura em duas colunas e junta palavras hifenizadas e parágrafos cortados entre colunas ou páginas. Detecta títulos, listas e tabelas e traduz o conteúdo das células. As imagens são preservadas, e cada página de origem fica marcada ("página N do original"). A partir do título "References" (ou equivalente), a bibliografia fica no idioma original. URLs, DOIs e e-mails também não são traduzidos.

## Limites

- É **tradução automática, não revisada**. Termos técnicos e números podem mudar. Para citar, confira o original.
- Fórmulas matemáticas e layouts complexos podem sair desalinhados. Tabelas são extraídas em grade simples.
- PDFs escaneados (só imagem) não têm texto. Precisariam de OCR, que a ferramenta não faz.
- As cópias traduzidas são obras derivadas de textos de terceiros, para estudo pessoal. Por isso os PDFs, os EPUBs e o manifesto de `arquivos_traduzidos/` ficam fora do Git (`.gitignore`).
