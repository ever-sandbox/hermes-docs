# hermes-docs

Documentação da plataforma de CI/CD **Hermes**, organizada pelo [Diátaxis](https://diataxis.fr/):
tutoriais, guias, referência e explicação.

- Site: <https://ever-sandbox.github.io/hermes-docs/>
- Backstage: importe o `catalog-info.yaml` deste repositório. Ele registra o System `hermes`, este
  Component (com TechDocs, `backstage.io/techdocs-ref: dir:.`) e uma Location que traz o
  `hermes-engine` e o `hermes-portal`, que também publicam TechDocs.

## Rodar localmente

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
mkdocs serve            # http://127.0.0.1:8000
mkdocs build --strict   # o mesmo que o CI roda
```

O `mkdocs.yml` usa o plugin `techdocs-core` (o mesmo do Backstage), que já traz o
`mkdocs-material`. Por isso uma única configuração serve ao TechDocs e ao site público.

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
