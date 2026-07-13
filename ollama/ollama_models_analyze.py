from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Cria o prompt
def create_prompt():
    return ChatPromptTemplate.from_template(
        """
You are an expert in Quartz Scheduler and Java.

Question:
{question}

Answer:
"""
    )

# Cria o chat com a LLM
def create_llm(model_name):
    return ChatOllama(model=model_name, temperature=0)

# Cria a pipeline
def create_pipeline(model_name):
    prompt = create_prompt()
    llm = create_llm(model_name)

    chain = (
        prompt
        | llm
        | StrOutputParser()
    )

    return chain

# Executa a pipeline
def execute_pipeline():
    question = (
        "How to avoid that one job execute in concurrency of multiple nodes with Quartz Scheduler in Java?"
    )

    models = [
        "mistral",
        "gemma3"
    ]

    for model in models:
        print("=" * 80)
        print("MODEL:", model)

        pipeline = create_pipeline(model)

        answer = pipeline.invoke({
            "question": question
        })

        print(answer)
        print()


if __name__ == "__main__":
    execute_pipeline()