import time

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


model_name = "qwen2.5:0.5b"

# Cria o prompt Zero Shot
def create_zero_shot_prompt():
    return ChatPromptTemplate.from_template(
        """
You are an expert in Quartz Scheduler and Java.

Answer the following question using your knowledge of Quartz Scheduler.

Return the answer as valid JSON with the following fields:

{{
  "answer": "...",
  "doc_url": "..."
}}

Question:
{question}
"""
    )

# Cria o prompt Role-Context-Task-Output
def create_role_context_task_output_prompt():
    return ChatPromptTemplate.from_template(
        """
You are a senior Java developer specialized in Quartz Scheduler.

Context:

The user is working with Quartz Scheduler version 2.5.x and needs technically accurate answers based on the official documentation.

Task:

Answer the question concisely.

If the answer is documented by Quartz, include the official documentation page or Javadoc page.

Output format:

Return ONLY valid JSON.

{{
  "answer": "...",
  "doc_url": "..."
}}

Question:
{question}
"""
    )

# Cria o prompt Few-Shot
def create_few_shot_prompt():
    return ChatPromptTemplate.from_template(
        """
You are an expert in Quartz Scheduler.

Example 1

Question:

What is a Trigger?

Answer:

{{
  "answer": "A component that defines the schedule upon which a given Job will be executed."
  "doc_url": "https://www.quartz-scheduler.org/documentation/quartz-2.5.x/tutorials/tutorial-lesson-02.html"
}}

Example 2

Question:

What is JobDataMap?

Answer:

{{
  "answer": "JobDataMap is an implementation of the Java Map interface, and has some added convenience methods for storing and retrieving data of primitive types.",
  "doc_url": "https://www.quartz-scheduler.org/documentation/quartz-2.5.x/tutorials/tutorial-lesson-03.html"
}}

Now answer the following question using exactly the same JSON format.

Question:
{question}
"""
    )

# Cria o chat com a LLM
def create_llm():
    return ChatOllama(model=model_name, temperature=0, num_predict=1000)

# Cria a pipeline
def create_pipeline(prompt: ChatPromptTemplate):
    llm = create_llm()
    chain = (prompt | llm | StrOutputParser())
    return chain

# Printa o prompt no console
def show_prompt(prompt: ChatPromptTemplate):
    formatted = prompt.format_messages(
        question="How to avoid that one job execute in concurrency of multiple nodes with Quartz Scheduler in Java?"
    )

    for msg in formatted:
        print(msg.content)

# Executa a pipeline
def execute_pipeline(question: str, prompt: ChatPromptTemplate):
    pipeline = create_pipeline(prompt)
    show_prompt(prompt)

    start = time.perf_counter()

    for chunk in pipeline.stream({"question": question}):
        print(chunk, end="", flush=True)

    end = time.perf_counter()
    print()
    print(f"\nTempo: {end - start:.2f} segundos")


if __name__ == "__main__":
    print("Zero Shot Prompting")
    execute_pipeline("How to avoid that one job execute in concurrency of multiple nodes with Quartz Scheduler in Java?", create_zero_shot_prompt())
    print("=" * 70)
    print("=" * 70)
    print("Role - Context - Task - Output Prompting")
    execute_pipeline("How to avoid that one job execute in concurrency of multiple nodes with Quartz Scheduler in Java?", create_role_context_task_output_prompt())
    print("=" * 70)
    print("=" * 70)
    print("Few Shot Prompting")
    execute_pipeline("How to avoid that one job execute in concurrency of multiple nodes with Quartz Scheduler in Java?", create_few_shot_prompt())