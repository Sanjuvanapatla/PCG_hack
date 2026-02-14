
import requests
import json
import logging

# Configuration
QA_SERVICE_URL = "http://localhost:8004"

def print_result(name, passed, detail=""):
    icon = "✅" if passed else "❌"
    print(f"{icon} {name} {detail}")

def test_real_question():
    print("\n[Scenario 1] Real Question (Effective Date)...")
    
    # 1. Index Content
    index_payload = {
        "chunks": [{
            "chunk_id": "date-clause-1",
            "text": "The effective date of this agreement is January 1st, 2024.",
            "page": 1,
            "clause_number": "1.0",
            "section": "Introduction"
        }],
        "document_id": "mock-doc-date"
    }
    try:
        requests.post("http://localhost:8002/index-document", json=index_payload)
    except:
        pass

    # 2. Query
    payload = {"query": "What is the effective date?"}
    try:
        response = requests.post(f"{QA_SERVICE_URL}/ask", json=payload)
        if response.status_code == 200:
            data = response.json()
            
            has_answer = data["answer"] != "No grounded evidence found."
            has_citation = len(data.get("citations", [])) > 0
            
            print_result("Returns Answer", has_answer)
            print_result("Includes Citation", has_citation)
            if has_answer:
                print(f"   Answer: {data['answer']}")
        else:
            print_result("API Call Failed", False)
    except Exception as e:
        print_result(f"Error: {e}", False)

def test_tricky_question():
    print("\n[Scenario 2] Tricky Question (Missing Detail)...")
    # "Penalty" is not in the mock context (which only has fee/date), so it should return no evidence.
    payload = {"query": "What is the penalty for late payment?"}
    try:
        response = requests.post(f"{QA_SERVICE_URL}/ask", json=payload)
        if response.status_code == 200:
            data = response.json()
            
            # Expect "No grounded evidence"
            is_fallback = "No grounded evidence" in data["answer"]
            
            print_result("Returns 'No grounded evidence'", is_fallback, f"(Got: {data['answer']})")
        else:
            print_result("API Call Failed", False)
    except Exception as e:
        print_result(f"Error: {e}", False)

def test_irrelevant_question():
    print("\n[Scenario 3] Irrelevant Question (Out of Scope)...")
    payload = {"query": "What is the capital of Mars?"}
    try:
        response = requests.post(f"{QA_SERVICE_URL}/ask", json=payload)
        if response.status_code == 200:
            data = response.json()
            
            is_fallback = "No grounded evidence" in data["answer"]
            
            print_result("Returns 'No grounded evidence'", is_fallback)
        else:
            print_result("API Call Failed", False)
    except Exception as e:
        print_result(f"Error: {e}", False)

if __name__ == "__main__":
    test_real_question()
    test_tricky_question()
    test_irrelevant_question()
