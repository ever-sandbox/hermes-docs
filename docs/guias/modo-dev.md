# Modo desenvolvimento

O modo desenvolvimento deixa **uma pessoa só** levar uma mudança até produção.

O problema que ele resolve: produção exige a aprovação de alguém que **não** é o autor do PR, e
o GitHub não deixa o autor aprovar o próprio PR. Sem o modo, quem está sozinho nunca chega a
produção.

Com o modo ligado, a etiqueta **`hermes:aprovado`** vale como aprovação, mesmo colocada pelo
próprio autor.

!!! danger "Temporário e visível"
    O modo tem prazo de no máximo **90 dias** e aparece em **toda** execução como o aviso
    `DEV001`. Ele existe para o começo de um projeto ou para testar a plataforma. Quando o time
    tiver uma segunda pessoa, saia do modo.

## Dois jeitos de ligar: na org ou no repositório

| | Na org | No repositório (desde a `hermes/v0.27.0`) |
|---|---|---|
| Onde fica | `governanca.modo_dev` no `hermes-org.yml` | Bloco `modo_dev` no `hermes.yml` do repositório |
| Vale para | **Todos** os repositórios da org | **Só** aquele repositório |
| Quem liga | O time da plataforma (`hermes setup org`) | O próprio time, por PR. A org precisa permitir antes (`governanca.modo_dev_no_repo: true`) |
| Para quê | Sandbox: testar a plataforma inteira com uma pessoa | Projeto novo, com uma pessoa só, que precisa chegar a produção |
| Como sair | Apagar o bloco do `hermes-org.yml` | Um PR que apaga o bloco do `hermes.yml` |

