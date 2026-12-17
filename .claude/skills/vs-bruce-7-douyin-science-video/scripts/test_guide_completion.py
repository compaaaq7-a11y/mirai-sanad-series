"""Original-word preparation and actual final-glyph/pen timing regressions."""
import os
import copy,json,tempfile,unittest
from pathlib import Path
import numpy as np
from test_teaching_plan import fixture_v2
from teaching_plan import validate_teaching_plan,guide_target_frame
from ordered_text import validate_guide_prediction,validate_guide_completion


def fixture_v3():
    args=fixture_v2();m,c,source,chars=args;m['teachingPlanVersion']=3
    p=m['comicPanels'][0]['drawPlan'];a=p['annotations'][0]
    a.update(kind='text',text='甲',textSourceRanges=[[7,8]])
    a['speechAnchor']['preparationSourceTextRange']=[5,7]
    p['events'][1]['endFrame']=30
    p['events'][2].update(startFrame=30,endFrame=46)
    p['events'][3]['startFrame']=46
    return args


class GuidePlanTests(unittest.TestCase):
    def plan(self,args):return args[0]['comicPanels'][0]['drawPlan']
    def test_original_words_written_before_speech_and_complete_on_target(self):
        args=fixture_v3();before=copy.deepcopy(args);validate_teaching_plan(*args)
        self.assertEqual(args,before);self.assertEqual(guide_target_frame(self.plan(args)['annotations'][0],args[3]),45)
        from render_draw_on import validate_semantic_windows
        validate_semantic_windows(args[0],args[1],[])
    def test_finish_one_frame_early_allowed_but_late_or_too_early_rejected(self):
        args=fixture_v3();self.plan(args)['events'][2]['endFrame']=45;validate_teaching_plan(*args)
        for end in (44,47,60):
            args=fixture_v3();self.plan(args)['events'][2]['endFrame']=end
            with self.assertRaisesRegex(ValueError,'must complete'):validate_teaching_plan(*args)
    def test_original_object_name_can_join_current_action_words(self):
        args=fixture_v3();a=self.plan(args)['annotations'][0];a.update(text='这个人：甲',textSourceRanges=[[1,4],[7,8]])
        validate_teaching_plan(*args)
        a.update(text='这个人',textSourceRanges=[[1,4]])
        with self.assertRaisesRegex(ValueError,'corresponding speech occurrence'):validate_teaching_plan(*args)
        a.update(text='甲职责',textSourceRanges=[[7,8],[11,13]])
        with self.assertRaisesRegex(ValueError,'future speech'):validate_teaching_plan(*args)
    def test_explicit_user_guide_keeps_real_source_and_completion_constraints(self):
        args=fixture_v3();a=self.plan(args)['annotations'][0]
        a.update(text='自定义说明',userApprovedText=dict(text='自定义说明',approvedBy='user',approvalContext='用户明确确认这句替换'))
        validate_teaching_plan(*args)
        self.plan(args)['events'][2]['endFrame']=47
        with self.assertRaisesRegex(ValueError,'must complete'):validate_teaching_plan(*args)
        args=fixture_v3();a=self.plan(args)['annotations'][0]
        a.update(text='自定义说明',userApprovedText=dict(text='自定义说明',approvedBy='user',approvalContext='用户明确确认这句替换'))
        a['speechAnchor']['sourcePhrase']='虚构'
        with self.assertRaisesRegex(ValueError,'differs from source'):validate_teaching_plan(*args)
    def test_user_approval_cannot_authorize_other_text_or_missing_context(self):
        for patch in (dict(text='其他句子'),dict(approvedBy='AI'),dict(approvalContext='')):
            args=fixture_v3();a=self.plan(args)['annotations'][0]
            a.update(text='自定义说明',userApprovedText=dict(text='自定义说明',approvedBy='user',approvalContext='用户明确确认这句替换'))
            a['userApprovedText'].update(patch)
            with self.assertRaisesRegex(ValueError,'invalid user-approved'):validate_teaching_plan(*args)
    def test_new_guidance_cannot_fall_back_to_old_first_ink_rule(self):
        args=fixture_v3();p=self.plan(args);p['events'][2].update(startFrame=45,endFrame=57)
        with self.assertRaisesRegex(ValueError,'must complete'):validate_teaching_plan(*args)
    def test_new_fields_missing_or_rewording_rejected(self):
        for mutation in ('ranges','prep','word','value','order'):
            args=fixture_v3();a=self.plan(args)['annotations'][0]
            if mutation=='ranges':a.pop('textSourceRanges')
            elif mutation=='prep':a['speechAnchor'].pop('preparationSourceTextRange')
            elif mutation=='word':a['text']='身份'
            elif mutation=='value':a['textSourceRanges']=[[6,7]]
            else:a['textSourceRanges']=[[7,8],[7,8]]
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):validate_teaching_plan(*args)
    def test_cannot_use_previous_unrelated_phrase_or_write_outside_preparation(self):
        args=fixture_v3();self.plan(args)['annotations'][0]['speechAnchor']['preparationSourceTextRange']=[0,5]
        self.plan(args)['events'][2]['semanticCueIds']=['intro','name']
        with self.assertRaisesRegex(ValueError,'immediately precede'):validate_teaching_plan(*args)
        args=fixture_v3();self.plan(args)['events'][2]['startFrame']=29
        with self.assertRaisesRegex(ValueError,'source-bound preparation'):validate_teaching_plan(*args)
    def test_preparation_cues_are_actual_activity_not_trigger_cue(self):
        args=fixture_v3();p=self.plan(args)
        a=p['annotations'][0];a.update(text='说明职责',textSourceRanges=[[9,13]])
        a['speechAnchor'].update(cueIds=['explain'],sourcePhrase='说明职责',sourceTextRange=[9,13],startFrame=60,endFrame=90,preparationSourceTextRange=[5,9])
        p['events'][2].update(startFrame=30,endFrame=61,semanticCueIds=['name','explain']);p['events'][3].update(startFrame=61,semanticCueIds=['explain','recall'])
        validate_teaching_plan(*args)
        from render_draw_on import validate_semantic_windows
        validate_semantic_windows(args[0],args[1],[])
    def test_guidance_cannot_truncate_a_protected_term_or_unit(self):
        args=fixture_v3();p=self.plan(args);a=p['annotations'][0]
        a.update(text='职',textSourceRanges=[[11,12]])
        a['speechAnchor'].update(cueIds=['explain'],sourcePhrase='职责',sourceTextRange=[11,13],startFrame=60,endFrame=90,preparationSourceTextRange=[9,11])
        p['events'][2].update(startFrame=60,endFrame=73,semanticCueIds=['explain'])
        args[1]['protectedSourceRanges']=[dict(sourceTextRange=[11,13],text='职责')]
        with self.assertRaisesRegex(ValueError,'protected term/number/unit'):validate_teaching_plan(*args)
    def test_subject_must_finish_before_writing(self):
        args=fixture_v3();p=self.plan(args);p['events'][0]['endFrame']=31;p['teachingUnits'][0]['readyObjects'][0]['byFrame']=31
        p['teachingUnits'][0]['readyObjects'][0]['requiredSourceTextRange']=[7,8]
        p['teachingUnits'][0]['readyObjects'][0]['setupSourceTextRange']=[0,7];p['teachingUnits'][0]['setupCueIds']=['intro','name'];p['events'][0]['semanticCueIds']=['intro','name']
        p['events'].pop(1)
        with self.assertRaisesRegex(ValueError,'before complete subject'):validate_teaching_plan(*args)
    def test_silent_gap_and_unreliable_preparation_timing_rejected(self):
        args=fixture_v3();p=self.plan(args);p['events'][2]['semanticCueIds']=['intro','name'];args[1]['cues'][1]['startFrame']=31
        with self.assertRaisesRegex(ValueError,'silent gap'):validate_teaching_plan(*args)
        args=fixture_v3();args[3]['characters'][5]['score']=0
        with self.assertRaisesRegex(ValueError,'unreliable'):validate_teaching_plan(*args)
    def test_consecutive_guidance_has_separate_completion_targets(self):
        args=fixture_v3();p=self.plan(args);a=copy.deepcopy(p['annotations'][0]);a.update(id='label2',text='职责',textSourceRanges=[[11,13]])
        a['speechAnchor'].update(cueIds=['explain'],sourcePhrase='职责',sourceTextRange=[11,13],startFrame=60,endFrame=90,preparationSourceTextRange=[9,11])
        p['annotations'].append(a);p['teachingUnits'][0]['focusIds'].append('label2')
        p['events'][3].update(endFrame=60,semanticCueIds=['name'])
        p['events'].extend([dict(id='second',kind='annotate',targetIds=['label2'],semanticCueIds=['explain'],startFrame=60,endFrame=73,teachingUnitId='u',teachingIntent='准备下一项提示'),dict(id='read2',kind='hold',targetIds=['label2'],semanticCueIds=['explain','recall'],startFrame=73,endFrame=120,holdReason='查看职责',teachingUnitId='u',teachingIntent='听解释')])
        validate_teaching_plan(*args)
        from render_draw_on import validate_semantic_windows
        validate_semantic_windows(args[0],args[1],[])
        p['events'][4]['endFrame']=74
        with self.assertRaisesRegex(ValueError,'must complete'):validate_teaching_plan(*args)
    def test_legacy_story_source_adapter_keeps_its_six_argument_interface(self):
        import sys,types
        from unittest.mock import patch
        import render_draw_on as draw
        calls=[]
        def adapter(source,panel,masks,root,font,engine):
            calls.append(engine);yield 'unchanged pixels','unchanged tip'
        panel={'drawPlan':{'events':[{'revealMode':'source'}]}}
        with patch.dict(sys.modules,source_color_render=types.SimpleNamespace(render_source=adapter)):
            result=list(draw.render_cumulative(None,panel,None,None,None))
        self.assertEqual(result,[('unchanged pixels','unchanged tip')]);self.assertEqual(calls,[draw])
    def test_opening_with_no_lead_time_is_not_silently_moved(self):
        args=fixture_v3();a=self.plan(args)['annotations'][0]
        a['speechAnchor'].update(cueIds=['intro'],sourcePhrase='看',sourceTextRange=[0,1],startFrame=0,endFrame=30,preparationSourceTextRange=[0,1]);a.update(text='看',textSourceRanges=[[0,1]])
        with self.assertRaises(ValueError):validate_teaching_plan(*args)
    def test_leader_uses_same_preparation_and_precedes_text(self):
        args=fixture_v3();p=self.plan(args);a=p['annotations'][0]
        leader=dict(id='leader',kind='path',subjectIds=['head'],bindsTextId='label',speechAnchor=copy.deepcopy(a['speechAnchor']))
        p['annotations'].insert(0,leader);p['events'].insert(2,dict(id='line',kind='annotate',targetIds=['leader'],semanticCueIds=['name'],startFrame=30,endFrame=34,teachingUnitId='u',teachingIntent='局部引线'))
        p['events'][3]['startFrame']=34;validate_teaching_plan(*args)
        leader['speechAnchor']['sourcePhrase']='乙'
        with self.assertRaises(ValueError):validate_teaching_plan(*args)


class GuideActualCompletionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'captions').mkdir()
        self.args=fixture_v3();self.panel=self.args[0]['comicPanels'][0]
        (self.root/'captions/字词时间轴.json').write_text(json.dumps(self.args[3]))
    def tearDown(self):self.tmp.cleanup()
    def tips(self):
        tips=[dict(x=160,y=80,visible=False,penDown=False,eventId=None,phase='hold',newInkPixels=0) for _ in range(120)]
        for f in range(30,46):tips[f]=dict(x=160+f-30,y=80,visible=True,penDown=f>30,eventId='label',phase='annotate',newInkPixels=1 if f>30 else 0,pathProgress=(f-30)/15,annotationVisiblePixels=min(f-30,9) if f<45 else 10,annotationTotalPixels=10,annotationStrokeComplete=f==45)
        return tips
    def check(self,tips):validate_guide_completion(tips,self.panel,self.root,self.args[1])
    def test_real_completion_on_speech_target(self):self.check(self.tips())
    def test_event_end_alone_does_not_prove_complete_pixels(self):
        tips=self.tips();tips[45]['annotationVisiblePixels']=9
        with self.assertRaisesRegex(ValueError,'glyph/final stroke'):self.check(tips)
    def test_glyph_already_complete_but_final_pen_not_complete(self):
        tips=self.tips();tips[45]['annotationStrokeComplete']=False
        with self.assertRaisesRegex(ValueError,'glyph/final stroke'):self.check(tips)
    def test_early_full_word_late_stroke_and_missing_metrics_rejected(self):
        for mutation in ('early','stroke','metrics','backward'):
            tips=self.tips()
            if mutation=='early':
                for f in range(42,46):tips[f]['annotationVisiblePixels']=10
            elif mutation=='stroke':tips[45]['pathProgress']=.9
            elif mutation=='metrics':tips[40].pop('annotationTotalPixels')
            else:tips[41]['annotationVisiblePixels']=1
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):self.check(tips)
    def test_source_prediction_checks_pixels_not_only_end_frame(self):
        a=self.panel['drawPlan']['annotations'][0]
        layer=np.zeros((1,3,4),np.uint8);layer[:,:,3]=255
        samples=[(0,0,True),(1,0,True),(2,0,True)]
        coverage=np.array([(0,0,0),(1,1,0),(2,2,0)],dtype=float)
        prepared={'label':(layer,samples,1,coverage,dict(strokeCount=2))}
        validate_guide_prediction(self.panel,prepared,self.args[3])
        coverage[:,0]*=.5
        with self.assertRaisesRegex(ValueError,'actual glyph completion'):validate_guide_prediction(self.panel,prepared,self.args[3])
    def test_flash_word_cannot_replace_canonical_writing(self):
        layer=np.zeros((1,2,4),np.uint8);layer[:,:,3]=255
        prepared={'label':(layer,[(0,0,True),(1,0,True)],1,np.array([(0,0,0),(1,1,0)],float),dict(strokeCount=20))}
        with self.assertRaisesRegex(ValueError,'insufficient writing frames'):validate_guide_prediction(self.panel,prepared,self.args[3])


