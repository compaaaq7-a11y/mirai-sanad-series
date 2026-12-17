"""Short real-Remotion fixture: first-frame header, cut/silence, CTA and legacy."""
import os
from pathlib import Path
import json
import shutil
import subprocess
import tempfile
import unittest

import numpy as np
from PIL import Image, ImageDraw

import story_title as title
from production_choices import DEFAULT_CTA_LINES
from test_story_title import manifest, install

WORKSPACE=Path(os.environ.get('REMOTION_PROJECT', '.')).resolve()
NODE=os.environ.get('SKILL_NODE', 'node')
BROWSER=os.environ.get('REMOTION_BROWSER', '')


class RealRemotionHeaderTests(unittest.TestCase):
    def test_actual_component_shares_exact_rgba_header_over_cut_silent_hold_and_cta(self):
        with tempfile.TemporaryDirectory(prefix='story-title-remotion-') as directory:
            root=Path(directory);public=root/'public';public.mkdir()
            (root/'node_modules').symlink_to(WORKSPACE/'node_modules',target_is_directory=True)
            templates=Path(__file__).resolve().parents[1]/'assets/draw-on'
            for path in templates.glob('*.ts*'):shutil.copy2(path,root/path.name)
            m=manifest();config,_=install(public,m)
            for name,color in [('paper.png','#375866'),('paper2.png','#B34A42')]:
                image=Image.new('RGB',(1080,1920),'#E8DFCF')
                ImageDraw.Draw(image).rectangle((100,500,300,700),fill=color);image.save(public/name)
            data={'panels':m['comicPanels'],'headerTitle':config,'fixedCta':{'lines':DEFAULT_CTA_LINES,'fontFamily':'Wawati SC','fill':'#FFFFFF','stroke':'#000000','strokeWidth':4,'center':[540,960],'minDurationFrames':30}}
            (root/'inputs.json').write_text(json.dumps(data,ensure_ascii=False))
            (root/'entry.tsx').write_text('''
import React from 'react';
import {AbsoluteFill, Composition, registerRoot} from 'remotion';
import {ComicDrawOnSequence} from './ComicDrawOnSequence';
import {headerTitleVisibleAt, type HeaderTitle, type Panel, type FixedCta} from './draw-on-geometry';
import data from './inputs.json';
const Scene:React.FC<{headerTitle?:HeaderTitle}>=({headerTitle})=><AbsoluteFill style={{backgroundColor:'#E8DFCF'}}>
 <ComicDrawOnSequence panels={data.panels as Panel[]} tracks={{}} fixedCta={data.fixedCta as FixedCta} headerTitle={headerTitle}/>
</AbsoluteFill>;
const defaultProps={headerTitle:data.headerTitle as HeaderTitle};
if (!headerTitleVisibleAt(defaultProps.headerTitle,0) || headerTitleVisibleAt(defaultProps.headerTitle,24) || headerTitleVisibleAt(undefined,0)) throw new Error('header time API failed');
registerRoot(()=><>
 <Composition id="TitleFixture" component={Scene} defaultProps={defaultProps} width={1080} height={1920} fps={30} durationInFrames={54}/>
 <Composition id="LegacyTitleFixture" component={Scene} defaultProps={{}} width={1080} height={1920} fps={30} durationInFrames={54}/>
</>);
''')
            (root/'run.cjs').write_text('''
const {bundle}=require('@remotion/bundler');
const {selectComposition,renderStill}=require('@remotion/renderer');
const ts=require('typescript');const path=require('node:path');
(async()=>{
 const program=ts.createProgram(['entry.tsx','ComicDrawOnSequence.tsx','draw-on-geometry.ts'],{target:ts.ScriptTarget.ES2020,module:ts.ModuleKind.CommonJS,moduleResolution:ts.ModuleResolutionKind.NodeJs,jsx:ts.JsxEmit.ReactJSX,esModuleInterop:true,resolveJsonModule:true,strict:true,skipLibCheck:true,noEmit:true});
 const errors=ts.getPreEmitDiagnostics(program);
 if(errors.length)throw new Error(ts.formatDiagnosticsWithColorAndContext(errors,{getCurrentDirectory:()=>__dirname,getCanonicalFileName:f=>f,getNewLine:()=>"\\n"}));
 const browserExecutable=process.argv[2];
 const serveUrl=await bundle({entryPoint:path.join(__dirname,'entry.tsx'),publicDir:path.join(__dirname,'public'),outDir:path.join(__dirname,'bundle')});
 const composition=await selectComposition({serveUrl,id:'TitleFixture',browserExecutable,logLevel:'error'});
 for(const frame of [0,3,6,11,12,18,23,24,25])await renderStill({serveUrl,composition,browserExecutable,logLevel:'error',frame,output:path.join(__dirname,`frame-${frame}.png`)});
 const legacy=await selectComposition({serveUrl,id:'LegacyTitleFixture',browserExecutable,logLevel:'error'});
 await renderStill({serveUrl,composition:legacy,browserExecutable,logLevel:'error',frame:0,output:path.join(__dirname,'legacy.png')});
})().catch(e=>{console.error(e);process.exit(1)});
''')
            result=subprocess.run([NODE,str(root/'run.cjs'),str(BROWSER)],cwd=root,capture_output=True,text=True,timeout=180)
            self.assertEqual(result.returncode,0,result.stderr[-5000:]+result.stdout[-1000:])
            blank=Image.new('RGB',(1080,1920),'#E8DFCF')
            expected=np.asarray(title.overlay_header(blank,m,public,0).convert('RGB'))[:252]
            for frame in [0,3,6,11,12,18,23]:
                rendered=np.asarray(Image.open(root/f'frame-{frame}.png').convert('RGB'))
                self.assertLessEqual(np.abs(rendered[:252].astype(int)-expected.astype(int)).max(),1,frame)
            before=np.asarray(Image.open(root/'frame-11.png').convert('RGB'))
            after=np.asarray(Image.open(root/'frame-12.png').convert('RGB'))
            self.assertFalse(np.array_equal(before[500:701,100:301],after[500:701,100:301]))
            for name in ['frame-24.png','frame-25.png','legacy.png']:
                rendered=np.asarray(Image.open(root/name).convert('RGB'))
                np.testing.assert_array_equal(rendered[:252],np.asarray(blank)[:252],name)


if __name__=='__main__':unittest.main()
