"""Build OrenCut's public catalog and one offline ZIP per component."""

import argparse
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED


root = Path(__file__).resolve().parent.parent
site = 'https://orenfang.github.io/orencut/'
release = 'studio-v0.2.0'
downloads = f'https://github.com/OrenFang/orencut/releases/download/{release}/'
shotcraft_ids = frozenset(str(ident) for ident in range(38, 50))


def entry(scene):
    ident = scene['id']
    counter = ident == '27'
    portrait = scene['portrait']
    local = scene.get('localOnly', False)
    return {
        'id': ident, 'title': scene['title'], 'group': scene['group'],
        'keywords': list(dict.fromkeys([source['label'] for source in scene['sources']] +
                                       [source['symbol'] for source in scene['sources']] + scene.get('keywords', []))),
        'width': scene.get('previewWidth', 540 if portrait else 960),
        'height': scene.get('previewHeight', 960 if portrait else 540),
        'fps': scene['fps'], 'frames': scene['frames'], 'durationSeconds': scene['seconds'],
        'mode': 'counter' if counter else 'clip', 'audio': False,
        'inputs': {
            'title': {'type': 'string', 'maxLength': 80, 'default': ''},
            **({'endValue': {'type': 'integer', 'minimum': 0, 'maximum': 9999, 'default': 1000},
                'unit': {'type': 'string', 'maxLength': 4, 'default': ''},
                'caption': {'type': 'string', 'maxLength': 42, 'default': ''}} if counter else
               {'position': {'type': 'string', 'enum': ['bottom', 'top', 'middle'], 'default': 'bottom'}}),
        },
        'previewPath': f'previews/{ident}.mp4', 'posterPath': f'previews/{ident}.jpg',
        **({'editPath': 'studio-assets/27-clean.mp4'} if counter else {}),
        'previewUrl': f'{"" if local else site}previews/{ident}.mp4',
        'studioUrl': f'{"" if local else site}studio.html?id={ident}',
        'downloadUrl': f'{"downloads/" if local else downloads}orencut-{ident}.zip',
        **({'localOnly': True} if local else {}),
        **({'sourceFormat': scene['sourceFormat']} if 'sourceFormat' in scene else {}),
        **({key: scene[key] for key in ('slug', 'styleKey', 'upstream', 'nativeWidth', 'nativeHeight')}
           if ident in shotcraft_ids and local else {}),
        **({key: scene[key] for key in ('slug', 'upstream', 'nativeWidth', 'nativeHeight')}
           if ident == '51' and local else {}),
    }


def append_chart_wall(bundle, name):
    prefix = f'{name}/Remotion'
    scene = root / 'src/scenes/34'
    for filename in ('ChartWall.tsx', 'ChartArt.tsx', 'motion.mjs', 'wall-poses.json', 'index.tsx'):
        bundle.write(scene / filename, f'{prefix}/src/scenes/34/{filename}')
    for filename in ('presenter.mp4', 'presenter-wall-tail.mp4', 'presenter-return.mp4'):
        path = f'public/chart-wall-34/{filename}'
        bundle.write(root / path, f'{prefix}/{path}')
    package = json.loads((root / 'package.json').read_text())
    package['scripts'] = {'studio': package['scripts']['studio:34'], 'render': package['scripts']['render:34'], 'typecheck': 'tsc --noEmit'}
    bundle.writestr(f'{prefix}/package.json', json.dumps(package, indent=2) + '\n')
    for filename in ('package-lock.json', 'tsconfig.json'):
        bundle.write(root / filename, f'{prefix}/{filename}')
    bundle.write(scene / 'README.md', f'{prefix}/README.md')


