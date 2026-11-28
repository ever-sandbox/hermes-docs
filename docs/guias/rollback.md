# Fazer rollback

No Hermes, rollback também é um PR. Ele devolve o overlay de um ambiente ao **digest anterior**,
tirado do histórico git do próprio overlay. Nada é reconstruído.

## Rollback manual

Pelo GitHub: **Actions → hermes-rollback → Run workflow**, informe o ambiente e o motivo.

Pelo terminal:

```bash
gh workflow run hermes-rollback -f ambiente=prod -f motivo="latência alta depois da versão 1.4.0"
```

O workflow roda `hermes rollback --ambiente <ambiente> --motivo <motivo>` e abre o PR
`hermes: rollback <ambiente> (<sha7>)`, na branch `hermes/rollback-<ambiente>-<sha7>`. O PR lista
os arquivos alterados e o motivo.

- **Ambiente automático** (ex.: dev): o PR ganha auto-merge.
- **Produção:** a aprovação de um aprovador que não é o autor continua obrigatória (`PRD001`).
  Além disso, o digest de destino precisa ter estado numa candidata aceita (`REL002`).
- **Outros ambientes:** faça o merge depois de revisar.

O workflow `hermes-rollback` volta todos os targets do ambiente que têm overlay. Para voltar só
alguns, use o CLI (em um checkout com histórico completo e o `HERMES_TOKEN` definido):

```bash
hermes rollback --ambiente homolog --target loja-api --target loja-web --motivo "..."
```

## Rollback automático

Quando uma promoção entra num ambiente com `smoke: true` e o smoke de um target falha, o Hermes:

1. abre o PR de rollback daquele ambiente para o digest anterior;
2. **não** abre a promoção para o ambiente seguinte.

## Depois do merge

Depois do merge de um rollback, a cadeia de promoção fica **suspensa até o próximo build**. A
correção segue o caminho normal: PR, merge, build, dev, homolog, candidata e prod.

Se o Hermes responder "nenhum digest anterior encontrado no histórico", o overlay daquele
ambiente só teve um digest até agora e não há para onde voltar.
