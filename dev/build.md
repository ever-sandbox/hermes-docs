# O que é construído

O Hermes responde a duas perguntas diferentes:

1. **O que precisa ser verificado neste PR?** A resposta é a **seleção**: só os targets afetados.
2. **A imagem deste código já existe?** A resposta é o **cache por conteúdo**: se existe, não
   constrói de novo.

## 1. A seleção: só o que o PR afetou

Para cada arquivo alterado no PR, o Hermes decide quais targets entram:

| O arquivo alterado está... | Entra no PR |
|---|---|
| dentro de um target | esse target |
| na raiz de um bounded context (`apps/backend/catalogo/`) | todos os targets do contexto |
| em `docs/`, `infra/`, `observability/` ou é um `.md` | nenhum target |
| em `hermes.yml`, `.github/` ou outro arquivo global | **todos** os targets |
| em qualquer outro lugar que o Hermes não reconhece | **todos** os targets (na dúvida, testa mais) |

Depois, entram também os targets que **dependem** dos selecionados (em .NET, veja
[dependências](monorepo.md#dependencias-entre-targets)).

```mermaid
flowchart LR
    F["PR mexe em<br/>shared/libraries/loja-core/"] --> S1["loja-core"]
    S1 --> S2["loja-api<br/>(usa loja-core)"]
    S1 --> S3["catalogo-api<br/>(usa loja-core)"]
    W["web-portal"]:::fora

    classDef fora fill:#f3f4f6,stroke:#9ca3af,color:#6b7280
```

O `web-portal` não usa a biblioteca: fica de fora, e o PR fica mais rápido.

Para ver a seleção na sua máquina:

```bash
hermes plan --base origin/main --why
```

### Em que ordem

Os targets rodam em **ondas**: primeiro quem não depende de ninguém, depois quem depende deles.
Na figura acima, `loja-core` roda na primeira onda e as duas APIs, na segunda.

## 2. O que roda em cada target

Tudo roda em contêiner, com a mesma imagem no CI e na sua máquina. O comando depende da stack:

| Stack | Imagem | Comando |
|---|---|---|
| .NET | `mcr.microsoft.com/dotnet/sdk:8.0` | `dotnet test <arquivo .sln> -c Release` |
| Java (Maven) | `maven:3.9-eclipse-temurin-21` | `mvn -B -q -f pom.xml verify` |
| Java (Gradle) | `gradle:8-jdk21` | `gradle -p <pasta> build` |
| Angular | `node:22-bookworm-slim` | `npm ci` e `npm run build` |

Falhou? É o `TST001`. Rode o mesmo comando na pasta do target para reproduzir.

!!! note "Angular"
    Em Angular, o Hermes roda `npm ci` e `npm run build`. Se você quer testes no CI, chame-os no
    script `build` do `package.json`.

### O build da imagem, ainda no PR

Para cada target selecionado que tem `Dockerfile`, o Hermes também **constrói a imagem sem
publicar**. Assim, um `Dockerfile` quebrado aparece no PR, não depois do merge. Falhou? É o
`BLD001`. Reproduza na **raiz do repositório**:

```bash
docker build -f apps/backend/loja-api/Dockerfile .
```

O contexto do build é a raiz: o `Dockerfile` pode copiar `shared/`.

## 3. Depois do merge: uma imagem, construída uma vez

No push da `main`, o Hermes constrói e **publica** a imagem de cada target que mudou. É essa mesma
imagem, identificada pelo **digest** (`sha256:...`), que passa por `dev`, `homolog` e `prod`. Nada é
reconstruído no caminho.

```mermaid
flowchart TD
    A["Merge na main"] --> B["Hash do conteúdo<br/>do target"]
    B --> C{"Já existe imagem<br/>desse conteúdo?"}
    C -->|sim| D["Reaproveita<br/>(sem build)"]
    C -->|não| E["Constrói e publica"]
    D --> F["Mesmo digest<br/>em dev, homolog e prod"]
    E --> F
```

O **hash de conteúdo** é calculado dos arquivos do target e das bibliotecas de que ele depende.
Mesmos arquivos, mesmo hash, mesma imagem: um revert, por exemplo, volta para a imagem antiga sem
construir nada.

A imagem ganha duas etiquetas para gente ler:

| Etiqueta | Exemplo | Quando |
|---|---|---|
| Candidata | `v1.5.0-rc.7` | quando vai para a candidata de produção |
| Versão | `v1.5.0` | quando chega a produção |

No build, ela ganha também `sha-<12>` (o commit) e `hash-<40>` (o cache). Essas são internas do
Hermes.

O ambiente nunca usa etiqueta: os arquivos de `infra/` apontam sempre para o digest.
