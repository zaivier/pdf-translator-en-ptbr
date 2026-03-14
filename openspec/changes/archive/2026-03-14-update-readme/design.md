## Context

O `README.md` atual é tecnicamente preciso — cobre arquitetura FSD, diagramas Mermaid do pipeline, tabela de configuração, instruções de uso e glossário. Contudo, ele não comunica o contexto mais importante: este projeto foi criado como um **exercício de Specification Driven Design (SDD)** onde toda a implementação foi delegada a um agente de IA (Claude Code).

O projeto está 100% implementado. Todas as 6 changes foram arquivadas em `openspec/changes/archive/`.

## Goals / Non-Goals

**Goals:**
- Adicionar seções de contexto (sobre o projeto, metodologia, estado atual) no topo do README
- Preservar integralmente todo o conteúdo técnico existente
- Refletir com precisão o estado atual: projeto concluído, pipeline funcional

**Non-Goals:**
- Alterar arquitetura, código ou configuração do projeto
- Reescrever ou reorganizar a documentação técnica existente
- Adicionar documentação de testes (o projeto não tem testes por design)

## Decisions

### Estrutura das novas seções

As novas seções entram **acima** do conteúdo técnico atual, após o título e subtítulo. O Sumário é atualizado para incluí-las.

```
# PDF Translator EN → PT-BR

[descrição técnica curta]

## Sumário
1. Sobre o Projeto        ← NOVO
2. Metodologia            ← NOVO
3. Estado do Projeto      ← NOVO
4. Arquitetura            ← existente
5. Fluxo de Dados         ← existente
...
```

**Alternativa considerada:** criar um arquivo `ABOUT.md` separado. Descartado — o README é o ponto de entrada natural e fragmentar a documentação prejudica a descoberta.

### Conteúdo da seção "Metodologia"

Descrever o workflow OpenSpec de forma concisa:
1. `/opsx:propose` — usuário descreve a change, agente gera proposal + design + tasks
2. `/opsx:apply` — agente implementa as tasks autonomamente
3. `/opsx:archive` — change concluída é arquivada

Incluir a tabela de changes arquivadas com o que cada uma entregou.

### Idioma

Manter português brasileiro (PT-BR), consistente com o README atual.

## Risks / Trade-offs

- **Risco:** Seção "Estado do Projeto" pode ficar desatualizada se novas changes forem adicionadas → **Mitigação:** Documentar apenas o estado atual como fato histórico ("o projeto foi concluído em X com Y changes"), não como lista viva.
- **Trade-off:** README mais longo vs. mais informativo. Aceito — o contexto SDD é o diferencial do projeto.
