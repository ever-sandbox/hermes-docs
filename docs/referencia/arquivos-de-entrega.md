# Arquivos de entrega

O estado de cada ambiente mora no Git. O Hermes grava estes arquivos pelos PRs que abre. Não os
edite à mão.

```
infra/
├── kubernetes/kustomize/<alvo>/
│   ├── base/
│   │   ├── kustomization.yaml       # gerado pelo hermes init; você ajusta
│   │   └── deployment.yaml
│   └── overlays/<ambiente>/
│       ├── kustomization.yaml       # ponteiro de digest do ambiente
│       └── hermes-origem.yaml       # de onde veio esse digest
└── releases/
    ├── candidata-<N>.yaml           # manifesto imutável da candidata N
    └── aceite-candidata-<N>.yaml    # registro imutável do aceite
```

## Overlay: `overlays/<ambiente>/kustomization.yaml`

O ambiente **é** este arquivo: um ponteiro de digest.

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base
images:
  - name: ghcr.io/acme/loja-api
    digest: sha256:f1087127d9d317f2d9bfd751ad70e631f3560a1005b644c3c5cf6e201aa8659f
```

- Só digest: tag no overlay é reprovada (`CFG011`).
- O overlay alterado precisa renderizar com `kustomize build` e passar no `kubeconform -strict`
  (`CFG010`).
- Em silver e gold, cada digest é verificado com `cosign verify` (`SIG002`).
- Em produção, todo digest novo precisa estar numa candidata aceita (`REL002`). Desde a v0.33.0, vale o
  que o overlay **renderiza**: toda imagem do render é do registry da org e por digest (`CFG011`).
- Um só `kustomization.yaml` por pasta de overlay (`CFG015`).

## `hermes-origem.yaml`

Fica ao lado de cada overlay e acompanha o digest na promoção e no rollback. É a fonte primária do
portal para "de onde veio isto".

```yaml
alvo: loja-api
imagem: ghcr.io/acme/loja-api
digest: sha256:f1087127d9d317f2d9bfd751ad70e631f3560a1005b644c3c5cf6e201aa8659f
commit: 96783b6f3e17facc97a78d7a35bf0c23500a339b
execucao: https://github.com/acme/loja/actions/runs/123
assinada: true
versao: 0.2.0
hash_conteudo: 3f2a9c...
candidata: 3
```

| Campo | Descrição |
|---|---|
| `alvo` | ID do target |
| `imagem` | Nome da imagem |
| `digest` | Digest descrito por este arquivo |
| `commit` | Commit do build |
| `execucao` | URL da execução do build (pode faltar) |
| `assinada` | Se o build assinou a imagem |
| `versao` | Versão SemVer do target no build (quando calculada) |
| `hash_conteudo` | Hash do conteúdo que a `main` construiu (desde a v0.33.0): prova do cache e da quarentena |
| `candidata` | Só em produção: número da candidata aceita que trouxe o digest |

## `infra/releases/candidata-<N>.yaml`

Gerado quando uma promoção entra no ambiente anterior à produção (e o smoke passa). Numeração
sequencial; depois do merge, o número nunca é reaproveitado e o arquivo nunca muda (`REL001`).

```yaml
# Candidata gerada pelo Hermes. Imutável depois do merge (REL001).
alvos:
  loja-api:
    digest: sha256:f108…
    imagem: ghcr.io/acme/loja-api
    versao: 0.2.0
candidata: 3
commit: 3bef9dc59ae31fa0708805548b2f7922b95049fa
de: homolog
para: prod
```

| Campo | Descrição |
|---|---|
| `candidata` | Número N |
| `de` / `para` | Ambiente de origem e de produção |
| `commit` | Commit da `main` em que a candidata foi gerada |
| `alvos.<id>.imagem`, `.digest` | Só os digests que diferem dos de produção |
| `alvos.<id>.versao` | Versão congelada do target |

O PR da candidata usa a branch `hermes/candidata-<ambiente>-<sha7>`.

## `infra/releases/aceite-candidata-<N>.yaml`

Gravado no PR de produção, depois que a candidata foi aceita e mergeada. Também imutável.

```yaml
aceita_por:
  - maria-qa
candidata: 3
manifesto_sha256: bd762df485cb0288f7330302a54a70b506857db0fe1f35bb009c4f2521a549d1
pr: 102
resultado: aceita
```

| Campo | Descrição |
|---|---|
| `candidata` | Número N |
| `manifesto_sha256` | sha256 do manifesto como está no repositório. O CI confere contra a base |
| `pr` | PR da candidata (o CI reconfere na API: mergeado, com o manifesto e com aprovação válida) |
| `aceita_por` | Quem aceitou |
| `resultado` | `aceita` |

## `.hermes/quarentena/<nome>.yml`

Liberação de um digest que um rollback rejeitou (desde a v0.33.0). É você quem cria, num PR próprio
aprovado por um aprovador de produção. Não muda nem some depois do merge (`QUA002`).

| Campo | Descrição |
|---|---|
| `ambiente` | Ambiente em que o digest foi rejeitado |
| `alvo` | ID do target |
| `digest` | Digest completo |
| `rollback` | Commit do rollback na `main`, com 40 caracteres |
| `motivo` | Por que pode voltar (20 a 500 caracteres) |

Veja [Liberar um digest em quarentena](../guias/liberar-quarentena.md). Schema:
[`hermes-quarentena.schema.json`](https://github.com/ever-sandbox/hermes-engine/blob/main/schemas/hermes-quarentena.schema.json).

## PRs do Hermes

| Título | Branch |
|---|---|
| `hermes: promover <ambiente> (<sha7>)` | `hermes/promover-<ambiente>-<sha7>` |
| `hermes: candidata <N> para <prod> (<sha7>)` | `hermes/candidata-<ambiente>-<sha7>` |
| `hermes: promover <prod> com a candidata <N> (<sha7>)` | `hermes/promover-<ambiente>-<sha7>` |
| `hermes: rollback <ambiente> (<sha7>)` | `hermes/rollback-<ambiente>-<sha7>` |

Desde a v0.40.0, os títulos de promoção, candidata e produção continuam com a etapa e as
versões: `hermes: promover homolog (abc1234) · etapa 3/5 · loja-api 1.3.2 → 1.4.0` (até dois
targets, depois `+N`). O começo é o da tabela e não muda: para achar um PR, compare só o começo.

Como as branches começam com `hermes/`, esses PRs ficam fora do `CMT001` (título em
Conventional Commits).

A branch de PR mergeado o GitHub apaga; a de PR fechado sem merge, o Hermes. Desde a v0.36.0, a cada
entrega de promoção, candidata ou PR de produção, o Hermes também apaga as branches da mesma
família (mesmo tipo e ambiente) que sobraram de PRs já fechados ou mergeados. Branch de PR aberto
nunca é apagada. Veja [Branches que sobram](../explicacao/promocao-por-pr.md#branches-que-sobram).

Etiquetas: `hermes:substituido` (PR do Hermes fechado porque um mais novo, para o mesmo
ambiente, o substituiu) e `hermes:aprovado` (aprovação em
[modo desenvolvimento](../guias/modo-dev.md)).
