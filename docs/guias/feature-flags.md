# Integrar trabalho inacabado com feature flag

Trunk-based pede que o seu trabalho chegue na `main` **todo dia**. Mas e quando a funcionalidade
leva duas semanas? Você não quer deixar a branch aberta esse tempo todo (o `TBD001` avisa) nem
mandar um PR de 3.000 linhas (o `TBD002` avisa). E também não quer que o usuário veja uma tela
pela metade.

A saída é a **feature flag**: o código novo entra na `main` e vai para produção, mas fica
**desligado** até você decidir ligar.

## Quando usar este guia

- A funcionalidade leva mais de 3 dias, e você quer integrar aos poucos.
- O `TBD001` (branch longa) ou o `TBD002` (PR grande) apareceu no seu PR e o "como corrigir"
  sugere uma feature flag.
- Você quer ligar uma funcionalidade nova primeiro em dev ou em homolog, e só depois em produção.

Não precisa de flag para correção de bug, refatoração que não muda comportamento ou mudança pequena
que já está pronta: essas entram direto.

## O que você precisa antes

- [ ] Um lugar de onde o código lê a flag. O mais simples: uma **variável de ambiente** do
      contêiner, que fica no overlay de cada ambiente
      (`infra/kubernetes/kustomize/<alvo>/overlays/<env>/`). Se o time já usa um serviço de flags,
      use o dele.
- [ ] Um nome claro, com prefixo, por exemplo `FEATURE_CUPOM_DESCONTO`.

## O que é, em uma frase

Um `if` que decide se o caminho novo roda. A flag começa **desligada**: o código novo está em
produção, mas ninguém passa por ele.

```mermaid
flowchart LR
    D1["Dia 1<br/>PR: flag + esqueleto<br/>flag desligada"] --> D2["Dia 2<br/>PR: regra de cálculo<br/>flag desligada"]
    D2 --> D3["Dia 3<br/>PR: tela<br/>flag desligada"]
    D3 --> L["Liga em dev e homolog<br/>QA testa"]
    L --> P["Liga em prod"]
    P --> R["PR que apaga a flag<br/>e o caminho antigo"]
```

Cada PR é pequeno, entra na `main` no mesmo dia e passa por todo o ciclo do Hermes (gates, dev,
homolog, candidata, produção). Nada fica esperando numa branch.

## Passo a passo

### 1. Crie a flag desligada

Um exemplo em C# (o mesmo vale para qualquer linguagem):

```csharp
// Lê a flag uma vez. Sem a variável, fica desligada.
var cupomLigado = Environment.GetEnvironmentVariable("FEATURE_CUPOM_DESCONTO") == "true";

decimal Total(Pedido pedido)
{
    if (cupomLigado)
        return CalculoComCupom(pedido);   // caminho novo, ainda em construção
    return CalculoAtual(pedido);          // caminho de hoje, que continua valendo
}
```

O mesmo em TypeScript:

```typescript
const cupomLigado = process.env.FEATURE_CUPOM_DESCONTO === "true";

export function total(pedido: Pedido): number {
  return cupomLigado ? calculoComCupom(pedido) : calculoAtual(pedido);
}
```

Regras simples:

- **Desligada por padrão.** Sem a variável, o comportamento é o de hoje.
- **Um `if` só, num lugar só.** Não espalhe a mesma flag por dez arquivos.
- **Teste os dois caminhos.** Um teste com a flag ligada e outro com ela desligada.

### 2. Integre todo dia, com a flag desligada

Abra um PR pequeno por pedaço (`feat(loja-api): esqueleto do cálculo com cupom`,
`feat(loja-api): regra de validade do cupom`...). Cada um entra na `main` e segue para os
ambientes. Como a flag está desligada, o usuário não vê nada.

### 3. Ligue num ambiente de cada vez

Ligar é mudar a variável no overlay do ambiente, num PR próprio:

```yaml
# infra/kubernetes/kustomize/loja-api/overlays/homolog/kustomization.yaml (trecho)
patches:
  - target:
      kind: Deployment
      name: loja-api
    patch: |-
      - op: add
        path: /spec/template/spec/containers/0/env/-
        value:
          name: FEATURE_CUPOM_DESCONTO
          value: "true"
```

Comece por dev ou homolog. Em produção, o PR do overlay passa pela aprovação de produção
(`PRD001`), como qualquer mudança de produção.

### 4. Apague a flag

Depois que a funcionalidade está ligada em produção e estável (por exemplo, uma ou duas semanas sem
problema), abra um PR que:

- apaga o `if` e o **caminho antigo**;
- apaga a variável dos overlays.

!!! warning "Flag esquecida vira dívida"
    Cada flag dobra os caminhos do código. Uma flag que fica meses no código vira um `if` que
    ninguém sabe se pode apagar. Combine no time um prazo (por exemplo, 30 dias depois de ligar em
    produção) e anote a data de remoção no PR que cria a flag.

## Como saber que deu certo

- Os PRs da funcionalidade entraram pequenos e no mesmo dia, sem `TBD001` nem `TBD002`.
- Com a flag desligada, o comportamento em produção é o de antes.
- Depois de ligar, a funcionalidade aparece só no ambiente onde você ligou.
- No fim, a flag não existe mais no código nem nos overlays.

## Problemas comuns

| O que aparece | Causa provável | O que fazer |
|---|---|---|
| O usuário viu a tela pela metade | A flag estava ligada por padrão, ou o `if` não cobre a tela inteira | O padrão é desligado. Proteja a entrada da tela (o menu, a rota), não cada botão |
| A funcionalidade quebrou depois de ligar | O caminho novo tem um bug | Desligue a flag num PR (mais rápido que um rollback) e corrija com calma |
| `TBD002` mesmo com flag | O pedaço ainda é grande | Divida mais: primeiro a refatoração que prepara o terreno, depois o comportamento |
| Ninguém lembra se a flag pode sair | Faltou prazo de remoção | Veja se ela está ligada em todos os ambientes há tempo. Se sim, apague |

Veja também [os padrões da plataforma](../comece-aqui/padroes.md#as-quatro-promessas-e-quem-cobra-cada-uma)
e [Entendendo o vermelho do Hermes](entender-o-vermelho.md#avisos-trunk-based-tbd001-tbd002-e-tbd003).
