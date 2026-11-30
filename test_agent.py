"""Run test questions through the agent and save results to results.csv.

Usage:  python test_agent.py 0 5    -> runs questions 0-4
        python test_agent.py 5 5    -> runs questions 5-9 (appends to results.csv)
Run in small batches because the free API tier has daily limits.
"""
import csv
import os
import sys
import time

from agent import run_agent

QUESTIONS = [
    "What are the latest uses of AI in farming?",
    "What is retrieval-augmented generation (RAG)?",
    "Who won the most recent Cricket World Cup?",
    "What is the difference between supervised and unsupervised learning?",
    "What are the main causes of overfitting in machine learning?",
    "What is the current population of India?",
    "What is LangGraph used for?",
    "How does the Elbow Method work in K-Means clustering?",
    "What are the health benefits of regular exercise?",
    "What is the James Webb Space Telescope designed to study?",
    "What is the difference between Python lists and tuples?",
    "What are the latest trends in electric vehicles in India?",
    "What is a transformer model in AI?",
    "How does UPI work in India?",
    "What is the capital of Australia?",
    "What are common uses of the Pandas library?",
    "What is climate change and what causes it?",
    "What is agentic AI?",
    "What is the Silhouette Score in clustering?",
    "What are the benefits of using Git for projects?",
]

FILE = "results.csv"


def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    new_file = not os.path.exists(FILE)

    with open(FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["no", "question", "tool_steps", "has_sources", "failed",
                        "seconds", "answer", "correct_Y_or_N (fill manually)"])
        for i in range(start, min(start + count, len(QUESTIONS))):
            q = QUESTIONS[i]
            steps = []
            t0 = time.time()
            answer, _ = run_agent(q, [], on_step=lambda name, args: steps.append(name))
            secs = round(time.time() - t0, 1)
            failed = answer.startswith(("Sorry", "I couldn't", "No answer"))
            w.writerow([i + 1, q, len(steps), "http" in answer, failed, secs, answer, ""])
            f.flush()
            print(f"[{i + 1}/{len(QUESTIONS)}] steps={len(steps)} failed={failed} ({secs}s)")
            time.sleep(10)  # pause to stay under rate limits


if __name__ == "__main__":
    main()