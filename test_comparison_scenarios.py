
import requests
import json
import logging

# Configuration
EXTRACTION_SERVICE_URL = "http://localhost:8003"

def print_result(name, passed):
    icon = "✅" if passed else "❌"
    print(f"{icon} {name}")

def test_similar_contracts():
    print("\n[Scenario 1] Similar Contracts (Change Detection)...")
    old_chunks = [{"text": "The fee is $1000.", "page": 1}]
    new_chunks = [{"text": "The fee is $5000.", "page": 1}]
    
    payload = {"old_doc_chunks": old_chunks, "new_doc_chunks": new_chunks}
    response = requests.post(f"{EXTRACTION_SERVICE_URL}/compare", json=payload)
    
    if response.status_code == 200:
        data = response.json()
        changed = data.get("changed_clauses", [])
        
        # Expect 1 change, "Financial terms" risk (Medium)
        has_change = len(changed) == 1
        has_risk = changed[0]["risk_level"] == "Medium"
        
        print_result("Detects modification", has_change)
        print_result("Classifies 'fee' change as Medium risk", has_risk)
    else:
        print_result("API Call Failed", False)

def test_different_contracts():
    print("\n[Scenario 2] Different Contracts (Add/Remove)...")
    old_chunks = [{"text": "This is a confidentiality agreement.", "page": 1}]
    new_chunks = [{"text": "This is a completely different lease agreement.", "page": 1}]
    
    payload = {"old_doc_chunks": old_chunks, "new_doc_chunks": new_chunks}
    response = requests.post(f"{EXTRACTION_SERVICE_URL}/compare", json=payload)
    
    if response.status_code == 200:
        data = response.json()
        
        # Expect 0 changes (too different), 1 added, 1 removed
        # Note: Depending on threshold, they might match poorly. 
        # But "confidentiality" and "lease" are semantically distant.
        
        added = len(data.get("added_clauses", []))
        removed = len(data.get("removed_clauses", []))
        
        print_result(f"Detects addition (Got {added})", added == 1)
        print_result(f"Detects removal (Got {removed})", removed == 1)
        
    else:
        print_result("API Call Failed", False)

def test_risk_classification():
    print("\n[Scenario 3] Risk Classification (High Risk)...")
    old_chunks = [{"text": "Liability is limited to $100.", "page": 1}]
    # Using more similar text to force a "Modification" detection rather than Add/Remove
    new_chunks = [{"text": "Liability is limited to $1000.", "page": 1}]
    
    payload = {"old_doc_chunks": old_chunks, "new_doc_chunks": new_chunks}
    response = requests.post(f"{EXTRACTION_SERVICE_URL}/compare", json=payload)
    
    if response.status_code == 200:
        data = response.json()
        changed = data.get("changed_clauses", [])
        
        if changed:
            risk = changed[0]["risk_level"]
            print_result(f"Classifies 'liability' change as High risk (Got {risk})", risk == "High")
        else:
            print_result("Failed to detect liability change", False)
            print("DEBUG Response:", json.dumps(data, indent=2))
    else:
        print_result("API Call Failed", False)

if __name__ == "__main__":
    test_similar_contracts()
    test_different_contracts()
    test_risk_classification()
