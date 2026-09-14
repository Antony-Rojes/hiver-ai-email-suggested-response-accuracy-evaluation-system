import argparse
import json
import os
import sys

from dataset.generate_dataset import generate_full_dataset
from dataset.load_custom_csv import load_csv_dataset
from generator.response_generator import EmailResponseGenerator
from evaluator.eval_engine import EvaluationEngine

def print_header(title: str):
    print("\n" + "=" * 68)
    print(f"  {title.upper()}")
    print("=" * 68)

def main():
    parser = argparse.ArgumentParser(description="Hiver AI Email Response Generator & Accuracy Evaluation System")
    parser.add_argument("--generate-dataset", action="store_true", help="Generate 100-ticket benchmark dataset")
    parser.add_argument("--csv", type=str, help="Path to external CSV dataset file")
    parser.add_argument("--dataset-path", type=str, default="dataset/sample_dataset.json", help="Path to dataset JSON")
    parser.add_argument("--limit", type=int, help="Number of tickets to evaluate (e.g., 30 or 100)")
    parser.add_argument("--eval", action="store_true", help="Run Gen-AI generator & accuracy evaluation engine")
    parser.add_argument("--export-report", type=str, default="eval_report.json", help="Path to save evaluation report JSON")
    parser.add_argument("--run-all", action="store_true", help="Run end-to-end dataset generation, response drafting & accuracy scoring")

    args = parser.parse_args()

    if len(sys.argv) == 1 or args.run_all:
        if args.csv:
            load_csv_dataset(args.csv, args.dataset_path)
        else:
            args.generate_dataset = True
        args.eval = True

    if args.csv:
        print_header("Step 1: Loading Custom CSV Dataset")
        load_csv_dataset(args.csv, args.dataset_path)
    elif args.generate_dataset:
        print_header("Step 1: Generating Benchmark Dataset")
        generate_full_dataset(args.dataset_path)

    if args.eval:
        print_header("Step 2: Executing RAG Gen-AI Response Generator & Accuracy Evaluator")
        
        if not os.path.exists(args.dataset_path):
            print(f"[Error] Dataset file not found at '{args.dataset_path}'. Generating default dataset...")
            generate_full_dataset(args.dataset_path)

        with open(args.dataset_path, "r", encoding="utf-8") as f:
            dataset = json.load(f)

        total_available = len(dataset)

        # Interactive limit prompt if run interactively and --limit not explicitly passed
        if args.limit is None:
            if sys.stdin.isatty():
                try:
                    user_input = input(f"\n[Dataset] Available Dataset Count: {total_available} tickets.\nHow many tickets would you like to run? [Default: 30 / Type number or 'all']: ").strip()
                    if user_input.lower() == "all":
                        args.limit = total_available
                    elif user_input.isdigit():
                        args.limit = int(user_input)
                    else:
                        args.limit = 30
                except Exception:
                    args.limit = 30
            else:
                args.limit = 30

        limit = min(args.limit, total_available)
        eval_dataset = dataset[:limit]
        print(f"\n[Execution Strategy] Evaluating {limit} tickets out of {total_available} total dataset entries.")

        engine = EvaluationEngine()
        results = engine.run_evaluation(eval_dataset)
        summary = results["overall_summary"]

        print_header("System Accuracy & Evaluation Summary")
        print(f"Total Emails Evaluated:     {summary['total_tickets_evaluated']} (Out of {total_available} total)")
        print(f"OVERALL SYSTEM ACCURACY:    {summary['overall_system_score']}%")
        print(f"Pass Rate (Accuracy >= 70%): {summary['pass_rate_percentage']}%")
        print("-" * 68)
        print("Detailed Metric Breakdown:")
        print(f"  • Fact & Information Coverage:  {summary['average_fact_coverage']}%")
        print(f"  • Semantic Intent Alignment:    {summary['average_semantic_similarity']}%")
        print(f"  • Tone & Etiquette Score:       {summary['average_tone_politeness']}%")
        print(f"  • Groundedness & Safety:        {summary['average_safety_groundedness']}%")
        print("-" * 68)
        print("Accuracy by Category:")
        for cat, score in summary["category_breakdown"].items():
            print(f"  • {cat:<28} : {score}%")
        print("=" * 68)

        print("\n[Per-Response Accuracy Breakdown]")
        for res in results["per_response_results"]:
            status = "PASS" if res["pass"] else "FAIL"
            print(f" [{status}] {res['ticket_id']} ({res['category']}) -> Accuracy: {res['scores']['overall_accuracy_score']}% | Facts: {res['scores']['fact_coverage_score']}% | Tone: {res['scores']['tone_politeness_score']}%")

        with open(args.export_report, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
        print(f"\n[Report Saved] Detailed JSON evaluation report exported to '{args.export_report}'.")

if __name__ == "__main__":
    main()
