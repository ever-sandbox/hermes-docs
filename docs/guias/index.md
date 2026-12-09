# Guias

Um guia é uma **receita para uma tarefa só**. Você chega com um objetivo ("quero voltar a versão
de produção") e sai com ele resolvido.

Todos os guias têm as mesmas partes, na mesma ordem:

1. **Quando usar este guia:** para você saber se está no lugar certo.
2. **O que você precisa antes:** acessos, ferramentas e arquivos.
3. **Passo a passo:** passos numerados. Faça na ordem.
4. **Como saber que deu certo:** o que você deve ver no fim.
5. **Problemas comuns:** a mensagem que aparece e o que fazer.

!!! tip "Primeira vez no Hermes?"
    Os guias supõem que você já sabe o básico do ciclo (PR, build, ambientes, promoção). Se
    ainda não sabe, leia antes [O ciclo do Hermes](../comece-aqui/o-ciclo.md) ou faça o
    [tutorial do zero à produção](../tutoriais/do-zero-ao-prod.md). Palavras estranhas estão no
    [glossário](../referencia/glossario.md).

## Eu quero...

| Eu quero... | Guia |
|---|---|
| ...preparar uma org que nunca usou o Hermes (administradores) | [Preparar uma org nova](preparar-org.md) |
| ...colocar um repositório que já existe no Hermes | [Adotar um repositório](adotar-repositorio.md) |
| ...criar um serviço, front-end ou biblioteca nova no monorepo | [Adicionar um target](adicionar-target.md) |
| ...aceitar uma candidata (UAT) ou aprovar a ida para produção | [Aprovar uma produção](aprovar-producao.md) |
| ...testar a plataforma sozinho, sem uma segunda pessoa para aprovar | [Modo desenvolvimento](modo-dev.md) |
| ...andar com a cadeia de promoção quando ela parou (pelo portal ou pelo Actions) | [Promover pelo portal](promover-sob-demanda.md) |
| ...voltar um ambiente para uma versão anterior | [Fazer rollback](rollback.md) |
| ...deixar voltar uma imagem que um rollback tirou | [Liberar um digest em quarentena](liberar-quarentena.md) |
| ...levar uma correção urgente direto para produção, sem candidata | [Corrigir produção com hotfix](hotfix.md) |
| ...corrigir só a versão que está em produção, sem o resto da `main` | [Corrigir só a versão em produção](linha-de-manutencao.md) |
| ...ver a promoção virar pod num cluster local com Argo CD | [Ver o deploy num cluster local](cluster-local.md) |
| ...liberar um gate por um tempo, com justificativa | [Pedir um waiver](waivers.md) |
| ...entregar uma funcionalidade grande aos poucos, sem mostrar nada pela metade | [Integrar com feature flag](feature-flags.md) |
| ...mudar o banco de dados (Liquibase) com segurança, junto com a aplicação | [Migrações de banco](migracoes-de-banco.md) |
| ...saber qual gate falhou, onde está o log e se o erro é meu, da infraestrutura ou espera de alguém | [Entendendo o vermelho do Hermes](entender-o-vermelho.md) |
| ...entender por que o `Hermes CI` do meu PR está vermelho | [Diagnosticar o Hermes CI vermelho](diagnosticar-hermes-ci.md) |
| ...saber qual versão está em cada ambiente e quem aprovou | [Ler o portal](ler-portal.md) |
| ...saber quanto tempo uma mudança leva até produção e decidir quando as garantias trunk-based passam a bloquear | [Métricas (DORA)](metricas.md) |
| ...receber no Teams o que precisa de ação | [Receber avisos no Teams](teams.md) |
| ...criar os GitHub Apps que o Hermes usa na org (administradores) | [Criar os GitHub Apps](configurar-apps.md) |
| ...conferir se a org segue a política de uso do GitHub (administradores) | [Auditar as políticas da organização](politicas-da-org.md) |
| ...entrar na `main` numa emergência em que o próprio Hermes está fora do ar (time de emergência) | [Quebra-vidro](quebra-vidro.md) |

Deu problema agora (produção quebrada, segredo vazado, GitHub fora)? Vá direto para a
[Operação](../operacao/index.md).

## Onde cada guia entra no ciclo

O desenho mostra o caminho de uma mudança, do PR até produção, e em que ponto cada guia ajuda.

```mermaid
flowchart LR
    PR["Seu PR"] --> CI{"Hermes CI verde?"}
    CI -- "não" --> G1["Diagnosticar o Hermes CI"]
    G1 --> PR
    CI -- "sim" --> MAIN["Merge na main"]
    MAIN --> DEV["dev"]
    DEV --> HML["homolog"]
    HML --> CAND["Candidata (UAT)"]
    CAND --> PRD["prod"]
    CAND -.-> G2["Aprovar uma produção"]
    PRD -.-> G2
    PRD -. "deu problema" .-> G3["Fazer rollback"]
    HML -. "deu problema" .-> G3
    PRD -. "correção urgente" .-> G4["Corrigir com hotfix"]
    G4 -. "PR hotfix/ e PR urgente" .-> PRD
```

Os outros guias são de preparação (adotar um repositório, adicionar um target, modo
desenvolvimento, waiver) ou de consulta (ler o portal, auditar as políticas da org).
