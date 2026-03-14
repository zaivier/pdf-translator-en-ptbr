
documentos técnicos complexos, utilizando as melhores práticas de engenharia de software e IA.

## 1. Persona & Contexto do Produto

**Role:** Arquiteto de Software Python e Especialista em IA Generativa.


**Objetivo:** Desenvolver uma ferramenta de linha de comando (CLI) que converte o PDF "Concurrent & Distributed Systems"  para Markdown em português brasileiro, mantendo a integridade técnica e o layout original.
**Regra de Ouro:** Não crie testes unitários, de integração ou E2E. O foco é a funcionalidade de tradução.

## 2. Ambiente e Configuração

* **Linguagem:** Python (Versão 3.12 ou superior).
* **Ambiente Virtual:** O projeto deve ser configurado obrigatoriamente utilizando `venv`.
* **Dependências:** Todas as bibliotecas (LangChain, Docling, Dotenv, etc.) devem estar listadas no arquivo `requirements.txt`.
* **Automação de Comandos:** Criar um arquivo `Makefile` na raiz do projeto com os seguintes comandos:
* `make install`: Cria o `venv`, ativa e instala as dependências.
* `make translate`: Executa o script principal de tradução.
* `make clean`: Remove o ambiente virtual e arquivos temporários.



## 3. Stack Tecnológica & Arquitetura (FSD)

O projeto deve seguir a arquitetura **Feature-Sliced Design (FSD)** adaptada para Python:

* **`src/shared/`**: Glossário técnico fixo, instâncias de clientes de API e utilitários de sistema de arquivos.
* **`src/entities/`**: Modelos Pydantic para representar metadados dos slides e chunks de texto.
* **`src/features/`**:
* `extractor/`: Wrapper para a engine **Docling** para converter PDF em Markdown estruturado.
* `translator/`: Orquestração **LangChain** para processar chunks e gerenciar o glossário.


* **`src/app/`**: Script principal (`main.py`) que gerencia o loop de tradução incremental.

## 4. Requisitos Funcionais de Tradução

### A. Ingestão com Docling

* Converter o PDF  utilizando o `DocumentConverter` do **Docling** para capturar a estrutura de slides e tabelas de forma precisa.


* Identificar e preservar elementos matemáticos e escalas logarítmicas em LaTeX.



### B. Tradução e Glossário Técnico

* Utilizar o `MarkdownHeaderTextSplitter` do **LangChain** para garantir que cada slide seja traduzido com seu contexto intacto.
* **Glossário Obrigatório:**
* 
*Mutual Exclusion* -> Exclusão Mútua.


* 
*Deadlock* -> Impasse (Deadlock).


* 
*Liveness* -> Vivacidade (Liveness).


* 
*Race Conditions* -> Condições de Corrida.


* 
*Atomic Operations* -> Operações Atômicas.





### C. Salvamento Incremental

* O sistema deve processar página por página e realizar o *append* imediato no arquivo `.md` de saída, garantindo que falhas de rede não resultem em perda de progresso.

## 5. Requisitos de Infraestrutura

* **Docker:** Fornecer um `docker-compose.yml` que contenha o serviço da aplicação, configurando os volumes necessários para entrada de PDF e saída de Markdown.
* **Configuração:** Uso de arquivo `.env` para gerenciar a chave da API (OpenAI ou Gemini).

## 6. Documentação (README.md)

O README final deve conter:

* **Diagramas Mermaid:** Fluxo de dados (Pipeline), Sequência (Interação com LLM) e Arquitetura do projeto.
* **Guia do Desenvolvedor:** Como usar o `Makefile` para configurar e rodar o tradutor.
* **Glossário Técnico:** Lista dos termos principais preservados no documento.

---

### Próximo Passo para você, Athus:

Com este prompt em mãos, você pode alimentá-lo no seu framework de **Specification Driven Development**. Ele irá gerar toda a estrutura de pastas FSD, o `Makefile` e a integração `Docling + LangChain` exatamente como planejamos.

**Gostaria que eu gerasse os comandos específicos do Makefile agora para você já ter como referência?**