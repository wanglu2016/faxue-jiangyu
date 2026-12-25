"""按用字裁剪字体。用法：python3 tools/fonts.py <pinzi.py 的输出> <ZhuqueFangsong-Regular.ttf> <noto-cjk 的 Sans/SubsetOTF/SC 目录>
法条全文用朱雀仿宋，字多，单放；其余按网页里出现的字裁。"""
import sys, glob, os, subprocess, json, base64, zlib
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HW, ZQ, NO = sys.argv[1:4]; O = R + '/assets/fonts/'; os.makedirs(O, exist_ok=True)
rd = lambda f: open(f, encoding='utf8').read()
base = set(''.join(rd(f) for f in glob.glob(R + '/*.html') + [f for f in glob.glob(R + '/assets/*.js') if 'text' not in f])) | set(map(chr, range(32, 127))) | set('“”‘’—…·、。，；：？！（）《》〈〉％＋－×〇←→')
law = zlib.decompress(base64.b64decode(rd(R + '/assets/d-tiaowen-text.js')[12:-2]), -15).decode()
all_ = {c for c in base | set(law) if ord(c) > 31}; base = {c for c in base if ord(c) > 31}
F = [('Huiwen', 400, HW, 'hui', base - set('，。、；：？！“”‘’《》（）…—·〈〉')), ('Zhuque', 400, ZQ, 'fang', all_), *[('Noto Sans SC', w, f'{NO}/NotoSansSC-{n}.otf', f'sans-{w}', all_ if w == 400 else base) for w, n in ((400, 'Regular'), (500, 'Medium'), (700, 'Bold'))]]
css = []
for fam, w, src, out, cs in F:
    open('/tmp/u.txt', 'w', encoding='utf8').write(''.join(sorted(cs)))
    subprocess.run(['pyftsubset', src, '--text-file=/tmp/u.txt', '--flavor=woff2', f'--output-file={O}{out}.woff2', '--layout-features=kern,liga,locl,vert'], check=True)
    css.append(f'@font-face{{font-family:"{fam}";font-weight:{w};font-display:swap;src:url({out}.woff2) format("woff2")}}'); print(out, len(cs), os.path.getsize(f'{O}{out}.woff2') // 1000, 'KB')
open(O + 'fonts.css', 'w').write('\n'.join(css) + '\n')
