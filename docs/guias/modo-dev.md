# Modo desenvolvimento

O modo desenvolvimento serve para **validar a plataforma com uma pessoa só**.

O problema que ele resolve: produção exige a aprovação de alguém que **não** é o autor do PR, e
o GitHub não deixa o autor aprovar o próprio PR. Sem o modo, quem está sozinho nunca chega a
produção.

!!! danger "Temporário e visível"
    O modo vale para a **org inteira**, tem prazo de no máximo **90 dias** e aparece em toda
    execução como o aviso `DEV001`. Desligue antes de qualquer uso real.

## Quando usar este guia

- Você está montando ou testando o Hermes num sandbox e não tem uma segunda pessoa para aprovar.
- Você quer desligar o modo desenvolvimento.

Se o seu time tem duas ou mais pessoas, **não use** este modo. Siga
[Aprovar uma produção](aprovar-producao.md).

## O que você precisa antes

- [ ] Acesso para editar o `hermes-org.yml` e rodar `hermes setup org` (normalmente o time da
      plataforma).
- [ ] Estar na lista de aprovadores (ou de aceite) do ambiente de produção.
- [ ] O `gh` (CLI do GitHub) instalado, se quiser usar o terminal.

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

## Passo a passo: ligar

1. **Edite o `hermes-org.yml`.** O modo só existe nele, nunca no `hermes.yml` de um
   repositório:

    ```yaml title="hermes-org.yml"
    governanca:
      aprovacoes_minimas: 0          # sandbox com uma pessoa
      modo_dev:
        expira: 2026-12-31           # obrigatório; no máximo 90 dias à frente
        motivo: validação inicial do sandbox com uma única pessoa
    ```

    - `expira` é obrigatório. Depois dessa data, o modo é ignorado sozinho.
    - `motivo` é obrigatório, com 10 a 200 caracteres.

2. **Publique a configuração:**

    ```bash
    hermes setup org acme --config hermes-org.yml --apply
    ```

    O CI lê o `hermes-org.yml` do repositório `<org>/.github`. Vale na próxima execução.

3. **Crie a etiqueta** no repositório, se ela ainda não existe (só uma vez):

    ```bash
    gh label create hermes:aprovado --description "Aprovação em modo desenvolvimento do Hermes"
    ```

## Passo a passo: usar a etiqueta `hermes:aprovado`

Com o modo ativo, a etiqueta **`hermes:aprovado`** conta como aprovação de:

- produção (`PRD001`);
- aceite da candidata (`ACE001`).

1. Abra o PR do Hermes (candidata ou produção).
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

## Como saber que deu certo

- Toda execução mostra o aviso `DEV001`: o modo está ativo.
- O portal mostra uma faixa no topo: "Modo desenvolvimento ativo até <data>".
- Depois de colocar a etiqueta, o `PRD001` (ou o `ACE001`) some e o `Hermes CI` fica verde.

## Passo a passo: desligar

1. Apague o bloco `modo_dev` do `hermes-org.yml`.
2. Volte `aprovacoes_minimas` para o valor real (o padrão é 1).
3. Rode `hermes setup org acme --config hermes-org.yml --apply`.

Ou simplesmente deixe expirar: depois de `expira`, o modo é ignorado.

## Avisos do modo

| Regra | Quando aparece |
|---|---|
| `DEV001` | Modo ativo: o autor pode aprovar a própria promoção pela etiqueta |
| `DEV002` | Modo expirado: é ignorado sozinho |
| `DEV003` | Validade acima de 90 dias: o modo é ignorado |

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| Coloquei a etiqueta e o `PRD001` continua | Você não está em `aprovadores`, ou o modo não está ativo | Confira o `DEV001` na execução e a lista do ambiente |
| `DEV002` | `expira` já passou | Renove a data (até 90 dias) ou desligue de vez |
| `DEV003` | `expira` está mais de 90 dias à frente | Encurte a data |
| A etiqueta não existe no repositório | Ela não é criada sozinha | `gh label create hermes:aprovado ...` (passo 3 de "ligar") |
| `gh pr edit` falha com erro sobre *Projects (classic)* | `gh` antigo | Atualize o `gh` ou use `gh api repos/<org>/<repo>/issues/<número>/labels -f 'labels[]=hermes:aprovado'` |
| O CI não reavaliou depois da etiqueta | O caller não escuta `labeled` | Confira se o `.github/workflows/hermes.yml` tem `types: [opened, synchronize, reopened, edited, labeled]` em `pull_request` |

Por que o modo foi desenhado assim: veja as [decisões (ADRs)](../explicacao/adrs.md).
