"""Evaluate the Knowledge Assistant against the gold questions with MLflow GenAI.

Each question in ``eval_questions.json`` has an ``expected_fact``. The KA
endpoint is called for every question and judged with the built-in
``Correctness`` (answer contains the expected fact) and ``RelevanceToQuery``
LLM judges. Results are logged to an MLflow experiment.

Usage:
    python evaluate_knowledge_assistant.py --endpoint ka-xxxx-endpoint \
        --experiment /Shared/DatabricksRag/ka-evaluation
"""

import argparse
import inspect
import json
import os

import mlflow
from databricks.sdk import WorkspaceClient
from mlflow.genai.scorers import Correctness, RelevanceToQuery

# `__file__` is not defined in a Databricks spark_python_task; use the code object's filename.
HERE = os.path.dirname(os.path.abspath(inspect.currentframe().f_code.co_filename))


def answer_text(resp: dict) -> str:
    parts = []
    for item in resp.get("output", []):
        if item.get("type") == "message":
            parts += [c.get("text", "") for c in item.get("content", []) if c.get("type") in ("output_text", "text")]
    return "".join(parts).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--experiment", default="/Shared/DatabricksRag/ka-evaluation")
    parser.add_argument("--questions", default=os.path.join(HERE, "eval_questions.json"))
    args, _ = parser.parse_known_args()

    with open(args.questions, encoding="utf-8") as f:
        questions = json.load(f)

    w = WorkspaceClient()

    @mlflow.trace
    def predict_fn(question: str) -> str:
        resp = w.api_client.do(
            "POST", f"/serving-endpoints/{args.endpoint}/invocations",
            body={"input": [{"role": "user", "content": question}]},
        )
        return answer_text(resp)

    data = [
        {
            "inputs": {"question": q["question"]},
            "expectations": {"expected_facts": [q["expected_fact"]]},
            "tags": {"source": q["source"]},
        }
        for q in questions
    ]

    mlflow.set_tracking_uri("databricks")
    mlflow.set_experiment(args.experiment)
    with mlflow.start_run(run_name=f"eval-{args.endpoint}"):
        result = mlflow.genai.evaluate(
            data=data, predict_fn=predict_fn, scorers=[Correctness(), RelevanceToQuery()],
        )

    print(json.dumps(result.metrics, indent=2))
    correctness = result.metrics.get("correctness/mean")
    if correctness is not None:
        print(f"Correctness: {correctness:.0%} on {len(data)} questions")


if __name__ == "__main__":
    main()
