"""Source-profile original-RGB strokes, mechanical geometry and legacy compatibility."""
import os
import copy,json,tempfile,unittest,subprocess
from pathlib import Path
from unittest import mock
import numpy as np
from PIL import Image
import render_draw_on as d
from ordered_source import compile_source
from prepare_source_layers import prepare_layers


class SourceTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.w=1080;self.h=160
  a=np.zeros((self.h,self.w,4),np.uint8);a[40:58,100:122]=[142,157,166,255]
  a[44:48,104:109]=[229,201,175,255];a[49:55,114:120]=[117,96,78,255]
  a[52:56,106:110]=[105,121,133,255];a[40,100]=[48,43,39,128]
  ink=np.zeros((self.h,self.w),bool);ink[40:58,100]=True;ink[40:58,121]=True;ink[40,100:122]=True;ink[57,100:122]=True
  a[ink,:3]=[48,43,39];tone=(a[:,:,3]>0)&~ink
  Image.fromarray(a).save(self.root/'rgba.png')
  for name,m in [('ink',ink),('tone',tone)]:Image.fromarray(m.astype(np.uint8)*255).save(self.root/f'{name}.png')
  strokes=[]
  def stroke(role,points):
   strokes.append(dict(strokeIndex=len(strokes),part='完整测试器物',paintRole=role,points=points,lockedStart=points[0],lockedEnd=points[-1],directionRule='按已编排局部方向连续行笔',coverageRadiusPx=1,coverage=[[x,y,i] for i,(x,y) in enumerate(points)]))
  stroke('ink',[[x,40] for x in range(100,122)])
  stroke('ink',[[121,y] for y in range(41,58)])
  stroke('ink',[[x,57] for x in range(120,99,-1)])
  stroke('ink',[[100,y] for y in range(56,40,-1)])
  for x in range(101,121):stroke('tone',[[x,y] for y in range(41,57)])
  self.data=dict(schemaVersion=1,kind='ordered-source',objectId='A',structureOrder=['完整测试器物'],strokes=strokes)
  self.save()
  self.region=dict(id='A',semanticObjectId='A',shape=dict(rect=[100,40,22,18]),sourceFile='rgba.png',inkMaskFile='ink.png',sourceToneMaskFile='tone.png',orderedSourceFile='strokes.json',plannedVisibleSize=[22,18])
  self.panel=dict(id='board',file='rgba.png',startFrame=0,endFrame=120,presentation='draw-on',semanticCueIds=['C1'],drawOutputs=dict(video='draw.mp4',tipTrack='tip.json'),drawPlan=dict(baseColor='#E8DFCF',inkMaskFile='ink.png',sourceToneMaskFile='tone.png',completeFrame=90,textClearancePx=16,regions=[self.region],annotations=[],events=[dict(id='paint',kind='reveal',revealMode='source',targetIds=['A'],startFrame=0,endFrame=90,semanticCueIds=['C1']),dict(id='read',kind='hold',targetIds=['A'],startFrame=90,endFrame=120,semanticCueIds=['C1'],holdReason='观察已完成器物')]))
  paper=Image.new('RGBA',(self.w,self.h),(232,223,207,255));self.expected=np.array(Image.alpha_composite(paper,Image.fromarray(a)).convert('RGB'))
  self.ink=ink;self.tone=tone
 def tearDown(self):self.temp.cleanup()
 def save(self):(self.root/'strokes.json').write_text(json.dumps(self.data,ensure_ascii=False))
 def compiled(self):return compile_source(self.root/'strokes.json',self.region,self.ink,self.tone,np.ones_like(self.ink))
 def geometry(self,prepared=None):
  masks=d.owned_masks(self.panel['drawPlan']['regions'],self.w,self.h);sources=d.region_sources(self.expected,self.panel['drawPlan'],self.root,self.w,self.h)
  d.validate_v3_geometry(self.panel,sources,masks,prepared or {},self.root,self.w,self.h)
 def test_rgb_shading_alpha_background_and_progress(self):
  final=None;partial=None;tips=[]
  for i,(pixels,tip) in enumerate(d.render_frames(self.expected,self.panel,self.root)):
   tips.append(tip)
   if i==0:self.assertTrue(np.all(pixels==[232,223,207]))
   if i==45:partial=pixels.copy()
   if i==89:final=pixels.copy()
   if i>=90:np.testing.assert_array_equal(pixels,final)
  np.testing.assert_array_equal(final,self.expected)
  self.assertTrue(np.any(partial!=final));self.assertTrue(np.any(partial[self.tone]!=[232,223,207]))
  self.assertTrue(all(t['visible'] for t in tips[:90]));d.validate_tip_track(tips,self.panel,self.w,self.h)
 def test_overlapping_rgba_layers_use_standard_alpha_composition(self):
  second=np.array(Image.open(self.root/'rgba.png'));second[second[:,:,3]>0,3]=128;Image.fromarray(second).save(self.root/'b.png')
  b=copy.deepcopy(self.region);b.update(id='B',semanticObjectId='B',sourceFile='b.png',orderedSourceFile='b-strokes.json')
  data=copy.deepcopy(self.data);data['objectId']='B';(self.root/'b-strokes.json').write_text(json.dumps(data,ensure_ascii=False))
  p=copy.deepcopy(self.panel);p['endFrame']=240;p['drawPlan']['completeFrame']=180;p['drawPlan']['regions'].append(b)
  p['drawPlan']['layoutPolicy']=dict(objectClearancePx=16,complexOutlineTargetPx=24,objectOrder=['A','B'],overlapExceptions=[dict(objectIds=['A','B'],type='occlusion',reason='合成夹具的透明叠层')])
  p['drawPlan']['events']=[p['drawPlan']['events'][0],dict(id='b',kind='reveal',revealMode='source',targetIds=['B'],startFrame=90,endFrame=180,semanticCueIds=['C1']),dict(id='read',kind='hold',targetIds=['A','B'],startFrame=180,endFrame=240,semanticCueIds=['C1'],holdReason='观察两层')]
  final=None
  for i,(image,_) in enumerate(d.render_frames(self.expected,p,self.root)):
   if i==179:final=image.copy()
  target=np.array(Image.alpha_composite(Image.fromarray(self.expected).convert('RGBA'),Image.fromarray(second)).convert('RGB'))
  np.testing.assert_array_equal(final,target)
 def test_missing_duplicate_and_far_finish_coverage_rejected(self):
  for mutation,pattern in [('missing','incomplete'),('duplicate','duplicate'),('far','too far')]:
   with self.subTest(mutation=mutation):
    old=copy.deepcopy(self.data)
    if mutation=='missing':self.data['strokes'][-1]['coverage'].pop()
    if mutation=='duplicate':self.data['strokes'][0]['coverage'].append(self.data['strokes'][0]['coverage'][0])
    if mutation=='far':self.data['strokes'][0]['coverage'][0][2]=20
    self.save()
    with self.assertRaisesRegex(ValueError,pattern):self.compiled()
    self.data=old;self.save()
 def test_structure_direction_and_tone_before_ink_rejected(self):
  for key,value in [('lockedEnd',[1,1]),('paintRole','tone')]:
   old=copy.deepcopy(self.data);self.data['strokes'][0][key]=value;self.save()
   with self.assertRaises(ValueError):self.compiled()
   self.data=old;self.save()
 def test_color_alpha_loss_rejected(self):
  a=np.array(Image.open(self.root/'tone.png'));a[44,104]=0;Image.fromarray(a).save(self.root/'tone.png')
  with self.assertRaisesRegex(ValueError,'full original alpha'):self.geometry()
 def test_planned_size_exact_10_percent_boundary(self):
  self.region['plannedVisibleSize']=[20,20];self.geometry() # actual22x18, exactly10%
  self.region['plannedVisibleSize']=[19.99,20]
  with self.assertRaisesRegex(ValueError,'10%'):self.geometry()
 def test_guide_distance_and_anchor_binding(self):
  annotation=dict(id='label',kind='text',subjectIds=['A'],anchorSubjectId='A')
  self.panel['drawPlan']['annotations']=[annotation]
  for x,allowed in [(221,True),(222,False)]:
   layer=np.zeros((self.h,self.w,4),np.uint8);layer[47,x]=[180,74,66,255]
   if allowed:self.geometry({'label':(layer,[],1)})
   else:
    with self.assertRaisesRegex(ValueError,'farther than 100px'):self.geometry({'label':(layer,[],1)})
  annotation['anchorSubjectId']='unknown'
  with self.assertRaisesRegex(ValueError,'anchorSubjectId'):self.geometry({'label':(layer,[],1)})
 def test_opening_states_voice_offset_and_actual_completion(self):
  p=self.panel;p['endFrame']=500;p['startFrame']=20
  p['compositionPlan']={'openingStates':[dict(globalFrame=f,requiredReadyIds=['A'],purpose='观察已形成主体') for f in [110,170,320]]}
  m={'comicPanels':[p]};c={'cues':[dict(startFrame=20,endFrame=490)]}
  d.validate_opening_states(m,c)
  p['compositionPlan']['openingStates'][0]['globalFrame']=80
  with self.assertRaisesRegex(ValueError,'not complete'):d.validate_opening_states(m,c)
  p['compositionPlan']['openingStates'][0]['globalFrame']=110;p['compositionPlan']['openingStates'][-1]['globalFrame']=330
  with self.assertRaisesRegex(ValueError,'voice'):d.validate_opening_states(m,c)
 def test_prepare_layers_preserves_all_rgb_and_requires_opaque_mask(self):
  result=prepare_layers(self.root/'rgba.png',self.root/'ink.png',self.root/'prepared',(self.w,self.h),[100,40,22,18])
  np.testing.assert_array_equal(np.array(Image.open(result['sourceFile']))[40:58,100:122],np.array(Image.open(self.root/'rgba.png'))[40:58,100:122])
  image=Image.open(self.root/'rgba.png').convert('RGB');image.save(self.root/'opaque.png')
  with self.assertRaisesRegex(ValueError,'explicit'):prepare_layers(self.root/'opaque.png',self.root/'ink.png',self.root/'bad',(self.w,self.h),[100,40,22,18])
  content=(self.ink|self.tone).astype(np.uint8)*255;Image.fromarray(content).save(self.root/'content.png')
  r=prepare_layers(self.root/'opaque.png',self.root/'ink.png',self.root/'opaque-ready',(self.w,self.h),[100,40,22,18],self.root/'content.png')
  self.assertTrue((np.array(Image.open(r['sourceFile']))[:,:,3]==0).any())
 def test_v2_through_v5_profile_pairs_and_no_implicit_upgrade(self):
  m=dict(visualMedium=d.VISUAL_MEDIUM,referenceGrammar=dict(mode=d.REFERENCE_GRAMMAR_MODE))
  self.assertEqual((d.CHANNEL_VISUAL_PROFILE_ID,d.CHANNEL_VISUAL_PROFILE_VERSION),('zh-ink-explainer-v5',5))
  for named_version in [2,3,4,5]:
   for version in [2,3,4,5]:
    with self.subTest(named_version=named_version,version=version):
     candidate={**m,'channelVisualProfile':{'id':f'zh-ink-explainer-v{named_version}','version':version}}
     if named_version==version:
      original=copy.deepcopy(candidate);d.validate_channel_visual_profile(candidate);self.assertEqual(candidate,original)
     else:
      with self.assertRaisesRegex(ValueError,'channelVisualProfile'):d.validate_channel_visual_profile(candidate)
 def source_manifest(self,version):
  p=copy.deepcopy(self.panel)
  p['compositionPlan']={'openingStates':[dict(globalFrame=89,requiredReadyIds=['A'],purpose='观察已形成器物')]}
  return dict(schemaVersion=7,canvas=dict(width=self.w,height=self.h,fps=30),visualMedium=d.VISUAL_MEDIUM,referenceGrammar=dict(mode=d.REFERENCE_GRAMMAR_MODE),channelVisualProfile=dict(id=f'zh-ink-explainer-v{version}',version=version),comicPanels=[p],drawingTool=dict(file='rgba.png',sourceSize=[self.w,self.h],tipAnchor=[100,40],displayWidth=80,rotationDeg=0))
 def test_source_profiles_use_ordered_annotations_geometry_and_opening(self):
  import ordered_text
  opening=d.validate_opening_states
  # This fixture has no speech artifact: inject only its caption interval, keeping
  # actual opening, geometry and ordered-annotation validators in the call path.
  for version in [3,4,5]:
   with self.subTest(version=version):
    m=self.source_manifest(version)
    def check_opening(manifest,captions):return opening(manifest,{'cues':[dict(startFrame=0,endFrame=120)]})
    with mock.patch.object(ordered_text,'prepare_v3_annotations',wraps=ordered_text.prepare_v3_annotations) as annotations, mock.patch.object(d,'validate_v3_geometry',wraps=d.validate_v3_geometry) as geometry, mock.patch.object(d,'validate_opening_states',side_effect=check_opening) as checkpoints:
     self.assertEqual(d.validate_manifest(m,self.root,production=False),(self.w,self.h))
     annotations.assert_called_once();geometry.assert_called_once();checkpoints.assert_called_once()
 def test_source_profiles_reject_lost_color_in_manifest(self):
  a=np.array(Image.open(self.root/'tone.png'));a[44,104]=0;Image.fromarray(a).save(self.root/'tone.png')
  for version in [3,4,5]:
   with self.subTest(version=version):
    with self.assertRaisesRegex(ValueError,'full original alpha'):d.validate_manifest(self.source_manifest(version),self.root,production=False)
 def test_source_profiles_require_actual_voice_opening(self):
  for version in [3,4,5]:
   with self.subTest(version=version):
    with self.assertRaisesRegex(ValueError,'actual voice captions'):d.validate_manifest(self.source_manifest(version),self.root,production=False)
 def test_v2_manifest_rejects_source_mode_without_migration(self):
  m=dict(schemaVersion=7,canvas=dict(width=self.w,height=self.h,fps=30),channelVisualProfile=dict(id='zh-ink-explainer-v2',version=2),comicPanels=[self.panel])
  with self.assertRaisesRegex(ValueError,'v3'):d.validate_manifest(m,self.root,production=False)
 def test_text_consumes_documented_strokes_and_rejects_reverse_order(self):
  from ordered_text import compile_text
  from PIL import ImageDraw,ImageFont
  font_path=os.environ.get('WAWATI_FONT', 'WawaSC-Regular.otf')
  canonical=str(Path(os.environ.get('HANZI_WRITER_DATA', 'hanzi-writer-data')) / 'data/十.json')
  font=ImageFont.truetype(font_path,32);layer=Image.new('RGBA',(self.w,self.h));dr=ImageDraw.Draw(layer);bb=font.getbbox('十');dr.text((300-bb[0],70-bb[1]),'十',font=font,fill='#B34A42')
  a=np.array(layer);ys,xs=np.where(a[:,:,3]>0);cy=int(np.argmax((a[:,:,3]>0).sum(1)));cx=int(np.argmax((a[:,:,3]>0).sum(0)))
  horizontal=[[int(x),cy] for x in np.where(a[cy,:,3]>0)[0]];vertical=[[cx,int(y)] for y in np.where(a[:,cx,3]>0)[0]]
  paths=[horizontal,vertical];cloud=np.stack([xs,ys],1);distances=[np.linalg.norm(cloud[:,None,:]-np.array(path)[None,:,:],axis=2) for path in paths];owners=np.where(distances[0].min(1)<distances[1].min(1),0,1)
  strokes=[]
  for k,path in enumerate(paths):
   sel=np.flatnonzero(owners==k);nearest=distances[k][sel].argmin(1)
   strokes.append(dict(characterIndex=0,character='十',strokeIndex=k,source=canonical,points=path,lockedStart=path[0],lockedEnd=path[-1],coverage=[[int(xs[i]),int(ys[i]),int(j)] for i,j in zip(sel,nearest)]))
  data=dict(kind='ordered-text',text='十',fontIdentity='DFWaWaSC-W5',characters=[dict(characterIndex=0,character='十',source=canonical,strokeCount=2)],strokes=strokes)
  file=self.root/'text.json';file.write_text(json.dumps(data,ensure_ascii=False));annotation=dict(text='十',fontSize=32)
  samples,pixels=compile_text(file,annotation,a,self.root,d);self.assertEqual(len(pixels),len(xs));self.assertTrue(any(not q[2] for q in samples))
  # Consume the same documented glyph through the real v3 renderer, not only the compiler.
  rendered_data=copy.deepcopy(data)
  for stroke in rendered_data['strokes']:
   stroke['points']=[[x-160,y+5] for x,y in stroke['points']]
   stroke['lockedStart']=stroke['points'][0];stroke['lockedEnd']=stroke['points'][-1]
   stroke['coverage']=[[x-160,y+5,k] for x,y,k in stroke['coverage']]
  file.write_text(json.dumps(rendered_data,ensure_ascii=False))
  p=copy.deepcopy(self.panel);p['endFrame']=210;p['drawPlan']['completeFrame']=150
  p['drawPlan']['annotations']=[dict(id='name',kind='text',text='十',rect=[140,75,64,48],fontSize=32,color='#B34A42',strokeColor='#B34A42',strokeWidth=0,subjectIds=['A'],anchorSubjectId='A',meaning='规范字形测试',orderedStrokeFile='text.json')]
  p['drawPlan']['events']=[p['drawPlan']['events'][0],dict(id='write',kind='annotate',targetIds=['name'],startFrame=90,endFrame=150,semanticCueIds=['C1']),dict(id='read',kind='hold',targetIds=['A','name'],startFrame=150,endFrame=210,semanticCueIds=['C1'],holdReason='阅读完成字形')]
  frames=d.render_frames(self.expected,p,self.root,Path(font_path));final=None
  for i,(image,tip) in enumerate(frames):
   if i==149:final=image.copy()
  shifted=np.zeros_like(a);shifted[75:120,140:220]=a[70:115,300:380]
  expected_image=np.array(Image.alpha_composite(Image.fromarray(self.expected).convert('RGBA'),Image.fromarray(shifted)).convert('RGB'))
  np.testing.assert_array_equal(final,expected_image)
  file.write_text(json.dumps(data,ensure_ascii=False))
  data['strokes']=data['strokes'][::-1];file.write_text(json.dumps(data,ensure_ascii=False))
  with self.assertRaisesRegex(ValueError,'in order'):compile_text(file,annotation,a,self.root,d)
  data['strokes']=strokes;data['strokes'][0]['points']=horizontal[::-1];data['strokes'][0]['lockedStart']=horizontal[-1];data['strokes'][0]['lockedEnd']=horizontal[0];file.write_text(json.dumps(data,ensure_ascii=False))
  with self.assertRaisesRegex(ValueError,'direction'):compile_text(file,annotation,a,self.root,d)
 def test_actual_local_encoding_keeps_source_colors(self):
  d.render_panel(self.expected,self.panel,self.root/'encoded.mp4',self.root/'track.json',self.root)
  raw=subprocess.check_output([d.FFMPEG,'-v','error','-i',str(self.root/'encoded.mp4'),'-vf','select=eq(n\\,89),crop=4:4:104:44','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
  pixel=np.frombuffer(raw,np.uint8).reshape(4,4,3).mean((0,1))
  np.testing.assert_allclose(pixel,self.expected[44:48,104:108].mean((0,1)),atol=12)

if __name__=='__main__':unittest.main()
