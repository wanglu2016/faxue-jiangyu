"""六个页面共用的外壳"""
NAV=[('index.html','疆域'),('shenjia.html','身价'),('tiaowen.html','条文'),('tongxing.html','通行'),('huajie.html','划界'),('dutu.html','读图')]
def page(f,title,desc,cls,main,scripts,img='preview.jpg'):
    nav=''.join(f'<a href="{a}"{" aria-current=\"page\"" if a==f else ""}>{b}</a>' for a,b in NAV)
    t='法学疆域图' if f=='index.html' else title+'｜法学疆域图'
    s=''.join(f'<script src="assets/{x}"></script>' for x in scripts)
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title>
<meta name="description" content="{desc}"><meta property="og:title" content="{t}"><meta property="og:description" content="{desc}"><meta property="og:image" content="https://wanglu2016.github.io/faxue-jiangyu/assets/{img}"><link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/fonts/fonts.css"><link rel="stylesheet" href="assets/site.css"></head>
<body class="{cls}"><header class="top"><h1><a href="index.html">法学疆域图</a></h1><nav>{nav}</nav><a class="src" href="https://github.com/wanglu2016/faxue-jiangyu">源码与数据</a></header>
{main}
{s}</body></html>
'''
