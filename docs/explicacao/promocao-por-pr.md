# Promoção por PR

## O problema

Promover recompilando, ou com tags móveis como `latest` ou `prod`, faz com que o que roda em
produção não seja exatamente o que foi testado. E pipelines que aplicam direto no cluster não
deixam uma trilha revisável de quem mudou o quê.

## A decisão

**Um ambiente é um ponteiro de digest no Git**, no arquivo
`infra/kubernetes/kustomize/<alvo>/overlays/<ambiente>/kustomization.yaml`. Mudar um ambiente é
mudar esse arquivo, e mudar um arquivo na `main` é sempre um PR.

O Hermes encadeia esses PRs:

1. Depois de um push confiável com imagens novas, `hermes promote` abre o PR para o primeiro
   ambiente.
2. Quando um PR de promoção para X é mergeado, ele abre o PR para o ambiente seguinte com o
   **mesmo digest**.
3. Antes da produção, em vez da promoção, vem a [candidata](candidata-e-aceite.md).

Regras da cadeia:

- ambiente `automatico` recebe auto-merge;
- ambiente em `entrega.pausar` é pulado;
- produção exige APPROVED de um aprovador que não seja o autor (`PRD001`), reavaliado a cada
  revisão;
- o Argo CD (ou outro reconciliador GitOps) aplica depois do merge.

## Smoke e rollback

Validar a inicialização do target e poder voltar a versão em minutos são parte do padrão. Sem
smoke, uma promoção quebrada seguiria na cadeia.

- Quando uma promoção entra num ambiente com `smoke: true`, o Hermes testa o health do target na
  URL do ambiente, se houver; senão, sobe a imagem promovida (por digest) num contêiner.
- Se o smoke falha, o Hermes abre um PR de rollback (digest anterior, tirado do histórico git do
  overlay) e não abre a promoção seguinte.
- O merge de um rollback suspende a cadeia até o próximo build.
- O rollback manual (`hermes-rollback`) também é um PR. Em produção, a aprovação continua
  obrigatória.

O smoke em contêiner valida a imagem, não o ambiente. Com cluster, configure `urls` para testar o
ambiente real.

## Consequências

- Toda mudança de ambiente é um PR com trilha: quem abriu, quem aprovou, quem fez o merge, qual
  build.
- Os PRs precisam ser abertos com um token próprio (`HERMES_PAT`), porque PRs abertos com o
  `GITHUB_TOKEN` não disparam o CI.
- O `hermes-origem.yaml` ao lado do overlay registra de onde veio cada digest e acompanha o digest
  na promoção e no rollback.

ADRs: [0007](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0007-promocao-por-pr.md)
e [0010](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0010-smoke-e-rollback.md).
