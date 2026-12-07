# GitHub ou registry fora do ar

## Quando usar

O `Hermes CI` mostra `INF001` ou código 4, jobs não iniciam, ou imagens não baixam. Desde a v0.38.1,
a descrição do `Hermes CI` começa com `infraestrutura, rode de novo` e o comentário do PR marca o
bloqueio com `🔧 infraestrutura, não é o seu código`.

## O que você precisa

- A página de status do GitHub: <https://www.githubstatus.com>.
- O contato de quem cuida do cluster e do registry.

!!! info "O que continua funcionando"
    O Hermes só muda o Git; quem aplica é o Argo CD. Com o GitHub fora, **o que está em produção
    continua rodando**. Só não há mudança nova.

## O que está fora?

| Fora | Efeito | O que fazer |
|---|---|---|
| Só o Actions | Nenhum job roda; `Hermes CI` não aparece; nada entra | Espere. Veja abaixo se for urgente |
| GitHub inteiro | Nem PR, nem merge. O Argo CD não lê mudanças | Espere |
| Registry | Build não publica (`INF001`); um pod novo pode não conseguir baixar a imagem. Pods no ar seguem | Evite reiniciar pods. Espere e reexecute |
| Sigstore (assinatura) | `SIG001` ao assinar ou `SIG002` ao conferir | Espere e reexecute |
| Só um scanner ou download | `INF001` naquele gate (desde a v0.38.1, no job daquele gate, como `hermes / Vulnerabilidades`) | Reexecute o job (**Re-run failed jobs**) |
| Limite de taxa da API do GitHub | Desde a v0.35.0, o Hermes espera o que o GitHub pede (até 2 minutos por vez) e repete, inclusive escritas: o job só demora mais. Se o GitHub pede mais que isso, falha na hora | Reexecute depois do horário que o erro indica |
| O CD (Argo CD) parado | Com a [confirmação da implantação](../explicacao/promocao-por-pr.md#como-o-hermes-sabe-que-o-cluster-aplicou) ligada, as promoções param com `DPL001` no prazo. Nada volta sozinho | Conserte o CD; o próximo push na `main` reavalia |

## Passo a passo

1. Confirme a causa na página de status e no log do job.
2. **Não mude código para "consertar"**: `INF001` não é erro do seu PR.
3. Quando voltar, reexecute: **Re-run failed jobs**. Se a entrega disser que o relatório não confere,
   use **Re-run all jobs**. É seguro: a entrega reexecutada termina o que faltou, sem duplicar PR.
4. Se um push na `main` **não gerou execução nenhuma**, os targets dele não foram construídos, e o
   próximo push só olha as próprias mudanças. Abra um PR pequeno que toque em cada target que ficou
   para trás. Para andar uma promoção que ficou parada, use a [promoção sob demanda](../guias/promover-sob-demanda.md).

### Rollback urgente sem o Actions

O PR pode ser aberto do seu terminal. Use um token seu que possa criar branch e PR, num clone com o
histórico completo, na `main` atualizada:

```bash
git switch main && git pull
unset GITHUB_TOKEN
export GITHUB_REPOSITORY=acme/loja   # opcional desde a v0.34.0: vem do remote origin
export HERMES_TOKEN=$(gh auth token)
hermes rollback --ambiente prod --motivo "INC-123: Actions fora do ar"
```

Sem `--target`, voltam os targets da última promoção da produção (desde a v0.34.0). Para voltar todos,
use `--target '*'`.

Mas o **merge continua exigindo o `Hermes CI`**, que só o Actions publica: o PR fica pronto,
esperando. Não há atalho no Hermes, de propósito.

Se a produção não pode esperar, quem cuida do cluster age direto nele, fora do Hermes (por exemplo,
fixando o digest anterior). Nesse caso:

1. registre quem fez, o que e quando;
2. suspenda a sincronização automática daquele app no Argo CD, senão ele desfaz a mudança;
3. quando o GitHub voltar, faça o merge do rollback e religue a sincronização.

## Como saber que acabou

- O job reexecutado ficou verde, sem `INF001`.
- O que está no cluster é o que está no Git (Argo CD **Synced**).

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| `INF001` continua depois que o serviço voltou | Leia o log do gate: pode ser bloqueio de rede do runner |
| Código 4 e `hermes-org.yml` | A API não devolveu o arquivo da org. Reexecute; se continuar, veja se o `.github` ainda é legível |
| `✗ nada promovido` | O relatório é de outra execução. **Re-run all jobs** |
| Nenhum aviso no Teams | O Teams também pode estar fora. A entrega não depende dele |
