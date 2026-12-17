"""Behavioral regressions for speech-driven explanation scheduling."""
import copy
import unittest
from teaching_plan import validate_teaching_plan

def fixture():
    captions = {'cues': [dict(id='intro', startFrame=0, endFrame=30, text='看这个人'),dict(id='name', startFrame=30, endFrame=60, text='他叫甲'),dict(id='explain', startFrame=60, endFrame=390, text='再解释他的职责')]}
    events = [dict(id='draw', kind='reveal', targetIds=['head'], semanticCueIds=['intro'], startFrame=0, endFrame=30),dict(id='label', kind='annotate', targetIds=['label'], semanticCueIds=['name'], startFrame=30, endFrame=60),dict(id='point', kind='point', targetIds=['head'], semanticCueIds=['explain'], startFrame=60, endFrame=80, pointReason='指向职责承担者'),dict(id='read', kind='hold', targetIds=['label'], semanticCueIds=['explain'], startFrame=80, endFrame=390, holdReason='保留角色和名称供职责解释')]
    for e in events:e.update(teachingUnitId='u', teachingIntent='建立角色身份并解释职责')
    plan = dict(regions=[dict(id='head', semanticObjectId='person')],annotations=[dict(id='label',subjectIds=['head'],speechAnchor=dict(cueId='name',sourcePhrase='他叫甲',startFrame=30,endFrame=60))],events=events,teachingUnits=[dict(id='u',semanticCueIds=['intro','name','explain'],setupCueIds=['intro'],focusIds=['person','label'],purpose='认出角色并理解职责',readyObjects=[dict(objectId='person',byFrame=30,forCueId='name')])])
    return dict(teachingPlanVersion=1,comicPanels=[dict(id='p',presentation='draw-on',startFrame=0,endFrame=390,drawPlan=plan)]),captions

class TeachingPlanTests(unittest.TestCase):
    def test_establish_then_name_point_and_long_explanation_are_allowed(self):
        validate_teaching_plan(*fixture())
    def test_late_label_in_later_valid_voice_window_is_rejected(self):
        m,c=fixture();e=m['comicPanels'][0]['drawPlan']['events'][1];e.update(startFrame=100,endFrame=130,semanticCueIds=['explain'])
        with self.assertRaisesRegex(ValueError,'speech anchor'):validate_teaching_plan(m,c)
    def test_drawing_that_misses_readiness_deadline_is_rejected(self):
        m,c=fixture();m['comicPanels'][0]['drawPlan']['events'][0]['endFrame']=40
        with self.assertRaisesRegex(ValueError,'not ready'):validate_teaching_plan(m,c)
    def test_early_label_before_full_subject_is_rejected(self):
        m,c=fixture();p=m['comicPanels'][0]['drawPlan'];p['teachingUnits'][0]['readyObjects'][0]['byFrame']=45;p['events'][0]['endFrame']=40
        with self.assertRaisesRegex(ValueError,'before complete subject'):validate_teaching_plan(m,c)
    def test_unexplained_empty_hold_is_rejected(self):
        m,c=fixture();m['comicPanels'][0]['drawPlan']['events'][-1]['targetIds']=[]
        with self.assertRaisesRegex(ValueError,'completed focus'):validate_teaching_plan(m,c)
    def test_forged_source_phrase_is_rejected(self):
        m,c=fixture();m['comicPanels'][0]['drawPlan']['annotations'][0]['speechAnchor']['sourcePhrase']='另外一个人'
        with self.assertRaisesRegex(ValueError,'speech anchor'):validate_teaching_plan(m,c)
    def test_drawing_moved_to_explanation_cue_is_rejected(self):
        m,c=fixture();m['comicPanels'][0]['drawPlan']['events'][0]['semanticCueIds']=['explain']
        with self.assertRaisesRegex(ValueError,'setup cues'):validate_teaching_plan(m,c)
    def test_writing_on_previous_subject_cannot_interrupt_next_drawing(self):
        m,c=fixture();p=m['comicPanels'][0]['drawPlan'];p['regions'].append(dict(id='new-head',semanticObjectId='new-person'));u=p['teachingUnits'][0];u['focusIds'].append('new-person');u['setupCueIds']+=['name','explain'];u['readyObjects'].append(dict(objectId='new-person',byFrame=90,forCueId='explain'))
        p['events'] += [dict(id='next-1',kind='reveal',targetIds=['new-head'],semanticCueIds=['name'],startFrame=30,endFrame=35,teachingUnitId='u',teachingIntent='建立下一人物'),dict(id='next-2',kind='reveal',targetIds=['new-head'],semanticCueIds=['explain'],startFrame=60,endFrame=90,teachingUnitId='u',teachingIntent='补完下一人物')]
        with self.assertRaisesRegex(ValueError,'interrupts an unfinished drawing'):validate_teaching_plan(m,c)
    def test_legacy_manifest_is_not_implicitly_migrated(self):
        m,c=fixture();m.pop('teachingPlanVersion');m['comicPanels'][0]['drawPlan'].pop('teachingUnits');validate_teaching_plan(m,c)

