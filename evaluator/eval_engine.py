import json
import os
from typing import List, Dict, Any, Optional
from generator.response_generator import EmailResponseGenerator, GeneratedResponse
from evaluator.metrics import MetricsCalculator

class EvaluationEngine:
    """
    Accuracy Evaluation Engine for Hiver Challenge.
    Evaluates generated responses against ground-truth dataset pairs and provides per-response & aggregate scores.
    """

    def __init__(self, generator: Optional[EmailResponseGenerator] = None):
        self.generator = generator or EmailResponseGenerator()

    def run_evaluation(self, dataset: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Runs evaluation on dataset of incoming emails & historical replies.
        Computes detailed per-response metrics and system-level aggregate scores.
        """
        per_response_results = []
        category_scores: Dict[str, List[float]] = {}

        total_fact = 0.0
        total_sim = 0.0
        total_tone = 0.0
        total_safety = 0.0
        total_overall = 0.0

        for ticket in dataset:
            ticket_id = ticket.get("id", ticket.get("ticket_id", "TCK-UNK"))
            category = ticket.get("category", "General")
            historical_reply = ticket.get("historical_reply", ticket.get("reference_reply", ""))
            key_facts = ticket.get("key_facts", ticket.get("expected_facts", []))
            target_tone = ticket.get("target_tone", "Polite")

            # 1. Generate AI Response using RAG Generator
            gen_response: GeneratedResponse = self.generator.generate_reply(ticket)

            # 2. Evaluate Accuracy against Ground-Truth Historical Reply & Facts
            scores = MetricsCalculator.evaluate_response(
                generated_body=gen_response.body,
                reference_reply=historical_reply,
                expected_facts=key_facts,
                kb_context=historical_reply,
                target_tone=target_tone
            )

            is_pass = scores["overall_accuracy_score"] >= 70.0

            result_entry = {
                "ticket_id": ticket_id,
                "category": category,
                "incoming_email": ticket.get("incoming_email", ticket.get("customer_query", "")),
                "retrieved_context_ids": gen_response.retrieved_examples_used,
                "generated_subject": gen_response.subject,
                "generated_body": gen_response.body,
                "action_items": gen_response.action_items,
                "scores": scores,
                "pass": is_pass
            }

            per_response_results.append(result_entry)

            # 3. Accumulate Statistics
            overall = scores["overall_accuracy_score"]
            total_fact += scores["fact_coverage_score"]
            total_sim += scores["semantic_similarity_score"]
            total_tone += scores["tone_politeness_score"]
            total_safety += scores["safety_groundedness_score"]
            total_overall += overall

            if category not in category_scores:
                category_scores[category] = []
            category_scores[category].append(overall)

        n = len(dataset) if dataset else 1
        category_averages = {
            cat: round(sum(scores) / len(scores), 2)
            for cat, scores in category_scores.items()
        }

        overall_metrics = {
            "total_tickets_evaluated": len(dataset),
            "pass_rate_percentage": round(sum(1 for r in per_response_results if r["pass"]) / n * 100, 2),
            "overall_system_score": round(total_overall / n, 2),
            "average_fact_coverage": round(total_fact / n, 2),
            "average_semantic_similarity": round(total_sim / n, 2),
            "average_tone_politeness": round(total_tone / n, 2),
            "average_safety_groundedness": round(total_safety / n, 2),
            "category_breakdown": category_averages
        }

        return {
            "overall_summary": overall_metrics,
            "per_response_results": per_response_results
        }
