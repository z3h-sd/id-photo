# 证件照相纸排版（id_photo）

自包含包，整目录拷走即可用，不依赖本机其他路径。

| 文件 | 说明 |
| :--- | :--- |
| `id_photo.html` | 完整离线版（919 KB），双击即用；Bootstrap、图标字体、页面全部外链脚本已内联，无外链 |
| `id_photo_lite.html` | 瘦身离线版（240 KB），功能与完整版一致；Bootstrap 按用类裁剪、图标字体子集化、第三方 JS 压缩 |
| `id_photo_intl.html` | 中英双语版完整离线版（941 KB），比单语版多一套界面文案与语言切换按钮，排版内核同一份 |
| `id_photo_intl_lite.html` | 双语版瘦身离线版（262 KB） |
| `id_photo.py` | 排版算法命令行（V2.10.3），300 DPI 出图，严格校验与退出码 |
| `build_idphoto_full.py` | 从 `d:\z3hWeb\frontend\static` 重新打包，一次生成单语 + 双语两个完整版，输出到本目录 |
| `build_idphoto_lite.py` | 同上，一次生成 `id_photo_lite.html` 与 `id_photo_intl_lite.html` |
| `证件照相纸排版工具-需求方案文档-v3.0.md` | 需求基线：像素标准、7 种版式与张数、列网格、页面流程、换底色、导出打印，含 ASCII 布局示意图 |

## 常用命令

```text
python id_photo.py --help
python id_photo.py -s 6 -m mix_2x2in_9x1in --img1 1寸.jpg --img2 2寸.jpg --dry-run
python id_photo.py -s 6 -m mix_2x2in_9x1in --img1 1寸.jpg --img2 2寸.jpg -o 输出.jpg
python id_photo.py --export-layout-preview
python build_idphoto_full.py
python build_idphoto_lite.py
```

## 两条注意事项

1. `id_photo.py` 的编辑源在 `D:\zhh\python\id_photo.py`，两份内容当前一致；改任何一份都要同步另一份，否则会分叉。
2. 打包脚本读的是仓库源码 `d:\z3hWeb\frontend\static\js\V6\tools\id_photo.html`，改了页面要重新跑打包脚本，两个 html 才会跟上。