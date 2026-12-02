import time
import requests

BASE_URL = "http://127.0.0.1:8000"

ANSWERABLE_QUESTIONS = [
    {"q": "How much NVMe SSD storage does the SmartHub X1 have?", "expected_page": 1},
    {"q": "How long do you wait for the SmartHub X1 LED to turn solid blue during boot?", "expected_page": 2},
    {"q": "What is the refund window for annual subscription plans?", "expected_page": 3},
    {"q": "What is the API rate limit in requests per minute for the Premium plan?", "expected_page": 5},
    {"q": "What does a blinking red LED on the SmartHub X1 mean?", "expected_page": 6},
    {"q": "How many seconds do you hold the Reset button for a factory reset on SmartHub X1?", "expected_page": 7},
]

UNANSWERABLE_QUESTIONS = [
    "Does the SmartHub X1 support Power over Ethernet (PoE+)?",
    "What is the phone number for CloudSync Pro billing support?",
    "Can I install CloudSync Pro on FreeBSD or Solaris?",
    "How much does a replacement 12V power adapter cost?",
]

def run_tests():
    print("===  TESTING POST /ask (6 ANSWERABLE) ===")
    for idx, item in enumerate(ANSWERABLE_QUESTIONS, 1):
        res = requests.post(f"{BASE_URL}/ask", json={"question": item["q"]}).json()
        pages = [s["page"] for s in res["sources"]]
        passed = (item["expected_page"] in pages) and ("i don't know" not in res["answer"].lower())
        status = "PASS" if passed else "FAIL"
        print(f"[Q{idx} - {status}] {item['q']}")
        print(f"   Answer : {res['answer']}")
        print(f"   Sources: {res['sources']} (Expected page: {item['expected_page']})\n")
        time.sleep(2)

    print("===  TESTING POST /ask (4 UNANSWERABLE) ===")
    for idx, q in enumerate(UNANSWERABLE_QUESTIONS, 7):
        res = requests.post(f"{BASE_URL}/ask", json={"question": q}).json()
        passed = res["answer"].strip().lower().startswith("i don't know")
        status = "PASS" if passed else "FAIL"
        print(f"[Q{idx} - {status}] {q}")
        print(f"   Answer : {res['answer']}")
        print(f"   Sources: {res['sources']}\n")
        time.sleep(2)

    print("===  TESTING POST /classify ===")
    cls_res = requests.post(
        f"{BASE_URL}/classify",
        json={"ticket": "My webhook endpoint keeps returning 500 errors since this morning."},
    ).json()
    print("POST /classify ->", cls_res, "\n")

    print("===  TESTING POST /chat (TOOLS + RAG COMBINED) ===")
    chat_res = requests.post(
        f"{BASE_URL}/chat",
        json={"message": "What plan is customer 2 on, and how do they perform a factory reset on their SmartHub X1?"},
    ).json()
    print("POST /chat ->", chat_res)

if __name__ == "__main__":
    run_tests()