def append_chart_suite(bundle, name):
    prefix = f'{name}/Remotion'
    scene = root / 'src/scenes/36'
    for filename in ('ChartSuite.tsx', 'chart-art.mjs', 'index.tsx'):
        bundle.write(scene / filename, f'{prefix}/src/{filename}')
    package = json.loads((root / 'package.json').read_text())
    package['scripts'] = {
        'studio': 'remotion studio src/index.tsx --host 127.0.0.1',
        'render': 'remotion render src/index.tsx --muted',
        'typecheck': 'tsc --noEmit',
    }
    bundle.writestr(f'{prefix}/package.json', json.dumps(package, indent=2) + '\n')
    for filename in ('package-lock.json', 'tsconfig.json'):
        bundle.write(root / filename, f'{prefix}/{filename}')
    bundle.write(scene / 'README.md', f'{prefix}/README.md')


def append_visual_reference(bundle, name):
    prefix = f'{name}/Remotion'
    scene = 'src/scenes/37'
    for filename in ('VisualReference.tsx', 'index.tsx', 'timeline.mjs', 'sourceFidelity.mjs', 'manifest.json'):
        path = f'{scene}/{filename}'
        bundle.write(root / path, f'{prefix}/{path}')
    bundle.write(root / scene / 'README.md', f'{prefix}/README.md')
    manifest = json.loads((root / scene / 'manifest.json').read_text())
    for track in [*manifest['tracks'], manifest['audio']]:
        filename = track['file']
        if filename != Path(filename).name:
            raise ValueError('Invalid original-material asset filename')
        path = f'public/visual-reference-37/{filename}'
        bundle.write(root / path, f'{prefix}/{path}')
    package = json.loads((root / 'package.json').read_text())
    package['scripts'] = {'studio': package['scripts']['studio:37'], 'render': package['scripts']['render:37'], 'typecheck': 'tsc --noEmit'}
    bundle.writestr(f'{prefix}/package.json', json.dumps(package, indent=2) + '\n')
    for filename in ('package-lock.json', 'tsconfig.json'):
        bundle.write(root / filename, f'{prefix}/{filename}')


def append_persuasion_data_wall(bundle, name):
    prefix = f'{name}/Remotion'
    scene = Path('src/scenes/50')
    for filename in ('Dashboard.tsx', 'ReferencePlates.tsx', 'data-cells.ts', 'frame-data.ts', 'index.tsx', 'plates.json', 'timeline.json'):
        path = scene / filename
        bundle.write(root / path, f'{prefix}/{path}')
    bundle.write(root / scene / 'README.md', f'{prefix}/README.md')

    plates = json.loads((root / scene / 'plates.json').read_text())
    filenames = {plate[4] for frame in plates for plate in frame.values()}
    for filename in ('native-ai-host.png', 'host-stage.png', 'host-provenance.json'):
        path = Path('public/data-wall-50') / filename
        bundle.write(root / path, f'{prefix}/{path}', compress_type=ZIP_STORED)
    for filename in sorted(filenames):
        relative = Path(filename)
        if relative.is_absolute() or '..' in relative.parts or relative.suffix != '.png':
            raise ValueError(f'Invalid data wall plate: {filename}')
        path = Path('public/data-wall-50') / relative
        bundle.write(root / path, f'{prefix}/{path}', compress_type=ZIP_STORED)

    package = json.loads((root / 'package.json').read_text())
    package['scripts'] = {'studio': package['scripts']['studio:50'], 'render': package['scripts']['render:50'], 'typecheck': 'tsc --noEmit'}
    bundle.writestr(f'{prefix}/package.json', json.dumps(package, indent=2) + '\n')
    for filename in ('package-lock.json', 'tsconfig.json'):
        bundle.write(root / filename, f'{prefix}/{filename}')


