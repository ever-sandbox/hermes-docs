# Assinatura das imagens

Resumo: **toda imagem que o Hermes constrói ganha um "lacre" digital. Antes de entrar num
ambiente, o Hermes confere se o lacre está lá e se é dele.**

## O problema

Promover, no Hermes, é copiar um **digest** (a impressão digital de uma imagem) de um overlay
para o seguinte. Veja [Promoção por PR](promocao-por-pr.md).

Agora imagine alguém colando num PR o digest de uma imagem construída no próprio laptop, fora do
Hermes. Sem nenhuma conferência, essa imagem poderia chegar a um ambiente sem ter passado pelos
testes e scans.

## A analogia do lacre

Pense num remédio. A fábrica fecha a caixa com um lacre. Na farmácia, o farmacêutico confere:

- o lacre está inteiro?
- o lacre é **desta** fábrica?
- o lacre é para **este** produto?

Se algo não bate, a caixa não vai para a prateleira.

No Hermes:

| Remédio | Hermes |
|---|---|
| Fábrica | O workflow reutilizável do engine (`ci.yml`), rodando numa tag de versão `hermes/vX.Y.Z` |
| Caixa | A imagem, identificada pelo digest |
| Lacre | A assinatura feita pelo `cosign` |
| Farmacêutico | O gate `signature`, que confere todo PR que muda um overlay |

## "Keyless": um lacre sem chave para guardar

Normalmente, assinar exige uma chave secreta. Alguém precisa guardá-la, trocá-la de tempos em
tempos e torcer para ela não vazar.

O Hermes usa o modo **keyless** do `cosign`. Em vez de uma chave guardada, o próprio GitHub
Actions emite, na hora, um "crachá" (um token **OIDC**) que diz: "eu sou o workflow
`ci.yml` do engine, rodando para o repositório `acme/loja`". O Sigstore (o serviço por trás do
`cosign`) transforma esse crachá num certificado de vida curta e registra a assinatura num log
público de transparência, o **Rekor**.

Resultado: não há chave para guardar nem para rotacionar. A identidade é o próprio workflow.

## O fluxo completo

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant ENG as Engine hermes
    participant REG as Registry
    participant SIG as Sigstore (Rekor)
    participant PR as PR de promoção

    Note over GHA,REG: 1. Assinar (push confiável na main)
    GHA->>ENG: hermes ci (job sem id-token)
    ENG->>REG: publica a imagem e recebe o digest
    GHA->>ENG: hermes assinar (job próprio, com id-token write)
    ENG->>GHA: pede o token OIDC
    GHA-->>ENG: token "sou o ci.yml do engine para acme/loja"
    ENG->>SIG: cosign sign com anotacao hermes.repo=acme/loja
    SIG-->>ENG: certificado de vida curta e registro no Rekor
    ENG->>REG: assinatura guardada ao lado da imagem

    Note over ENG,PR: 2. Verificar (todo PR que muda um overlay)
    PR->>ENG: hermes ci no PR de promoção
    ENG->>REG: cosign verify do digest
    alt lacre certo
        REG-->>ENG: assinatura confere
        ENG-->>PR: gate signature passou
    else sem lacre ou lacre de outro
        REG-->>ENG: falhou
        ENG-->>PR: SIG002, PR reprovado (gate bloqueante)
    end
```

## O que exatamente é conferido

Na verificação, o `cosign verify` exige as quatro coisas abaixo. Se qualquer uma falhar, a
verificação falha:

1. O certificado foi emitido para o workflow `<engine>/.github/workflows/ci.yml` numa tag de
   versão `hermes/vX.Y.Z` (ou `-rc.N`). O repositório do engine vem de `engine.repo` do `hermes-org.yml`.
2. Quem emitiu o crachá foi o GitHub Actions (`https://token.actions.githubusercontent.com`).
3. O repositório do workflow e a anotação `hermes.repo=<owner>/<repo>` são iguais ao
   repositório do PR. Uma imagem de `acme/outro-repo` não entra em `acme/loja`.
4. Desde a v0.32.0, a assinatura foi feita num **push da branch padrão** (ou da
   [linha de manutenção](../guias/linha-de-manutencao.md) registrada para aquele digest). Uma
   imagem assinada a partir de outra branch não entra. As imagens do ciclo normal, assinadas antes
   da v0.32.0, continuam valendo.

!!! warning "Renomeou a branch padrão?"
    As imagens antigas foram assinadas com o nome antigo da branch. Promova a partir de um build
    novo.

Desde a v0.32.0, o job que constrói (e roda o código do seu PR) não tem mais o crachá. Um job
separado, `assinar`, confere o relatório do build e assina só os digests que estão nele.

Desde a v0.33.0, a assinatura diz também o **target** e o **hash de conteúdo** da imagem. É ela que
[prova](cache-por-conteudo.md#a-prova) que uma imagem pode ser reaproveitada. Imagem reaproveitada nunca
é assinada de novo: o job só confere a assinatura que existe.

## O gate `signature`

| Regra | Quando acontece | Com o gate bloqueante (silver, gold) |
|---|---|---|
| `SIG001` | A assinatura falhou no build | A imagem não vira artefato e não é promovida |
| `SIG002` | A verificação falhou no PR que muda o overlay | O PR é reprovado |

```mermaid
flowchart TD
    N{"nível de segurança"} -->|"wood ou bronze"| OFF["gate signature não roda"]
    N -->|"silver ou gold"| ON["gate signature bloqueia"]
    ON --> M{"seguranca.modo"}
    M -->|"block"| BL["falha reprova"]
    M -->|"warn"| WA["falha vira aviso"]
    M -->|"observe"| OB["falha só fica registrada"]
```

Nenhum dos dois achados pode ser dispensado com waiver. Para ver se uma imagem foi assinada,
olhe `artifacts[].signed` no `hermes-report.json` ou `assinada` no `hermes-origem.yaml` ao lado
do overlay. O [portal](portal.md) mostra a mesma informação.

## O que isso muda para você

- **O caller precisa de `permissions: id-token: write`.** Sem isso não há crachá OIDC e a
  assinatura falha (`SIG001`). O `hermes doctor` acusa a falta. O caller gerado por
  `hermes init` já vem certo. A permissão é do caller; dentro do engine, só o job `assinar` a usa.
- **Digests antigos, de antes da assinatura, não passam mais** na promoção em silver e gold.
  Promova a partir de um build novo.
- **O log do Rekor é público** e guarda o nome da imagem. Em repositórios privados, avalie um
  Sigstore privado antes de ligar.
- **Próximo passo previsto (ainda não existe):** o Kyverno `verifyImages` conferir o mesmo lacre
  dentro do cluster.

## Para saber mais

- [Níveis e gates](../referencia/niveis-e-gates.md) e [Regras (IDs)](../referencia/regras.md).
- ADRs [0011](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0011-assinatura-de-imagens.md)
  e [0027](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0027-github-apps.md).