def fixture_v2():
    parts = ['看这个人。', '他叫甲，', '说明职责。', '再看甲。']
    names = ['intro', 'name', 'explain', 'recall']
    source = ''.join(parts)
    captions = {'fps': 30, 'cues': []}
    characters = []
    offset = 0
    for number, (part, name) in enumerate(zip(parts, names)):
        start = number * 30
        captions['cues'].append(dict(id=name, startFrame=start, endFrame=start+30,
                                    text=part, sourceTextRange=[offset, offset+len(part)]))
        for i, char in enumerate(part):
            characters.append(dict(sourceTextRange=[offset+i, offset+i+1], sourceText=char,
                                   startSec=(start+i*30/len(part))/30,
                                   endSec=(start+(i+1)*30/len(part))/30, score=1))
        offset += len(part)
    anchor = dict(cueIds=['name'], sourcePhrase='甲', sourceTextRange=[7, 8],
                  startFrame=30, endFrame=60)
    events = [dict(id='draw', kind='reveal', targetIds=['head'], semanticCueIds=['intro'],
                   startFrame=0, endFrame=24),
              dict(id='prepare', kind='hold', targetIds=['head'], semanticCueIds=['intro', 'name'],
                   startFrame=24, endFrame=45, holdReason='看已完成的人物，等待命名'),
              dict(id='label', kind='annotate', targetIds=['label'], semanticCueIds=['name'],
                   startFrame=45, endFrame=57),
              dict(id='read', kind='hold', targetIds=['label'], semanticCueIds=['name', 'explain', 'recall'],
                   startFrame=57, endFrame=120, holdReason='说明职责并回指人物')]
    for e in events:
        e.update(teachingUnitId='u', teachingIntent='紧邻备图、命名并解释职责')
    ready = dict(objectId='person', byFrame=30, forCueId='name',
                 setupSourceTextRange=[0, 5], requiredSourceTextRange=[5, 8])
    unit = dict(id='u', semanticCueIds=names, setupCueIds=['intro'],
                focusIds=['person', 'label'], purpose='理解人物身份及职责', readyObjects=[ready])
    plan = dict(regions=[dict(id='head', semanticObjectId='person')],
                annotations=[dict(id='label', subjectIds=['head'], speechAnchor=anchor)],
                events=events, teachingUnits=[unit])
    m = dict(teachingPlanVersion=2, comicPanels=[dict(id='p', presentation='draw-on',
                                                    startFrame=0, endFrame=120, drawPlan=plan)])
    return m, captions, source, dict(characters=characters, unresolvedIssues=[])


