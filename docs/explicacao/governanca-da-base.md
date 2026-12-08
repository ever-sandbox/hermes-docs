# Governança lida da base

Resumo: **num PR, as regras vêm da branch de destino (a "base"), não do próprio PR.** Assim,
ninguém consegue afrouxar as regras e passar na prova no mesmo PR.

## O problema, com uma analogia

Imagine uma prova em que o aluno pudesse trazer, junto com as respostas, uma folha nova de
regras: "nesta prova, nota 2 já aprova". Ele sempre passaria.

No CI é igual. As regras do Hermes ficam em arquivos do próprio repositório (`hermes.yml` e
`.hermes/waivers.yml`). Se o CI lesse esses arquivos **do PR** (o "head"), o PR poderia:

- baixar o nível de segurança;
- desligar um check;
- dar a si mesmo uma exceção (waiver);

tudo junto com o código que precisava disso.

## A decisão

Num PR, o Hermes lê o `hermes.yml`, os waivers e a política do commit **base**. Do PR (head) ele
só usa o diff, ou seja, quais arquivos mudaram. Depois compara o head com a base para pegar
tentativas de afrouxar.

```mermaid
flowchart LR
    subgraph BASE["Branch base (main)"]
        B1["hermes.yml"]
        B2[".hermes/waivers.yml"]
    end
    subgraph HEAD["Seu PR (head)"]
        H1["código alterado"]
        H2["hermes.yml alterado?"]
    end
    ORG["hermes-org.yml<br/>repo .github da org"]
    BASE -->|"regras que valem"| ENG["Engine hermes"]
    ORG -->|"piso da org"| ENG
    H1 -->|"só o diff"| ENG
    H2 -.->|"só para comparar"| ENG
    ENG --> V{"o PR afrouxa<br/>alguma regra?"}
    V -->|"sim"| X["achado de política<br/>bloqueia"]
    V -->|"não"| OK["segue o plano normal"]
```

## O que o Hermes pega

| O PR tenta... | Resultado |
|---|---|
| Baixar `seguranca.nivel` ou `seguranca.modo` no `hermes.yml` | `GOV009`, bloqueado; vale a configuração da base |
| Adicionar um waiver junto com outras mudanças | `GOV008`, bloqueado; o waiver precisa de um PR só dele |
| Ficar abaixo do piso da org | `POL001`; o piso continua valendo |
| Colocar alguém em `aprovadores` ou `aceite` e ser aprovado por essa pessoa | Não conta: o `PRD001` e o `ACE001` usam a lista da base (desde a v0.26.0) |
| Ligar o hotfix ou entrar em `declarantes` no próprio PR `hotfix/` | `HOT001` ou `HOT002`; vale a política de hotfix da base (desde a v0.26.0) |

| Ampliar `aprovadores`, ligar o hotfix, descongelar, desligar o smoke, renovar o `modo_dev` | `GOV010` até um aprovador da org aprovar o próprio PR (desde a v0.33.0) |

Nenhum desses achados pode ser dispensado com waiver.

A política da org vem do `hermes-org.yml` do repositório `<org>/.github`. Nenhum PR do seu
repositório consegue mudá-la.

## Então como mudo uma regra?

Em **dois passos**. Primeiro a regra, depois o código.

```mermaid
sequenceDiagram
    actor Dev
    participant PR1 as PR 1 (só hermes.yml ou waivers)
    participant MAIN as main
    participant PR2 as PR 2 (código)

    Dev->>PR1: abre PR só com a mudança de regra
    PR1->>PR1: revisão e Hermes CI verde
    PR1->>MAIN: merge
    Note over MAIN: agora a base tem a regra nova
    Dev->>PR2: abre o PR do código
    PR2->>MAIN: avaliado com a regra nova da base
```

Exemplos:

- Quer subir o smoke de um target ou trocar os aprovadores de produção? Abra um PR só com o
  `hermes.yml`. Se ele afrouxa algo, peça a revisão da org ([abaixo](#afrouxar-o-ciclo-pede-a-org)).
- Precisa de um waiver? Abra um PR só com o `.hermes/waivers.yml`, antes do código. Veja
  [pedir um waiver](../guias/waivers.md).
- Afrouxar segurança exige aprovação da plataforma, num PR separado.

## Afrouxar o ciclo pede a org

Desde a v0.33.0, um PR que **afrouxa** o `ciclo` do `hermes.yml` espera, nele mesmo, a aprovação de
alguém de `aprovadores_padrao` da org (`GOV010`). Não contam o autor nem quem empurrou commit no PR.

| É afrouxar | Não é |
|---|---|
| Remover um ambiente, tirá-lo do caminho até produção ou deixar de marcá-lo como `producao` | Acrescentar um ambiente sem tirar outro |
| Tirar um ambiente de `pausar` (descongelar) | Congelar |
| **Ampliar** `aprovadores`, `aceite`, `declarantes` ou aprovadores de hotfix. Lista vazia conta como a padrão da org | Tirar pessoas |
| Ligar o hotfix ou as linhas de manutenção, aumentar o prazo do pós-mortem, dispensar o incidente | Desligar ou encurtar |
| Desligar o `smoke`, tirar o check de um target que existe ou o `contem` dele | Acrescentar checks |
| Desligar a [confirmação da implantação](../referencia/hermes-yml.md#cicloimplantacao) num ambiente que a tinha (desde a v0.35.0) | Ligar |
| Ligar ou renovar o `modo_dev` | Encurtar ou apagar |
| No bloco `trunk` (desde a v0.41.0): baixar `modo` ou `main_vermelha` (`block` → `warn` → `desligado`), aumentar `branch_idade_max_dias` ou `pr_linhas_max`, acrescentar um glob em `ignorar` | Subir o rigor, baixar um limite, tirar um glob |

Só o modo dev **da org** permite a etiqueta `hermes:aprovado` aqui. A adoção (base sem `hermes.yml`)
fica de fora.

## Casos especiais

- **Adoção.** Quando a base ainda não tem `hermes.yml` (o repositório está adotando o Hermes),
  vale o do PR. O Hermes avisa com `GOV001` (só informação). Depois do merge, a base passa a
  governar.
- **Push na `main`.** Depois do merge, o commit já foi revisado e aprovado. Nesse caso (push
  confiável no branch padrão), o próprio commit governa.
- **No seu computador.** Vale a mesma regra: `hermes plan --base REV` lê a configuração de
  `REV`.

## Para saber mais

- [A org define o piso: "só endurece"](arquitetura.md#a-org-define-o-piso-so-endurece).
- [Regras (IDs)](../referencia/regras.md) para todos os códigos `GOV`, `POL` e `WAI`.
- ADRs [0003](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0003-governanca-da-base.md),
  [0004](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0004-so-endurece.md) e [0030](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0030-quem-pode-aprovar.md).
