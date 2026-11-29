# Adicionar um target

Um **target** é uma parte do repositório que dá para construir sozinha: um serviço, um
front-end ou uma biblioteca. Este guia cria um target novo num monorepo que já usa o Hermes.

!!! note "Não existe lista de targets"
    Você **não** cadastra o target em lugar nenhum. O Hermes **descobre** os targets olhando as
    pastas e os arquivos. Basta criar a pasta certa com o arquivo certo.

## Quando usar este guia

- Você vai criar um serviço, uma API, um worker, um front-end ou uma biblioteca nova.
- O repositório já foi adotado pelo Hermes. Se não foi, veja
  [Adotar um repositório](adotar-repositorio.md).

## O que você precisa antes

- [ ] O CLI `hermes` instalado (`hermes --version`).
- [ ] O `hermes-org.yml` da org à mão. O `init` usa o `registry` dele para gerar a base do
      Kustomize.
- [ ] Um nome para o target, em letras minúsculas e com `-` (kebab-case). Exemplo: `loja-api`.

## Como o Hermes enxerga um target

```mermaid
flowchart LR
    P["Pasta no lugar certo"] --> M["Marcador da stack"]
    M --> ID["ID do target"]
    ID --> IMG["Imagem: registry/ID"]
    ID --> OV["Overlays: infra/kubernetes/kustomize/ID/"]
    ID --> TAG["Tag: ID/vX.Y.Z"]
    ID --> CHK["Nome nos checks"]
```

O ID é o nome do target em todo lugar. Por isso ele precisa ser único.

## Passo a passo

1. **Crie a pasta no lugar certo.** A pasta decide o ID:

    | Tipo | Pasta | ID |
    |---|---|---|
    | Target direto | `apps/<categoria>/<target>/` | `<target>` |
    | Subtarget de bounded context | `apps/<categoria>/<bc>/<sub>/` | `<bc>-<sub>` |
    | Biblioteca compartilhada | `shared/libraries/<lib>/` | `<lib>` |
    | Raiz do repositório | `.` | `root` |
    | Outro caminho (fora do padrão) | qualquer outro | o caminho com `-` |

    Exemplo: `apps/backend/loja-api/` vira o target `loja-api`.

    **Atenção: o ID precisa ser único.** IDs repetidos são erro. Desde a v0.20.0, o nome da
    imagem não leva o nome do produto (é `<registry>/<alvo>`). Então o ID precisa ser único
    também entre os produtos que publicam no mesmo registry.

2. **Coloque o marcador da stack** na pasta do target:

    | Stack | Marcador |
    |---|---|
    | .NET | `*.sln` na raiz do target; os `.csproj` de `src/` e `tests/` pertencem a ele. Sem `.sln`, cada `*.csproj` é um target |
    | Java | `pom.xml`, `build.gradle` ou `build.gradle.kts` |
    | Angular | `angular.json` |

    Em .NET, as dependências entre targets vêm do `<ProjectReference>`. Se o target A depende do
    B, quando B muda, A também entra no plano, numa wave (etapa) posterior.

3. **Adicione um `Dockerfile`** na pasta do target, se ele vai ser implantado. Uma biblioteca
   não precisa.

    O `Dockerfile` só deve copiar arquivos do próprio target e das dependências internas dele.
    O que vier de fora fica fora do [hash de conteúdo](../explicacao/cache-por-conteudo.md), e o
    Hermes pode reaproveitar uma imagem velha sem perceber a mudança.

4. **Gere a base do Kustomize.** Todo target com `Dockerfile` precisa do arquivo
   `infra/kubernetes/kustomize/<alvo>/base/kustomization.yaml`. Rode o `init` de novo. Ele cria
   só o que falta e não mexe no resto:

    ```bash
    hermes init --org hermes-org.yml
    ```

    A base gerada tem um `Deployment` com a imagem `<registry>/<alvo>`, porta 8080 e
    `securityContext` restrito. Ajuste ao seu serviço (porta, variáveis, recursos).

5. **Configure o smoke (opcional, recomendado).** O smoke chama uma URL de saúde depois de cada
   promoção para um ambiente com `smoke: true`. Se falhar, o Hermes faz
   [rollback](rollback.md) sozinho.

    ```yaml title="hermes.yml"
    alvos:
      smoke:
        loja-api:
          porta: 8080
          caminho: /health
          contem: '"status":"ok"'      # opcional: texto esperado na resposta
          urls:                         # opcional: URL base por ambiente
            homolog: https://loja-api.homolog.acme.example
    ```

    Sem `urls`, o Hermes testa subindo a imagem num contêiner. Com `urls`, testa o ambiente de
    verdade.

6. **Confira no seu computador:**

    ```bash
    hermes doctor                        # "alvos" e "padrão" mostram o target novo
    hermes plan --base origin/main --why
    ```

    O `--why` diz **por que** cada target entrou no plano. Num repositório com `Makefile`, use
    `make doctor` e `make plan`.

7. **Abra o PR.** O PR roda os testes do target novo. Lembre: o smoke que você pôs no
   `hermes.yml` só vale depois do merge, porque o Hermes lê o `hermes.yml` da base.

!!! tip "Repositório com Claude Code"
    Se o repositório tem a skill `novo-target` (como o repositório de exemplo), peça a ela para
    criar o target. Ela segue os mesmos passos e roda `hermes doctor` e `hermes plan` no fim.

## Como saber que deu certo

- `hermes doctor` lista o target novo em `alvos`, com a stack entre parênteses, por exemplo
  `loja-api (dotnet)`.
- `hermes doctor` mostra `kustomize` ok: todo target com `Dockerfile` tem base.
- `hermes plan --base origin/main --why` mostra o target novo no plano.
- Depois do merge, o build publica a imagem e o target entra na cadeia de promoção. A primeira
  versão de um target que ainda não tem tag é `0.1.0`.

## Ajustes por target

Para desligar os testes de um target específico (por exemplo, código legado em reescrita), use
um override no `hermes.yml`:

```yaml title="hermes.yml"
alvos:
  overrides:
    - path: apps/legado/legado-api
      testes: false
```

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| `CFG012` no PR | Target com `Dockerfile` sem `infra/kubernetes/kustomize/<alvo>/base/kustomization.yaml` | Rode `hermes init --org hermes-org.yml` |
| `doctor`: `kustomize` com `targets com Dockerfile sem base` | Mesmo caso do `CFG012` | Idem |
| Erro de ID repetido | Dois targets com o mesmo ID | Renomeie uma das pastas |
| `doctor`: aviso em `padrão` | A pasta está fora de `apps/<categoria>/` ou `shared/libraries/` | Mova para o padrão. O ID fica mais curto e previsível |
| O target não aparece em `alvos` | Falta o marcador da stack | Confira o `.sln`/`.csproj`, `pom.xml`, `build.gradle` ou `angular.json` |
| `init` não gerou a base | Faltou o `registry` | Rode com `--org hermes-org.yml` ou `--registry` |
