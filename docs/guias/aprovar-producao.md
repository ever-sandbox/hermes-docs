# Aprovar uma produção

Para uma mudança chegar a produção, **duas decisões humanas** são necessárias, cada uma num PR
diferente. O Hermes abre os dois PRs sozinho. Você só revisa, aprova e faz o merge.

| PR | Título | Regra | Quem decide |
|---|---|---|---|
| 1. Candidata | `hermes: candidata <N> para <prod> (<sha7>)` | `ACE001` | Quem está em `aceite` do ambiente de produção (vazio: `aprovadores`) |
| 2. Produção | `hermes: promover <prod> com a candidata <N> (<sha7>)` | `PRD001` | Quem está em `aprovadores` do ambiente de produção |

!!! warning "O autor do PR não conta"
    Nos dois PRs, a aprovação do autor não vale. Com o App Hermes Entrega, o
    autor é o App. Sem ele, o Hermes usa o PAT de reserva e o GitHub mostra como **autor a pessoa
    dona desse token** (veja
    [autor dos PRs do Hermes](../referencia/glossario.md#autor-dos-prs-do-hermes)). Qualquer
    outra pessoa da lista pode decidir; o dono do token, não: o GitHub nem mostra o botão
    **Approve** para o autor. Num sandbox com uma pessoa só, use o
    [modo desenvolvimento](modo-dev.md) e a etiqueta `hermes:aprovado`.

## Como o aprovador fica sabendo

Desde a v0.26.1, nos PRs que esperam uma decisão (candidata, produção e rollback de produção), o
Hermes:

- **pede a revisão** (*review request*) a quem pode decidir: a pessoa recebe a notificação e o
  e-mail do GitHub, e o PR aparece na lista **Review requested** dela
  (`github.com/pulls/review-requested`);
- **menciona** essas pessoas na descrição do PR (`@maria-ops`).

Um time no formato `org*time` (`acme*qa`) vira um pedido de revisão para o time e a menção
`@acme/qa`. O autor do PR fica de fora, porque não pode aprovar. Se o GitHub recusar o pedido
(por exemplo, um time sem acesso ao repositório), o Hermes só registra um aviso no log da
execução: avise os aprovadores por outro canal. O [portal](ler-portal.md) também mostra o que
está esperando aprovação.

## Quando usar este guia

- O Hermes abriu um PR `hermes: candidata N para prod (...)` e pediram seu aceite (UAT).
- O Hermes abriu um PR `hermes: promover prod com a candidata N (...)` e você é aprovador.
- Você quer configurar quem pode aprovar produção.

## O que você precisa antes

- [ ] Estar na lista certa do ambiente de produção no `hermes.yml`: `aceite` para a candidata,
      `aprovadores` para a produção. Pode ser seu usuário ou um time seu (`acme*qa`).
- [ ] Acesso ao ambiente anterior à produção (normalmente `homolog`) para validar a candidata.
- [ ] Não ser o autor do PR.

## O fluxo completo

```mermaid
sequenceDiagram
    autonumber
    participant H as Hermes
    participant GH as GitHub (PRs)
    participant QA as Quem aceita (aceite)
    participant AP as Quem aprova (aprovadores)
    participant ARGO as Deploy (Argo CD)
    H->>GH: abre "hermes: candidata N para prod"
    Note over GH: ACE001 bloqueia: aguardando aceite
    QA->>QA: valida em homolog
    QA->>GH: Approve e merge
    H->>GH: abre "hermes: promover prod com a candidata N"
    Note over GH: PRD001 bloqueia: aguardando aprovação
    AP->>GH: Approve e merge
    ARGO->>ARGO: aplica o overlay de prod
    H->>GH: liberação: tag Git, tag vX.Y.Z e GitHub Release
```

## Como os PRs do Hermes aparecem

Desde a v0.22.0, todo PR do Hermes tem o mesmo visual: um cabeçalho com o ícone, "Hermes ·" e o
título, o nome da organização logo abaixo, uma caixa colorida (alerta do GitHub) com o que se
espera de você, tabelas curtas e um rodapé com a versão do Hermes e o link da execução.

| PR | Caixa no começo | Tabela de resumo |
|---|---|---|
| Candidata | **IMPORTANT:** "Aceite (UAT) necessário. Só o que está aqui vai para prod." | Candidata, caminho (`homolog` → `prod`), etiquetas e commit. Depois, "Como dar o aceite" em quatro passos, com quem pode aceitar |
| Produção | **IMPORTANT:** "Produção. O `Hermes CI` só passa com a aprovação de um aprovador permitido que não seja o autor. Depois do merge, o Hermes grava as tags de versão e o Release." | Ambiente, candidata e aceite (quem aceitou e em qual PR) |

Nos dois, a seção **Imagens** lista cada target com a versão e o digest curto, e as referências
completas (`imagem@digest`) ficam recolhidas logo abaixo. O PR de produção fica assim no GitHub:

```text
[ícone] Hermes · Promoção para prod com a candidata 3
ACME · liberação para produção

  ❗ Produção. O Hermes CI só passa com a aprovação de um aprovador
     permitido que não seja o autor. Depois do merge, o Hermes grava
     as tags de versão e o Release.

  Ambiente   Candidata   Aceite
  prod       3           ana-qa no PR #43

Imagens
  Target     Versão   Digest
  loja-api   1.4.0    e6209169297c

▶ Referências completas (imagem@digest)
─────────────────────────────────────────────
Hermes v0.32.0 · ACME · execução · documentação · aberto automaticamente:
não edite os arquivos deste PR à mão
```

Além da descrição, o Hermes deixa no PR o **comentário do relatório** do CI. Enquanto falta a
decisão, ele mostra o `ACE001` ou o `PRD001` na tabela de bloqueios, com quem pode aprovar.
Veja [como ler o comentário](diagnosticar-hermes-ci.md#como-ler-o-comentario-do-hermes-no-seu-pr).

!!! note "O comentário acompanha a aprovação (desde a v0.23.1)"
    A aprovação reavalia o check `Hermes CI` e atualiza o mesmo comentário: o bloqueio de
    `ACE001` ou `PRD001` some e o veredito fica verde.

## Parte 1: aceitar a candidata (UAT)

A candidata é o pacote de versões que vai para produção, congelado num arquivo. O PR da
candidata aparece depois que uma promoção entra no ambiente anterior à produção (normalmente
`homolog`).

1. **Abra o PR da candidata.** A descrição já mostra o caminho, as etiquetas, quem pode
   aceitar e as imagens (veja o exemplo completo em
   [O ciclo do Hermes](../comece-aqui/o-ciclo.md#9-pr-da-candidata-aceite-do-qa)). O arquivo `infra/releases/candidata-<N>.yaml` lista os targets,
   os digests e as versões que vão para produção. Só entram os digests que são diferentes dos que
   já estão em prod.

2. **Valide esse conjunto** no ambiente anterior à produção (normalmente `homolog`). As imagens
   também ganham as etiquetas `rc.<N>` e `vX.Y.Z-rc.<N>` no registry. É só um rótulo: o deploy
   continua por digest.

3. **Está bom? Aprove.** No GitHub: **Files changed → Review changes → Approve**. O
   `Hermes CI` é reavaliado sozinho quando a revisão é enviada e fica verde. Faça o merge.

4. **Não está bom? Feche o PR.** Fechar sem merge é **reprovar** a candidata. A próxima mudança
   que chegar a `homolog` gera uma candidata nova.

Pelo terminal, o mesmo fica assim:

```bash
gh pr review <número> --approve --body "Aceite: validado em homolog"
gh pr merge <número> --squash
```

## Parte 2: aprovar a produção

O merge da candidata faz o Hermes abrir o PR de produção. Ele contém:

- os overlays de prod com os digests da candidata;
- o registro do aceite, em `infra/releases/aceite-candidata-<N>.yaml`;
- o `hermes-origem.yaml` de cada target, com `candidata: <N>`.

Passos:

1. **Confira os digests.** Eles devem ser os da candidata aceita. O CI também confere
   (`REL002`): um digest que não está numa candidata aceita reprova o PR.

2. **Aprove o PR.** O `PRD001` passa e o `Hermes CI` fica verde.

3. **Faça o merge.** O Argo CD (ou o mecanismo de deploy do seu time) aplica o overlay. Depois, o
   Hermes faz a **liberação**: tag Git, tag `vX.Y.Z` na imagem e GitHub Release. Detalhes no
   [tutorial](../tutoriais/do-zero-ao-prod.md).

## Como saber que deu certo

- No PR da candidata, o `Hermes CI` fica verde depois da sua aprovação e o `ACE001` some do
  resumo do job.
- No PR de produção, o achado `PRD001` some e o `Hermes CI` fica verde.
- Depois do merge de produção, aparecem a tag Git `<alvo>/vX.Y.Z` e a GitHub Release de cada
  target liberado.
- No [portal](ler-portal.md), a candidata aparece como "aceita", depois "em prod" e "liberada".

## Quem pode aprovar

Configure no ambiente de produção do `hermes.yml`:

```yaml title="hermes.yml"
- nome: prod
  promove_de: homolog
  producao: true
  aprovadores: [acme*leads, maria-ops]   # usuários ou <org>*<time>
  aceite: [acme*qa]                      # quem aceita a candidata
```

!!! note "Lista de aprovadores vazia"
    `aprovadores: []` herda os `aprovadores_padrao` do `hermes-org.yml` (desde a v0.20.2). Isso
    vale para o `PRD001` e para o aceite da candidata (`ACE001`), quando `aceite` também está
    vazio. A mensagem do achado mostra quem pode aprovar:
    `promoção para prod aguardando aprovação (<aprovadores>); o autor não conta.`

!!! warning "Aprovador por time exige o App Hermes Leitura"
    O CI não consegue ler quem é membro de um time com o token padrão do Actions. Sem o
    [App Hermes Leitura](configurar-apps.md), a aprovação de alguém que está na lista só pelo time
    (`acme*leads`) **não é reconhecida**, e o relatório mostra o aviso `APR001`. Configure o App ou
    liste os usuários um a um.

Mudar `aprovadores` ou `aceite` é mudar a governança. Vale só **depois do merge**, porque o Hermes
lê o `hermes.yml` da branch base. Desde a v0.26.0, o `PRD001` e o `ACE001` também leem as listas
da base: um PR que coloca alguém na lista não consegue ser aprovado por essa pessoa.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| `ACE001` continua depois da aprovação | Quem aprovou não está em `aceite` (ou em `aprovadores`, se `aceite` está vazio), ou é o autor | Peça a revisão a alguém da lista |
| `PRD001` continua depois da aprovação | Quem aprovou não está em `aprovadores`, ou é o autor | Peça a revisão a alguém da lista |
| `APR001` junto do `PRD001` ou `ACE001` | O aprovador é um time e o CI não lê os membros | Configure o [App Hermes Leitura](configurar-apps.md) ou liste os usuários |
| Aprovei, e o check voltou a ficar vermelho | A revisão foi descartada ou alguém pediu mudanças. Só comentar não anula | Aprove de novo |
| `REL002` no PR de prod | Há um digest em prod que não está numa candidata aceita (PR editado à mão, por exemplo) | Não edite overlays de prod à mão. Deixe o Hermes abrir o PR a partir da candidata |
| `REL001` | O PR altera ou apaga algo em `infra/releases/` | Esses arquivos são imutáveis. Desfaça a mudança |
| A candidata sumiu (PR fechado com a etiqueta `hermes:substituido`) | Uma candidata mais nova a substituiu | Valide a candidata nova |
| O PR da candidata não aparece | Prod está congelado em `ciclo.entrega.pausar`, o smoke de `homolog` falhou, ou `homolog` e prod já têm os mesmos digests | Veja o log do job de promoção no Actions |
| O merge da candidata não abriu o PR de prod | A candidata entrou sem aceite válido (`candidata N entrou sem aceite válido`) | Leve uma mudança nova até `homolog`: ela gera uma candidata nova. Não faça merge de candidata sem aceite |
| `ENV001` no PR da candidata ou no PR de prod | Prod foi congelado (`ciclo.entrega.pausar`) depois que o PR abriu. Desde a v0.23.0, o CI do PR reprova a mudança de ambiente congelado, e a aprovação dispara o CI | Não faça o merge. Espere o time descongelar num PR próprio; depois, atualize a branch do PR (**Update branch**) para o CI rodar de novo |
| O merge da candidata não abriu o PR de prod, e o log diz `prod congelado (entrega.pausar)` | Prod foi congelado depois que a candidata abriu (desde a v0.21.0, o congelamento vale também para ela) | Espere o time descongelar. Depois, a próxima mudança que chegar a `homolog` gera uma candidata nova com o que ainda falta em prod |
| Só tem uma pessoa no time | O GitHub não deixa o autor aprovar o próprio PR | Use o [modo desenvolvimento](modo-dev.md), que é temporário |

Para entender o porquê deste fluxo, leia [Candidata e aceite](../explicacao/candidata-e-aceite.md).
