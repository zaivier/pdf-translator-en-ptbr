# readme-content Specification

## Purpose
TBD - created by archiving change update-readme. Update Purpose after archive.
## Requirements
### Requirement: README comunica o contexto do projeto de estudo
O README SHALL apresentar, no início do documento, que o projeto é um estudo de **Specification Driven Design (SDD)** com IA como agente de desenvolvimento — não apenas uma ferramenta técnica.

#### Scenario: Leitor entende o propósito do projeto
- **WHEN** alguém acessa o README
- **THEN** a primeira seção de conteúdo (após o título) explica que é um projeto de estudo de SDD com Claude Code como agente

#### Scenario: Objetivos de aprendizado estão visíveis
- **WHEN** alguém lê a seção "Sobre o Projeto"
- **THEN** encontra os objetivos: explorar SDD, usar Claude Code como agente autônomo, e estudar OpenSpec como ferramenta de gestão de changes

### Requirement: README documenta o workflow OpenSpec
O README SHALL descrever como as features foram criadas: usuário propõe via OpenSpec, Claude Code implementa autonomamente, change é arquivada.

#### Scenario: Metodologia de desenvolvimento está descrita
- **WHEN** alguém lê a seção "Metodologia"
- **THEN** encontra o ciclo: /opsx:propose → revisão → /opsx:apply → /opsx:archive

#### Scenario: Papel do Claude Code está claro
- **WHEN** alguém lê a seção "Metodologia"
- **THEN** fica evidente que o Claude Code foi responsável pela implementação completa de todas as features

### Requirement: README reflete o estado atual do projeto
O README SHALL indicar que o projeto está 100% implementado, listando as 6 changes arquivadas e o que cada uma entregou.

#### Scenario: Status do projeto está visível
- **WHEN** alguém lê a seção "Estado do Projeto"
- **THEN** encontra a informação de que o pipeline está completamente implementado e funcional

#### Scenario: Histórico de changes está documentado
- **WHEN** alguém lê a seção "Estado do Projeto"
- **THEN** encontra uma tabela com as 6 changes arquivadas: project-foundation, pdf-extractor, llm-factory, content-analyzer, translation-pipeline, documentation

### Requirement: Conteúdo técnico existente é preservado
O README SHALL manter integralmente todas as seções técnicas existentes (Arquitetura, Fluxo de Dados, Interação com LLM, Configuração, Como Usar, Docker, Glossário Técnico).

#### Scenario: Seções técnicas permanecem acessíveis
- **WHEN** alguém navega pelo README após a atualização
- **THEN** todas as 7 seções técnicas originais estão presentes e inalteradas

#### Scenario: Sumário está atualizado
- **WHEN** alguém visualiza o Sumário
- **THEN** as novas seções (Sobre o Projeto, Metodologia, Estado do Projeto) aparecem antes das seções técnicas existentes