def append_shotcraft(bundle, name, ident):
    """Pack the exact local scene, its editable inputs, and scoped media only."""
    project = f'{name}/Remotion'
    scene = Path('src/scenes') / ident
    scene_root = root / scene
    allowed = {'.tsx', '.ts', '.json', '.txt', '.md', '.mjs'}
    for path in sorted(scene_root.rglob('*')):
        if not path.is_file():
            continue
        if path.is_symlink() or path.suffix not in allowed or any(part.startswith('.') for part in path.relative_to(scene_root).parts):
            raise ValueError(f'Unexpected Shotcraft source: {path}')
        bundle.write(path, f'{project}/{path.relative_to(root).as_posix()}')
    public = root / 'public' / f'shotcraft-{ident}'
    for path in sorted(public.rglob('*')):
        if not path.is_file():
            continue
        if path.is_symlink() or path.suffix.lower() not in {'.png', '.jpg', '.jpeg', '.webp', '.svg'} or any(part.startswith('.') for part in path.relative_to(public).parts):
            raise ValueError(f'Unexpected Shotcraft texture: {path}')
        bundle.write(path, f'{project}/{path.relative_to(root).as_posix()}')
    package = json.loads((root / 'package.json').read_text())
    package['scripts'] = {
        'studio': f'remotion studio {scene}/index.tsx --host 127.0.0.1',
        'render': f'remotion render {scene}/index.tsx --muted',
        'still': f'remotion still {scene}/index.tsx',
        'typecheck': 'tsc --noEmit',
    }
    bundle.writestr(f'{project}/package.json', json.dumps(package, indent=2) + '\n')
    for filename in ('package-lock.json', 'tsconfig.json'):
        bundle.write(root / filename, f'{project}/{filename}')
    bundle.write(scene_root / 'README.md', f'{project}/README.md')


def append_split_compare_slider(bundle, name):
    """Pack the licensed, local-only TalkCraft example and its full edit project."""
    project = f'{name}/Remotion'
    scene = Path('src/scenes/51')
    for filename in ('SplitCompareSlider.tsx', 'split-compare-slider.tsx', 'index.tsx',
                     'example-props.json', 'upstream.json', 'TALKCRAFT-LICENSE.txt', 'TALKCRAFT-RECIPE.md', 'README.md'):
        path = scene / filename
        bundle.write(root / path, f'{project}/{path.as_posix()}')
    image = 'public/talkcraft-51/p-1043.jpg'
    bundle.write(root / image, f'{project}/{image}')
    package = json.loads((root / 'package.json').read_text())
    package['scripts'] = {kind: package['scripts'][f'{kind}:51'] for kind in ('studio', 'render', 'still')}
    package['scripts']['typecheck'] = 'tsc --noEmit'
    bundle.writestr(f'{project}/package.json', json.dumps(package, indent=2) + '\n')
    for filename in ('package-lock.json', 'tsconfig.json'):
        bundle.write(root / filename, f'{project}/{filename}')
    bundle.write(root / scene / 'README.md', f'{project}/README.md')


