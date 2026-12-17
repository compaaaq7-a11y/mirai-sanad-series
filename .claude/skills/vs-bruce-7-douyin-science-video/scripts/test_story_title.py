"""Mechanical tests for real-font editorial headers; all artifacts are temporary."""
import os
from pathlib import Path
import copy
import json
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image, ImageFont

import story_title as title

FONT=os.environ.get('WAWATI_FONT', 'WawaSC-Regular.otf')


def manifest(text='测试标题'):
    return {'canvas':{'width':1080,'height':1920,'fps':30},
            'annotationFontFile':FONT,'confirmedTitle':{'text':text},
            'comicPanels':[{'id':'one','startFrame':0,'endFrame':12,'presentation':'static','staticKind':'image','file':'paper.png'},
                           {'id':'two','startFrame':12,'endFrame':24,'presentation':'static','staticKind':'image','file':'paper2.png'},
                           {'id':'cta','startFrame':24,'endFrame':54,'presentation':'static','staticKind':'fixed-cta'}]}


def install(root, m, lines=None):
    config,image=title.prepare_header_title(m,root,lines)
    path=root/config['layerFile'];path.parent.mkdir(parents=True,exist_ok=True);image.save(path)
    m['headerTitle']=config
    return config,image


class HeaderTitleTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='story-title-test-')
        self.root=Path(self.temp.name)

    def tearDown(self):self.temp.cleanup()

    def test_single_line_actual_alpha_centered_and_bottom_aligned(self):
        m=manifest();config,image=install(self.root,m)
        self.assertEqual(title.validate_header_title(m,self.root),config)
        bbox=image.getchannel('A').getbbox()
        self.assertGreaterEqual(bbox[0],80);self.assertLessEqual(bbox[2],1000)
        self.assertGreaterEqual(bbox[1],32);self.assertEqual(bbox[3],172)
        self.assertLessEqual(abs((bbox[0]+bbox[2])/2-540),.5)
        self.assertEqual(config['fontSize'],72)
        self.assertEqual(config['safeRect'],[80,32,920,144])
        self.assertEqual(len(config['lineLayouts']),1)
        a=np.asarray(image)
        self.assertTrue((a[:,:,3]==0).any());self.assertTrue((a[:,:,3]>0).any())
        np.testing.assert_array_equal(np.unique(a[a[:,:,3]>0,:3],axis=0),[[179,74,66]])

    def test_long_title_shrinks_to_largest_single_line_font(self):
        text='这三款AI工具，到底有啥区别？'
        config,image=install(self.root,manifest(text))
        self.assertEqual(config['lines'],[text])
        self.assertLess(config['fontSize'],72)
        self.assertLessEqual(config['visibleRect'][2],920)
        self.assertGreater(title._line_pixels(text,ImageFont.truetype(FONT,config['fontSize']+1)).width,920)
        self.assertEqual(image.getchannel('A').getbbox()[3],172)

    def test_wrapping_changed_text_and_unreadably_long_title_are_rejected(self):
        for lines in (['测试','标题'],['测试标提'],['测','试','标题']):
            with self.subTest(lines=lines):
                with self.assertRaisesRegex(ValueError,'只允许单行'):
                    title.prepare_header_title(manifest(),self.root,lines)
        with self.assertRaisesRegex(ValueError,'44px 仍无法单行'):
            title.prepare_header_title(manifest('M'*80),self.root)

    def test_stored_legacy_two_lines_still_validate(self):
        m=manifest('为什么同样的历史承诺会有不同结果')
        legacy,image=title.prepare_header_title(m,self.root,['为什么同样的历史承诺','会有不同结果'],layout_version=1)
        path=self.root/legacy['layerFile']
        path.parent.mkdir(parents=True)
        image.save(path)
        m['headerTitle']=legacy
        self.assertEqual(title.validate_header_title(m,self.root),legacy)
        self.assertEqual(title.header_content_top(legacy),252)

    def test_title_characters_and_length_are_preserved(self):
        for text in ['', ' 测试', '测试\n标题','测试\u200b标题','测'*21]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):title.confirmed_title(manifest(text))
        self.assertEqual(title.confirmed_title(manifest('测试9次？')),'测试9次？')

    def test_real_font_identity_and_missing_glyph_are_rejected(self):
        m=manifest();m['annotationFontFile']='non-Wawati-fixture.ttf'
        # A collection file without a selected face is also not a valid Wawati source.
        with self.assertRaises(Exception):title.prepare_header_title(m,self.root)
        with self.assertRaisesRegex(ValueError,'缺字'):title.prepare_header_title(manifest('测试🫠'),self.root)

    def test_stale_layer_pixels_text_layout_style_or_frame_are_rejected(self):
        original=manifest();config,image=install(self.root,original)
        for change in [('endFrame',25),('startFrame',1),('fontSize',70),('fill','#FFFFFF'),('center',[541,126]),('lines',['测试标提']),('bottomInsetPx',0),('contentTopBoundary',195)]:
            m=copy.deepcopy(original);m['headerTitle'][change[0]]=change[1]
            with self.subTest(change=change):
                with self.assertRaises(ValueError):title.validate_header_title(m,self.root)
        m=copy.deepcopy(original);m['confirmedTitle']['text']='更换标题'
        with self.assertRaisesRegex(ValueError,'逐字'):title.validate_header_title(m,self.root)
        image.putpixel((540,126),(0,0,0,255));image.save(self.root/config['layerFile'])
        with self.assertRaisesRegex(ValueError,'精确等于'):title.validate_header_title(original,self.root)

    def test_invalid_cta_canvas_and_layer_path_are_rejected(self):
        for kind in ['no-cta','two-ctas','bad-start','wrong-canvas','outside-layer']:
            m=manifest();kwargs={}
            if kind=='no-cta':m['comicPanels']=[]
            elif kind=='two-ctas':m['comicPanels'].append(copy.deepcopy(m['comicPanels'][-1]))
            elif kind=='bad-start':m['comicPanels'][-1]['startFrame']=0
            elif kind=='wrong-canvas':m['canvas']['width']=720
            elif kind=='outside-layer':kwargs['layer_file']='../header.png'
            with self.subTest(kind=kind):
                with self.assertRaises(ValueError):title.prepare_header_title(m,self.root,**kwargs)

    def test_legacy_absence_is_noop_and_partial_configuration_rejected(self):
        legacy={};image=Image.new('RGB',(1080,1920),'#E8DFCF')
        self.assertIsNone(title.validate_header_title(legacy,self.root))
        np.testing.assert_array_equal(np.asarray(title.overlay_header(image,legacy,self.root,0).convert('RGB')),np.asarray(image))
        with self.assertRaises(ValueError):title.validate_header_title({'confirmedTitle':{'text':'测试'}},self.root)
        with self.assertRaises(ValueError):title.validate_header_title({'headerTitle':{}},self.root)

    def test_global_frames_keep_header_across_cut_and_silence_then_hide_at_cta(self):
        m=manifest();config,_=install(self.root,m)
        blank=Image.new('RGBA',(1080,1920),'#E8DFCF')
        expected=np.asarray(title.overlay_header(blank,m,self.root,0))
        self.assertFalse(title.title_visible_at(config,-1))
        for frame in [0,1,6,11,12,18,23]:
            with self.subTest(frame=frame):
                self.assertTrue(title.title_visible_at(config,frame))
                np.testing.assert_array_equal(np.asarray(title.overlay_header(blank,m,self.root,frame)),expected)
        for frame in [24,25,53]:
            self.assertFalse(title.title_visible_at(config,frame))
            np.testing.assert_array_equal(np.asarray(title.overlay_header(blank,m,self.root,frame)),np.asarray(blank))

    def test_knowledge_and_annotation_pixels_must_stay_below_header_zone(self):
        m=manifest();install(self.root,m)
        ink=np.zeros((1920,1080),bool);tone=ink.copy();owned=np.ones_like(ink)
        sources={'subject':(None,ink,tone)}
        title.validate_header_content_clearance(m,sources,[owned],{})
        ink[195,500]=True
        with self.assertRaisesRegex(ValueError,'正文知识'):title.validate_header_content_clearance(m,sources,[owned],{})
        ink[195,500]=False;ink[196,500]=True
        title.validate_header_content_clearance(m,sources,[owned],{})
        layer=np.zeros((1920,1080,4),np.uint8);layer[195,600,3]=255
        with self.assertRaisesRegex(ValueError,'知识标注'):title.validate_header_content_clearance(m,sources,[owned],{'name':(layer,[],0)})
        title.validate_header_content_clearance({},sources,[owned],{'name':(layer,[],0)})

    def test_caption_overlay_cli_shares_header_pixels_and_requires_paired_flags(self):
        m=manifest();install(self.root,m)
        assets=self.root/'assets';mp=assets/'manifest.json';mp.write_text(json.dumps(m))
        base=self.root/'base.png';Image.new('RGB',(1080,1920),'#E8DFCF').save(base)
        font=ImageFont.truetype(FONT,76);bbox=font.getbbox('测试字幕',stroke_width=2)
        captions={'textStyles':{'body':{'fontFile':FONT,'fill':'#FFFFFF','strokeColor':'#000000','strokeWidth':4,'background':None,'shadow':'none'}},
                  'cues':[{'id':'c1','text':'测试字幕','fontSize':76,'style':'body','measuredWidthPx':bbox[2]-bbox[0],'measuredHeightPx':bbox[3]-bbox[1],'maxWidth':920,'x':540,'y':1420}]}
        cp=self.root/'captions.json';cp.write_text(json.dumps(captions));out=self.root/'completion.png'
        script=Path(__file__).with_name('render_caption_overlay.py')
        command=[sys.executable,str(script),str(cp),str(base),'c1',str(out),'--manifest',str(mp)]
        missing=subprocess.run(command,capture_output=True,text=True)
        self.assertNotEqual(missing.returncode,0);self.assertIn('成对',missing.stderr)
        subprocess.run(command+['--frame','0'],check=True,capture_output=True)
        expected=title.overlay_header(Image.open(base),m,self.root,0).convert('RGB')
        np.testing.assert_array_equal(np.asarray(Image.open(out))[:252],np.asarray(expected)[:252])
        subprocess.run(command+['--frame','24'],check=True,capture_output=True)
        np.testing.assert_array_equal(np.asarray(Image.open(out))[:252],np.asarray(Image.open(base))[:252])


if __name__=='__main__':unittest.main()
