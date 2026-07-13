# Quartz Specialist

Sistema de Perguntas e Respostas sobre a documentação oficial do **Quartz Scheduler 2.5.x** utilizando **Retrieval-Augmented Generation (RAG)**, **LangChain**, **ChromaDB**, **BAAI BGE-M3** e **Ollama**.

O projeto foi desenvolvido como trabalho da Pós-Graduação em Engenharia de IA, Machine Learning e Deep Learning. Este projeto tem como objetivo avaliar o uso de modelos de linguagem locais combinados com técnicas de recuperação semântica para responder perguntas sobre a documentação oficial do Quartz Scheduler.

---

# Arquitetura

O pipeline RAG é composto pelas seguintes etapas:

1. Leitura da documentação e do Javadoc;
2. Chunking dos documentos;
3. Geração dos embeddings;
4. Armazenamento dos embeddings no ChromaDB;
5. Recuperação semântica dos documentos mais relevantes;
6. Geração da resposta utilizando um modelo LLM executado localmente pelo Ollama;
7. Retorno da resposta juntamente com a fonte utilizada.

---

# Tecnologias utilizadas

- Python 3.12+
- LangChain
- LangChain Ollama
- LangChain Chroma
- LangChain HuggingFace
- ChromaDB
- Hugging Face Transformers
- Ollama
- Flask

---

# Modelo LLM

Modelo escolhido para execução local:

```
qwen2.5:0.5b
```

Download:

https://ollama.com/library/qwen2.5:0.5b

---

# Modelo de Embeddings

Foi utilizado o modelo:

```
BAAI/bge-m3
```

Este modelo foi escolhido por apresentar excelente desempenho em tarefas de recuperação semântica (Retrieval) e resultados consistentes em benchmarks recentes de sistemas RAG. Além disso, foi desenvolvido especificamente para aplicações de busca vetorial, tornando-se uma opção adequada para recuperação de informações em documentação técnica.

---

# Banco Vetorial

Foi utilizado o **ChromaDB** como banco vetorial.

Principais motivos da escolha:

- integração nativa com LangChain;
- armazenamento persistente dos embeddings;
- simplicidade de configuração;
- suporte a metadados;
- busca vetorial por similaridade;
- adequado para aplicações locais e bases documentais de pequeno e médio porte.

---

# Estrutura do projeto

```
project
│
├── api
│     app.py
│
├── crawler
│     crawler.py
│
├── docs
│     documentation
│     javadoc
│
├── notebooks
│
├── ollama
│     ollama_models_analyze.py
│
├── pipeline
│     rag_pipeline.py
│
├── prompts
│     prompts_analyze.py
│
├── vector_store
│
├── requirements.txt
│
└── README.md
```

---

# Criando o ambiente virtual

### Windows

```bash
python -m venv .venv
```

Ativando:

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv .venv
```

Ativando:

```bash
source .venv/bin/activate
```

---

# Instalando as dependências

```bash
pip install -r requirements.txt
```

---

# Instalando o Ollama

Download:

https://ollama.com/download

Após a instalação, verifique se o Ollama foi instalado corretamente:

```bash
ollama --version
```

---

# Baixando o modelo LLM

```bash
ollama pull qwen2.5:0.5b
```

Verifique se o modelo foi instalado:

```bash
ollama list
```

Deverá aparecer algo semelhante a:

```
NAME
qwen2.5:0.5b
```

---

# Download da documentação

Antes de executar a pipeline RAG é necessário baixar toda a documentação oficial do Quartz Scheduler e o Javadoc.

Execute:

```bash
python crawler/crawler.py
```

Os arquivos serão armazenados automaticamente em:

```
docs/documentation
docs/javadoc
```

---

# Criação do banco vetorial

Na primeira execução da pipeline, caso o banco vetorial ainda não exista, ele será criado automaticamente utilizando todos os documentos presentes nas pastas:

```
docs/documentation
docs/javadoc
```

Os embeddings serão armazenados na pasta:

```
vector_store/
```

Após a criação, o banco vetorial será reutilizado nas próximas execuções, não sendo necessário gerar novamente os embeddings.

---

# Análise dos modelos

Para reproduzir os testes realizados durante o projeto:

```bash
python ollama/ollama_models_analyze.py
```

Modelos utilizados:

- qwen2.5:0.5b
- mistral
- gemma3

Caso algum modelo ainda não esteja instalado:

```bash
ollama pull mistral

ollama pull gemma3
```

---

# Comparação de Prompts

Para comparar os diferentes tipos de prompt avaliados no projeto:

```bash
python prompts/prompts_analyze.py
```

Foram comparadas as seguintes estratégias:

- Zero-Shot Prompting;
- Role + Context + Task + Output Prompting;
- Few-Shot Prompting.

---

# Executando a pipeline RAG

Para executar a pipeline utilizando uma pergunta fixa definida no código:

```bash
python pipeline/rag_pipeline.py
```

Durante a execução serão realizadas as seguintes etapas:

- carregamento do banco vetorial;
- recuperação dos documentos mais relevantes;
- construção do contexto;
- envio do prompt ao modelo;
- geração da resposta.

---

# Executando a API

Para iniciar a API Flask:

```bash
python api/app.py
```

A API ficará disponível em:

```
http://localhost:5000
```

---

# Exemplo de requisição

Exemplo utilizando cURL:

```bash
curl -X POST http://localhost:5000/question ^
-H "Content-Type: application/json" ^
-d "{\"question\":\"How to avoid that one job execute in concurrency of multiple nodes with Quartz Scheduler in Java?\"}"
```

Resposta esperada:

```json
{
  "answer": "...",
  "doc_url": "..."
}
```

A API pode ser testada utilizando qualquer cliente HTTP, como:

- cURL;
- Postman;
- Insomnia;
- Bruno.

---

# Notebooks

Os notebooks utilizados durante a análise dos modelos encontram-se na pasta:

```
notebooks/
```

Também podem ser acessados pelo Google Colab:

Notebook 1

https://colab.research.google.com/drive/1-1gTGvFl12Q-gyIa1Zmn9XgEocORb1vx

Notebook 2

https://colab.research.google.com/drive/1tBiOFDxc3uDFsLXRCFiUo1uhx6UDQK9K

Para melhor desempenho, recomenda-se utilizar uma GPU durante a execução.

---

# Vídeo de demonstração

**Link:** *https://youtu.be/7Mreq5tJ2Z8*

---

# Autor

Pedro Gustavo Duarte

Pós-Graduação em Engenharia de IA, Machine Learning e Deep Learning na Infnet