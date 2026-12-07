# Seu monorepo

Um **monorepo de produto** guarda num só repositório tudo o que forma um produto: as APIs, os
workers, o front-end, as bibliotecas compartilhadas, a infraestrutura e a documentação.

O Hermes não precisa de uma lista dos seus serviços. Ele **descobre** cada um olhando os arquivos.

## Produto, target e bounded context

| Palavra | O que é | Exemplo |
|---|---|---|
| **Produto** | O repositório inteiro | `loja` |
| **Target** | Uma parte que pode ser construída, testada e implantada sozinha | `loja-api`, `web-portal` |
| **Bounded context** | Uma pasta que só **agrupa** targets do mesmo assunto | `catalogo/`, com `api/` e `importador/` |
| **Biblioteca** | Um target sem `Dockerfile`: é testado, mas não vira imagem | `loja-core` |

Se você só guardar uma palavra, guarde **target**. Tudo no Hermes acontece por target.

## Onde fica cada coisa

```text
loja/
├── hermes.yml                          # o contrato do repositório com o Hermes
├── apps/
│   ├── backend/
│   │   ├── loja-api/                   # target           → ID loja-api
│   │   └── catalogo/                   # bounded context (só agrupa)
│   │       ├── api/                    # target           → ID catalogo-api
│   │       └── importador/             # target           → ID catalogo-importador
│   └── frontend/
│       └── web-portal/                 # target           → ID web-portal
├── shared/
│   └── libraries/
│       └── loja-core/                  # biblioteca       → ID loja-core
├── infra/
│   └── kubernetes/kustomize/<ID>/      # como cada target roda em cada ambiente
├── observability/                      # dashboards, alertas, runbooks
└── docs/adr/                           # decisões de arquitetura do produto
```

## Como o Hermes reconhece um target

Uma pasta vira target quando tem o **arquivo da stack**:

| Stack | Arquivo |
|---|---|
| .NET | `*.sln` (ou `*.csproj`, se não houver `.sln`) |
| Java | `pom.xml`, `build.gradle` ou `build.gradle.kts` |
| Angular | `angular.json` |

Se a pasta também tem um `Dockerfile`, o target **vira imagem** e pode ir para os ambientes.
Sem `Dockerfile`, ele é só testado: é o caso das bibliotecas.

Repositório com um serviço só, com o arquivo da stack na raiz? O ID é `root`.

## O ID do target

O ID é o nome do target **em todo lugar**. Ele sai da pasta:

| Onde está | ID | Exemplo |
|---|---|---|
| `apps/<categoria>/<target>/` | `<target>` | `apps/backend/loja-api/` → `loja-api` |
| `apps/<categoria>/<bc>/<sub>/` | `<bc>-<sub>` | `apps/backend/catalogo/api/` → `catalogo-api` |
| `shared/libraries/<lib>/` | `<lib>` | `shared/libraries/loja-core/` → `loja-core` |
| raiz do repositório | `root` | repositório com um só serviço |

```mermaid
flowchart LR
    ID["ID<br/>loja-api"] --> I["Imagem<br/>ghcr.io/acme/loja-api"]
    ID --> K["Kubernetes<br/>infra/kubernetes/kustomize/loja-api/"]
    ID --> C["Título do PR<br/>feat(loja-api): ..."]
    ID --> T["Tag da versão<br/>loja-api/v1.5.0"]
```

Regras:

- minúsculas, com hífen, sem acento: `loja-api`;
- nunca o nome de um ambiente: `loja-api-prod` é errado;
- **único** no repositório: duas pastas com o mesmo ID param o plano até uma ser renomeada;
- uma pasta, uma stack: `pom.xml` e `angular.json` juntos é erro.

## Dependências entre targets

Quando uma biblioteca muda, quem usa a biblioteca precisa ser testado de novo. Hoje o Hermes
enxerga essa ligação **em .NET**: pelos `<ProjectReference>` dos `.csproj`.

```mermaid
flowchart LR
    L["loja-core<br/>(biblioteca)"] --> A["loja-api"]
    L --> W["catalogo-api"]
```

Mudou a `loja-core`? A `loja-api` e a `catalogo-api` entram no PR também, e são testadas **depois**
da biblioteca.

!!! warning "Java e Angular"
    Em Java e Angular, o Hermes ainda não lê as dependências entre targets. Se uma biblioteca
    compartilhada dessas stacks mudar, só ela é testada no PR. Teste os consumidores localmente.

## O que não gera imagem nova

Mudar só estes arquivos não reconstrói nenhum serviço:

- `infra/`, `.github/`, `hermes.yml`;
- `docs/` da raiz e `observability/`;
- no topo da pasta de um target: `docs/`, `mkdocs.yml` e `catalog-info.yaml`.

O resto da pasta do target conta, inclusive o `README.md`.

## Adicionar um serviço novo

Crie a pasta no lugar certo, com o arquivo da stack, o `Dockerfile` e a base do Kustomize em
`infra/kubernetes/kustomize/<ID>/base/`. Sem essa base, o `Hermes CI` bloqueia com `CFG012`. O
passo a passo está em
[Adicionar um target](https://ever-sandbox.github.io/hermes-docs/guias/adicionar-target/).