class TeachingPlanV2Tests(unittest.TestCase):
    def plan(self, args):
        return args[0]['comicPanels'][0]['drawPlan']

    def test_source_bound_preparation_and_synchronous_name(self):
        validate_teaching_plan(*fixture_v2())

    def test_cross_sentence_writing_and_remaining_reading(self):
        args = fixture_v2(); p = self.plan(args)
        p['annotations'][0]['speechAnchor'].update(cueIds=['name', 'explain'], endFrame=90)
        p['events'][2].update(semanticCueIds=['name', 'explain'], endFrame=80)
        p['events'][3].update(startFrame=80, semanticCueIds=['explain', 'recall'])
        validate_teaching_plan(*args)
        from render_draw_on import validate_semantic_windows
        validate_semantic_windows(args[0], args[1], [])

    def test_nonconsecutive_or_reversed_cues_rejected(self):
        for ids in (['name', 'recall'], ['explain', 'name']):
            with self.subTest(ids=ids):
                args = fixture_v2(); p = self.plan(args)
                p['annotations'][0]['speechAnchor']['cueIds'] = ids
                p['events'][2]['semanticCueIds'] = ids
                with self.assertRaisesRegex(ValueError, 'consecutive and ordered'):
                    validate_teaching_plan(*args)

    def test_crossing_silent_gap_rejected(self):
        args = fixture_v2(); p = self.plan(args)
        args[1]['cues'][2]['startFrame'] = 61
        p['annotations'][0]['speechAnchor']['cueIds'] = ['name', 'explain']
        p['events'][2]['semanticCueIds'] = ['name', 'explain']
        with self.assertRaisesRegex(ValueError, 'silent gap'):
            validate_teaching_plan(*args)

    def test_deadline_at_explanation_end_is_rejected(self):
        args = fixture_v2()
        self.plan(args)['teachingUnits'][0]['readyObjects'][0]['byFrame'] = 60
        with self.assertRaisesRegex(ValueError, 'first required speech'):
            validate_teaching_plan(*args)

    def test_late_and_early_trigger_starts_rejected_even_inside_cue(self):
        for start in (40, 54):
            args = fixture_v2(); self.plan(args)['events'][2]['startFrame'] = start
            with self.assertRaisesRegex(ValueError, 'spoken trigger'):
                validate_teaching_plan(*args)

    def test_one_frame_rounding_tolerance(self):
        args = fixture_v2(); self.plan(args)['events'][2]['startFrame'] = 44
        validate_teaching_plan(*args)

    def test_drawing_before_declared_preparation_rejected(self):
        args = fixture_v2()
        self.plan(args)['teachingUnits'][0]['readyObjects'][0]['setupSourceTextRange'] = [1, 5]
        with self.assertRaisesRegex(ValueError, 'source-bound setup window'):
            validate_teaching_plan(*args)

    def test_annotation_end_outside_declared_window_rejected(self):
        args = fixture_v2(); self.plan(args)['events'][2]['endFrame'] = 61
        with self.assertRaisesRegex(ValueError, 'authored speech window'):
            validate_teaching_plan(*args)

    def test_invalid_source_range_or_phrase_rejected(self):
        for change in (dict(sourceTextRange=[-1, 8]), dict(sourcePhrase='乙'), dict(sourceTextRange=[7, 100])):
            args = fixture_v2(); self.plan(args)['annotations'][0]['speechAnchor'].update(change)
            with self.assertRaises(ValueError):
                validate_teaching_plan(*args)

    def test_repeated_phrase_does_not_select_wrong_occurrence(self):
        args = fixture_v2(); p = self.plan(args)
        index = args[2].rindex('甲')
        p['annotations'][0]['speechAnchor'].update(cueIds=['recall'], sourceTextRange=[index, index+1],
                                                  startFrame=90, endFrame=120)
        p['events'][2].update(semanticCueIds=['recall'], startFrame=105, endFrame=116)
        p['events'][3].update(startFrame=116, semanticCueIds=['recall'])
        validate_teaching_plan(*args)
        p['annotations'][0]['speechAnchor']['sourceTextRange'] = [7, 8]
        with self.assertRaisesRegex(ValueError, 'outside cited cues'):
            validate_teaching_plan(*args)

    def test_punctuation_in_trigger_is_preserved(self):
        args = fixture_v2()
        self.plan(args)['annotations'][0]['speechAnchor'].update(sourceTextRange=[7, 9], sourcePhrase='甲，')
        validate_teaching_plan(*args)
        self.assertEqual(args[2], '看这个人。他叫甲，说明职责。再看甲。')

    def test_missing_invalid_or_unresolved_character_timing_rejected(self):
        for change in ('missing', 'zero', 'nan', 'score', 'unresolved', 'wrong-source'):
            with self.subTest(change=change):
                args = fixture_v2(); doc = args[3]
                if change == 'missing': doc['characters'].pop(7)
                elif change == 'zero': doc['characters'][7]['endSec'] = doc['characters'][7]['startSec']
                elif change == 'nan': doc['characters'][7]['startSec'] = float('nan')
                elif change == 'score': doc['characters'][7]['score'] = 0
                elif change == 'unresolved': doc['unresolvedIssues'] = ['timing unresolved']
                else: doc['characters'][7]['sourceText'] = '乙'
                with self.assertRaises(ValueError): validate_teaching_plan(*args)
        args = fixture_v2()
        with self.assertRaisesRegex(ValueError, 'character timeline'):
            validate_teaching_plan(*args[:2])

    def test_manual_character_timing_can_replace_zero_score(self):
        args = fixture_v2()
        args[3]['characters'][7].update(score=0, alignmentStatus='manual-user-time-correction')
        validate_teaching_plan(*args)

    def test_one_frame_voice_floor_before_panel_does_not_allow_drawing_outside_panel(self):
        args = fixture_v2(); panel = args[0]['comicPanels'][0]
        panel['startFrame'] = 1; args[1]['cues'][0]['startFrame'] = 1
        for event in panel['drawPlan']['events']:
            event['startFrame'] = max(0, event['startFrame'] - 1)
            event['endFrame'] -= 1
        validate_teaching_plan(*args)
        panel['drawPlan']['events'][0]['startFrame'] = -1
        with self.assertRaisesRegex(ValueError, 'source-bound setup window'):
            validate_teaching_plan(*args)

    def test_panel_local_frames_are_compared_to_global_source_time(self):
        args = fixture_v2(); panel = args[0]['comicPanels'][0]; shift = 300
        panel['startFrame'] += shift; panel['endFrame'] += shift
        for cue in args[1]['cues']:
            cue['startFrame'] += shift; cue['endFrame'] += shift
        for char in args[3]['characters']:
            char['startSec'] += shift/30; char['endSec'] += shift/30
        plan = self.plan(args)
        plan['teachingUnits'][0]['readyObjects'][0]['byFrame'] += shift
        anchor = plan['annotations'][0]['speechAnchor']
        anchor['startFrame'] += shift; anchor['endFrame'] += shift
        validate_teaching_plan(*args)

    def test_duplicate_or_nonmonotonic_timing_rejected(self):
        for change in ('duplicate', 'backward'):
            args = fixture_v2()
            if change == 'duplicate':
                args[3]['characters'].append(copy.deepcopy(args[3]['characters'][7]))
            else:
                args[3]['characters'][2]['startSec'] = .1
            with self.assertRaises(ValueError): validate_teaching_plan(*args)

    def test_delayed_reveal_uses_its_real_trigger_and_requires_reason(self):
        args = fixture_v2(); p = self.plan(args)
        p['annotations'][0]['speechAnchor'].update(cueIds=['explain'], sourcePhrase='职责',
            sourceTextRange=[11, 13], startFrame=60, endFrame=90, revealMode='delayed',
            revealReason='先解释角色，再在职责揭示句明确身份')
        p['events'][2].update(semanticCueIds=['explain'], startFrame=72, endFrame=87)
        p['events'][3].update(startFrame=87, semanticCueIds=['explain', 'recall'])
        validate_teaching_plan(*args)
        for reason in (None, '', '   ', 1):
            p['annotations'][0]['speechAnchor']['revealReason'] = reason
            with self.assertRaisesRegex(ValueError, 'revealReason'):
                validate_teaching_plan(*args)

    def test_cannot_write_across_teaching_unit_or_panel(self):
        args = fixture_v2(); p = self.plan(args)
        p['teachingUnits'][0]['semanticCueIds'].remove('recall')
        p['teachingUnits'].append(dict(id='next', semanticCueIds=['recall'], setupCueIds=[],
            focusIds=['person'], purpose='另一知识点', readyObjects=[]))
        p['annotations'][0]['speechAnchor'].update(cueIds=['name', 'explain', 'recall'])
        p['events'][2]['semanticCueIds'] = ['name', 'explain', 'recall']
        with self.assertRaisesRegex(ValueError, 'intent/unit'):
            validate_teaching_plan(*args)
        args = fixture_v2(); args[0]['comicPanels'][0]['endFrame'] = 110
        with self.assertRaisesRegex(ValueError, 'outside panel'):
            validate_teaching_plan(*args)

    def test_v1_and_unversioned_inputs_are_not_changed(self):
        for version in (1, None):
            args = fixture()
            if version is None: args[0].pop('teachingPlanVersion')
            before = copy.deepcopy(args)
            validate_teaching_plan(*args)
            self.assertEqual(args, before)


if __name__=='__main__':unittest.main()
