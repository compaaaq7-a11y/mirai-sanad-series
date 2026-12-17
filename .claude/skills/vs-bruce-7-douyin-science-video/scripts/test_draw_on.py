"""Ink-first source masks, continuous strokes, accents and narration-state regressions."""
import os
import copy
import json
import shutil
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
import render_draw_on as draw
FONT=Path(os.environ.get('WAWATI_FONT', 'WawaSC-Regular.otf'))
BASE=[247,242,232]
def event(id,kind,target,a,b,**extra):
 if kind=='hold' and 'holdReason' not in extra:extra['holdReason']='brief narrated observation'
 if kind=='point' and 'pointReason' not in extra:extra['pointReason']='explicitly compare the declared targets'
 return dict(id=id,kind=kind,targetIds=target,startFrame=a,endFrame=b,semanticCueIds=['C1'],**extra)
def fixture(root):
 ink=np.zeros((160,96),np.uint8);accent=ink.copy()
 cv2.rectangle(ink,(20,30),(44,64),255,2);cv2.rectangle(ink,(55,45),(79,74),255,2)
 accent[40:49,29:35]=255;accent[55:64,65:71]=255
 image=np.full((160,96,3),BASE,np.uint8);image[ink>0]=[48,43,39];image[accent>0]=[185,76,60]
 Image.fromarray(image).save(root/'source.png');Image.fromarray(ink).save(root/'ink.png');Image.fromarray(accent).save(root/'accent.png')
 panel={'id':'chapter','file':'source.png','startFrame':0,'endFrame':90,'presentation':'draw-on','semanticCueIds':['C1'],
 'drawOutputs':{'video':'clip.mp4','tipTrack':'tip.json'},'drawPlan':{'baseColor':'#F7F2E8','inkMaskFile':'ink.png','accentMaskFile':'accent.png','completeFrame':55,'inkRadius':2,'brushRadius':6,
 'textClearancePx':2,
 'regions':[{'id':'A','shape':{'rect':[18,28,29,39]}},{'id':'B','shape':{'rect':[53,43,29,34]}}],
 'annotations':[{'id':'line','kind':'path','points':[[20,60],[70,60]],'width':3,'color':'#B94C3C','subjectIds':['A'],'meaning':'relation'},
 {'id':'name','kind':'text','text':'房屋','rect':[5,95,85,30],'fontSize':18,'color':'#302B27','strokeWidth':0,'strokeColor':'#302B27','subjectIds':['A'],'meaning':'name'}],
 'events':[event('a-ink','reveal',['A'],0,8,revealMode='ink'),event('a-color','reveal',['A'],8,15,revealMode='fill'),
 event('line','annotate',['line'],15,25),event('b-ink','reveal',['B'],25,32,revealMode='ink'),event('b-color','reveal',['B'],32,40,revealMode='fill'),
 event('name','annotate',['name'],40,55),event('point','point',['A','name'],55,65,points=[[30,40],[30,100]]),event('hold','hold',['A','B'],65,90)]}}
 return image,panel,ink>0,accent>0
class DrawTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
  self.image,self.panel,self.ink,self.accent=fixture(self.root)
 def tearDown(self):self.temp.cleanup()
 def frames(self,panel=None):
  return [(pixels.copy(),dict(tip)) for pixels,tip in draw.render_frames(self.image,panel or self.panel,self.root,FONT)]
 def test_explicit_standalone_text_retains_strict_subject_rules(self):
  p=copy.deepcopy(self.panel);a=p['drawPlan']['annotations'][1]
  a.update(standalone=True,subjectIds=[])
  draw.validate_panel(p,96,160)
  for key,value in [('subjectIds',['A']),('anchorSubjectId','A'),('bindsTextId','line')]:
   bad=copy.deepcopy(p);bad['drawPlan']['annotations'][1][key]=value
   with self.assertRaises(ValueError):draw.validate_panel(bad,96,160)
  bad=copy.deepcopy(p);bad['drawPlan']['annotations'][1].pop('standalone')
  with self.assertRaisesRegex(ValueError,'known subjectIds'):draw.validate_panel(bad,96,160)
  bad=copy.deepcopy(p);bad['drawPlan']['annotations'][0].update(standalone=True,subjectIds=[])
  with self.assertRaises(ValueError):draw.validate_panel(bad,96,160)
 def test_arc_clock_is_independent_of_density_and_keeps_lifts(self):
  samples=[(0,0,True),(1,0,True),(2,0,True),(100,0,True),(150,0,False)]
  arc=draw.path_arc_lengths(samples)
  positions=[draw.sample_path_at_distance(samples,arc,x) for x in range(0,151,10)]
  np.testing.assert_allclose([p[0] for p in positions],range(0,151,10),atol=1e-10)
  self.assertTrue(all(p[2] for p in positions[1:10]))
  self.assertTrue(all(not p[2] for p in positions[11:]))
 def test_short_hold_moves_lifted_hand_without_changing_the_canvas(self):
  p=copy.deepcopy(self.panel);plan=p['drawPlan'];plan['regions']=plan['regions'][:1];plan['annotations']=[];plan['completeFrame']=20
  plan['events']=[event('ink','reveal',['A'],0,8,revealMode='ink'),event('transition','hold',['A'],8,13),event('accent','reveal',['A'],13,20,revealMode='fill'),event('read','hold',['A'],20,90)]
  f=self.frames(p)
  for pixels,t in f[8:13]:
   np.testing.assert_array_equal(pixels,f[7][0]);self.assertTrue(t['visible']);self.assertFalse(t['penDown']);self.assertEqual(t['phase'],'pen-up-transition')
  self.assertTrue(all(not t['visible'] for _,t in f[20:]))
  tips=[t for _,t in f];draw.validate_tip_track(tips,p,96,160)
  bad=copy.deepcopy(tips);bad[40].update(visible=True,penDown=False,phase='pen-up-transition')
  with self.assertRaisesRegex(ValueError,'outside a planned short'):draw.validate_tip_track(bad,p,96,160)
  plan['handContinuityPolicy']={'shortTransitionMaxFrames':2}
  f=self.frames(p);self.assertTrue(all(not t['visible'] for _,t in f[8:13]))
 def test_drawing_progress_cannot_freeze_on_breath_or_caption_boundaries(self):
  p=copy.deepcopy(self.panel);plan=p['drawPlan'];plan['annotations']=[];plan['completeFrame']=50
  plan['events']=[event('ink','reveal',['A'],0,20,revealMode='ink'),event('fill','reveal',['A'],20,25,revealMode='fill'),event('b','reveal',['B'],25,40,revealMode='ink'),event('bf','reveal',['B'],40,50,revealMode='fill'),event('read','hold',['A','B'],50,90)]
  f=self.frames(p);tips=[t for _,t in f]
  self.assertTrue(all(b['pathProgress']>a['pathProgress'] for a,b in zip(tips[:19],tips[1:20])))
  paused=copy.deepcopy(tips);paused[8]['pathProgress']=paused[7]['pathProgress']
  with self.assertRaisesRegex(ValueError,'progress must advance continuously'):draw.validate_tip_track(paused,p,96,160)
 def test_canvas_transform_fields_are_rejected(self):
  for field,value in [
   ('openingCamera',dict(scale=1.4,translate=[12,-20],holdUntilFrame=6,endFrame=24)),
   ('cameraMoves',[dict(startFrame=10,endFrame=50,easeInFrames=5,
                        easeOutFrames=5,translate=[0,-20])]),
  ]:
   with self.subTest(field=field):
    p=copy.deepcopy(self.panel);p[field]=value
    with self.assertRaisesRegex(ValueError,'canvas must remain fixed'):
     draw.validate_panel(p,96,160)
 def test_same_source_disjoint_masks_with_overlapping_bounds_keep_all_ink(self):
  first=np.zeros((160,96),np.uint8);first[40:71,30:33]=255
  second=np.zeros_like(first);second[40:71,50:53]=255
  source=np.full((160,96,3),255,np.uint8)
  source[first>0]=[25,30,35];source[second>0]=[55,60,65]
  for name,data in [('shared.png',source),('first.png',first),('second.png',second)]:
   Image.fromarray(data).save(self.root/name)
  p=copy.deepcopy(self.panel);plan=p['drawPlan'];plan['annotations']=[];plan['completeFrame']=20
  plan['regions']=[{'id':name,'shape':{'rect':[25,35,35,40]},'sourceFile':'shared.png','inkMaskFile':name+'.png'} for name in ['first','second']]
  plan['events']=[event('first-ink','reveal',['first'],0,10,revealMode='ink'),event('second-ink','reveal',['second'],10,20,revealMode='ink'),event('hold','hold',['first','second'],20,90)]
  frames=self.frames(p)
  np.testing.assert_array_equal(frames[9][0][first>0],source[first>0])
  self.assertTrue(np.all(frames[9][0][second>0]==BASE))
  union=(first|second)>0
  np.testing.assert_array_equal(frames[19][0][union],source[union])
  self.assertTrue(np.all(frames[19][0][~union]==BASE))
  # Omitted overrides still share ordinary panel rectangular ownership.
  plain=[{'id':'a','shape':{'rect':[10,10,20,20]}},{'id':'b','shape':{'rect':[20,20,20,20]}}]
  owned=draw.owned_masks(plain,96,160)
  self.assertFalse(owned[0][25,25]);self.assertTrue(owned[1][25,25])
 def test_rgba_region_source_composites_antialiased_edges_over_paper(self):
  rgba=np.zeros((160,96,4),np.uint8);rgba[40,30]=[20,20,20,128]
  Image.fromarray(rgba,'RGBA').save(self.root/'rgba-source.png')
  mask=np.zeros((160,96),np.uint8);mask[40,30]=255
  Image.fromarray(mask).save(self.root/'rgba-ink.png')
  p=copy.deepcopy(self.panel);plan=p['drawPlan']
  plan['regions']=[{'id':'edge','shape':{'rect':[25,35,15,15]},
   'sourceFile':'rgba-source.png','inkMaskFile':'rgba-ink.png'}]
  sources=draw.region_sources(self.image,plan,self.root,96,160)
  expected=np.rint((np.array(BASE)*127+np.array([20,20,20])*128)/255).astype(np.uint8)
  np.testing.assert_allclose(sources['edge'][0][40,30],expected,atol=1)
 def test_ink_precedes_accents_and_never_reveals_paper_rectangles(self):
  f=self.frames();m=self.ink.copy();m[:,48:]=False
  self.assertTrue(np.all(f[0][0]==BASE));self.assertTrue(f[0][1]['visible']);self.assertFalse(f[0][1]['penDown'])
  np.testing.assert_array_equal(f[7][0][m],self.image[m])
  self.assertTrue(np.all(f[7][0][self.accent]==BASE))
  np.testing.assert_array_equal(f[14][0][42,32],self.image[42,32])
  np.testing.assert_array_equal(f[14][0][50,40],BASE)
  self.assertTrue(np.all(f[24][0][45:50,55:80]==BASE))
  np.testing.assert_array_equal(f[39][0][56,68],self.image[56,68])
 def test_prior_relation_survives_future_object_and_holds(self):
  f=self.frames()
  np.testing.assert_array_equal(f[24][0][60,60],[185,76,60]);np.testing.assert_array_equal(f[39][0][60,60],[185,76,60])
  for i in range(55,90):np.testing.assert_array_equal(f[i][0],f[54][0])
  self.assertTrue(all(t['visible'] and not t['penDown'] for _,t in f[55:65]))
  self.assertTrue(all(not t['visible'] for _,t in f[65:]))
 def test_adjacent_events_keep_a_continuous_lift_without_ink(self):
  p=copy.deepcopy(self.panel);plan=p['drawPlan'];plan['annotations']=[];plan['completeFrame']=50
  plan['events']=[event('a-ink','reveal',['A'],0,8,revealMode='ink'),
   event('a-fill','reveal',['A'],8,15,revealMode='fill'),
   event('first','point',['A'],15,25,points=[[25,40],[20,30]]),
   event('second','point',['A'],25,35,points=[[40,50],[44,60]]),
   event('b-ink','reveal',['B'],35,43,revealMode='ink'),
   event('b-fill','reveal',['B'],43,50,revealMode='fill'),
   event('hold','hold',['A','B'],50,90)]
  tips=[tip for _,tip in self.frames(p)]
  self.assertLessEqual(tips[24]['x'],20)
  self.assertTrue(all(t['visible'] and not t['penDown'] for t in tips[15:35]))
  self.assertAlmostEqual(tips[25]['x'],tips[24]['x'])
  self.assertAlmostEqual(tips[25]['y'],tips[24]['y'])
  self.assertAlmostEqual(tips[34]['x'],44)
  self.assertFalse(tips[50]['visible'])
 def test_knowledge_text_must_bind_one_cue(self):
  p=copy.deepcopy(self.panel);p['semanticCueIds'].append('C2')
  name=next(e for e in p['drawPlan']['events'] if e['id']=='name')
  name['semanticCueIds']=['C1','C2']
  with self.assertRaisesRegex(ValueError,'exactly one semantic cue'):
   draw.validate_panel(p,96,160)
 def test_v2_cross_cue_text_runs_through_real_panel_and_frame_renderer(self):
  p=copy.deepcopy(self.panel);p['semanticCueIds'].append('C2')
  name=next(e for e in p['drawPlan']['events'] if e['id']=='name')
  name['semanticCueIds']=['C1','C2']
  annotation=next(a for a in p['drawPlan']['annotations'] if a['id']=='name')
  annotation['speechAnchor']={'cueIds':['C1','C2']}
  draw.validate_panel(p,96,160,teaching_plan_version=2)
  frames=list(draw.render_frames(self.image,p,self.root,FONT,teaching_plan_version=2))
  self.assertEqual(len(frames),90)
  self.assertTrue(any(t['penDown'] and t.get('eventId')=='name' for _,t in frames))
  annotation['speechAnchor']['cueIds']=['C1']
  with self.assertRaisesRegex(ValueError,'matching speechAnchor'):
   draw.validate_panel(p,96,160,teaching_plan_version=2)
 def test_uniform_background_survives_outside_ink_and_accent(self):
  background=np.full((160,96,3),BASE,np.uint8)
  Image.fromarray(background).save(self.root/'base.png')
  self.panel['drawPlan']['baseFile']='base.png'
  frames=self.frames()
  np.testing.assert_array_equal(frames[0][0],background)
  untouched=~(self.ink|self.accent)
  untouched[55:66,:]=False;untouched[95:126,:]=False
  for pixels,_ in frames:
   np.testing.assert_array_equal(pixels[untouched],background[untouched])
  np.testing.assert_array_equal(frames[14][0][self.ink & (np.indices(self.ink.shape)[1]>48)],background[self.ink & (np.indices(self.ink.shape)[1]>48)])
 def test_paper_default_and_explicit_colors_preserve_ink_accents_and_annotations(self):
  # Source paper deliberately differs from every output paper: masks must exclude it.
  self.image[~(self.ink|self.accent)]=255
  plan=self.panel['drawPlan']
  plan['annotations'][1]['color']='#A34225'
  plan['annotations'][0]['color']='#375866'
  ink_support=self.ink|self.accent
  layers=draw.prepare_annotations(plan,96,160,FONT)
  support=ink_support.copy()
  for pixels,_,_ in layers.values():support |= pixels[:,:,3]>0
  for color in ['#E8DFCF','#FFFFFF','#B7AA92']:
   with self.subTest(color=color):
    plan['baseColor']=color
    frames=self.frames()
    background=np.full((160,96,3),draw.rgb(color),np.uint8)
    np.testing.assert_array_equal(frames[0][0],background)
    for pixels,_ in frames:
     np.testing.assert_array_equal(pixels[~support],background[~support])
    expected=background.copy();expected[ink_support]=self.image[ink_support]
    expected=Image.fromarray(expected).convert('RGBA')
    for pixels,_,_ in layers.values():expected=Image.alpha_composite(expected,Image.fromarray(pixels))
    np.testing.assert_array_equal(frames[-1][0],np.array(expected.convert('RGB')))
 def test_prepainted_or_different_background_is_rejected(self):
  self.panel['drawPlan']['baseFile']='base.png'
  for patterned in (False,True):
   background=np.full((160,96,3),BASE if patterned else [230,230,230],np.uint8)
   if patterned:background[30:40,20:30]=0
   Image.fromarray(background).save(self.root/'base.png')
   with self.assertRaisesRegex(ValueError,'uniform image matching baseColor'):self.frames()
 def test_later_independent_object_does_not_cut_out_its_underlay(self):
  ink=np.zeros((160,96),np.uint8);ink[41:48,30]=255
  accent=np.zeros_like(ink);accent[42:46,31:34]=255
  pixels=np.full((160,96,3),255,np.uint8)
  pixels[ink>0]=[30,35,40];pixels[accent>0]=[100,150,160]
  for name,data in [('person.png',pixels),('person-ink.png',ink),('person-accent.png',accent)]:Image.fromarray(data).save(self.root/name)
  p=copy.deepcopy(self.panel);plan=p['drawPlan']
  plan['regions']=plan['regions'][:1]+[{'id':'person','shape':{'rect':[28,39,9,11]},'sourceFile':'person.png','inkMaskFile':'person-ink.png','accentMaskFile':'person-accent.png'}]
  plan['annotations']=[];plan['completeFrame']=40
  plan['events']=[event('base-ink','reveal',['A'],0,10,revealMode='ink'),event('base-color','reveal',['A'],10,20,revealMode='fill'),
   event('person-ink','reveal',['person'],20,30,revealMode='ink'),event('person-color','reveal',['person'],30,40,revealMode='fill'),event('hold','hold',['A','person'],40,90)]
  frames=self.frames(p)
  np.testing.assert_array_equal(frames[19][0][42:46,30:34],self.image[42:46,30:34])
  np.testing.assert_array_equal(frames[29][0][ink>0],pixels[ink>0])
  np.testing.assert_array_equal(frames[39][0][accent>0],pixels[accent>0])
  np.testing.assert_array_equal(frames[39][0][48,32],self.image[48,32])
  plan['regions'][1].pop('sourceFile')
  with self.assertRaisesRegex(ValueError,'requires sourceFile'):self.frames(p)
 def test_glyph_layer_is_exact_and_hand_leads_progressive_text(self):
  f=self.frames();label=draw.prepare_annotations(self.panel['drawPlan'],96,160,FONT)['name'][0]
  base=Image.fromarray(np.full((160,96,3),BASE,np.uint8)).convert('RGBA')
  expected=np.array(Image.alpha_composite(base,Image.fromarray(label)).convert('RGB'))
  np.testing.assert_array_equal(f[54][0][95:125],expected[95:125])
  self.assertTrue(np.all(f[40][0][95:125]==BASE))
  self.assertTrue(f[40][1]['visible'])
  self.assertFalse(f[40][1]['penDown'])
  self.assertTrue(any(t['visible'] and t['penDown'] for _,t in f[41:55]))
  self.assertTrue(all(t['visible'] for _,t in f[40:55]))
  self.assertTrue(all(t['visible'] or not t['penDown'] for _,t in f[40:55]))
  counts=[np.count_nonzero(np.any(pixels[95:125]!=BASE,axis=2)) for pixels,_ in f[40:55]]
  self.assertEqual(counts[0],0)
  self.assertGreater(len(set(counts)),3)
  self.assertEqual(counts,sorted(counts))
  np.testing.assert_array_equal(f[60][0][95:125],expected[95:125])
 def test_knowledge_text_rejects_appear(self):
  self.panel['drawPlan']['annotations'][1]['revealStyle']='appear'
  with self.assertRaisesRegex(ValueError,'appear is not allowed'):
   self.frames()
 def test_knowledge_text_must_clear_actual_illustration_pixels(self):
  hand=np.zeros((120,100,4),np.uint8);hand[10:90,10:70]=[220,180,150,255];Image.fromarray(hand).save(self.root/'hand.png')
  manifest={'schemaVersion':7,'canvas':{'width':96,'height':160,'fps':30},
   'drawingTool':{'file':'hand.png','sourceSize':[100,120],'displayWidth':80,'tipAnchor':[10,20]},
   'annotationFontFile':str(FONT),'comicPanels':[self.panel]}
  draw.validate_manifest(manifest,self.root,production=False)
  self.panel['drawPlan']['annotations'][1]['rect']=[20,30,70,30]
  with self.assertRaisesRegex(ValueError,'chapter/text=name:.*overlaps.*illustration pixels'):
   draw.validate_manifest(manifest,self.root,production=False)
  self.panel['drawPlan']['textClearancePx']=0
  self.panel['drawPlan']['annotations'][1]['rect']=[5,76,85,30]
  with self.assertRaisesRegex(ValueError,'textClearancePx'):
   draw.validate_manifest(manifest,self.root,production=False)
  self.panel['drawPlan'].pop('textClearancePx')
  with self.assertRaisesRegex(ValueError,'textClearancePx is required'):
   draw.validate_manifest(manifest,self.root,production=False)
 def test_continuous_segments_and_lifts_do_not_bridge(self):
  frames=self.frames()
  for start,end in [(0,8),(8,15),(15,25),(25,32),(32,40),(40,55)]:
   visible_start=start
   self.assertTrue(frames[visible_start][1]['visible'])
   self.assertFalse(frames[visible_start][1]['penDown'])
   self.assertTrue(all(frames[i][1]['visible'] for i in range(visible_start,end)))
   self.assertTrue(all(t['visible'] or not t['penDown'] for _,t in frames[start:end]))
   if start:
    np.testing.assert_array_equal(frames[start][0],frames[start-1][0])
  self.assertTrue(all(t['visible'] for _,t in frames[1:55]))
  self.assertTrue(any(t['visible'] and not t['penDown'] for _,t in frames[:55]))
  mask=np.zeros((40,60),bool);mask[10,5:31]=True;mask[30,40:56]=True
  canvas=np.full((40,60,3),BASE,np.uint8);source=np.zeros_like(canvas)
  strokes=[[(5,10),(30,10)],[(40,30),(55,30)]];samples=draw.path_events(strokes)
  previous=None
  for x,y,down in samples:
   if down:draw.reveal_ink_segment(canvas,source,mask,previous or (x,y),(x,y),1);previous=(x,y)
   else:previous=None
  self.assertTrue(any(not down for _,_,down in samples));self.assertTrue(np.all(canvas[mask]==0));self.assertTrue(np.all(canvas[~mask]==BASE))
 def test_every_ink_pixel_is_covered_without_end_patch(self):
  mask=np.zeros((80,100),np.uint8);cv2.ellipse(mask,(40,40),(25,19),0,0,360,255,5);mask[7,85]=255
  strokes=draw.covered_ink_strokes(mask>0,2);canvas=np.full((80,100,3),BASE,np.uint8);source=np.zeros_like(canvas);previous=None
  for x,y,down in draw.path_events(strokes):
   if down:draw.reveal_ink_segment(canvas,source,mask>0,previous or (x,y),(x,y),2);previous=(x,y)
   else:previous=None
  self.assertTrue(np.all(canvas[mask>0]==0));self.assertTrue(np.all(canvas[mask==0]==BASE))
 def test_nearest_stroke_order_reverses_closer_endpoint(self):
  strokes=[[(0,0),(10,0)],[(100,0),(20,0)],[(110,0),(120,0)]]
  ordered=draw._order_skeleton_strokes(strokes)
  self.assertEqual(ordered[0],strokes[0])
  self.assertEqual(ordered[1][0],(20,0))
  self.assertEqual(ordered[1][-1],(100,0))
  self.assertEqual(ordered[2][0],(110,0))
 def test_new_ink_stays_inside_the_current_semantic_object_mask(self):
  frames=self.frames()
  allowed=self.ink.copy();allowed[:,48:]=False
  for index in range(1,8):
   previous_pixels,_=frames[index-1];pixels,_=frames[index]
   changed=np.any(pixels!=previous_pixels,axis=2)
   if not changed.any():continue
   self.assertFalse(np.any(changed & ~allowed))
 def test_tip_track_rejects_long_active_stall(self):
  frames=[tip for _,tip in self.frames()]
  draw.validate_tip_track(frames,self.panel,96,160)
  stalled=copy.deepcopy(frames)
  event=self.panel['drawPlan']['events'][-2]
  event['startFrame'],event['endFrame']=55,70
  self.panel['drawPlan']['events'][-1]['startFrame']=70
  for index in range(55,70):
   stalled[index].update(x=30,y=40,visible=True,penDown=False,eventId='point',phase='point')
  with self.assertRaisesRegex(ValueError,'stationary'):
   draw.validate_tip_track(stalled,self.panel,96,160)
 def test_rejects_fill_only_wrong_order_and_missing_ink(self):
  for events in [[event('bad','reveal',['A'],0,10,revealMode='fill')],self.panel['drawPlan']['events'][1:]]:
   spec=copy.deepcopy(self.panel);spec['drawPlan']['events']=events
   with self.assertRaisesRegex(ValueError,'ink'):draw.validate_panel(spec,96,160)
 def test_explicit_masks_reject_overlap_size_or_missing_path(self):
  spec=copy.deepcopy(self.panel['drawPlan']);spec.pop('inkMaskFile')
  with self.assertRaisesRegex(ValueError,'inkMaskFile'):draw.load_source_masks(spec,self.root,96,160)
  spec['inkMaskFile']='ink.png';spec['accentMaskFile']='ink.png'
  with self.assertRaisesRegex(ValueError,'disjoint'):draw.load_source_masks(spec,self.root,96,160)
  with self.assertRaisesRegex(ValueError,'exact-size'):draw.load_source_masks(self.panel['drawPlan'],self.root,1080,1920)
 def test_dependencies_bounds_and_obsolete_grid(self):
  mutations=[lambda p:p['drawPlan'].update(completeFrame=61),lambda p:p['drawPlan'].update(inkPath='grid'),
   lambda p:p['drawPlan']['events'][2].update(startFrame=14),lambda p:p['drawPlan']['annotations'][0].update(subjectIds=['B']),
   lambda p:p['drawPlan']['events'][0].update(semanticCueIds=['missing']),lambda p:p['drawPlan']['events'][6].update(points=[[96,20]]),
   lambda p:p['drawPlan']['events'][6].pop('pointReason')]
  for change in mutations:
   spec=copy.deepcopy(self.panel);change(spec)
   with self.assertRaises(ValueError):draw.validate_panel(spec,96,160)
 def test_point_path_must_touch_targets_end_at_last_and_avoid_detours(self):
  hand=np.zeros((120,100,4),np.uint8);hand[10:90,10:70]=[220,180,150,255];Image.fromarray(hand).save(self.root/'hand.png')
  manifest={'schemaVersion':7,'canvas':{'width':96,'height':160,'fps':30},
   'drawingTool':{'file':'hand.png','sourceSize':[100,120],'displayWidth':80,'tipAnchor':[10,20]},
   'annotationFontFile':str(FONT),'comicPanels':[self.panel]}
  draw.validate_manifest(manifest,self.root,production=False)
  p=copy.deepcopy(self.panel);p['drawPlan']['events'][6]['points']=[[90,140],[90,150]]
  manifest['comicPanels']=[p]
  with self.assertRaisesRegex(ValueError,'never reaches target'):
   draw.validate_manifest(manifest,self.root,production=False)
  p=copy.deepcopy(self.panel);p['drawPlan']['events'][6]['points']=[[30,40],[90,140],[5,140],[30,100]]
  manifest['comicPanels']=[p]
  with self.assertRaisesRegex(ValueError,'unnecessary detour'):
   draw.validate_manifest(manifest,self.root,production=False)
 def write_timing_documents(self,cues,timeline=None,source='测试字幕'):
  (self.root/'captions').mkdir(exist_ok=True);(self.root/'story').mkdir(exist_ok=True)
  (self.root/'story/配音稿.md').write_text('## 朗读正文\n'+source+'\n\n## 尾部安全生成段（仅供 TTS）\n保护句。')
  for cue in cues:
   cue.setdefault('sourceTextRange',[0,len(source)]);cue.setdefault('text',draw.normalize_caption_text(source))
  document={'captionSchemaVersion':1,'sourceTextFile':'story/配音稿.md','sourceSection':'朗读正文',
   'sourceNormalization':'caption-v1','protectedSourceRanges':[],
   'textStyles':{'body':{'strokeWidth':1}},'cues':cues}
  (self.root/'captions/语义字幕.json').write_text(json.dumps(document,ensure_ascii=False))
  (self.root/'story/视听时间轴.json').write_text(json.dumps(timeline or []))
 def test_semantic_windows_reject_early_and_late_active_events(self):
  cues=[{'id':'C1','startFrame':0,'endFrame':90,'x':48,'y':155,
         'measuredWidthPx':20,'measuredHeightPx':8,'style':'body'}]
  self.write_timing_documents(cues)
  hand=np.zeros((120,100,4),np.uint8);hand[10:90,10:70]=[220,180,150,255];Image.fromarray(hand).save(self.root/'hand.png')
  manifest={'schemaVersion':7,'canvas':{'width':96,'height':160,'fps':30},
   'drawingTool':{'file':'hand.png','sourceSize':[100,120],'displayWidth':40,'tipAnchor':[10,20]},
   'annotationFontFile':str(FONT),'comicPanels':[self.panel]}
  draw.validate_manifest(manifest,self.root,production=False)
  cues[0]['startFrame']=1;self.write_timing_documents(cues)
  with self.assertRaisesRegex(ValueError,'outside its exact cited voice windows'):
   draw.validate_manifest(manifest,self.root,production=False)
  cues[0].update(startFrame=0,endFrame=54);self.write_timing_documents(cues)
  with self.assertRaisesRegex(ValueError,'outside its exact cited voice windows'):
   draw.validate_manifest(manifest,self.root,production=False)
 def test_caption_text_is_a_deterministic_partition_of_confirmed_narration(self):
  source='甲，使用ESP32-C3（芯片）。'
  split=2
  protected_text='ESP32-C3（芯片）'
  protected_start=source.index(protected_text);protected_end=protected_start+len(protected_text)
  cues=[{'id':'C1','sourceTextRange':[0,split],'text':'甲','startFrame':0,'endFrame':10,
         'x':48,'y':155,'measuredWidthPx':20,'measuredHeightPx':8,'style':'body'},
        {'id':'C2','sourceTextRange':[split,len(source)],
         'text':draw.normalize_caption_text(source[split:]),'startFrame':10,'endFrame':30,
         'x':48,'y':155,'measuredWidthPx':40,'measuredHeightPx':8,'style':'body'}]
  self.write_timing_documents(cues,source=source)
  path=self.root/'captions/语义字幕.json';document=json.loads(path.read_text())
  protected=[(protected_start,protected_end,'chip')]
  document['protectedSourceRanges']=[{'id':'chip','sourceTextRange':[protected_start,protected_end],
                                      'text':protected_text}]
  document['cues'][1]['text']=draw.normalize_caption_text(source[split:],protected,split)
  draw.validate_caption_document(document,self.root)
  document['cues'][1]['text']='改写后的字幕'
  with self.assertRaisesRegex(ValueError,'normalized sourceTextRange'):
   draw.validate_caption_document(document,self.root)
  document=json.loads(path.read_text());document['protectedSourceRanges']=[
   {'id':'chip','sourceTextRange':[protected_start,protected_end],'text':protected_text}]
  document['cues'][1]['text']=draw.normalize_caption_text(source[split:],protected,split)
  document['cues'][0]['sourceTextRange']=[0,protected_start+1]
  document['cues'][0]['text']=draw.normalize_caption_text(source[:protected_start+1])
  document['cues'][1]['sourceTextRange']=[protected_start+1,len(source)]
  document['cues'][1]['text']=draw.normalize_caption_text(source[protected_start+1:])
  with self.assertRaisesRegex(ValueError,'splits protected range'):
   draw.validate_caption_document(document,self.root)
 def test_caption_start_must_match_first_timed_character_and_manual_provenance(self):
  cues=[{'id':'C1','sourceTextRange':[0,4],'text':'测试字幕','startFrame':30,'endFrame':60,
         'x':48,'y':155,'measuredWidthPx':40,'measuredHeightPx':8,'style':'body'}]
  self.write_timing_documents(cues,source='测试字幕')
  characters=[]
  for index,char in enumerate('测试字幕'):
   characters.append({'sourceTextRange':[index,index+1],'text':char,
    'startSec':1+index*.1,'endSec':1+(index+1)*.1,'alignmentStatus':'aligned','score':1})
  (self.root/'captions/字词时间轴.json').write_text(json.dumps({'characters':characters},ensure_ascii=False))
  document=json.loads((self.root/'captions/语义字幕.json').read_text())
  draw.validate_caption_document(document,self.root)
  document['cues'][0]['startFrame']=33
  with self.assertRaisesRegex(ValueError,'first spoken character frame'):
   draw.validate_caption_document(document,self.root)
  document['cues'][0]['startFrame']=30
  characters[0]['alignmentStatus']='manual-user-time-correction';characters[0]['score']=None
  (self.root/'captions/字词时间轴.json').write_text(json.dumps({'characters':characters},ensure_ascii=False))
  with self.assertRaisesRegex(ValueError,'manualTimingCorrections provenance'):
   draw.validate_caption_document(document,self.root)
  document['manualTimingCorrections']=[{'cueId':'C1','startFrame':30,'source':'user-audible-location'}]
  draw.validate_caption_document(document,self.root)
 def test_v2_manifest_entry_requires_and_passes_source_and_character_truth(self):
  from unittest.mock import patch
  source='测试字幕'
  cues=[{'id':'C1','startFrame':0,'endFrame':90,'x':48,'y':155,
         'measuredWidthPx':20,'measuredHeightPx':8,'style':'body'}]
  self.write_timing_documents(cues,source=source)
  manifest={'schemaVersion':7,'teachingPlanVersion':2,
   'canvas':{'width':96,'height':160,'fps':30},'comicPanels':[self.panel]}
  with self.assertRaisesRegex(ValueError,'requires the character timeline'):
   draw.validate_manifest(manifest,self.root,production=False)
  document={'characters':[{'sourceTextRange':[i,i+1],'sourceText':char,
                           'startSec':i*.1,'endSec':(i+1)*.1,'score':1}
                          for i,char in enumerate(source)]}
  (self.root/'captions/字词时间轴.json').write_text(json.dumps(document,ensure_ascii=False))
  # Stop immediately after the real entry has loaded and bound both authorities.
  with patch('teaching_plan.validate_teaching_plan',side_effect=ValueError('entry captured')) as call:
   with self.assertRaisesRegex(ValueError,'entry captured'):
    draw.validate_manifest(manifest,self.root,production=False)
   self.assertEqual(call.call_args.args[2],source)
   self.assertEqual(call.call_args.args[3],document)
 def test_bidirectional_voice_coverage_and_exact_windows(self):
  def manifest(events,presentation='draw-on'):
   panel={'id':'P','presentation':presentation,'startFrame':0,'endFrame':90}
   if presentation=='draw-on':panel['drawPlan']={'events':events}
   return {'comicPanels':[panel]}
  captions={'cues':[{'id':'A','startFrame':0,'endFrame':10},
                    {'id':'B','startFrame':20,'endFrame':30}]}
  bridging=[{'id':'bridge','kind':'point','semanticCueIds':['A','B'],'startFrame':0,'endFrame':30}]
  with self.assertRaisesRegex(ValueError,'exact cited voice windows'):
   draw.validate_semantic_windows(manifest(bridging),captions,[])
  captions={'cues':[{'id':'A','startFrame':0,'endFrame':20}]}
  gap=[{'id':'one','kind':'point','semanticCueIds':['A'],'startFrame':0,'endFrame':10},
       {'id':'two','kind':'point','semanticCueIds':['A'],'startFrame':11,'endFrame':20}]
  with self.assertRaisesRegex(ValueError,'complete draw/annotate/point/hold coverage'):
   draw.validate_semantic_windows(manifest(gap),captions,[])
  complete=[{'id':'one','kind':'point','semanticCueIds':['A'],'startFrame':0,'endFrame':10},
            {'id':'two','kind':'point','semanticCueIds':['A'],'startFrame':10,'endFrame':20}]
  draw.validate_semantic_windows(manifest(complete),captions,[])
  with self.assertRaisesRegex(ValueError,'static panels cannot overlap narrated cues'):
   draw.validate_semantic_windows(manifest([],presentation='static'),captions,[])
  timeline=[{'id':'silent','timingBasis':'visualHold','startFrame':20,'endFrame':30,
             'motionPlanIds':['one']}]
  with self.assertRaisesRegex(ValueError,'silent intervals cannot bind active events'):
   draw.validate_semantic_windows(manifest(complete),captions,timeline)
 def test_narrated_hold_may_cover_the_confirmed_voice_window(self):
  captions={'cues':[{'id':'A','startFrame':0,'endFrame':46}]}
  panel={'id':'P','presentation':'draw-on','startFrame':0,'endFrame':90,'drawPlan':{'events':[
   {'id':'h1','kind':'hold','semanticCueIds':['A'],'startFrame':0,'endFrame':23,
    'holdReason':'read the completed relation'},
   {'id':'h2','kind':'hold','semanticCueIds':['A'],'startFrame':23,'endFrame':46,
    'holdReason':'continue reading the same relation'}]}}
  draw.validate_semantic_windows({'comicPanels':[panel]},captions,[])
  limited=copy.deepcopy(panel);limited['drawPlan']['layoutPolicy']={'maxPassiveNarrationFrames':40}
  with self.assertRaisesRegex(ValueError,'above maxPassiveNarrationFrames'):
   draw.validate_semantic_windows({'comicPanels':[limited]},captions,[])
  captions={'cues':[{'id':'A','startFrame':0,'endFrame':23},
                    {'id':'B','startFrame':23,'endFrame':46}]}
  panel['drawPlan']['events'][0]['semanticCueIds']=['A','B']
  panel['drawPlan']['events'][1]['semanticCueIds']=['B','A']
  draw.validate_semantic_windows({'comicPanels':[panel]},captions,[])
  captions={'cues':[{'id':'A','startFrame':0,'endFrame':45}]}
  panel['drawPlan']['events'][0]['semanticCueIds']=['A']
  panel['drawPlan']['events'][1]['semanticCueIds']=['A']
  panel['drawPlan']['events'][1]['endFrame']=45;captions['cues'][0]['endFrame']=45
  draw.validate_semantic_windows({'comicPanels':[panel]},captions,[])
 def test_silent_hold_may_omit_cues_but_cannot_overlap_voice(self):
  captions={'cues':[{'id':'A','startFrame':0,'endFrame':20}]}
  panel={'id':'P','presentation':'draw-on','startFrame':0,'endFrame':90,'drawPlan':{'events':[
   {'id':'active','kind':'point','semanticCueIds':['A'],'startFrame':0,'endFrame':20},
   {'id':'silent','kind':'hold','semanticCueIds':[],'targetIds':[],'startFrame':20,'endFrame':30}]}}
  draw.validate_semantic_windows({'comicPanels':[panel]},captions,[])
  panel['drawPlan']['events'][1].update(startFrame=19,endFrame=30)
  with self.assertRaisesRegex(ValueError,'silent hold overlaps narrated cues'):
   draw.validate_semantic_windows({'comicPanels':[panel]},captions,[])
 def test_fixed_channel_profile_and_drawing_tool_contract(self):
  profile={'visualMedium':'whiteboard-ink-explainer','referenceGrammar':{'mode':'narrated-whiteboard-build'},
   'channelVisualProfile':{'id':'zh-ink-explainer-v2','version':2}}
  draw.validate_channel_visual_profile(profile)
  with self.assertRaisesRegex(ValueError,'channelVisualProfile'):
   draw.validate_channel_visual_profile({**profile,'channelVisualProfile':{'id':'per-story-style','version':1}})
  with self.assertRaisesRegex(ValueError,'visualMedium'):
   draw.validate_channel_visual_profile({**profile,'visualMedium':'comic-storyboard'})
  target=self.root/'assets/drawing-tool/卡通手笔.png';target.parent.mkdir(parents=True)
  shutil.copy2(draw.CANONICAL_DRAWING_TOOL,target)
  tool={'assetId':draw.DRAWING_TOOL_ASSET_ID,'canonicalSourceFile':str(draw.CANONICAL_DRAWING_TOOL),
   'assetSha256':draw.DRAWING_TOOL_SHA256,'file':draw.DRAWING_TOOL_STORY_FILE,
   'sourceSize':draw.DRAWING_TOOL_SIZE,'tipAnchor':draw.DRAWING_TOOL_TIP_ANCHOR,
   'displayWidth':130,'rotationDeg':0}
  draw.validate_tool(tool,self.root,canonical=True)
  tool['rotationDeg']=1
  with self.assertRaisesRegex(ValueError,'must remain 0'):
   draw.validate_tool(tool,self.root,canonical=True)
  tool['rotationDeg']=0
  tool['assetSha256']='0'*64
  with self.assertRaisesRegex(ValueError,'assetSha256'):
   draw.validate_tool(tool,self.root,canonical=True)
  tool['assetSha256']=draw.DRAWING_TOOL_SHA256
  target.write_bytes(target.read_bytes()+b'changed')
  with self.assertRaisesRegex(ValueError,'byte-for-byte copy'):
   draw.validate_tool(tool,self.root,canonical=True)
 def test_fixed_cta_is_exact_deterministic_and_final(self):
  cta={'id':'cta','presentation':'static','staticKind':'fixed-cta','startFrame':100,'endFrame':130}
  manifest={'fixedCta':copy.deepcopy(draw.FIXED_CTA),'comicPanels':[
   {'id':'body','presentation':'draw-on','startFrame':0,'endFrame':100},cta]}
  draw.validate_fixed_cta(manifest)
  for change,pattern in [({'fixedCta':{**draw.FIXED_CTA,'lines':['点亮关注','长点知识']}},'exact channel CTA'),
                         ({'comicPanels':[cta,manifest['comicPanels'][0]]},'final static'),
                         ({'comicPanels':[manifest['comicPanels'][0],{**cta,'file':'cta.png'}]},'must not provide file'),
                         ({'comicPanels':[manifest['comicPanels'][0],{**cta,'endFrame':129}]},'shorter than 30')]:
   with self.subTest(change=change):
    invalid=copy.deepcopy(manifest);invalid.update(change)
    with self.assertRaisesRegex(ValueError,pattern):draw.validate_fixed_cta(invalid)
 def test_cta_one_second_boundary_and_legacy_duration(self):
  self.assertEqual(draw.FIXED_CTA['minDurationFrames'],30)
  for version in (None,1):
   for minimum in (30,60):
    cta={'id':'cta','presentation':'static','staticKind':'fixed-cta','startFrame':100,'endFrame':100+minimum}
    manifest={'fixedCta':{**draw.FIXED_CTA,'minDurationFrames':minimum},'comicPanels':[cta]}
    if version is not None:
     manifest['productionChoicesVersion']=version
     manifest['fixedCta']['lines']=['关注我','带你了解更多长征故事']
    with self.subTest(version=version,minimum=minimum):
     draw.validate_fixed_cta(manifest)
     draw.validate_panel(cta,1080,1920)
     cta['endFrame']-=1
     with self.assertRaisesRegex(ValueError,f'shorter than {minimum}'):
      draw.validate_fixed_cta(manifest)
     if minimum==30:
      with self.assertRaisesRegex(ValueError,'at least 30'):
       draw.validate_panel(cta,1080,1920)
  for invalid in (29,True,30.0):
   bad=copy.deepcopy(manifest);bad['fixedCta']['minDurationFrames']=invalid
   with self.assertRaisesRegex(ValueError,'minDurationFrames'):
    draw.validate_fixed_cta(bad)
  for mode in ('draw-on','static'):
   body=copy.deepcopy(self.panel);body.update(presentation=mode,endFrame=59)
   if mode=='static':body.update(staticKind='image',file='source.png')
   with self.assertRaisesRegex(ValueError,'at least 60'):
    draw.validate_panel(body,96,160)
 def test_fixed_channel_audio_gains(self):
  (self.root/'audio').mkdir()
  with wave.open(str(self.root/'voice.wav'),'wb') as stream:
   stream.setnchannels(1);stream.setsampwidth(2);stream.setframerate(48000)
   stream.writeframes(b'\0\0'*48000)
  mapping={'voice':{'file':'voice.wav','endFrame':30,'gainDb':0},
   'bgm':[{'gainDb':-11,'narrationDuckingDb':-3}], 'soundEffects':[]}
  (self.root/'audio/配乐音频映射.json').write_text(json.dumps(mapping))
  manifest={'comicPanels':[{'id':'cta','presentation':'static','staticKind':'fixed-cta',
   'startFrame':30,'endFrame':60}]}
  draw.validate_voice_before_cta(manifest,self.root,30)
  manifest['comicPanels'][0]['startFrame']=29
  with self.assertRaisesRegex(ValueError,'before the confirmed narration WAV ends'):
   draw.validate_voice_before_cta(manifest,self.root,30)
  manifest['comicPanels'][0]['startFrame']=30
  mapping['bgm'][0]['gainDb']=-22
  (self.root/'audio/配乐音频映射.json').write_text(json.dumps(mapping))
  with self.assertRaisesRegex(ValueError,'BGM gain'):
   draw.validate_voice_before_cta(manifest,self.root,30)
 def test_caption_protection_rejects_objects_text_paths_and_drawing_tip(self):
  cues=[{'id':'C1','startFrame':0,'endFrame':90,'x':48,'y':70,
         'measuredWidthPx':90,'measuredHeightPx':50,'style':'body'}]
  self.write_timing_documents(cues)
  hand=np.zeros((120,100,4),np.uint8);hand[10:90,10:70]=[220,180,150,255];Image.fromarray(hand).save(self.root/'hand.png')
  tool={'file':'hand.png','sourceSize':[100,120],'displayWidth':40,'tipAnchor':[10,20]}
  manifest={'schemaVersion':7,'canvas':{'width':96,'height':160,'fps':30},
   'drawingTool':tool,'annotationFontFile':str(FONT),'comicPanels':[self.panel]}
  with self.assertRaisesRegex(ValueError,'overlap subtitle'):
   draw.validate_manifest(manifest,self.root,production=False)
  # Move the subtitle away from content, then make the true drawing tip collide.
  cues[0].update(x=48,y=159,measuredWidthPx=20,measuredHeightPx=5);self.write_timing_documents(cues)
  draw.validate_manifest(manifest,self.root,production=False)
  frames=[tip for _,tip in self.frames()]
  cues[0].update(x=35,y=80,measuredWidthPx=20,measuredHeightPx=8)
  captions={'textStyles':{'body':{'strokeWidth':1}},'cues':cues}
  with self.assertRaisesRegex(ValueError,'drawing tip overlaps subtitle'):
   draw.validate_tip_track(frames,self.panel,96,160,tool,self.root,captions)
 def strict_panel(self):
  p=copy.deepcopy(self.panel);plan=p['drawPlan']
  plan['annotations']=[];plan['completeFrame']=40
  plan['regions'][0]['semanticObjectId']='object-a';plan['regions'][1]['semanticObjectId']='object-b'
  plan['layoutPolicy']={'objectClearancePx':2,'complexOutlineTargetPx':3,
   'objectOrder':['object-a','object-b'],'overlapExceptions':[]}
  plan['events']=[event('a-ink','reveal',['A'],0,10,revealMode='ink'),
   event('a-color','reveal',['A'],10,20,revealMode='fill'),
   event('b-ink','reveal',['B'],20,30,revealMode='ink'),
   event('b-color','reveal',['B'],30,40,revealMode='fill'),event('hold','hold',['A','B'],40,90)]
  return p
 def strict_tool(self):
  hand=np.zeros((20,20,4),np.uint8);hand[2:18,2:18]=[220,180,150,255];Image.fromarray(hand).save(self.root/'strict-hand.png')
  return {'file':'strict-hand.png','sourceSize':[20,20],'displayWidth':20,'tipAnchor':[0,0]}
 def test_semantic_objects_draw_in_one_contiguous_authored_order(self):
  p=self.strict_panel();draw.validate_panel(p,96,160)
  events=p['drawPlan']['events']
  events[1],events[2]=events[2],events[1]
  events[1]['startFrame'],events[1]['endFrame']=10,20
  events[2]['startFrame'],events[2]['endFrame']=20,30
  with self.assertRaisesRegex(ValueError,'cannot return to semantic object'):
   draw.validate_panel(p,96,160)
 def test_strict_object_clearance_and_declared_contact_layers(self):
  p=self.strict_panel();p['drawPlan']['layoutPolicy'].update(objectClearancePx=16,complexOutlineTargetPx=24)
  manifest={'schemaVersion':7,'canvas':{'width':96,'height':160,'fps':30},
   'annotationFontFile':str(FONT),'drawingTool':self.strict_tool(),'comicPanels':[p]}
  with self.assertRaisesRegex(ValueError,'violate 16px clearance'):
   draw.validate_manifest(manifest,self.root,production=False)
  first=(self.ink & (np.indices(self.ink.shape)[1]<48)).astype(np.uint8)*255
  second=(self.ink & (np.indices(self.ink.shape)[1]>=48)).astype(np.uint8)*255
  Image.fromarray(first).save(self.root/'first-ink.png');Image.fromarray(second).save(self.root/'second-ink.png')
  for region,name in zip(p['drawPlan']['regions'],['first','second']):
   region['sourceFile']='source.png';region['inkMaskFile']=name+'-ink.png'
  p['drawPlan']['events']=[event('a-ink','reveal',['A'],0,20,revealMode='ink'),
   event('b-ink','reveal',['B'],20,40,revealMode='ink'),event('hold','hold',['A','B'],40,90)]
  p['drawPlan']['layoutPolicy']['overlapExceptions']=[{'objectIds':['object-a','object-b'],
   'type':'contact','reason':'the two factual parts meet'}]
  draw.validate_manifest(manifest,self.root,production=False)
 def test_actual_main_content_pixels_must_stay_inside_horizontal_safe_area(self):
  p=copy.deepcopy(self.panel);plan=p['drawPlan']
  sources=draw.region_sources(self.image,plan,self.root,96,160)
  masks=draw.owned_masks(plan['regions'],96,160)
  prepared=draw.prepare_annotations(plan,96,160,FONT)
  with self.assertRaisesRegex(ValueError,'annotation=name: visible pixel bounds.*safe area'):
   draw.validate_main_content_horizontal_safe_area(p,sources,masks,prepared,96)
  plan['annotations'][1]['rect'][0]=8
  prepared=draw.prepare_annotations(plan,96,160,FONT)
  draw.validate_main_content_horizontal_safe_area(p,sources,masks,prepared,96)
  bad_ink=np.zeros((160,96),bool);bad_ink[40,2]=True
  bad_sources=dict(sources);bad_sources['A']=(sources['A'][0],bad_ink,np.zeros_like(bad_ink))
  bad_masks=list(masks);bad_masks[0]=np.ones((160,96),bool)
  with self.assertRaisesRegex(ValueError,'object=A: visible pixel bounds.*safe area'):
   draw.validate_main_content_horizontal_safe_area(p,bad_sources,bad_masks,prepared,96)
 def test_strict_relation_path_binds_both_object_endpoints(self):
  p=self.strict_panel();plan=p['drawPlan'];plan['completeFrame']=50
  plan['annotations']=[{'id':'relation','kind':'path','points':[[44,60],[55,60]],'width':1,
   'color':'#B94C3C','arrow':True,'subjectIds':['A','B'],'fromSubjectId':'A','toSubjectId':'B',
   'meaning':'A points to B'}]
  plan['events'].insert(-1,event('relation','annotate',['relation'],40,50))
  plan['events'][-1]['startFrame']=50
  manifest={'schemaVersion':7,'canvas':{'width':96,'height':160,'fps':30},
   'drawingTool':self.strict_tool(),'comicPanels':[p]}
  draw.validate_manifest(manifest,self.root,production=False)
  plan['annotations'][0]['toSubjectId']='A'
  with self.assertRaisesRegex(ValueError,'distinct fromSubjectId and toSubjectId'):
   draw.validate_manifest(manifest,self.root,production=False)
 def test_font_is_required_and_bounds_are_checked(self):
  with self.assertRaises(ValueError):draw.prepare_annotations(self.panel['drawPlan'],96,160,None)
  self.panel['drawPlan']['annotations'][1]['rect']=[5,95,5,5]
  with self.assertRaises(ValueError):draw.prepare_annotations(self.panel['drawPlan'],96,160,FONT)
 def leader_panel(self):
  p=copy.deepcopy(self.panel);plan=p['drawPlan']
  plan['annotations'][0].update(bindsTextId='name',points=[[20,60],[5,95]])
  plan['events']=[e for e in plan['events'] if e['id']!='line']
  plan['events'].insert(4,event('line','annotate',['line'],32,40))
  plan['events'][3].update(startFrame=29,endFrame=32)
  plan['events'][2].update(startFrame=25,endFrame=29)
  return p
 def check_leader_entrypoints(self,p,reason=None):
  hand=np.zeros((120,100,4),np.uint8);hand[10:90,10:70]=[220,180,150,255];Image.fromarray(hand).save(self.root/'hand.png')
  manifest={'schemaVersion':7,'canvas':{'width':96,'height':160,'fps':30},'drawingTool':{'file':'hand.png','sourceSize':[100,120],'displayWidth':240,'tipAnchor':[10,20]},'annotationFontFile':str(FONT),'comicPanels':[p]}
  for run in [lambda:draw.validate_manifest(manifest,self.root,production=False),lambda:self.frames(p)]:
   if reason:
    with self.assertRaisesRegex(ValueError,reason):run()
   else:run()
 def test_declared_leader_requires_binding(self):
  p=self.leader_panel();line=p['drawPlan']['annotations'][0]
  line['role']='leader';line.pop('bindsTextId')
  self.check_leader_entrypoints(p,'chapter/leader=line/text=<missing>:.*requires bindsTextId')
 def test_leader_cannot_bind_nontext_or_unfinished_object(self):
  p=self.leader_panel();p['drawPlan']['annotations'][0]['bindsTextId']='other'
  other=copy.deepcopy(p['drawPlan']['annotations'][0]);other['id']='other';other.pop('bindsTextId')
  p['drawPlan']['annotations'].append(other)
  self.check_leader_entrypoints(p,'chapter/leader=line/text=other:.*another text')
  p=self.leader_panel();events=p['drawPlan']['events']
  events[0]['targetIds'],events[4]['targetIds']=['line'],['A']
  events[0]['kind']='annotate';events[0].pop('revealMode')
  events[4].update(kind='reveal',revealMode='ink')
  self.check_leader_entrypoints(p,'chapter/leader=line/text=name:.*object ink')
 def test_leader_valid_rect_and_glyph_contact(self):
  p=self.leader_panel();self.check_leader_entrypoints(p)
  layer=draw.prepare_annotations(p['drawPlan'],96,160,FONT)['name'][0]
  ys,xs=np.nonzero(layer[:,:,3]);p['drawPlan']['annotations'][0]['points'][-1]=[int(xs[0]),int(ys[0])]
  self.check_leader_entrypoints(p)
 def test_multiple_leaders_and_semantic_cue(self):
  p=self.leader_panel();plan=p['drawPlan']
  second=copy.deepcopy(plan['annotations'][0]);second.update(id='line2',points=[[20,60],[10,70],[10,90],[90,95]])
  plan['annotations'].append(second)
  plan['events'][4]['endFrame']=36
  plan['events'].insert(5,event('line2','annotate',['line2'],36,40))
  self.check_leader_entrypoints(p)
  p['semanticCueIds'].append('C2');plan['events'][5]['semanticCueIds']=['C2']
  self.check_leader_entrypoints(p,'share a semantic cue')
 def test_leader_binding_geometry_and_sequence_rejections(self):
  changes=[
   (lambda p:p['drawPlan']['annotations'][0].update(bindsTextId='missing'),'bindsTextId'),
   (lambda p:p['drawPlan']['annotations'][0].update(bindsTextId='line'),'bindsTextId'),
   (lambda p:p['drawPlan']['annotations'][0].update(subjectIds=['B']),'same objects'),
   (lambda p:p['drawPlan']['annotations'][0].update(points=[[30,55],[5,95]]),'object endpoint'),
   (lambda p:p['drawPlan']['annotations'][0].update(points=[[20,60],[80,85]]),'text endpoint'),
   (lambda p:p['drawPlan']['annotations'][0].update(points=[[5,95],[20,60]]),'object endpoint'),
   (lambda p:p['drawPlan']['annotations'][0].update(points=[[20,60],[60,60],[5,95]]),'covers.*illustration pixels'),
   (lambda p:p['drawPlan']['events'][4].update(startFrame=33,endFrame=39),'without gaps'),
   (lambda p:p['drawPlan']['events'][4].update(targetIds=['name']),'immediately precede'),
  ]
  for change,reason in changes:
   with self.subTest(reason=reason):
    p=self.leader_panel();change(p)
    if reason=='immediately precede':p['drawPlan']['events'][5]['targetIds']=['line']
    self.check_leader_entrypoints(p,reason)
 def test_leader_length_is_limited(self):
  p=self.leader_panel();p['drawPlan']['leaderMaxLengthPx']=70
  p['drawPlan']['annotations'][0]['points']=[[20,60],[5,140],[5,95]]
  self.check_leader_entrypoints(p,'leader length.*exceeds 70px')
 def test_schema_and_input_output_protection(self):
  hand=np.zeros((120,100,4),np.uint8);hand[10:90,10:70]=[220,180,150,255];Image.fromarray(hand).save(self.root/'hand.png')
  tool={'file':'hand.png','sourceSize':[100,120],'displayWidth':240,'tipAnchor':[10,20]}
  manifest={'schemaVersion':7,'canvas':{'width':96,'height':160,'fps':30},'drawingTool':tool,'annotationFontFile':str(FONT),'comicPanels':[self.panel]}
  self.assertEqual(draw.validate_manifest(manifest,self.root,production=False),(96,160))
  with self.assertRaisesRegex(ValueError,'obsolete'):draw.validate_tool(dict(tool,label={}),self.root)
  manifest['schemaVersion']=6
  with self.assertRaisesRegex(ValueError,'schemaVersion'):draw.validate_manifest(manifest,self.root,production=False)
  manifest['schemaVersion']=7;self.panel['drawOutputs']['video']='ink.png'
  with self.assertRaisesRegex(ValueError,'overwrite'):draw.validate_manifest(manifest,self.root,production=False)
 def test_real_encoding_and_track_metadata(self):
  draw.render_panel(self.image,self.panel,self.root/'clip.mp4',self.root/'tip.json',self.root,FONT)
  meta=json.loads(subprocess.check_output([draw.FFPROBE,'-v','error','-show_streams','-of','json',str(self.root/'clip.mp4')]))
  stream=meta['streams'][0];self.assertEqual(len(meta['streams']),1)
  self.assertEqual((stream['width'],stream['height'],stream['avg_frame_rate'],stream['nb_frames']),(96,160,'30/1','90'))
  track=json.loads((self.root/'tip.json').read_text());self.assertEqual(len(track['frames']),90)
  self.assertFalse(list(self.root.glob('*.partial*')))
if __name__=='__main__':unittest.main()
