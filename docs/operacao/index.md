# Operação

Roteiros curtos (*runbooks*) para quando algo sai do normal. Cada um diz o que fazer **agora**, na
ordem, e como saber que acabou.

| O que aconteceu | Roteiro |
|---|---|
| A produção está com problema | [Incidente de produção](incidente-producao.md) |
| Um digest bom ficou preso depois de um rollback | [Liberar um digest em quarentena](../guias/liberar-quarentena.md) |
| Um token, uma chave ou um endereço vazou | [Segredo vazado](segredo-vazado.md) |
| O GitHub, o Actions ou o registry está fora do ar | [GitHub ou registry fora](github-ou-registry-fora.md) |
| Alguém saiu do time ou da empresa | [Saída de uma pessoa](saida-de-pessoa.md) |
| Vou atualizar o engine, ou a versão nova deu problema | [Atualizar e voltar a versão do engine](versao-do-engine.md) |
| A plataforma vai para uma org nova | [Configurar o Hermes em uma org](configurar-org.md) |

!!! tip "Prepare antes"
    Três coisas que fazem falta no meio do incidente:

    - o [hotfix](../guias/hotfix.md) já ligado, com declarantes e aprovadores;
    - duas pessoas com papel de **owner** na org;
    - os [GitHub Apps](../guias/configurar-apps.md) no lugar do token de uma pessoa.
