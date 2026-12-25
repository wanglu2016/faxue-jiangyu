# 脚本

在仓库根目录运行。需要 Python 3.10+，`pip install shapely numpy scipy pandas babel fonttools brotli cairocffi pyreadr`，以及 Node。

| 顺序 | 命令 | 做什么 |
|---|---|---|
| 1 | `python3 tools/parse.py` | 读 `data/` 里的文本，查重名、断线、年代倒置，算每丘田的大小，写 `data/cities.json`、`cities.csv`。加 `-v` 看统计 |
| 2 | `python3 tools/layout.py` | 划圩、切田、放字、求四至，写 `data/layout.json`，约半分钟 |
| 3 | `python3 tools/pack.py` | 合成 `assets/d-jiangyu.js` |
| 4 | `python3 tools/tiaowen.py <whthomas/china-laws 目录>` | 切条文、分口气、找引用 |
| 5 | `python3 tools/tongxing.py <数据目录>` | 十七条规则的年份，国家排格子。目录里要有 `untreaties/`、`mapping_un_treaties/`、`humanrights-treaties-ratification-status/`、`npm/node_modules/world-countries/`；另需从 V-Dem 的 `vdem.RData` 取出 `country_name,country_text_id,year,v2elsuffrage,v2elage` 存成 `/tmp/vd.csv` |
| 6 | `python3 tools/huajie.py` | 三十二样东西的地图 |
| 7 | `python3 tools/dutu.py` | 写 `dutu.html` |
| 8 | `python3 tools/pinzi.py <匯文明朝體.ttf> <hui.ttf>` | 拼出 12 个简体字 |
| 9 | `python3 tools/fonts.py <hui.ttf> <ZhuqueFangsong-Regular.ttf> <noto-cjk/Sans/SubsetOTF/SC>` | 按用字裁字体。改了文字就要重跑 |
| 10 | `python3 tools/zip.py` | 打离线包 |

身价的数字在 `assets/d-shenjia.js`，直接改。

## 加一丘田

在 `data/cities/` 对应的文件里加一行：

```
id|名|年|人或地|法系|种类|承|对|说明
```

法系：古 罗 普 中 教 国 他。种类：法 案 说 约 制。公元前写负数。“承”写它接着谁，用逗号隔开。“对”里写 `id` 是驳它，写 `!id` 是废了它；写一个比自己晚的 id 或一个年份，是自己到那时为止。然后跑 1、2、3、9、10。
