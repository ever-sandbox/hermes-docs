# hermes-docs

Documentação da plataforma de CI/CD **Hermes**, organizada pelo [Diátaxis](https://diataxis.fr/):
tutoriais, guias, referência e explicação.

- Site: <https://ever-sandbox.github.io/hermes-docs/>
- Backstage: importe o `catalog-info.yaml` deste repositório. Ele registra o System `hermes`, este
  Component (com TechDocs, `backstage.io/techdocs-ref: dir:.`), o Component `hermes-docs-dev`
  (o site dos devs, só com o link: o TechDocs pede um `mkdocs.yml` na pasta das páginas ou acima
  dela, e o `dev/` herda a configuração da raiz) e uma Location que traz o `hermes-engine` e o
  `hermes-portal`, que também publicam TechDocs.

## Duas configurações

| Arquivo | Para quê | Tema |
|---|---|---|
| `mkdocs.yml` | TechDocs no Backstage (plugin `techdocs-core`, o mesmo que o portal usa) | Material reduzido pelo techdocs-core |
| `mkdocs.site.yml` | Site público no GitHub Pages | Material completo |

O `mkdocs.site.yml` herda o `mkdocs.yml` com `INHERIT` (navegação, metadados, logo) e troca o
`techdocs-core` pelo plugin `search`. O motivo: o techdocs-core zera `theme.palette`, adiciona
recursos de tema próprios e liga as extensões de Markdown por conta própria. No site público
queremos paleta clara/escura, fontes, `navigation.instant` e os diagramas com zoom.

Como o `INHERIT` mescla: dicionários são mesclados chave a chave; listas (`plugins`,
`markdown_extensions`, `extra_css`, `theme.features`) são substituídas por inteiro. Por isso o
`mkdocs.site.yml` repete a lista completa de extensões, igual à que o techdocs-core liga, para as
páginas renderizarem do mesmo jeito nos dois lugares.

O CI (`.github/workflows/docs.yml`) compila as duas com `--strict`; só o site público vai para o
Pages.

## Guia rápido (HTML)

`docs/guia-rapido/index.html` é o **Hermes em 10 minutos**: uma página HTML só, sem MkDocs, para
quem desenvolve ler de uma vez (o caminho até produção, os conceitos, o CI vermelho, os gates e o
que fazer num incidente). O MkDocs copia o arquivo como está para `site/guia-rapido/`; os botões
do início dos dois sites apontam para ele. O CSS e o JS ficam dentro do arquivo, com as cores da
marca. O `conferir_vocabulario.py` também confere o texto visível dele.

Mudou algo na página de um guia do `dev/`? Confira se o guia rápido diz a mesma coisa.

## Identidade visual

- Ícone em `docs/assets/hermes-icon.svg` (logo) e `.png` (favicon), copiados do `hermes-engine`.
- Cores e estilo em `docs/stylesheets/extra.css` (vale nos dois lugares): azul `#1E3A8A` →
  `#0F172A` e âmbar `#FBBF24` / `#F59E0B`. Links e destaques têm contraste AA nos modos claro e
  escuro; os valores e as razões estão no topo do arquivo.
- `docs/stylesheets/site.css` (só no site público): diagramas e o modal de ampliação.
- Fontes Inter e JetBrains Mono (Google Fonts, pelo tema Material) só no site público.

## Diagramas Mermaid

Escreva os diagramas em blocos ` ```mermaid `, como sempre.

- **Site público:** a fence sai como `<pre class="hermes-mermaid">`, fora da integração do
  Material (que desenha num shadow DOM fechado, inacessível ao JS da página). O
  `docs/javascripts/diagramas.js` carrega o Mermaid `11.17.2` do jsDelivr com SRI, desenha com
  as cores da marca (e redesenha ao trocar claro/escuro) e põe um botão de ampliar em cada
  diagrama. O modal tem zoom pela roda do mouse, pinça e botões `+` / `−` / ajustar, arrastar
  para mover, tela cheia e fecha com `Esc` ou clique fora. Funciona com `navigation.instant`.
  Se o Mermaid não carregar, o código-fonte do diagrama aparece no lugar.
- **Backstage (TechDocs):** o Backstage não roda JS customizado da documentação. A fence continua
  como `<pre class="mermaid">`: com o addon de Mermaid do TechDocs instalado no portal, o diagrama
  é desenhado (sem o zoom); sem o addon, aparece o código-fonte. As cores e o estilo do
  `extra.css` valem lá também. A página inicial avisa o leitor ("Diagramas no Backstage") e
  aponta o site publicado.

Para trocar a versão do Mermaid, atualize `MERMAID_SRC` e `MERMAID_SRI` no `diagramas.js`
(SRI: `openssl dgst -sha384 -binary mermaid.min.js | openssl base64 -A`).

## Rodar localmente

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

mkdocs serve -f mkdocs.site.yml            # site público, http://127.0.0.1:8000
mkdocs serve                               # como o TechDocs vê

# O mesmo que o CI roda:
mkdocs build --strict --site-dir /tmp/techdocs
mkdocs build --strict -f mkdocs.site.yml   # gera ./site
python -m http.server -d site 8000         # confere o build estático
```

## A documentação acompanha o engine

`tools/engine.json` é o inventário do engine na versão documentada: regras, ADRs, comandos e campos.
O CI (`python tools/conferir_engine.py verificar`) falha, sem usar a rede, se uma página perde algum
item ou se um exemplo usa outra versão. Quando a rede ajuda, o CI também confere o inventário com a
tag e **falha** se a `main` do engine já tem algo novo (regra, ADR, comando ou campo): atualize o
inventário e as páginas no mesmo PR. Cada regra tem a sua seção em `referencia/regras.md`, com a
âncora `{#<id em minúsculas>}`, porque o comentário do PR e o portal linkam para ela.

Ao sair uma versão do engine:

```bash
git clone --depth 1 --branch hermes/vX.Y.Z https://github.com/<org>/hermes-engine /tmp/engine
python tools/conferir_engine.py inventario --engine /tmp/engine --ref hermes/vX.Y.Z
python tools/conferir_engine.py verificar     # o que falta escrever
python -m unittest discover -s tests
```

## Termos oficiais

A mesma coisa tem o mesmo nome no portal, no PR, no Teams, no CLI e aqui: target (não alvo),
waiver (o verbo é dispensar), onda, etapa, caminho até produção, candidata (rc), aceite,
pós-mortem... A tabela e o porquê de cada escolha estão em
[Glossário › Termos oficiais](docs/referencia/glossario.md#termos-oficiais); a mesma lista, legível
por máquina, em `tools/termos.json`. O CI (`python tools/conferir_vocabulario.py`) reprova as
variantes proibidas fora de código e confere que cada termo do glossário dos devs (`dev/`) linka a
sua seção no glossário completo.

## Contribuir

- Escreva em português do Brasil; identificadores de código em inglês.
- Cada página tem um tipo só: tutorial (aprender fazendo), guia (resolver uma tarefa), referência
  (consultar) ou explicação (entender o porquê).
- As fontes de verdade ficam no [`hermes-engine`](https://github.com/ever-sandbox/hermes-engine):
  JSON Schemas, código do CLI, catálogo de regras e ADRs. Não documente comportamento que o engine
  não tem; quando algo ainda não existe, diga isso.
- Repositório público: use a org fictícia `acme` nos exemplos e nunca inclua dados internos,
  nomes de pessoas, hosts ou credenciais.
- PRs pequenos, Conventional Commits, squash merge com o check `Hermes CI` verde.
