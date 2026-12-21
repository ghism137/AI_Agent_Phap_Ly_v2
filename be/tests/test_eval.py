"""Offline checks for golden-set scoring; no Qdrant, model or Groq access."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.run_eval import EVAL_DIR, METRICS, citation_valid, numbers, score, summarize, ungrounded_numbers
from rag.prompt import CALC_NOTICE

QUOTE = "1. Người lao động phải báo trước:\na) Ít nhất 45 ngày;\nc) Ít nhất 03 ngày làm việc;"
LOOKUP = {"id": "L", "category": "lookup", "question": "Báo trước bao nhiêu ngày?",
          "expect": {"articles": ["Điều 35"], "doc_hint": "VBPLHN2026"}}


def answered(explanation):
    citation = {"chunk_id": "c1", "doc_name": "VBPLHN2026", "article": "Điều 35", "clause": None,
                "point": None, "quote": QUOTE}
    return {"status": "answered", "answer": explanation + "\n\nCăn cứ pháp lý từ dữ liệu truy xuất:\n\n9999",
            "citations": [citation], "top_5_after_rerank": [{"chunk_id": "c1", "content": "x " + QUOTE}]}


class EvalTests(unittest.TestCase):
    def test_numbers_normalise_leading_zeros_separators_and_skip_list_markers(self):
        self.assertEqual(numbers("1. Có 03 ngày và 5.000.000 đồng", skip_list_markers=True), {"3", "5000000"})
        self.assertEqual(numbers("1. Khoản"), {"1"})  # kept in source text: "Khoản 1" may be cited by number
        self.assertEqual(numbers("50 000 000 đồng, 5 triệu, 1,5 tỷ, từ 12 đến 36"),
                         {"50000000", "5000000", "1500000000", "12", "36"})

    def test_invented_number_in_explanation_is_caught(self):
        result = answered("Báo trước 45 ngày, ngành đặc thù 120 ngày.")
        self.assertEqual(ungrounded_numbers(LOOKUP, result), ["120"])
        checks = score(LOOKUP, result)
        self.assertFalse(checks["numbers_grounded"])
        self.assertTrue(checks["citation_valid"] and checks["citation_correct"])

    def test_numbers_from_quote_question_or_evidence_section_are_allowed(self):
        case = {**LOOKUP, "question": "Hợp đồng 12 tháng thì báo trước bao nhiêu ngày?"}
        text = "Ít nhất 3 ngày làm việc nếu dưới 12 tháng, Điều 35 khoản 1, VBPLHN2026."
        self.assertEqual(ungrounded_numbers(case, answered(text)), [])
        self.assertEqual(ungrounded_numbers(case, answered("Theo Điều 122 thì vô hiệu.")), ["122"])

    def test_citation_with_wrong_document_or_altered_quote_fails(self):
        result = answered("Ít nhất 45 ngày.")
        result["citations"][0]["doc_name"] = "135_VBHN-VPQH"
        self.assertFalse(score(LOOKUP, result)["citation_correct"])
        result["citations"][0]["quote"] = "quote không có trong chunk"
        self.assertFalse(score(LOOKUP, result)["citation_valid"])

    def test_calculation_needs_the_fixed_notice_below_cited_answer(self):
        case = {"id": "C", "category": "calculation", "question": "Tính tiền làm thêm giờ cho tôi.",
                "expect": {"calc_notice": True}}
        good = answered("Theo Điều 35.")
        good = {**good, "answer": f"{good['answer']}\n\n{CALC_NOTICE}", "calculation": True}
        self.assertTrue(score(case, good)["calc_notice"])
        self.assertFalse(score(case, {**good, "calculation": False})["calc_notice"])
        self.assertFalse(score(case, answered("Theo Điều 35."))["calc_notice"])  # LLM answer without the notice
        self.assertFalse(score(case, {**good, "answer": good["answer"] + "\n\n" + CALC_NOTICE})["calc_notice"])  # twice
        self.assertFalse(score(case, {**good, "citations": []})["calc_notice"])
        self.assertFalse(score(case, {"status": "insufficient_context", "citations": []})["calc_notice"])

    def test_refusal(self):
        out = {"id": "O", "category": "out_of_scope", "question": "q", "expect": {"refuse": True}}
        self.assertTrue(score(out, {"status": "insufficient_context", "citations": []})["refusal_correct"])
        self.assertFalse(score(out, answered("x"))["refusal_correct"])

    def test_citation_valid_works_from_saved_context(self):
        result = answered("x")
        contents = {c["chunk_id"]: c["content"] for c in result["top_5_after_rerank"]}
        self.assertTrue(citation_valid("answered", result["citations"], contents))
        self.assertFalse(citation_valid("answered", result["citations"], {"c1": "khác"}))
        self.assertFalse(citation_valid("insufficient_context", result["citations"], contents))

    def test_rewrite_report_separates_number_blocks_from_wrong_word_blocks(self):
        from eval.rewrite_report import blocked, candidates, wrongly_blocked

        def record(rid, expect, coverage, numbers=()):
            check = {"ungrounded_numbers": list(numbers), "ungrounded_quantities": [], "word_coverage": coverage,
                     "unknown_words": []}
            return {"id": rid, "rewrite_expect": expect, "rewrite": {"status": "x", "check": check}}

        rows = candidates([record("a", "rewrite", 0.8), record("b", "rewrite", 1.0, ["45"]),
                           record("c", "rewrite", 0.95), {"id": "d", "rewrite": {"status": "no_history"}}])
        self.assertEqual([r["id"] for r in rows], ["a", "b", "c"])
        self.assertEqual([wrongly_blocked(r, 0.9) for r in rows], [True, False, False])
        self.assertEqual([blocked(r, 0.9) for r in rows], [True, True, False])

    def test_phase3_metrics_false_block_miss_and_doc_names(self):
        lookup = {**LOOKUP, "question": "Báo trước bao nhiêu ngày?"}
        ok = answered("Phải báo trước 45 ngày.")
        ok["validation"] = {"ok": True, "problems": []}
        checks = score(lookup, ok)
        self.assertTrue(checks["validator_false_block"] and checks["validator_miss"] and checks["doc_name_valid"])
        blocked = {**ok, "status": "validation_failed", "pre_validation_answer": ok["answer"],
                   "validation": {"ok": False, "problems": [{"type": "number", "value": "45"}]}}
        self.assertFalse(score(lookup, blocked)["validator_false_block"])  # a correct answer was blocked
        bad = answered("Phải báo trước 120 ngày.")
        bad["validation"] = {"ok": True, "problems": []}
        self.assertFalse(score(lookup, bad)["validator_miss"])  # an ungrounded number got through
        invented = {**blocked, "validation": {"ok": False, "problems": [{"type": "doc_name", "value": "Nghị định 52/2026"}]}}
        self.assertFalse(score(lookup, invented)["doc_name_valid"])
        named = answered("Theo Bộ luật Lao động 2019, phải báo trước 45 ngày.")
        self.assertEqual((score(lookup, named)["numbers_grounded"], score(lookup, named)["numbers_grounded_v2"]),
                         (False, True))  # the year of an official name is not an invented number in v2
        listed = answered("Cần: (1) báo trước; (2) đủ 45 ngày; (3) bằng văn bản.")
        self.assertTrue(score(lookup, listed)["numbers_grounded_v2"])  # inline list markers are not quantities

    def test_strict_refusal_does_not_count_a_crash(self):
        case = {"category": "out_of_scope", "question": "q", "expect": {}}
        self.assertEqual(score(case, {"status": "error"}), {"refusal_correct": True, "refusal_correct_strict": False})
        self.assertTrue(score(case, {"status": "insufficient_context"})["refusal_correct_strict"])

    def test_golden_file_is_well_formed(self):
        cases = json.loads((EVAL_DIR / "golden.json").read_text(encoding="utf-8"))["cases"]
        followups = json.loads((EVAL_DIR / "golden_followup.json").read_text(encoding="utf-8"))["cases"]
        tools = json.loads((EVAL_DIR / "golden_heldout.json").read_text(encoding="utf-8"))["cases"]
        tools += json.loads((EVAL_DIR / "golden_heldout_validator.json").read_text(encoding="utf-8"))["cases"]
        tools += json.loads((EVAL_DIR / "golden_heldout_validator_v2.json").read_text(encoding="utf-8"))["cases"]
        self.assertTrue(all(c["category"] == "follow_up" and c["history"] and c["rewrite_expect"] in
                            ("rewrite", "unchanged") for c in followups))
        cases = cases + followups + tools
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        categories = {c for cats in METRICS.values() for c in cats}
        for case in cases:
            self.assertIn(case["category"], categories)
            if case["category"] == "calculation":
                self.assertEqual(case["expect"], {"calc_notice": True})
        self.assertEqual(summarize([{"checks": {"refusal_correct": True}}, {"checks": {"refusal_correct": False}}]),
                         {"refusal_correct": {"passed": 1, "total": 2, "rate": 0.5}})


if __name__ == "__main__":
    unittest.main()
