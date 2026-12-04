# Incidente de produção

## Quando usar

A produção está com problema **agora**.

## O que você precisa

- Permissão de escrita no repositório.
- Um aprovador de produção disponível, que não seja o autor do PR nem quem vai pedir o rollback.

## Passo a passo

```mermaid
flowchart TD
    A["Produção com problema"] --> B{"Começou depois<br/>de uma entrega?"}
    B -- "sim" --> C["Rollback"]
    B -- "não" --> F["Infraestrutura?<br/>Chame quem cuida do cluster"]
    C --> D{"Voltou ao normal?"}
    D -- "sim" --> E["Corrija com calma<br/>(ciclo normal ou hotfix)"]
    D -- "não" --> G["Hotfix ou linha de manutenção"]
```

1. **Avise** no canal do time: o que está errado e quem está cuidando. Abra o incidente e anote a
   chave (por exemplo `INC-123`).
2. **O que mudou?** No [portal](../guias/ler-portal.md), abra o target e veja quando e por qual PR a
   versão de produção chegou.
3. **Segure novas entregas.** Coloque `prod` em `ciclo.entrega.pausar` num PR só com isso. O rollback
   do Hermes passa mesmo assim. **Um PR de hotfix não passa**: se for usá-lo, não congele (ou
   descongele antes, com um aprovador da org).
4. **Volte a versão** com o [rollback](../guias/rollback.md):

    ```bash
    gh workflow run hermes-rollback --ref main -f ambiente=prod -f motivo="INC-123: erro 500 no login"
    ```

    Sem `target`, voltam os targets da **última promoção** de produção (desde a v0.34.0). Para um
    target só, acrescente `-f target=loja-api`; para todos, `-f target='*'`; para uma versão
    específica que já esteve lá, também `-f digest=sha256:...` (desde a v0.33.0).

5. **Peça a aprovação** do PR de rollback e faça o merge.
6. **Confirme** que voltou ao normal. Com `smoke: true`, o Hermes testa os targets que voltaram; se
   falhar, ele avisa e para: confira o ambiente ou peça outro digest.
7. **Corrija:** pelo ciclo normal, se puder esperar; por [hotfix](../guias/hotfix.md), se não; pela
   [linha de manutenção](../guias/linha-de-manutencao.md), se a `main` tem coisas que não podem ir.
8. **Feche:** tire `prod` de `pausar` (descongelar espera um aprovador da org, `GOV010`) e registre o pós-mortem. No hotfix, o link vai em
   `.hermes/hotfix/<N>.yml` antes do prazo, ou o próximo hotfix é bloqueado.

## Como saber que acabou

- O serviço voltou e o portal mostra, em produção, a versão que você espera.
- `prod` não está mais em `pausar`.
- O pós-mortem foi registrado.

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| `nenhum digest anterior não rejeitado no histórico` | Não há para onde voltar. [Libere](../guias/liberar-quarentena.md) um digest ou vá para o hotfix |
| `QUA001` numa promoção depois do rollback | O digest que saiu está em quarentena. Entregue a correção |
| O rollback está verde, mas a produção não mudou | O Hermes só muda o Git. Veja o Argo CD |
| `REL002` no rollback | O digest de destino não passou por candidata aceita. Vá para o hotfix |
| O aprovador não é reconhecido (`APR001`) | Ele está na lista só por um time. Peça a alguém listado pelo login, ou veja o [App Leitura](../guias/configurar-apps.md) |
| O banco de dados também mudou | O rollback só volta a imagem. Combine com quem cuida do banco antes do merge |
