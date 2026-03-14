# Change: documentation

## Summary

Criar o `README.md` do projeto com diagramas Mermaid (pipeline de dados, sequência de interação com LLM e arquitetura FSD), guia do desenvolvedor via Makefile e glossário técnico completo.

## Problem

O projeto está funcional mas sem documentação. Um desenvolvedor novo não consegue entender a arquitetura, configurar o ambiente ou entender as decisões de design sem ler o código fonte.

## Goals

- README.md completo e auto-suficiente
- Diagrama de fluxo de dados (pipeline completo)
- Diagrama de sequência (interação com o LLM por slide)
- Diagrama de arquitetura (estrutura FSD)
- Guia de configuração e uso via Makefile e Docker
- Glossário técnico dos termos preservados na tradução

## Non-goals

- Não gerar documentação de API interna (docstrings — fora do escopo)
- Não criar wiki ou site de documentação

## Solution

### Estrutura do README.md

```markdown
# PDF Translator EN → PT-BR

Ferramenta CLI para tradução de PDFs técnicos do inglês para o português
brasileiro, preservando estrutura de slides, fórmulas LaTeX e tabelas.

## Sumário
1. [Arquitetura](#arquitetura)
2. [Fluxo de Dados](#fluxo-de-dados)
3. [Interação com o LLM](#interação-com-o-llm)
4. [Configuração](#configuração)
5. [Como Usar](#como-usar)
6. [Docker](#docker)
7. [Glossário Técnico](#glossário-técnico)
```

### Diagrama de Arquitetura (Mermaid)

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

### Diagrama de Fluxo de Dados (Mermaid)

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

### Diagrama de Sequência (Mermaid)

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

### Seção de Configuração

Documentar cada variável do `.env.example` com:
- Tipo e valores aceitos
- Default
- Quando usar cada opção de LLM_PROVIDER
- Como ajustar `CONTEXT_WINDOW_MATH` para documentos mais densos em matemática

### Seção Como Usar (Makefile)

```bash
# 1. Clonar e configurar
git clone <repo>
cd pdf-translator-en-ptbr
cp .env.example .env
# Editar .env com suas chaves e caminho do PDF

# 2. Instalar dependências
make install

# 3. Rodar tradução
make translate

# 4. Limpar ambiente
make clean
```

### Seção Docker

```bash
# Build + run
docker compose up --build

# Apenas rodar (já construído)
docker compose up
```

### Glossário Técnico

Tabela com todos os termos do `shared/glossary.py`:

| Termo em inglês    | Tradução PT-BR           |
|--------------------|--------------------------|
| Mutual Exclusion   | Exclusão Mútua           |
| Deadlock           | Impasse (Deadlock)       |
| Liveness           | Vivacidade (Liveness)    |
| Race Conditions    | Condições de Corrida     |
| Atomic Operations  | Operações Atômicas       |
| Thread             | Thread                   |
| Process            | Processo                 |
| Semaphore          | Semáforo                 |
| Monitor            | Monitor                  |
| Critical Section   | Seção Crítica            |
| Concurrency        | Concorrência             |
| Parallelism        | Paralelismo              |
| Distributed System | Sistema Distribuído      |
| Consensus          | Consenso                 |
| Fault Tolerance    | Tolerância a Falhas      |

## Tasks

- [x] Criar `README.md` na raiz do projeto
  - [x] Seção de arquitetura com diagrama Mermaid (graph TD)
  - [x] Seção de fluxo de dados com diagrama Mermaid (flowchart LR)
  - [x] Seção de sequência com diagrama Mermaid (sequenceDiagram)
  - [x] Seção de configuração documentando todas as variáveis do `.env`
  - [x] Seção "Como Usar" com comandos Makefile passo a passo
  - [x] Seção Docker com comandos `docker compose`
  - [x] Glossário técnico em formato de tabela Markdown

## Dependencies

- `translation-pipeline` (deve existir para os diagramas refletirem a implementação real)