Os dois têm os mesmos campos (`expira`, `motivo`, `autoaprovacao`) e o mesmo prazo máximo de 90
dias por declaração. O do repositório tem ainda um **total acumulado** (padrão 180 dias,
[desde a v0.33.0](#renovar-e-o-total-acumulado)). Se os dois estiverem ligados, **vale o da org**.

## Quando usar este guia

- Você começou um projeto sozinho e precisa chegar a produção sem uma segunda aprovadora.
- Você está montando ou testando o Hermes num sandbox.
- O time cresceu e você quer **sair** do modo desenvolvimento.

Se o seu time já tem duas ou mais pessoas, **não use** este modo. Siga
[Aprovar uma produção](aprovar-producao.md).

## A vida típica de um projeto no modo do repositório

```mermaid
timeline
    title Um projeto do nascimento ao time completo
    section Nasce
        hermes init : o hermes.yml ja vem com o bloco modo_dev (90 dias)
        PR de adocao : merge na main, o modo passa a valer
    section Avanca sozinho
        Cada entrega : aviso DEV001 em toda execucao
        Producao : o proprio autor aprova com a etiqueta
    section Time cresce
        Chega a segunda pessoa : ela entra em aprovadores
        PR remove o bloco modo_dev : merge e o modo acaba
    section Dali em diante
        Producao : aprovacao de outra pessoa, como em qualquer repo
```

Em palavras:

1. **O projeto nasce em modo desenvolvimento.** O `hermes init` já escreve o bloco `modo_dev` no
   `hermes.yml`, com validade de 90 dias.
2. **Ele avança sozinho.** Depois do merge do PR de adoção, você mesmo aprova as idas para
   produção com a etiqueta `hermes:aprovado`. Toda execução lembra disso com o aviso `DEV001`.
3. **O time cresce.** Chegou uma segunda pessoa que pode aprovar? Coloque-a em `aprovadores`.
4. **Um PR remove o bloco.** Depois do merge, produção volta a exigir a aprovação de outra
   pessoa. Se ninguém fizer nada, o modo acaba sozinho quando passa a data de `expira`.

## Qual modo vale nesta execução

O Hermes decide assim, a cada execução:

```mermaid
flowchart TD
    A{"Modo da org ligado<br/>e dentro do prazo?"} -->|sim| ORG["Vale o da org<br/>DEV001"]
    A -->|não| B{"O hermes.yml tem<br/>o bloco modo_dev?"}
    B -->|não| OFF["Sem modo dev<br/>aprovação normal"]
    B -->|sim| C{"A org permite?<br/>modo_dev_no_repo: true"}
    C -->|não| D4["Ignorado<br/>DEV004"]
    C -->|sim| E{"expira já passou?"}
    E -->|sim| D2["Ignorado<br/>DEV002"]
    E -->|não| F{"expira mais de<br/>90 dias à frente?"}
    F -->|sim| D3["Ignorado<br/>DEV003"]
    F -->|não| G{"Passou do total<br/>acumulado?"}
    G -->|sim| D5["Ignorado<br/>DEV005"]
    G -->|não| ON["Vale o do repositório<br/>DEV001"]
```

!!! warning "O bloco é lido do `hermes.yml` confiável"
    Num PR (e na fila de merge), o Hermes lê o `modo_dev` do `hermes.yml` da **branch base**. Na
    entrega, depois do merge, lê o da `main`. Por isso, **um PR que liga o modo não se aprova
    sozinho**: o modo só vale depois do merge desse PR. É a mesma regra dos aprovadores (veja
    [governança lida da base](../explicacao/governanca-da-base.md)).

## Como a etiqueta funciona

```mermaid
sequenceDiagram
    autonumber
    participant VC as Você (autor e aprovador)
    participant GH as GitHub (PR do Hermes)
    participant CI as Hermes CI
    Note over GH: PRD001 ou ACE001 bloqueia
    VC->>GH: adiciona a etiqueta hermes:aprovado
    GH->>CI: evento pull_request labeled
    CI->>CI: modo dev ativo e você é aprovador?
    CI-->>GH: Hermes CI verde (com aviso DEV001)
    VC->>GH: merge
```

## O que você precisa antes

- [ ] Estar na lista de aprovadores (ou de aceite) do ambiente de produção.
- [ ] O `gh` (CLI do GitHub) instalado, se quiser usar o terminal.
- [ ] **No repositório:** a org permitir (`governanca.modo_dev_no_repo: true`). Se não permitir,
      peça ao time da plataforma.
- [ ] **Na org:** acesso para editar o `hermes-org.yml` e rodar `hermes setup org`
      (normalmente o time da plataforma).

## Passo a passo: ligar no repositório

1. **A plataforma permite, uma vez para a org.** No `hermes-org.yml`:

    ```yaml title="hermes-org.yml"
    governanca:
      modo_dev_no_repo: true      # repos podem ligar o próprio modo desenvolvimento
    ```

    E publica com `hermes setup org <org> --config hermes-org.yml --apply`. Sem isso, o bloco do
    repositório é ignorado com o aviso `DEV004`.

2. **O bloco no `hermes.yml`.** Num projeto novo, o `hermes init` já o escreve, com validade de
   90 dias a partir de hoje:

    ```yaml title="hermes.yml"
    # Modo desenvolvimento (ADR 0022): o autor pode aprovar a própria ida para
    # produção com a etiqueta hermes:aprovado. Vale só se a org permitir
    # (governanca.modo_dev_no_repo) e até a data. Para sair, apague este bloco num PR.
    modo_dev:
      expira: 2027-02-28          # obrigatório; no máximo 90 dias à frente
      motivo: projeto novo em adoção do Hermes
    ```

    - `expira` é obrigatório. Depois dessa data, o modo é ignorado sozinho.
    - `motivo` é obrigatório, com 10 a 200 caracteres.
    - `autoaprovacao` é opcional (padrão `true`): com `true`, a etiqueta `hermes:aprovado` conta
      como aprovação.

    Quer outro prazo? `hermes init --dias-modo-dev 30` (de 1 a 90 dias). Não quer o modo?
    `hermes init --sem-modo-dev`. Num repositório que já usa o Hermes, acrescente o bloco à mão,
    num PR. Desde a v0.33.0, esse PR espera a aprovação de alguém de `aprovadores_padrao` da org
    (`GOV010`). Na adoção (a base ainda sem `hermes.yml`), não.

3. **Faça o merge do PR** que traz o bloco. A partir da próxima execução, aparece o aviso
   `DEV001` com o texto "MODO DESENVOLVIMENTO DESTE REPOSITÓRIO ATIVO até <data>".

4. **Crie a etiqueta** no repositório, se ela ainda não existe (só uma vez):

    ```bash
    gh label create hermes:aprovado --description "Aprovação em modo desenvolvimento do Hermes"
    ```

## Passo a passo: ligar na org

Use só num sandbox: vale para **todos** os repositórios da org.

1. **Edite o `hermes-org.yml`:**

    ```yaml title="hermes-org.yml"
    governanca:
      aprovacoes_minimas: 0          # sandbox com uma pessoa
      modo_dev:
        expira: 2026-12-31           # obrigatório; no máximo 90 dias à frente
        motivo: validação inicial do sandbox com uma única pessoa
    ```

2. **Publique a configuração:**

    ```bash
    hermes setup org acme --config hermes-org.yml --apply
    ```

    O CI lê o `hermes-org.yml` do repositório `<org>/.github`. Vale na próxima execução.

3. **Crie a etiqueta** em cada repositório onde for usar (veja o passo 4 acima).

## Passo a passo: usar a etiqueta `hermes:aprovado`

Com o modo ativo (da org ou do repositório), a etiqueta **`hermes:aprovado`** conta como
aprovação de:

- produção (`PRD001`);
- aceite da candidata (`ACE001`);
- PR urgente do [hotfix](hotfix.md) (`HOT006`);
- liberação de [quarentena](liberar-quarentena.md) (`QUA003`).

Enquanto o modo vale, os [quatro olhos](aprovar-producao.md#quatro-olhos-quem-conta) ficam suspensos.

1. Abra o PR do Hermes (candidata, produção ou hotfix).
2. Adicione a etiqueta. Pelo GitHub, em **Labels**. Pelo terminal:

    ```bash
    gh pr edit <número> --add-label hermes:aprovado
    ```

    Se o seu `gh` for antigo, esse comando pode falhar com um erro sobre *Projects (classic)*.
    Atualize o `gh` ou use a API direto (no GitHub, etiqueta de PR é etiqueta de *issue*):

    ```bash
    gh api repos/<org>/<repo>/issues/<número>/labels -f 'labels[]=hermes:aprovado'
    ```

3. Espere o `Hermes CI` ser reavaliado. O caller escuta `pull_request: labeled`, então isso
   acontece logo depois.
4. Faça o merge.

Regras da etiqueta:

- Quem coloca a etiqueta precisa estar na lista de aprovadores (ou de aceite) do ambiente. Pode
  ser o próprio autor.
- Conta quem colocou a etiqueta **e não a tirou depois**.
- Fora do modo desenvolvimento, a etiqueta é ignorada.

!!! note "A etiqueta não muda o ruleset do GitHub"
    A etiqueta substitui a aprovação que o **Hermes** confere. Se a org exige aprovações no
    ruleset (`governanca.aprovacoes_minimas` maior que 0), o GitHub continua pedindo essa revisão
    antes do merge. Num sandbox com uma pessoa, a org usa `aprovacoes_minimas: 0`.

## Como saber que deu certo

- Toda execução mostra o aviso `DEV001`: o modo está ativo. No modo do repositório, o texto diz
  "DESTE REPOSITÓRIO".
- O portal mostra uma faixa no topo: "Modo desenvolvimento ativo até <data>".
- Depois de colocar a etiqueta, o `PRD001` (ou o `ACE001`) some e o `Hermes CI` fica verde.

## Renovar, e o total acumulado

Desde a v0.33.0:

- **Ligar ou renovar** (aumentar `expira`) num repositório que já usa o Hermes espera um aprovador da
  org no próprio PR (`GOV010`). Só o modo da **org** deixa o autor usar a etiqueta ali: o modo do
  repositório não aprova a própria renovação. Encurtar e sair são livres.
- **O total é somado** do histórico do `hermes.yml` na `main`. Desligar e religar não zera, e o dia
  conta inteiro. Passou de `governanca.modo_dev_total_dias` (padrão 180), o modo é ignorado com
  `DEV005` e o `setup org` volta a exigir as aprovações do ruleset. Só a org estende.

## Passo a passo: sair do modo

**No repositório** (o fim normal da vida típica):

1. Coloque a segunda pessoa em `aprovadores` (e, se for o caso, em `aceite`) do ambiente de
   produção. Pode ser no mesmo PR.
2. Abra um PR que **apaga o bloco `modo_dev`** do `hermes.yml`. O título pode ser
   `chore: sai do modo desenvolvimento`.
3. Faça o merge. A partir daí, o `DEV001` some e produção volta a exigir a aprovação de outra
   pessoa.

**Na org:**

1. Apague o bloco `modo_dev` do `hermes-org.yml`.
2. Volte `aprovacoes_minimas` para o valor real (o padrão é 1).
3. Rode `hermes setup org acme --config hermes-org.yml --apply`.

Ou simplesmente deixe expirar: depois de `expira`, o modo é ignorado (aviso `DEV002`). Mesmo
assim, apague o bloco depois, para o aviso sumir.

## Avisos do modo

| Regra | Quando aparece |
|---|---|
| `DEV001` | Modo ativo: o autor pode aprovar a própria promoção pela etiqueta. No modo do repositório, a mensagem diz "MODO DESENVOLVIMENTO DESTE REPOSITÓRIO ATIVO até <data>" |
| `DEV002` | Modo expirado: é ignorado sozinho |
| `DEV003` | Validade acima de 90 dias: o modo é ignorado |
| `DEV004` | O `hermes.yml` tem `modo_dev`, mas a org não permite o modo por repositório: é ignorado (desde a `hermes/v0.27.0`) |
| `DEV005` | O repositório já usou o total acumulado de dias: o modo é ignorado (desde a `hermes/v0.33.0`) |

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| Coloquei a etiqueta e o `PRD001` continua | Você não está em `aprovadores`, ou o modo não está ativo | Confira o `DEV001` na execução e a lista do ambiente |
| Liguei o modo no PR e a etiqueta não vale nele | O bloco é lido da branch base: vale só depois do merge | Faça o merge do PR que liga o modo; a etiqueta vale nos PRs seguintes |
| `DEV004` | A org não permite `modo_dev` no repositório | Peça à plataforma `governanca.modo_dev_no_repo: true`, ou apague o bloco `modo_dev` |
| `DEV002` | `expira` já passou | Renove a data num PR (até 90 dias, com um aprovador da org) ou saia do modo de vez |
| `DEV005` | O total acumulado acabou | Saia do modo. Só a org estende (`modo_dev_total_dias`) |
| `GOV010` no PR que liga ou renova | Falta um aprovador da org | Peça a revisão a alguém de `aprovadores_padrao` |
| `DEV003` | `expira` está mais de 90 dias à frente | Encurte a data |
| `Hermes CI` verde, mas o GitHub não deixa fazer o merge | O ruleset da org exige revisão (`aprovacoes_minimas`) | A etiqueta não substitui o ruleset; veja o quadro "A etiqueta não muda o ruleset do GitHub" |
| A etiqueta não existe no repositório | Ela não é criada sozinha | `gh label create hermes:aprovado ...` (passo 4 de "ligar no repositório") |
| `gh pr edit` falha com erro sobre *Projects (classic)* | `gh` antigo | Atualize o `gh` ou use `gh api repos/<org>/<repo>/issues/<número>/labels -f 'labels[]=hermes:aprovado'` |
| O CI não reavaliou depois da etiqueta | O caller não escuta `labeled` | Confira se o `.github/workflows/hermes.yml` tem `types: [opened, synchronize, reopened, edited, labeled]` em `pull_request` |

Por que o modo foi desenhado assim: veja as [decisões (ADRs)](../explicacao/adrs.md), em
especial a 0008 (modo da org), a 0022 (modo do repositório) e a 0030 (quem aprova e o total de dias).
