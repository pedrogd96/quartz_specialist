from pathlib import Path
import shutil

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableParallel


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_PATH = PROJECT_ROOT / Path("docs")
VECTOR_STORE_DIR = PROJECT_ROOT / "vector_store"
EMBEDDINGS_MODEL_NAME = "BAAI/bge-m3"
LLM_MODEL = "qwen2.5:0.5b"

# Carrega os documentos
def load_documents():
    documents = []

    for folder in ["documentation", "javadoc"]:
        current_folder = DOCS_PATH / folder

        for file in current_folder.rglob("*.txt"):
            text = file.read_text(encoding="utf-8")
            documents.append(Document(page_content=text, metadata={"source": str(file), "type": folder}))

    return documents

# Cria os chunks
def create_chunks(documents):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    return text_splitter.split_documents(documents)

# Retorna o modelo de embedding
def create_embedding_model():
    return HuggingFaceEmbeddings(model=EMBEDDINGS_MODEL_NAME)

# Salva o banco vetorial
def build_vector_store():
    if VECTOR_STORE_DIR.exists():
        shutil.rmtree(VECTOR_STORE_DIR)

    documents = load_documents()
    chunks = create_chunks(documents)
    embedding_model = create_embedding_model()

    Chroma.from_documents(documents=chunks, embedding=embedding_model, persist_directory=str(VECTOR_STORE_DIR), collection_name="quartz_docs")
    print(f"Vector Store created in: {VECTOR_STORE_DIR}")

# Carrega o banco vetorial
def load_vector_store():
    if not vector_store_exists():
        print("Vector Store not found. Creating...")
        build_vector_store()

    embedding_model = create_embedding_model()
    return Chroma(persist_directory=str(VECTOR_STORE_DIR), embedding_function=embedding_model, collection_name="quartz_docs")

# Retorna se já existe o banco vetorial
def vector_store_exists():
    if not VECTOR_STORE_DIR.exists():
        return False

    return any(VECTOR_STORE_DIR.iterdir())

# Cria o retriever do banco vetorial
def create_retriever(vector_store):
    return vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 5})

# Cria o prompt
def create_prompt():
    return ChatPromptTemplate.from_template(
        """
        You are a senior Java developer specialized in Quartz Scheduler.
        
        Context:
        
        The user is working with Quartz Scheduler version 2.5.x and needs technically accurate answers based on the official documentation above.
        
        {context}
        
        Task:
        
        Answer the question concisely.
        
        If the answer is documented by Quartz, include the official documentation page or Javadoc page. The link to the page is after URL: 
        
        Output format:
        
        Return ONLY a valid JSON object.
        
        {{
          "answer": "...",
          "doc_url": "..."
        }}
        
        Question:
        {question}
        """
    )

# Retorna o modelo do Qwen no Ollama
def create_llm():
    return ChatOllama(model=LLM_MODEL, temperature=0)

# Cria a pipeline
def create_pipeline(retriever, prompt, llm):
    def format_documents(docs):
        return "\n\n".join([doc.page_content for doc in docs])

    answer_chain = (
            {"context": retriever | format_documents, "question": RunnablePassthrough()}
            | prompt
            | llm
            | StrOutputParser()
    )
    return RunnableParallel(answer=answer_chain, sources=retriever)

# Printa o prompt
def print_prompt(prompt, question, docs):
    context = "\n\n".join(doc.page_content for doc in docs)
    prompt_value = prompt.invoke({"context": context, "question": question})

    print("=" * 80)
    print("PROMPT")
    print("=" * 80)
    print(prompt_value.to_string())

# Cria a pipeline RAG
def create_rag_pipeline():
    vector_store = load_vector_store()
    retriever = create_retriever(vector_store)
    prompt = create_prompt()
    llm = create_llm()
    pipeline = create_pipeline(retriever, prompt, llm)
    return pipeline, retriever, prompt

# Executa a pipeline completa e printa a resposta
def main(question):
    rag_pipeline, retriever, prompt = create_rag_pipeline()
    docs = retriever.invoke(question)
    print_prompt(prompt, question, docs)

    print()
    print("=" * 80)
    print("ANSWER")
    print("=" * 80)

    result = rag_pipeline.invoke(question)
    print(result["answer"])


if __name__ == "__main__":
    main("How to avoid that one job execute in concurrency of multiple nodes with Quartz Scheduler in Java ?")