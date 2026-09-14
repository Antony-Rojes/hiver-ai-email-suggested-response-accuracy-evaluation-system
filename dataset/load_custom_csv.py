"""
Custom CSV Dataset Loader for Hiver Open Challenge.
Allows loading external public CSV datasets (e.g., Kaggle, HuggingFace, internal support logs)
and mapping them into Hiver's evaluation schema.
"""

import csv
import json
import os
from typing import List, Dict, Any, Optional

def load_csv_dataset(csv_filepath: str, output_json_path: str = "dataset/sample_dataset.json") -> List[Dict[str, Any]]:
    """
    Parses a CSV file containing columns like 'incoming_email', 'historical_reply', 'category'
    and converts it into Hiver's evaluation dataset format.
    """
    if not os.path.exists(csv_filepath):
        raise FileNotFoundError(f"CSV file not found at '{csv_filepath}'")

    dataset: List[Dict[str, Any]] = []

    with open(csv_filepath, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, 1):
            incoming = row.get("incoming_email") or row.get("customer_query") or row.get("text") or ""
            reply = row.get("historical_reply") or row.get("reference_reply") or row.get("response") or ""
            category = row.get("category") or "General Support"
            sentiment = row.get("sentiment") or "neutral"
            target_tone = row.get("target_tone") or "Professional"
            
            # Simple keyword fact extractor for external datasets
            key_facts = [word for word in reply.split() if word.isupper() and len(word) > 3][:4]

            item = {
                "id": f"CSV-{i:03d}",
                "category": category,
                "incoming_email": incoming,
                "historical_reply": reply,
                "key_facts": key_facts,
                "sentiment": sentiment,
                "target_tone": target_tone
            }
            dataset.append(item)

    # Save converted JSON dataset
    os.makedirs(os.path.dirname(output_json_path), exist_ok=True)
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2)

    print(f"[CSV Loader] Successfully converted '{csv_filepath}' ({len(dataset)} items) to '{output_json_path}'.")
    return dataset

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        load_csv_dataset(sys.argv[1])
    else:
        print("Usage: python dataset/load_custom_csv.py path/to/your_file.csv")