class GuideRenderIntegrationTests(unittest.TestCase):
    def setUp(self):
        # Use the existing real-RGB fixture; never copy a finished story.
        from test_source_color import SourceTests
        from PIL import Image,ImageDraw,ImageFont
        import render_draw_on as draw
        self.fixture=SourceTests();self.fixture.setUp();self.addCleanup(self.fixture.tearDown)
        self.root=self.fixture.root;self.panel=copy.deepcopy(self.fixture.panel);self.font=Path(os.environ.get('WAWATI_FONT', 'WawaSC-Regular.otf'))
        self.draw=draw;plan=self.panel['drawPlan'];plan['completeFrame']=151;self.panel['endFrame']=210
        font=ImageFont.truetype(str(self.font),32);image=Image.new('RGBA',(1080,160));painter=ImageDraw.Draw(image);bb=font.getbbox('十口');painter.text((140-bb[0],75-bb[1]),'十口',font=font,fill='#B34A42');layer=np.array(image)
        strokes=[];characters=[];data_root=Path(os.environ.get('HANZI_WRITER_DATA', 'hanzi-writer-data')) / 'data'
        for ci,char in enumerate('十口'):
            bound=round(140-bb[0]+font.getlength('十口'[:ci]));end=round(140-bb[0]+font.getlength('十口'[:ci+1]))
            ys,xs=np.where(layer[:,max(0,bound):end,3]>0);xs+=max(0,bound)
            cloud=np.stack([xs,ys],axis=1);left,right,top,bottom=int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max())
            if char=='十':
                cy=int(np.argmax((layer[:,bound:end,3]>0).sum(1)));cx=bound+int(np.argmax((layer[:,bound:end,3]>0).sum(0)))
                paths=[[[int(x),cy] for x in range(left,right+1)],[[cx,int(y)] for y in range(top,bottom+1)]]
            else:
                def near(x,y):return cloud[np.argmin(np.linalg.norm(cloud-[x,y],axis=1))].astype(int).tolist()
                tl,tr,br,bl=[near(x,y) for x,y in [(left,top),(right,top),(right,bottom),(left,bottom)]]
                # Three canonical strokes: vertical, continuous horizontal-turn, horizontal.
                paths=[[tl,bl],[tl,tr,br],[bl,br]]
            dense=[]
            for path in paths:
                points=[path[0]]
                for a,b in zip(path,path[1:]):
                    count=max(1,int(np.ceil(np.linalg.norm(np.array(b)-a))))
                    points.extend(np.linspace(a,b,count+1)[1:].tolist())
                dense.append(points)
            paths=dense
            distances=[np.linalg.norm(cloud[:,None,:]-np.array(path)[None,:,:],axis=2) for path in paths]
            owners=np.argmin(np.stack([z.min(1) for z in distances])[::-1],axis=0);owners=len(paths)-1-owners
            # The authored pen stops on the final bottom/right glyph pixel.
            characters.append(dict(characterIndex=ci,character=char,source=str(data_root/f'{char}.json'),strokeCount=len(paths)))
            for k,path in enumerate(paths):
                chosen=np.flatnonzero(owners==k);nearest=distances[k][chosen].argmin(1)
                strokes.append(dict(characterIndex=ci,character=char,strokeIndex=k,source=str(data_root/f'{char}.json'),points=path,lockedStart=path[0],lockedEnd=path[-1],coverage=[[int(xs[j]),int(ys[j]),int(q)] for j,q in zip(chosen,nearest)]))
        (self.root/'text.json').write_text(json.dumps(dict(kind='ordered-text',text='十口',fontIdentity='DFWaWaSC-W5',characters=characters,strokes=strokes),ensure_ascii=False))
        source='先看这个器物，再看十口。';i=source.index('十');doc=dict(characters=[],unresolvedIssues=[])
        for k,c in enumerate(source):
            start=k*5/i if k<i else 5+(k-i)*.2;end=(k+1)*5/i if k<i else start+.2
            doc['characters'].append(dict(sourceTextRange=[k,k+1],sourceText=c,startSec=start,endSec=end,score=1))
        (self.root/'captions').mkdir();(self.root/'captions/字词时间轴.json').write_text(json.dumps(doc))
        self.captions=dict(fps=30,cues=[dict(id='C1',startFrame=0,endFrame=210,text=source,sourceTextRange=[0,len(source)],x=540,y=1420,measuredWidthPx=100,measuredHeightPx=30)]);self.document=doc;self.source=source
        anchor=dict(cueIds=['C1'],sourcePhrase='十口',sourceTextRange=[i,i+2],startFrame=0,endFrame=210,preparationSourceTextRange=[0,i])
        plan['annotations']=[dict(id='name',kind='text',text='十口',rect=[140,75,100,48],fontSize=32,color='#B34A42',strokeColor='#B34A42',strokeWidth=0,subjectIds=['A'],anchorSubjectId='A',meaning='正常交叉笔画与连续折笔测试',orderedStrokeFile='text.json',textSourceRanges=[[i,i+2]],speechAnchor=anchor)]
        plan['events']=[plan['events'][0],dict(id='write',kind='annotate',targetIds=['name'],startFrame=90,endFrame=151,semanticCueIds=['C1']),dict(id='read',kind='hold',targetIds=['A','name'],startFrame=151,endFrame=210,semanticCueIds=['C1'],holdReason='保留图和词供同步解释')]
        for e in plan['events']:e.update(teachingUnitId='u',teachingIntent='提前正常书写，末笔与对应语音起点同步')
        plan['teachingUnits']=[dict(id='u',semanticCueIds=['C1'],setupCueIds=['C1'],focusIds=['A','name'],purpose='验证真实字形与讲画完成对齐',readyObjects=[dict(objectId='A',byFrame=90,forCueId='C1',setupSourceTextRange=[0,i],requiredSourceTextRange=[i,i+2])])]
        self.expected=np.array(Image.alpha_composite(Image.fromarray(self.fixture.expected).convert('RGBA'),image).convert('RGB'))
    def validate_plan(self):
        validate_teaching_plan(dict(teachingPlanVersion=3,comicPanels=[self.panel]),self.captions,self.source,self.document)
    def test_real_multichar_crossing_fold_strokes_and_short_lossless_encoding(self):
        self.validate_plan();tips=[];previous=None
        for frame,(image,tip) in enumerate(self.draw.render_frames(self.fixture.expected,self.panel,self.root,self.font,3)):
            tips.append(tip)
            if frame==0:self.assertTrue(np.all(image==[232,223,207]))
            if frame==149:self.assertTrue(np.any(image!=self.expected))
            if frame>=150:np.testing.assert_array_equal(image,self.expected)
            if frame==150:self.assertTrue(tip['annotationStrokeComplete']);self.assertEqual(tip['annotationVisiblePixels'],tip['annotationTotalPixels'])
            previous=image
        self.draw.validate_tip_track(tips,self.panel,1080,160,root=self.root,captions=self.captions,teaching_plan_version=3)
        self.draw.render_panel(self.fixture.expected,self.panel,self.root/'encoded.mp4',self.root/'track.json',self.root,self.font,captions=self.captions,teaching_plan_version=3)
        track=json.loads((self.root/'track.json').read_text());self.assertEqual(len(track['frames']),210);self.assertTrue(track['frames'][150]['annotationStrokeComplete'])
    def test_actual_leader_then_multichar_text_share_preparation_without_retiming(self):
        plan=self.panel['drawPlan'];text=plan['annotations'][0]
        plan['annotations'].insert(0,dict(id='leader',kind='path',role='leader',bindsTextId='name',subjectIds=['A'],meaning='测试局部文字引线',color='#B34A42',width=2,points=[[121,45],[126,45],[140,75]],speechAnchor=copy.deepcopy(text['speechAnchor'])))
        plan['events'].insert(1,dict(id='line',kind='annotate',targetIds=['leader'],startFrame=90,endFrame=100,semanticCueIds=['C1'],teachingUnitId='u',teachingIntent='对象完成后先引线再连续书写'))
        plan['events'][2]['startFrame']=100;self.validate_plan()
        tips=[]
        for frame,(image,tip) in enumerate(self.draw.render_frames(self.fixture.expected,self.panel,self.root,self.font,3)):tips.append(tip)
        self.draw.validate_tip_track(tips,self.panel,1080,160,root=self.root,captions=self.captions,teaching_plan_version=3)
        self.assertEqual(tips[99]['regionId'],'leader');self.assertEqual(tips[100]['regionId'],'name');self.assertEqual(tips[150]['pathProgress'],1)


if __name__=='__main__':unittest.main()
