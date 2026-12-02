import json
import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def run_eval(version: str):
    prompt_path = f"prompts/classifier_{version}.txt"
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    with open("golden.jsonl", "r", encoding="utf-8") as f:
        dataset = [json.loads(line) for line in f if line.strip()]

    correct = 0
    total = len(dataset)

    for item in dataset:
        prompt = prompt_template.replace("{{ticket}}", item["ticket"])
        
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.0,
            ),
        )
        
        prediction = response.text.strip().rstrip(".")
        if prediction.lower() == item["category"].lower():
            correct += 1

    accuracy = int((correct / total) * 100)
    print(f"{version}: {correct}/{total} ({accuracy}%)")
    return correct, total, accuracy

if __name__ == "__main__":
    v1_correct, total, v1_acc = run_eval("v1")
    v2_correct, _, v2_acc = run_eval("v2")
    print(f"Accuracy diff: +{v2_acc - v1_acc}% ({v1_correct}/{total} -> {v2_correct}/{total})")

