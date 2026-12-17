"""Offline input-transformation tests. No Qwen, ASR, media reads, or production edits."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
import unicodedata
from pathlib import Path
from build_tts_input import (
    FENCE, SAFETY_SUFFIX, build_input, build_from_story, extract_body,
    load_reading_map, read_utf8, write_input,
)

def mapping(body, word, pinyin, start=0):
    a = body.index(word, start)
    return dict(sourceText=word, ttsText=pinyin, sourceTextRange=[a, a + len(word)])

def script(body, safety=SAFETY_SUFFIX):
    return f"# 题目\n\n## 朗读正文\n\n{body}\n\n## 尾部安全生成段（仅供 TTS）\n\n{safety}\n"

def plan(rows):
    return f"# 配音方案\n\n## 本期配音读法映射\n\n{FENCE}json\n{json.dumps(rows, ensure_ascii=False)}\n{FENCE}\n"

class InputTests(unittest.TestCase):
    def test_only_model_punctuation_changes(self):
        body = "为什么？甲 乙，保持《原文》与12.5。\n"
        # The extracted body has no Markdown separator newline.
        body = extract_body(script(body.rstrip("\n")))
        self.assertEqual(build_input(body, []), "为什么，甲 乙，保持原文与12.5。" + SAFETY_SUFFIX)
        self.assertEqual(body, "为什么？甲 乙，保持《原文》与12.5。")

    def test_same_character_uses_separate_context_readings(self):
        body = "数量不同，数一数。"
        rows = [mapping(body, "数量", "shù liàng"), mapping(body, "数一数", "shǔ yī shǔ")]
        before = copy.deepcopy(rows)
        self.assertEqual(build_input(body, rows), "shù liàng不同，shǔ yī shǔ。" + SAFETY_SUFFIX)
        self.assertEqual(rows, before)
        self.assertEqual(body, "数量不同，数一数。")

    def test_adjacent_pinyin_is_separated(self):
        body = "还要说。"
        rows = [mapping(body, "还", "hái"), mapping(body, "要", "yào")]
        self.assertEqual(build_input(body, rows), "hái yào说。" + SAFETY_SUFFIX)

    def test_newlines_cannot_merge_pinyin_and_offsets_remain_original(self):
        for separator in ["\n\n", "\r\n\r\n", "\r"]:
            with self.subTest(separator=repr(separator)):
                body = "还" + separator + "要。"
                rows = [mapping(body, "还", "hái"), mapping(body, "要", "yào")]
                self.assertEqual(build_input(body, rows), "hái yào。" + SAFETY_SUFFIX)

    def test_existing_interior_whitespace_is_preserved(self):
        body = "还，\n要 说明？数量不同。"
        rows = [mapping(body, "还", "hái"), mapping(body, "要", "yào"),
                mapping(body, "数量", "shù liàng")]
        self.assertEqual(build_input(body, rows), "hái，yào 说明，shù liàng不同。" + SAFETY_SUFFIX)

    def test_multicharacter_word_and_umlaut_neutral_tone(self):
        body = "女儿认识狻猊。"
        rows = [mapping(body, "女儿", "nǚ er"), mapping(body, "狻猊", "suān ní")]
        self.assertEqual(build_input(body, rows), "nǚ er认识suān ní。" + SAFETY_SUFFIX)

    def test_decomposed_pinyin_is_normalized_without_normalizing_source(self):
        body = "数。"
        rows = [mapping(body, "数", unicodedata.normalize("NFD", "shù"))]
        self.assertEqual(build_input(body, rows), "shù。" + SAFETY_SUFFIX)

    def test_astral_codepoint_does_not_shift_ranges(self):
        body = "😀𠮷说数。"
        rows = [mapping(body, "𠮷", "jí"), mapping(body, "数", "shù")]
        self.assertEqual(rows[0]["sourceTextRange"], [1, 2])
        self.assertEqual(build_input(body, rows), "😀jí说shù。" + SAFETY_SUFFIX)

    def test_source_range_mismatch_is_rejected(self):
        row = mapping("数量。", "数量", "shù liàng")
        row["sourceText"] = "数理"
        with self.assertRaisesRegex(ValueError, "切片"):
            build_input("数量。", [row])

    def test_invalid_ranges_are_rejected(self):
        for span in [[-1, 1], [0, 5], [1, 1], [1, 0], [True, 1], [0.0, 1], [0], "0:1"]:
            with self.subTest(span=span), self.assertRaises(ValueError):
                build_input("数。", [dict(sourceText="数", ttsText="shù", sourceTextRange=span)])

    def test_overlapping_duplicate_and_unsorted_rows_are_rejected(self):
        body = "数量数。"
        first = mapping(body, "数量", "shù liàng")
        final = mapping(body, "数", "shǔ", start=2)
        overlapping = mapping(body, "量数", "liàng shǔ")
        for rows in [[first, overlapping], [first, first], [final, first]]:
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, "重叠|顺序"):
                build_input(body, rows)

    def test_empty_annotation_hidden_and_merged_pinyin_are_rejected(self):
        for value in ["", " ", None, "shu4", "**shù**", "(shù)", "shù（读音）",
                      "shù\u200b", "shù\ufeff", "shù\n", "shù\t", "shù liàng", "shùliàng"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                build_input("数。", [mapping("数。", "数", value)])
        with self.assertRaises(ValueError):
            build_input("数量。", [mapping("数量。", "数量", "shùliang")])

    def test_mapping_cannot_remove_punctuation(self):
        with self.assertRaisesRegex(ValueError, "标点"):
            build_input("数，说明。", [mapping("数，说明。", "数，", "shù")])

    def test_normal_source_punctuation_becomes_comma_model_body(self):
        cases = [
            ("先说明背景。再讲过程。最后给出结论。", "先说明背景，再讲过程，最后给出结论。"),
            ("事情说清了。你怎么看？", "事情说清了，你怎么看。"),
            ("原来如此！", "原来如此。"),
            ("他说：“先渡江，再架桥！”", "他说，先渡江，再架桥。"),
            ("例子有甲、乙（也称丙）；原因是：条件不同——结论仍要验证……",
             "例子有甲，乙，也称丙，原因是，条件不同，结论仍要验证。"),
            ("先说明，接着讲过程，最后给出结论。", "先说明，接着讲过程，最后给出结论。"),
            ("没有末尾标点", "没有末尾标点。"),
        ]
        for body, expected in cases:
            with self.subTest(body=body):
                self.assertEqual(extract_body(script(body)), body)
                self.assertEqual(build_input(body, []), expected + SAFETY_SUFFIX)

    def test_english_punctuation_brackets_and_repeated_pauses(self):
        body = '，？！先说:甲,乙;丙...再说—丁--戊–己(补充)[说明]【保留】{内容}!??， \n '
        expected = '先说，甲，乙，丙，再说，丁，戊，己，补充，说明，保留，内容。'
        self.assertEqual(build_input(body, []), expected + SAFETY_SUFFIX)

    def test_quotes_are_removed_but_their_content_is_preserved(self):
        body = '《甲》〈乙〉「丙」『丁』“戊”‘己’"庚"\'辛\'＂壬＂＇癸＇。'
        self.assertEqual(build_input(body, []), '甲乙丙丁戊己庚辛壬癸。' + SAFETY_SUFFIX)

    def test_numbers_names_and_english_apostrophes_survive(self):
        body = "数值12.5或-0.25，型号COVID-19和X‐光，O'Neill与don't，还有O’Neill。"
        self.assertEqual(build_input(body, []), body + SAFETY_SUFFIX)

    def test_original_context_preserves_hyphen_at_mapping_boundaries(self):
        body = "X-光，数-量。"
        rows = [mapping(body, "光", "guāng"), mapping(body, "数", "shù"), mapping(body, "量", "liàng")]
        self.assertEqual(build_input(body, rows), "X-guāng，shù-liàng。" + SAFETY_SUFFIX)

    def test_deleted_quotes_cannot_merge_adjacent_pinyin(self):
        for separator in ['”“', "’‘", "》《", '”\n\n“', '""', "''"]:
            body = "还" + separator + "要。"
            rows = [mapping(body, "还", "hái"), mapping(body, "要", "yào")]
            with self.subTest(separator=separator):
                self.assertEqual(build_input(body, rows), "hái yào。" + SAFETY_SUFFIX)

    def test_punctuation_only_body_is_rejected_after_conversion(self):
        for body in ["。", "，？！……——", '“”（）[]《》', "😀！", " ， \n ， "]:
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, "可朗读"):
                build_input(body, [])

    def test_one_body_period_and_unchanged_safety_suffix(self):
        for body in ["甲。乙！丙？", "甲，乙。", "“甲！”\n\n乙，", "，甲， ，乙；？！ "]:
            full = build_input(body, [])
            model_body = full[:-len(SAFETY_SUFFIX)]
            with self.subTest(body=body):
                self.assertTrue(model_body.endswith("。"))
                self.assertEqual(model_body.count("。"), 1)
                self.assertNotIn("，，", model_body)
                self.assertEqual(full[-len(SAFETY_SUFFIX):], SAFETY_SUFFIX)
                self.assertEqual(full.count("尾部缓冲"), 3)
                self.assertEqual(full.count("。"), 4)
                self.assertEqual(build_input(model_body, []), full)

    def test_mixed_punctuation_mapping_preserves_original_ranges(self):
        body = "他说：“数清楚！”\n\n数量（含小数）不同；你会数一数吗？"
        rows = [mapping(body, "数", "shǔ"), mapping(body, "数量", "shù liàng"),
                mapping(body, "数一数", "shǔ yī shǔ")]
        before = copy.deepcopy(rows)
        self.assertEqual(extract_body(script(body)), body)
        self.assertEqual(build_input(body, rows),
                         "他说，shǔ清楚，shù liàng，含小数，不同，你会shǔ yī shǔ吗。" + SAFETY_SUFFIX)
        self.assertEqual(rows, before)

    def test_empty_hidden_source_and_reserved_prefix_are_rejected(self):
        for body in ["", " ", "\n\n", "说\u200b数。", "说\t数。", "尾部缓冲。"]:
            with self.subTest(body=body), self.assertRaises(ValueError):
                build_input(body, [])
            with self.subTest(extract=body), self.assertRaises(ValueError):
                extract_body(script(body))

    def test_sections_are_unique_and_suffix_is_exact(self):
        self.assertEqual(extract_body(script("数。")), "数。")
        for doc in [script("数。") + script("量。"), script("数。", "尾部缓冲到此结束。"),
                    script("数。", SAFETY_SUFFIX + " "), "# 缺少正文"]:
            with self.subTest(doc=doc), self.assertRaises(ValueError):
                extract_body(doc)

    def test_map_is_read_only_from_named_section(self):
        rows = [mapping("数。", "数", "shù")]
        self.assertEqual(load_reading_map(plan(rows)), rows)
        self.assertEqual(load_reading_map("## 生成参数\n" + FENCE + "json\n[]\n" + FENCE), [])
        self.assertEqual(load_reading_map(plan([])), [])
        bad = ["## 本期配音读法映射\n无数组", plan(rows) + plan(rows),
               plan(rows).replace(FENCE + "json", FENCE + "text"),
               plan(rows).replace(json.dumps(rows, ensure_ascii=False), "{}")]
        for content in bad:
            with self.subTest(content=content), self.assertRaises(ValueError):
                load_reading_map(content)

    def test_file_read_preserves_crlf_codepoint_offsets(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "source.md"
            text = script("还\r\n\r\n要。").replace("## 朗读正文\n", "## 朗读正文\r\n")
            path.write_bytes(text.encode("utf-8"))
            self.assertEqual(read_utf8(path), text)
            self.assertEqual(extract_body(read_utf8(path)), "还\r\n\r\n要。")

    def test_candidate_plan_does_not_replace_formal_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp); root = base / "episode"
            (root / "story").mkdir(parents=True); (root / "voice").mkdir()
            (root / "story/配音稿.md").write_text(script("数。"), encoding="utf-8")
            formal = root / "voice/配音方案.md"
            formal.write_text(plan([]), encoding="utf-8"); before = formal.read_bytes()
            candidate = base / "candidate-plan.md"
            candidate.write_text(plan([mapping("数。", "数", "shù")]), encoding="utf-8")
            entry = Path(__file__).with_name("build_tts_input.py"); output = base / "input.txt"
            result = subprocess.run([sys.executable, "-B", str(entry), "--root", str(root),
                                     "--plan", str(candidate), "--output", str(output)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_text(), "shù。" + SAFETY_SUFFIX)
            self.assertEqual(formal.read_bytes(), before)

    def test_cli_writes_only_new_external_input_and_failure_preserves_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "episode"
            (root / "story").mkdir(parents=True)
            (root / "voice").mkdir()
            body = "还\n\n要说明数量。你会数一数吗？"
            rows = [mapping(body, "还", "hái"), mapping(body, "要", "yào"),
                    mapping(body, "数量", "shù liàng"), mapping(body, "数一数", "shǔ yī shǔ")]
            source = root / "story/配音稿.md"
            scheme = root / "voice/配音方案.md"
            source.write_text(script(body), encoding="utf-8")
            scheme.write_text(plan(rows), encoding="utf-8")
            expected_sources = {p: p.read_bytes() for p in [source, scheme]}
            entry = Path(__file__).with_name("build_tts_input.py")
            output = base / "input.txt"
            command = [sys.executable, "-B", str(entry), "--root", str(root), "--output", str(output)]
            run = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(output.read_text(), "hái yào说明shù liàng，你会shǔ yī shǔ吗。" + SAFETY_SUFFIX)
            self.assertNotIn("\n", output.read_text())
            self.assertEqual(output.read_text().count(SAFETY_SUFFIX), 1)
            self.assertEqual({p: p.read_bytes() for p in expected_sources}, expected_sources)
            original_output = output.read_bytes()
            again = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(again.returncode, 0)
            self.assertEqual(output.read_bytes(), original_output)
            with self.assertRaisesRegex(ValueError, "故事目录外"):
                write_input(root, root / "voice/坏输入.txt", "内容")
            self.assertFalse((root / "voice/坏输入.txt").exists())
            scheme.write_text(plan([mapping(body, "数量", "")]), encoding="utf-8")
            failure_output = base / "must-not-exist.txt"
            failed = subprocess.run(command[:-1] + [str(failure_output)], capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertFalse(failure_output.exists())

if __name__ == "__main__":
    unittest.main()
