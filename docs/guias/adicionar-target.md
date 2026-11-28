# Adicionar um target

Um target é uma unidade construível do repositório: um serviço, um front-end ou uma biblioteca.
O Hermes **descobre** os targets pelos arquivos. Não existe lista de targets no `hermes.yml`.

## 1. Crie a pasta no lugar certo

| Tipo | Pasta | ID |
|---|---|---|
| Target direto | `apps/<categoria>/<target>/` | `<target>` |
| Subtarget de bounded context | `apps/<categoria>/<bc>/<sub>/` | `<bc>-<sub>` |
| Biblioteca compartilhada | `shared/libraries/<lib>/` | `<lib>` |
| Raiz do repositório | `.` | `root` |

O ID é usado no nome da imagem (`<registry>/<alvo>`), na pasta dos overlays
(`infra/kubernetes/kustomize/<alvo>/`), nos checks e nas tags (`<alvo>/vX.Y.Z`). IDs repetidos
são erro. Como a imagem não leva o nome do produto (desde a v0.20.0), o ID precisa ser único
entre os produtos que publicam no mesmo registry.

## 2. Coloque o marcador da stack

| Stack | Marcador |
|---|---|
| .NET | `*.sln` na raiz do target; os `.csproj` de `src/` e `tests/` pertencem a ele |
| Java | `pom.xml`, `build.gradle` ou `build.gradle.kts` |
| Angular | `angular.json` |

Dependências .NET entre targets vêm de `<ProjectReference>`. Um target que depende de outro
entra no plano quando a dependência muda, numa wave posterior.

Para ser implantável, o target precisa de um `Dockerfile` na pasta dele. O `Dockerfile` não deve
copiar nada fora do target e das dependências internas, senão essa parte fica fora do
[hash de conteúdo](../explicacao/cache-por-conteudo.md).

## 3. Gere a base do Kustomize

Todo target com `Dockerfile` precisa de `infra/kubernetes/kustomize/<alvo>/base/kustomization.yaml`.
Sem ela, o PR é reprovado com `CFG012`, porque a promoção geraria um overlay que não renderiza.

Rode o `init` de novo. Ele cria só o que falta e não toca no resto:

```bash
hermes init --org hermes-org.yml
```

A base gerada tem um `Deployment` com a imagem `<registry>/<alvo>`, porta 8080 e
`securityContext` restrito. Ajuste ao seu serviço.

## 4. Configure o smoke (opcional, recomendado)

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

## 5. Confira e abra o PR

```bash
hermes doctor                       # "alvos" e "padrão" mostram o target novo
hermes plan --base origin/main --why
```

O `--why` diz por que cada target entrou no plano. O PR roda os testes do target novo. Depois do
merge, o build publica a imagem e o target entra na cadeia de promoção. A primeira versão de um
target sem tag é `0.1.0`.

## Ajustes por target

Para desligar os testes de um target específico (por exemplo, código legado em reescrita), use
um override:

```yaml
alvos:
  overrides:
    - path: apps/legado/legado-api
      testes: false
```
