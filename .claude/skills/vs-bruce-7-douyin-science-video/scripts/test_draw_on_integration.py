"""Synthetic 1080x1920 render through the actual Remotion component.

Uses the existing local Node, browser and font. No ImageGen, story media, network
downloads or visual inspection. All generated files live in a temporary folder.
"""
import os
import json
import argparse
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

import render_draw_on as draw

WORKSPACE = Path(os.environ.get('REMOTION_PROJECT', '.')).resolve()
NODE = os.environ.get('SKILL_NODE', 'node')
FONT = os.environ.get('WAWATI_FONT', 'WawaSC-Regular.otf')
BROWSER = os.environ.get('REMOTION_BROWSER', '')
DELIVERY_OUTPUT = None  # Only retain the synthetic test video when explicitly requested.


class IntegrationTest(unittest.TestCase):
    def test_full_size_shared_canvas_annotations_recall_and_necessary_cut(self):
        with tempfile.TemporaryDirectory(prefix='draw-on-integration-') as directory:
            root = Path(directory)
            public = root/'public'
            public.mkdir()
            (root/'node_modules').symlink_to(WORKSPACE/'node_modules', target_is_directory=True)
            templates = Path(__file__).resolve().parents[1]/'assets/draw-on'
            for item in templates.glob('*.ts*'):
                shutil.copy2(item, root/item.name)
            image = np.full((1920,1080,3), [232,223,207], np.uint8)
            ink = np.zeros((1920,1080), np.uint8)
            # Keep a compact synthetic outline while exercising a large shared canvas.
            cv2.rectangle(ink,(315,505),(624,784),255,4)
            cv2.rectangle(ink,(715,505),(804,594),255,4)
            image[ink>0] = [48,43,39]
            Image.fromarray(image).save(public/'source.png')
            Image.fromarray(ink).save(public/'ink.png')
            hand = np.zeros((300,200,4), np.uint8)
            hand[15:240,15:195] = [224,175,140,255]
            cv2.circle(hand,(20,20),4,(255,0,0,255),-1)  # measurable tip marker
            Image.fromarray(hand).save(public/'hand.png')
            page = {'id':'draw', 'file':'source.png', 'startFrame':0, 'endFrame':265,
                'beatIds':['observation', 'mechanism', 'conclusion'],
                'semanticCueIds':['intro', 'relation', 'recall', 'new-condition',
                                  'relation-2', 'recall-2', 'recap'],
                'presentation':'draw-on', 'drawOutputs':{'video':'page.mp4','tipTrack':'page.tip.json'},
                'drawPlan':{'inkMaskFile':'ink.png','baseColor':'#E8DFCF','completeFrame':185,
                    'textClearancePx':16, 'regions':[
                    {'id':'subject','shape':{'rect':[310,500,320,290]}},
                    {'id':'part','shape':{'rect':[710,500,100,100]}}],
                    'annotations':[
                        {'id':'name','kind':'text','text':'部件','rect':[330,830,240,100],
                         'fontSize':64,'color':'#A34225','strokeColor':'#000000','strokeWidth':0,
                         'subjectIds':['subject'],'meaning':'name this object'},
                        {'id':'arrow','kind':'path','points':[[660,650],[810,650]],'width':6,
                         'color':'#375866','arrow':True,'subjectIds':['subject'],'meaning':'direction'}],
                    'events':[
                        {'id':'reveal','kind':'reveal','targetIds':['subject'],'revealMode':'ink',
                         'startFrame':0,'endFrame':40,'semanticCueIds':['intro']},
                        {'id':'name','kind':'annotate','targetIds':['name'],
                         'startFrame':40,'endFrame':90,'semanticCueIds':['relation']},
                        {'id':'recall','kind':'point','targetIds':['subject','name'],
                         'pointReason':'the narration explicitly compares the object and its name',
                         'points':[[470,650],[420,870]],'startFrame':90,'endFrame':140,'semanticCueIds':['recall']},
                        {'id':'part','kind':'reveal','targetIds':['part'],'revealMode':'ink',
                         'startFrame':140,'endFrame':160,'semanticCueIds':['new-condition']},
                        {'id':'arrow','kind':'annotate','targetIds':['arrow'],
                         'startFrame':160,'endFrame':185,'semanticCueIds':['relation-2']},
                        {'id':'final-recall','kind':'point','targetIds':['subject','part'],
                         'pointReason':'the narration explicitly compares the subject and new part',
                         'points':[[470,650],[760,505]],'startFrame':185,'endFrame':235,'semanticCueIds':['recall-2']},
                        {'id':'hold','kind':'hold','targetIds':['subject','part','name','arrow'],
                         'startFrame':235,'endFrame':265,'semanticCueIds':['recap'],
                         'holdReason':'read the completed relation'}]}}
            second = {'id':'next', 'file':'source.png', 'startFrame':265,'endFrame':345,
                'semanticCueIds':['next'], 'presentation':'draw-on',
                'drawOutputs':{'video':'next.mp4','tipTrack':'next.tip.json'},
                'drawPlan':{'inkMaskFile':'ink.png','baseColor':'#E8DFCF','completeFrame':40,
                    'regions':[{'id':'subject','shape':{'rect':[310,500,320,290]}}], 'annotations':[],
                    'events':[{'id':'next-reveal','kind':'reveal','targetIds':['subject'],'revealMode':'ink',
                               'startFrame':0,'endFrame':40,'semanticCueIds':['next']},
                              {'id':'next-hold','kind':'hold','targetIds':['subject'],
                               'startFrame':40,'endFrame':80,'semanticCueIds':['next'],
                               'holdReason':'read the completed next state'}]}}
            tool = {'file':'hand.png', 'sourceSize':[200,300], 'displayWidth':180,
                'tipAnchor':[20,20], 'rotationDeg':0}
            manifest = {'schemaVersion':7,'canvas':{'width':1080,'height':1920,'fps':30},
                'annotationFontFile':FONT, 'drawingTool':tool, 'fixedCta':draw.FIXED_CTA,
                'comicPanels':[page, second,
                    {'id':'cta','presentation':'static','staticKind':'fixed-cta','startFrame':345,'endFrame':615}]}
            (public/'captions').mkdir();(public/'story').mkdir()
            cue_specs=[('intro',0,40,'开场'),('relation',40,90,'关系'),('recall',90,140,'回指'),
                ('new-condition',140,160,'新条件'),('relation-2',160,185,'新关系'),
                ('recall-2',185,235,'再回指'),('recap',235,265,'停留'),('next',265,345,'下一页')]
            source=''
            ranges=[]
            for index,(_,_,_,text) in enumerate(cue_specs):
                start=len(source);source+=text+('，' if index<len(cue_specs)-1 else '。');ranges.append([start,len(source)])
            (public/'story/配音稿.md').write_text('## 朗读正文\n'+source+'\n\n## 尾部安全生成段（仅供 TTS）\n保护句。')
            captions={'captionSchemaVersion':1,'sourceTextFile':'story/配音稿.md',
                'sourceSection':'朗读正文','sourceNormalization':'caption-v1',
                'protectedSourceRanges':[],'textStyles':{'body':{'strokeWidth':4}},'cues':[
                {'id':cue,'startFrame':start_frame,'endFrame':end_frame,
                 'sourceTextRange':source_range,'text':draw.normalize_caption_text(source[source_range[0]:source_range[1]]),
                 'x':540,'y':1420,'measuredWidthPx':300,'measuredHeightPx':80,'style':'body'}
                for (cue,start_frame,end_frame,_),source_range in zip(cue_specs,ranges)]}
            (public/'captions/语义字幕.json').write_text(json.dumps(captions))
            (public/'story/视听时间轴.json').write_text('[]')
            draw.validate_manifest(manifest, public, production=False)
            tracks = {}
            for spec in (page, second):
                draw.render_panel(image, spec, public/spec['drawOutputs']['video'],
                                  public/spec['drawOutputs']['tipTrack'], public, Path(FONT), tool, captions)
                tracks[spec['id']] = json.loads((public/spec['drawOutputs']['tipTrack']).read_text())
            track = tracks['draw']
            self.assertEqual(len(track['frames']), 265)
            self.assertTrue(any(t['visible'] for t in track['frames'][:25]))
            self.assertTrue(all(t['visible'] and not t['penDown'] for t in track['frames'][90:140]))
            self.assertTrue(all(t['eventId'] == 'part' for t in track['frames'][141:160]))
            self.assertTrue(all(t['visible'] and not t['penDown'] for t in track['frames'][185:235]))
            self.assertTrue(all(not t['visible'] for t in track['frames'][235:]))
            (root/'inputs.json').write_text(json.dumps({'panels':manifest['comicPanels'],
                'drawingTool':tool, 'fixedCta':manifest['fixedCta'], 'tracks':tracks}, ensure_ascii=False))
            (root/'entry.tsx').write_text('''
import React from 'react';
import {AbsoluteFill, Composition, registerRoot} from 'remotion';
import {ComicDrawOnSequence} from './ComicDrawOnSequence';
import type {FixedCta} from './draw-on-geometry';
import data from './inputs.json';
// Compile the real custom-text interface while keeping all channel styles.
const customCta: FixedCta = {...data.fixedCta as FixedCta, lines:['铭记历史','读懂来时的路']};
const Scene=(props: typeof data)=> <AbsoluteFill>
  <ComicDrawOnSequence {...props as any} />
  <div style={{position:'absolute', left:80, top:1300, width:920, height:30, zIndex:2, background:'#fff'}} />
</AbsoluteFill>;
registerRoot(()=> <Composition id="SyntheticDrawOn" component={Scene} defaultProps={data} width={1080} height={1920} fps={30} durationInFrames={615} />);
''')
            (root/'run.cjs').write_text('''
const {bundle}=require('@remotion/bundler');
const {selectComposition,renderMedia,renderStill}=require('@remotion/renderer');
const path=require('node:path');
const fs=require('node:fs');
const ts=require('typescript');
(async()=>{
 const program=ts.createProgram(['entry.tsx','ComicDrawOnSequence.tsx','draw-on-geometry.ts'], {
  target:ts.ScriptTarget.ES2020,module:ts.ModuleKind.CommonJS,moduleResolution:ts.ModuleResolutionKind.NodeJs,
  jsx:ts.JsxEmit.ReactJSX,esModuleInterop:true,resolveJsonModule:true,strict:true,skipLibCheck:true,noEmit:true});
 const diagnostics=ts.getPreEmitDiagnostics(program);
 if(diagnostics.length) throw new Error(ts.formatDiagnosticsWithColorAndContext(diagnostics, {
  getCurrentDirectory:()=>__dirname,getCanonicalFileName:f=>f,getNewLine:()=>"\\n"}));
 const browserExecutable=process.argv[2];
 const serveUrl=await bundle({entryPoint:path.join(__dirname,'entry.tsx'), publicDir:path.join(__dirname,'public'), outDir:path.join(__dirname,'bundle')});
 const composition=await selectComposition({serveUrl,id:'SyntheticDrawOn',browserExecutable,logLevel:'error'});
 const inputProps=JSON.parse(fs.readFileSync('inputs.json','utf8'));
 const options={serveUrl,composition,browserExecutable,logLevel:'error'};
 options.composition=await selectComposition({serveUrl,id:'SyntheticDrawOn',browserExecutable,inputProps,logLevel:'error'});
 fs.writeFileSync('render-inputs.json',JSON.stringify(inputProps));
 for(const frame of [0,1,6,15,24,235,265,266,344,345]) {
  await renderStill({...options,inputProps,frame,output:path.join(__dirname,`frame-${frame}.png`)});
 }
 const customProps={...inputProps,fixedCta:{...inputProps.fixedCta,lines:['铭记历史','读懂来时的路']}};
 const customComposition=await selectComposition({serveUrl,id:'SyntheticDrawOn',browserExecutable,inputProps:customProps,logLevel:'error'});
 await renderStill({...options,composition:customComposition,inputProps:customProps,frame:345,output:path.join(__dirname,'custom-cta.png')});
 await renderMedia({...options,inputProps,codec:'h264',outputLocation:path.join(__dirname,'final.mp4'),concurrency:2});
 console.log('Remotion synthetic integration render complete');
})().catch(e=>{console.error(e);process.exit(1)});
''')
            process = subprocess.run([NODE,str(root/'run.cjs'),BROWSER,sys.executable], cwd=root,
                                     capture_output=True, text=True, timeout=240)
            self.assertEqual(process.returncode,0,process.stderr[-3000:]+process.stdout[-1000:])
            meta = json.loads(subprocess.check_output([draw.FFPROBE,'-v','error','-show_streams',
                                                      '-of','json',str(root/'final.mp4')]))
            video = meta['streams'][0]
            self.assertEqual((video['width'],video['height'],video['avg_frame_rate'],video['nb_frames']),
                             (1080,1920,'30/1','615'))
            rendered = {f:np.array(Image.open(root/f'frame-{f}.png').convert('RGB'))
                        for f in [0,1,6,15,24,235,265,266,344,345]}
            hand_areas = []
            for f in [0,1,6,15,24]:
                pixels = rendered[f]
                self.assertLessEqual(np.ptp(pixels[100].astype(int),axis=0).max(),1,
                    f"frame={f}, row colors={np.unique(pixels[100],axis=0).tolist()}")
                np.testing.assert_array_equal(pixels[1300:1330,80:1000],255)
                tip = track['frames'][f]
                red = (pixels[:,:,0]>240)&(pixels[:,:,1]<25)&(pixels[:,:,2]<25)
                yy,xx = np.where(red)
                self.assertGreater(len(xx),10)
                self.assertLess(abs(xx.mean()-tip['x']),2)
                self.assertLess(abs(yy.mean()-tip['y']),2)
                pink = np.max(abs(pixels.astype(int)-[224,175,140]),axis=2)<3
                hand_areas.append(pink.sum())
                self.assertLess(np.where(pink)[0].max(),1300)
                dark = np.max(pixels[:1200],axis=2)<90
                if f == 0:
                    self.assertFalse(dark.any())
                else:
                    iy,ix = np.where(dark)
                    self.assertGreater(len(ix),0)  # ink begins immediately
                    self.assertGreaterEqual(ix.min(),297)
                    self.assertLessEqual(ix.max(),653)
                    self.assertGreaterEqual(iy.min(),497)
                    self.assertLessEqual(iy.max(),803)
            self.assertLess(max(hand_areas)/min(hand_areas),1.02)
            # Holds hide the hand; every later active event also starts poised and visible.
            for f in [235,344,345]:
                pixels=rendered[f]
                self.assertFalse(((pixels[:,:,0]>240)&(pixels[:,:,1]<25)&(pixels[:,:,2]<25)).any())
            for f in [265,266]:
                pixels=rendered[f]
                self.assertTrue(((pixels[:,:,0]>240)&(pixels[:,:,1]<25)&(pixels[:,:,2]<25)).any())
            self.assertTrue((rendered[235][784,624]<90).all())
            self.assertTrue((rendered[265][784,624]>150).all())
            np.testing.assert_array_equal(rendered[345][100,100],[232,223,207])
            cta_center=rendered[345][760:1160,180:900]
            self.assertGreater(((cta_center[:,:,0]>220)&(cta_center[:,:,1]>220)&(cta_center[:,:,2]>220)).sum(),1000)
            custom_cta=np.array(Image.open(root/'custom-cta.png').convert('RGB'))
            self.assertGreater(np.any(custom_cta[760:1160]!=rendered[345][760:1160],axis=2).sum(),1000)
            np.testing.assert_array_equal(custom_cta[:700],rendered[345][:700])
            custom_center=custom_cta[760:1160,180:900]
            self.assertGreater(np.all(custom_center>220,axis=2).sum(),1000)
            # Inspect decoded MP4 too, not just lossless renderStill output.
            capture=cv2.VideoCapture(str(root/'final.mp4'))
            for f in [0,6,15,24]:
                capture.set(cv2.CAP_PROP_POS_FRAMES,f)
                ok,pixels=capture.read();self.assertTrue(ok)
                self.assertLessEqual(np.ptp(pixels[100,2:1078].astype(int),axis=0).max(),3)
            capture.release()
            if DELIVERY_OUTPUT is not None:
                DELIVERY_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run([draw.FFMPEG, '-y', '-v', 'error', '-i', str(root/'final.mp4'),
                    '-map', '0:v:0', '-c', 'copy', '-map_metadata', '-1', '-map_chapters', '-1',
                    '-metadata', 'encoder=', '-metadata', 'comment=',
                    '-metadata:s:v:0', 'encoder=', '-movflags', '+faststart', str(DELIVERY_OUTPUT)], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--output', type=Path, help='explicitly retain the synthetic test video')
    options, remaining = parser.parse_known_args()
    DELIVERY_OUTPUT = options.output
    unittest.main(argv=[sys.argv[0], *remaining])
