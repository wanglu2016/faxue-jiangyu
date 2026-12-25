"""打离线包：download/faxue-jiangyu-site.zip"""
import zipfile, os, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); os.makedirs('download', exist_ok=True)
Z = 'download/faxue-jiangyu-site.zip'
with zipfile.ZipFile(Z, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob('*.html')) + ['README.md', 'LICENSE'] + sorted(f for f in glob.glob('assets/**/*', recursive=True) if os.path.isfile(f)): z.write(f, 'faxue-jiangyu/' + f)
    z.writestr('faxue-jiangyu/使用说明.txt', '解压以后，双击 index.html 就能看，不用联网。\n请用较新的 Chrome、Edge、Safari 或 Firefox。\n')
print(os.path.getsize(Z) // 1000, 'KB')
