import json
import re
from flask import Flask, request, jsonify
from pipeline.rag_pipeline import create_rag_pipeline


app = Flask(__name__)

print("=" * 80)
print("Loading RAG pipeline...")
print("=" * 80)
rag_pipeline, retriever, prompt = create_rag_pipeline()
print("Pipeline loaded.")


@app.route("/question", methods=["POST"])
def ask_question():
    body = request.get_json()

    if body is None:
        return jsonify({"error": "Invalid JSON."}), 400

    question = body.get("question")

    if not question:
        return jsonify({"error": "Parameter 'question' is required."}), 400

    try:
        result = rag_pipeline.invoke(question)
        answer = result["answer"]

        try:
            answer = parse_llm_json(answer)
            json_answer = json.loads(answer)

            return jsonify({
                "answer": json_answer.get("answer"),
                "doc_url": json_answer.get("doc_url")
            })

        except json.JSONDecodeError:
            return jsonify({"answer": answer, "doc_url": None})

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500


def parse_llm_json(answer: str):
    # Remove ```json no início e ``` no final
    answer = re.sub(r"^```json\s*|\s*```$", "", answer.strip(), flags=re.IGNORECASE)
    return answer


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)