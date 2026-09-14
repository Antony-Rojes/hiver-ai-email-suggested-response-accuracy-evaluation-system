import os
import json
import pytest
from dataset.generate_dataset import generate_full_dataset, HISTORICAL_PAIRS
from generator.response_generator import EmailResponseGenerator
from evaluator.metrics import MetricsCalculator
from evaluator.eval_engine import EvaluationEngine

def test_dataset_generation(tmp_path):
    dataset_file = tmp_path / "test_dataset.json"
    dataset = generate_full_dataset(str(dataset_file))
    assert os.path.exists(dataset_file)
    assert len(dataset) == 500
    assert "incoming_email" in dataset[0]

def test_generator_rag_output():
    generator = EmailResponseGenerator()
    ticket = HISTORICAL_PAIRS[0]
    res = generator.generate_reply(ticket)
    
    assert res.ticket_id == ticket["id"]
    assert len(res.subject) > 0
    assert len(res.body) > 0
    assert isinstance(res.retrieved_examples_used, list)
    assert 0.0 <= res.confidence_score <= 1.0

def test_metrics_calculation():
    scores = MetricsCalculator.evaluate_response(
        generated_body="Hi Sarah, Your refund for order #ORD-88291 has been processed via FedEx tracking FX-99210482. Delivery by Friday by 4:00 PM.",
        reference_reply="Hi Sarah, refund processed for ORD-88291 via FX-99210482. Delivery Friday by 4:00 PM.",
        expected_facts=["ORD-88291", "FX-99210482", "Friday by 4:00 PM"],
        kb_context="FedEx FX-99210482 ETA Friday 4 PM.",
        target_tone="Empathetic"
    )
    
    assert scores["overall_accuracy_score"] >= 70.0
    assert scores["fact_coverage_score"] == 100.0

def test_eval_engine():
    engine = EvaluationEngine()
    test_subset = HISTORICAL_PAIRS[:10]
    results = engine.run_evaluation(test_subset)
    
    assert "overall_summary" in results
    assert "per_response_results" in results
    assert len(results["per_response_results"]) == 10
    assert results["overall_summary"]["overall_system_score"] > 0
