"""Offline choice gates, verbatim custom input and old-story compatibility."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from production_choices import (
    DEFAULT_INSTRUCT, DEFAULT_CTA_LINES, load_story_choices,
    parse_story_choices, validate_choices, validate_manifest_choices,
)
from build_tts_input import build_from_story, SAFETY_SUFFIX
import render_draw_on as draw


def selected():
    return {"productionChoicesVersion": 1,
            "voice": {"mode": "default", "instruct": DEFAULT_INSTRUCT},
            "cta": {"mode": "default", "lines": DEFAULT_CTA_LINES.copy()}}


def document(choices):
    return '# 故事设计\n\n## 本期制作选择\n\n```json\n' + json.dumps(choices, ensure_ascii=False) + '\n```\n\n## 主线\n未朗读的设计说明。\n'


class ProductionChoiceTests(unittest.TestCase):
    def test_defaults_are_valid_only_when_explicitly_selected(self):
        self.assertEqual(validate_choices(selected()), selected())
        self.assertIsNone(parse_story_choices('# 旧故事\n', required=False))
        with self.assertRaisesRegex(ValueError, '本期制作选择'):
            parse_story_choices('# 没有选择\n')
        for voice, cta in [(None, None), (selected()['voice'], None), (None, selected()['cta'])]:
            with self.subTest(voice=voice, cta=cta), self.assertRaisesRegex(ValueError, 'pending'):
                validate_choices(dict(productionChoicesVersion=1, voice=voice, cta=cta))

    def test_previously_confirmed_defaults_are_preserved(self):
        choices = selected()
        choices["voice"]["instruct"] = "年轻亲切的中国女性知识故事讲解员，普通话标准清晰，声音明亮柔和但不过分甜。"
        choices["cta"]["lines"] = ["关注我", "带你了解更多有趣知识"]
        self.assertEqual(parse_story_choices(document(choices)), choices)
        draw.validate_fixed_cta({
            "fixedCta": {**draw.FIXED_CTA, "lines": choices["cta"]["lines"]},
            "comicPanels": [
                dict(presentation="static", staticKind="fixed-cta", startFrame=100, endFrame=130),
            ],
        })

    def test_custom_strings_and_punctuation_are_verbatim(self):
        choices = selected()
        choices['voice'] = dict(mode='custom', instruct='  成熟、沉稳的中国男性讲解员，克制但有力量；“不煽情”。\n保持自然停顿。  ')
        choices['cta'] = dict(mode='custom', lines=['铭记历史', '带你读懂来时的路。'])
        self.assertEqual(parse_story_choices(document(choices)), choices)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root/'story').mkdir()
            (root/'story/故事设计.md').write_text(document(choices))
            result = subprocess.run([sys.executable, str(Path(__file__).with_name('production_choices.py')),
                                     '--root', str(root)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), choices)

    def test_invalid_modes_versions_and_default_values(self):
        for key, value in [('productionChoicesVersion', True), ('productionChoicesVersion', 2),
                           ('voice', dict(mode='auto', instruct=DEFAULT_INSTRUCT)),
                           ('voice', dict(mode='default', instruct='换个声音')),
                           ('cta', dict(mode='default', lines=['铭记历史', '读懂历史']))]:
            bad = selected(); bad[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                validate_choices(bad)

    def test_hidden_empty_and_multiline_choices_are_rejected(self):
        for text in ['', ' ', None, '提示\t词', '尾部\u200b空白', '换行\u2028文字']:
            for key in ('voice', 'cta'):
                bad = selected()
                bad[key] = dict(mode='custom', **({'instruct': text} if key=='voice' else {'lines':['关注我', text]}))
                with self.subTest(key=key, text=text), self.assertRaises(ValueError):
                    validate_choices(bad)
        for lines in [[], ['一行'], ['一', '二', '三'], '一行\n二行']:
            bad = selected(); bad['cta'] = dict(mode='custom', lines=lines)
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                validate_choices(bad)

    def test_duplicate_or_nonunique_choice_blocks_are_rejected(self):
        for text in [document(selected())+document(selected()),
                     document(selected()).replace('## 主线', '```json\n{}\n```\n## 主线')]:
            with self.assertRaises(ValueError): parse_story_choices(text)

    def test_tts_gate_does_not_change_source_or_reading_map(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'story').mkdir();(root/'voice').mkdir()
            body='先说明背景。\n\n“还”要继续？'
            (root/'story/配音稿.md').write_text('## 朗读正文\n'+body+'\n\n## 尾部安全生成段（仅供 TTS）\n'+SAFETY_SUFFIX)
            a=body.index('还');rows=[dict(sourceText='还',ttsText='hái',sourceTextRange=[a,a+1])]
            (root/'voice/配音方案.md').write_text('## 本期配音读法映射\n```json\n'+json.dumps(rows)+'\n```\n')
            expected='先说明背景，hái要继续。'+SAFETY_SUFFIX
            self.assertEqual(build_from_story(root),(expected,1)) # old-data compatibility only
            with self.assertRaises(OSError):build_from_story(root,require_production_choices=True)
            choices=selected();choices['voice']=None
            (root/'story/故事设计.md').write_text(document(choices))
            with self.assertRaisesRegex(ValueError,'pending'):build_from_story(root)
            output=root.parent/(root.name+'-input.txt')
            result=subprocess.run([sys.executable,str(Path(__file__).with_name('build_tts_input.py')),
                                   '--root',str(root),'--output',str(output),'--require-production-choices'],capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0);self.assertFalse(output.exists())
            (root/'story/故事设计.md').write_text(document(selected()))
            self.assertEqual(build_from_story(root,require_production_choices=True),(expected,1))
            self.assertIn(body,(root/'story/配音稿.md').read_text())

    def test_manifest_matches_selected_cta_and_keeps_legacy_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            validate_manifest_choices({},root)
            (root/'story').mkdir()
            choices=selected();choices['cta']=dict(mode='custom',lines=['铭记历史','带你读懂来时的路'])
            (root/'story/故事设计.md').write_text(document(choices))
            manifest=dict(productionChoicesVersion=1,fixedCta={**draw.FIXED_CTA,'lines':choices['cta']['lines']})
            validate_manifest_choices(manifest,root)
            with self.assertRaisesRegex(ValueError,'differs'):validate_manifest_choices({**manifest,'fixedCta':draw.FIXED_CTA},root)
            with self.assertRaisesRegex(ValueError,'productionChoicesVersion'):validate_manifest_choices({'fixedCta':manifest['fixedCta']},root)

    def test_custom_cta_keeps_style_final_position_and_duration(self):
        manifest=dict(productionChoicesVersion=1,
                      fixedCta={**draw.FIXED_CTA,'lines':['铭记历史','带你读懂来时的路']},
                      comicPanels=[dict(id='body',presentation='draw-on',startFrame=0,endFrame=100),
                                   dict(id='cta',presentation='static',staticKind='fixed-cta',startFrame=100,endFrame=130)])
        draw.validate_fixed_cta(manifest)
        legacy=copy.deepcopy(manifest);legacy.pop('productionChoicesVersion')
        with self.assertRaisesRegex(ValueError,'exact channel CTA'):draw.validate_fixed_cta(legacy)
        for key,value in [('fontFamily','Kaiti SC'),('center',[540,980]),('strokeWidth',2)]:
            bad=copy.deepcopy(manifest);bad['fixedCta'][key]=value
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'retain the channel'):draw.validate_fixed_cta(bad)
        for change in [{'lines':['一行']},{'lines':['第一行','第二\n行']},{'lines':['第一行','']}]:
            bad=copy.deepcopy(manifest);bad['fixedCta'].update(change)
            with self.assertRaises(ValueError):draw.validate_fixed_cta(bad)
        for key,value in [('endFrame',129),('file','cta.png'),('semanticCueIds',['cue'])]:
            bad=copy.deepcopy(manifest);bad['comicPanels'][-1][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):draw.validate_fixed_cta(bad)


if __name__ == '__main__':
    unittest.main()