def build_pack(data, target, html, assets):
    name = f'orencut-{data["id"]}'
    packed = {'component': data}
    for key in ('preview', 'poster', 'edit'):
        if location := data.get(f'{key}Path'):
            packed[key] = b64encode((root / location).read_bytes()).decode('ascii')
    asset_script = 'globalThis.OrenCutPackage = ' + json.dumps(packed, ensure_ascii=False, separators=(',', ':')) + ';\n'
    info = ('OrenCut Studio\n\n在新版桌面 Chrome 或 Edge 中打开 index.html。\n'
            '点击播放预览。填写标题后可导出静音 MP4。留空直接导出原版画面。\n'
            '此包包含组件画面和浏览器运行代码。先解压整个 ZIP，再打开 index.html。\n')
    with ZipFile(target / f'{name}.zip', 'w', compression=ZIP_DEFLATED, compresslevel=5) as bundle:
        bundle.writestr(f'{name}/index.html', html)
        bundle.writestr(f'{name}/studio-data.js', asset_script)
        bundle.writestr(f'{name}/component.json', json.dumps({'entry': 'index.html', **data}, ensure_ascii=False, indent=2))
        bundle.writestr(f'{name}/README.txt', info)
        for path in assets:
            bundle.write(path, Path(name) / path.relative_to(root))
        if data.get('sourceFormat') == 'remotion-react':
            scene = root / 'src/scenes' / data['id']
            for filename in ('ChartCards.tsx', 'ChartArt.tsx', 'motion.ts', 'index.tsx'):
                bundle.write(scene / filename, f'{name}/Remotion/src/{filename}')
            bundle.write(scene / 'README.md', f'{name}/Remotion/README.md')
            package = json.loads((root / 'package.json').read_text())
            package['scripts'] = {'studio': 'remotion studio src/index.tsx --host 127.0.0.1',
                                  'render': 'remotion render src/index.tsx --muted', 'typecheck': 'tsc --noEmit'}
            bundle.writestr(f'{name}/Remotion/package.json', json.dumps(package, indent=2) + '\n')
            for filename in ('package-lock.json', 'tsconfig.json'):
                bundle.write(root / filename, f'{name}/Remotion/{filename}')
        if data.get('sourceFormat') == 'remotion-project' and data['id'] == '34':
            append_chart_wall(bundle, name)
        if data.get('sourceFormat') == 'remotion-project' and data['id'] == '36':
            append_chart_suite(bundle, name)
        if data.get('sourceFormat') == 'remotion-project' and data['id'] == '37' and data.get('localOnly'):
            append_visual_reference(bundle, name)
        if data['id'] == '50':
            if not data.get('localOnly') or data.get('sourceFormat') != 'remotion-project':
                raise ValueError('The source-faithful data wall pack is local only')
            append_persuasion_data_wall(bundle, name)
        if data['id'] in shotcraft_ids:
            if not data.get('localOnly') or data.get('sourceFormat') != 'remotion-project':
                raise ValueError('Local Shotcraft pack cannot be published')
            append_shotcraft(bundle, name, data['id'])
        if data['id'] == '51':
            if not data.get('localOnly') or data.get('sourceFormat') != 'remotion-project':
                raise ValueError('The TalkCraft split compare source is local only')
            append_split_compare_slider(bundle, name)
    with ZipFile(target / f'{name}.zip') as bundle:
        if bundle.testzip() is not None:
            raise ValueError(f'Invalid component ZIP: {name}')
    return name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', type=Path, help='directory for component ZIPs')
    parser.add_argument('--catalog-only', action='store_true')
    parser.add_argument('--only', help='emit only one component ZIP, without changing other ZIPs')
    args = parser.parse_args()
    rows = json.loads((root / 'src/catalog.json').read_text())
    components = [entry(row) for row in sorted(rows, key=lambda row: row['id'])]
    if not components or len({row['id'] for row in components}) != len(components):
        raise ValueError('Invalid component catalog: empty or duplicate IDs')
    public = [row for row in components if not row.get('localOnly') and row['id'] not in shotcraft_ids and row['id'] != '51']
    packages = public if args.only is None else [row for row in components if row['id'] == args.only]
    if not packages:
        parser.error(f'unknown component ID: {args.only}')
    target = args.target.resolve()
    if target == root:
        parser.error('select a separate build directory; the live catalog will not be overwritten')
    target.mkdir(parents=True, exist_ok=True)
    if args.only is None:
        catalog = {'schemaVersion': 1, 'name': 'OrenCut Studio', 'release': release, 'components': public}
        (target / 'catalog.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n')
    if args.catalog_only:
        return

    page = (root / 'studio.html').read_text()
    html = page.replace('<!-- standalone data -->', '<script defer src="studio-data.js"></script>')
    asset_names = ['studio.css', 'studio.js', 'renderer.js', 'mediabunny.js', 'MEDIABUNNY-LICENSE.txt', 'THIRD-PARTY.md']
    assets = [root / 'studio-assets' / name for name in asset_names] + [root / 'LICENSE', root / 'NOTICE']
    with ThreadPoolExecutor(max_workers=3) as pool:
        for name in pool.map(lambda row: build_pack(row, args.target, html, assets), packages):
            print(name, flush=True)


if __name__ == '__main__':
    main()
