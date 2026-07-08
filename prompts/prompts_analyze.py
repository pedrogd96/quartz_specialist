import time

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


model_name = "qwen2.5:0.5b"

def create_prompt():
    return ChatPromptTemplate.from_template(
        """
You are an expert in Quartz Scheduler and Java.

Question:
{question}

Answer:
"""
    )


def create_llm():
    return ChatOllama(
        model=model_name,
        temperature=0,
        num_predict=1000
    )


def create_pipeline(prompt: ChatPromptTemplate):
    llm = create_llm()
    chain = (prompt | llm | StrOutputParser())
    return chain


def execute_pipeline(question: str, prompt: ChatPromptTemplate):
    print("=" * 70)
    print("=" * 70)
    pipeline = create_pipeline(prompt)
    start = time.perf_counter()

    for chunk in pipeline.stream({"question": question}):
        print(chunk, end="", flush=True)

    end = time.perf_counter()
    print()
    print(f"\nTempo: {end - start:.2f} segundos")


if __name__ == "__main__":
    execute_pipeline("How to avoid that one job execute in concurrency of multiple nodes with Quartz Scheduler in Java?", create_prompt())