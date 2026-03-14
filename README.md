# PDF Translator EN → PT-BR

Ferramenta CLI para tradução de PDFs técnicos do inglês para o português
brasileiro, preservando estrutura de slides, fórmulas LaTeX e tabelas.

## Sumário

1. [Sobre o Projeto](#sobre-o-projeto)
2. [Metodologia](#metodologia)
3. [Estado do Projeto](#estado-do-projeto)
4. [Arquitetura](#arquitetura)
5. [Fluxo de Dados](#fluxo-de-dados)
6. [Interação com o LLM](#interação-com-o-llm)
7. [Configuração](#configuração)
8. [Como Usar](#como-usar)
9. [Docker](#docker)
10. [Glossário Técnico](#glossário-técnico)

---

## Sobre o Projeto

Este projeto é um **estudo de Specification Driven Design (SDD)** — uma metodologia onde as especificações são escritas antes do código, e um agente de IA é o responsável por toda a implementação.

### Objetivos de aprendizado

- Explorar o **Specification Driven Design** como metodologia de desenvolvimento
- Usar o **Claude Code** como agente autônomo de desenvolvimento de software
- Estudar o **OpenSpec** como ferramenta de gestão de changes e especificações
- Entender os limites e capacidades de agentes de IA em projetos reais

### O que o projeto produz

Como subproduto do estudo, o projeto entrega uma **ferramenta CLI funcional** que:

- Converte PDFs técnicos (slides, papers) de inglês para português brasileiro
- Preserva fórmulas LaTeX, tabelas Markdown e blocos de código
- Suporta múltiplos providers de LLM: OpenAI, Anthropic (Claude) e Google (Gemini)
- Escreve o resultado incrementalmente em um arquivo Markdown de saída

---

## Metodologia

Todo o desenvolvimento seguiu o workflow do **OpenSpec**, com o **Claude Code** como agente de implementação:

```
Usuário                    Claude Code (Agente)
   │                              │
   │  /opsx:propose               │
   │  (descreve a feature)        │
   │─────────────────────────────▶│
   │                              │  gera proposal.md
   │                              │  gera design.md
   │                              │  gera tasks.md
   │◀─────────────────────────────│
   │                              │
   │  revisa os artefatos         │
   │  (aprova ou ajusta)          │
   │                              │
   │  /opsx:apply                 │
   │─────────────────────────────▶│
   │                              │  implementa todas as tasks
   │                              │  autonomamente
   │◀─────────────────────────────│
   │                              │
   │  /opsx:archive               │
   │─────────────────────────────▶│  change arquivada
```

O usuário atua como **product owner**: descreve o que quer, revisa os artefatos gerados e aprova a implementação. O Claude Code atua como **engenheiro**: propõe o design, detalha as tasks e escreve o código.

---

## Estado do Projeto

**Status: concluído.** O pipeline está completamente implementado e funcional.

Todas as 6 changes foram propostas, implementadas e arquivadas pelo Claude Code:

| Change | O que entregou |
|---|---|
| `project-foundation` | Estrutura FSD, configuração Pydantic Settings, Makefile, Dockerfile multi-stage, docker-compose |
| `pdf-extractor` | `DoclingExtractor`: converte PDF → lista de `SlideMetadata` por página, com suporte a batches |
| `llm-factory` | Factory LangChain para OpenAI / Anthropic / Gemini com LRU cache |
| `content-analyzer` | Detecção de LaTeX, tabelas e código via regex; chunking com janela de contexto configurável |
| `translation-pipeline` | `TranslationChain`: extrai placeholders de código, monta prompt com glossário e contexto, chama o LLM, restaura blocos |
| `documentation` | README técnico inicial com diagramas Mermaid, tabela de configuração e glossário |

---

## Arquitetura

Estrutura baseada em Feature-Sliced Design (FSD) adaptado para Python:

```mermaid
graph TD
    subgraph shared
        CFG[config.py]
        LLM[llm_factory.py]
        GLO[glossary.py]
    end

    subgraph entities
        SM[SlideMetadata]
        TC[TranslationChunk]
    end

    subgraph features/extractor
        DE[DoclingExtractor]
    end

    subgraph features/translator
        CA[content_analyzer]
        TT[translation_chain]
    end

    subgraph app
        MAIN[main.py]
    end

    MAIN --> DE
    MAIN --> CA
    MAIN --> TT
    DE --> SM
    CA --> SM
    CA --> TC
    TT --> LLM
    TT --> GLO
    TT --> TC
    CFG --> LLM
    CFG --> CA
```

---

## Fluxo de Dados

```mermaid
flowchart LR
    PDF[(PDF Input)] --> DOC[Docling\nExtractor]
    DOC --> SLIDES[list of\nSlideMetadata]
    SLIDES --> ANA[Content\nAnalyzer]
    ANA --> CHUNK[TranslationChunk\ncom contexto]
    CHUNK --> CHAIN[Translation\nChain]
    GLO[(Glossário)] --> CHAIN
    CHAIN --> LLM[LLM API\nopenai/claude/gemini]
    LLM --> OUT[Markdown\ntraduzido]
    OUT --> APPEND[(output.md\nappend incremental)]
```

---

## Interação com o LLM

```mermaid
sequenceDiagram
    participant M as main.py
    participant E as DoclingExtractor
    participant A as ContentAnalyzer
    participant T as TranslationChain
    participant L as LLM API

    M->>E: extract(pdf_path)
    E-->>M: list[SlideMetadata]

    loop Para cada slide
        M->>A: analyze_slide(slide)
        A-->>M: SlideMetadata anotado

        M->>A: build_chunk(slides, i)
        A-->>M: TranslationChunk

        M->>T: translate_chunk(chunk)
        T->>T: monta prompt\n(glossário + contexto + conteúdo)
        T->>L: invoke(prompt)
        L-->>T: texto traduzido
        T-->>M: markdown traduzido

        M->>M: append to output.md\n+ flush()
    end
```

---

## Configuração

Copie `.env.example` para `.env` e preencha os valores:

```bash
cp .env.example .env
```

| Variável               | Tipo                          | Default                    | Descrição                                                |
|------------------------|-------------------------------|----------------------------|----------------------------------------------------------|
| `PDF_PATH`             | path                          | `./input/document.pdf`     | Caminho para o PDF de entrada                            |
| `LLM_PROVIDER`         | `openai` \| `claude` \| `gemini` | `openai`                | Provider do LLM a usar                                   |
| `LLM_MODEL`            | string (opcional)             | default do provider        | Override do modelo (ex: `gpt-4o`, `claude-opus-4-6`)    |
| `OPENAI_API_KEY`        | string                        | —                          | Obrigatório se `LLM_PROVIDER=openai`                     |
| `ANTHROPIC_API_KEY`     | string                        | —                          | Obrigatório se `LLM_PROVIDER=claude`                     |
| `GEMINI_API_KEY`        | string                        | —                          | Obrigatório se `LLM_PROVIDER=gemini`                     |
| `OUTPUT_PATH`          | path                          | `./output/translated.md`   | Arquivo de saída Markdown                                |
| `CONTEXT_WINDOW_MATH`  | int                           | `3`                        | Slides anteriores enviados como contexto para slides com LaTeX |
| `CONTEXT_WINDOW_DEFAULT` | int                         | `1`                        | Slides anteriores para slides de texto puro              |
| `PRESERVE_CODE_BLOCKS` | bool                          | `true`                     | Se `true`, blocos de código não são traduzidos           |

**Modelos default por provider:**

| Provider | Modelo default       | Context window |
|----------|----------------------|----------------|
| `openai` | `gpt-4o`             | 128k tokens    |
| `claude` | `claude-sonnet-4-6`  | 200k tokens    |
| `gemini` | `gemini-2.0-flash`   | 1M tokens      |

---

## Como Usar

```bash
# 1. Clonar e configurar
git clone <repo>
cd pdf-translator-en-ptbr
cp .env.example .env
# Editar .env com suas chaves e caminho do PDF

# 2. Instalar dependências
make install

# 3. Colocar o PDF em input/
cp /caminho/para/seu.pdf input/document.pdf

# 4. Rodar tradução
make translate

# 5. Resultado em output/translated.md

# 6. Limpar ambiente
make clean
```

> **Nota:** O Docling faz download de modelos ML (~500MB) na primeira execução, armazenados em `~/.cache/docling`.

---

## Docker

```bash
# Build + run (primeira vez)
docker compose up --build

# Apenas rodar (já construído)
docker compose up
```

O volume `docling-models` persiste o cache dos modelos ML entre execuções, evitando re-download.

Coloque o PDF em `./input/` e o resultado aparecerá em `./output/`.

---

## Glossário Técnico

Termos preservados e padronizados na tradução:

| Termo em inglês     | Tradução PT-BR           |
|---------------------|--------------------------|
| Mutual Exclusion    | Exclusão Mútua           |
| Deadlock            | Impasse (Deadlock)       |
| Liveness            | Vivacidade (Liveness)    |
| Race Conditions     | Condições de Corrida     |
| Atomic Operations   | Operações Atômicas       |
| Thread              | Thread                   |
| Process             | Processo                 |
| Semaphore           | Semáforo                 |
| Monitor             | Monitor                  |
| Critical Section    | Seção Crítica            |
| Concurrency         | Concorrência             |
| Parallelism         | Paralelismo              |
| Distributed System  | Sistema Distribuído      |
| Consensus           | Consenso                 |
| Fault Tolerance     | Tolerância a Falhas      |
