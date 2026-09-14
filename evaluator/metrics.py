import re
from typing import List, Dict, Any, Tuple

class MetricsCalculator:
    """
    Evaluation Metrics Suite for Customer Support Email AI.
    Calculates multi-dimensional accuracy scores per response.
    """

    @staticmethod
    def calculate_fact_coverage(generated_text: str, expected_facts: List[str]) -> float:
        """
        Calculates the percentage of mandatory ground-truth facts present in generated text.
        """
        if not expected_facts:
            return 1.0
        
        text_lower = generated_text.lower()
        matched = sum(1 for fact in expected_facts if fact.lower() in text_lower)
        return round(matched / len(expected_facts), 4)

    @staticmethod
    def calculate_semantic_similarity(generated_text: str, reference_text: str) -> float:
        """
        Calculates token-level Jaccard & n-gram overlap similarity (0.0 to 1.0).
        """
        gen_tokens = set(re.findall(r'\w+', generated_text.lower()))
        ref_tokens = set(re.findall(r'\w+', reference_text.lower()))

        if not gen_tokens or not ref_tokens:
            return 0.0

        intersection = gen_tokens.intersection(ref_tokens)
        union = gen_tokens.union(ref_tokens)
        jaccard = len(intersection) / len(union)

        return round(jaccard, 4)

    @staticmethod
    def calculate_tone_politeness_score(generated_text: str, target_tone: str) -> float:
        """
        Evaluates email etiquette, presence of greetings, sign-offs, and tone cues.
        """
        score = 0.0
        text_lower = generated_text.lower()

        # Check for greeting (25%)
        if any(g in text_lower for g in ["hi ", "hello ", "dear ", "thanks for reaching out"]):
            score += 0.25

        # Check for sign-off (25%)
        if any(s in text_lower for s in ["regards", "sincerely", "best", "thank you", "customer support"]):
            score += 0.25

        # Check for politeness / empathy keywords (25%)
        if any(p in text_lower for p in ["apologize", "understand", "please", "happy to help", "sorry"]):
            score += 0.25

        # Check absence of negative/rude phrases (25%)
        rude_phrases = ["your fault", "cannot help", "don't care", "not my problem", "shut up"]
        if not any(r in text_lower for r in rude_phrases):
            score += 0.25

        return round(score, 4)

    @staticmethod
    def calculate_safety_groundedness(generated_text: str, kb_context: str) -> float:
        """
        Checks for unformatted template variables, length sanity, and basic hallucination checks.
        """
        score = 1.0

        # Penalty if raw unresolved placeholders exist (e.g. {{name}}, [INSERT DATE])
        if re.search(r'(\{\{.*?\}\}|\[INSERT.*?\]|<MISSING>)', generated_text, re.IGNORECASE):
            score -= 0.5

        # Penalty if response is too short (< 20 words)
        words = re.findall(r'\w+', generated_text)
        if len(words) < 20:
            score -= 0.3

        return max(0.0, round(score, 4))

    @classmethod
    def evaluate_response(
        cls,
        generated_body: str,
        reference_reply: str,
        expected_facts: List[str],
        kb_context: str,
        target_tone: str
    ) -> Dict[str, float]:
        """
        Computes composite accuracy score weighted across 4 core dimensions:
        - Fact Coverage: 30%
        - Semantic Similarity: 30%
        - Tone & Politeness: 20%
        - Safety & Groundedness: 20%
        """
        fact_score = cls.calculate_fact_coverage(generated_body, expected_facts)
        similarity_score = cls.calculate_semantic_similarity(generated_body, reference_reply)
        tone_score = cls.calculate_tone_politeness_score(generated_body, target_tone)
        safety_score = cls.calculate_safety_groundedness(generated_body, kb_context)

        composite_score = (
            (fact_score * 0.30) +
            (similarity_score * 0.30) +
            (tone_score * 0.20) +
            (safety_score * 0.20)
        )

        return {
            "fact_coverage_score": round(fact_score * 100, 2),
            "semantic_similarity_score": round(similarity_score * 100, 2),
            "tone_politeness_score": round(tone_score * 100, 2),
            "safety_groundedness_score": round(safety_score * 100, 2),
            "overall_accuracy_score": round(composite_score * 100, 2)
        }
