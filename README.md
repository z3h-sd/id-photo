# 证件照相纸排版（id-photo）

**中文** | [English](README_en.md)

把标准 1 寸 / 2 寸证件照拼版到 5 寸（127×89mm）或 6 寸（152×102mm）相纸，300 DPI、页边距 0，冲印店拿图即可出片。

两种用法：**网页版**（单文件、离线可用、拖进浏览器就能跑）和 **命令行排版算法**（`id_photo.py`，适合批量或自动化）。

**电脑、平板、手机都能用**：同一个 HTML 文件，电脑端双栏并排，手机端自动收成单列，功能一个不少，不需要装 App。

## 在线使用

| 入口 | 地址 | 说明 |
| :--- | :--- | :--- |
| GitHub Pages | <https://z3h-sd.github.io/id-photo/> | 本仓库 `docs/index.html` 发布 |
| Trae 托管镜像 | <https://37la2w7s5yld4tz0nru.traesite.cn/> | 同一份页面 |
| 作者博客 | <https://blog.csdn.net/z3h> | 版本更新与使用说明 |

源码仓库：

| 平台 | 地址 | 说明 |
| :--- | :--- | :--- |
| GitHub | <https://github.com/z3h-sd/id-photo/> | 原仓库，Pages 由此发布 |
| Gitee | <https://gitee.com/z3h/id-photo> | 国内镜像，访问更快 |
| GitCode | <https://gitcode.com/z3h/id-photo> | 国内镜像（AtomGit），由 GitHub 自动同步 |

```text
git clone https://github.com/z3h-sd/id-photo.git
# 或
git clone https://gitee.com/z3h/id-photo.git
git clone https://gitcode.com/z3h/id-photo.git
```

网页版全程在浏览器内存里处理照片，**不上传任何服务器**，断网也能用。

## 界面预览

电脑端（左边选照片、裁剪，右边相纸与模板实时预览）：

![电脑端界面](docs/screenshot-desktop-zh.jpg)

手机端（窄屏自动单列，控件重新排布，竖着就能操作完）：

| 选照片与裁剪 | 相纸、模板与预览 |
| :---: | :---: |
| ![手机端 · 选择与裁剪](docs/screenshot-mobile-crop.jpg) | ![手机端 · 预览与保存](docs/screenshot-mobile-preview.jpg) |

## 网页版能做什么

- **相纸**：5 寸横版（127×89mm）/ 6 寸横版（152×102mm）
- **7 种排版**：全 1 寸正放 / 横放、全 2 寸、以及 4 种 1 寸 2 寸混排（见下方版式表）
- **裁剪**：1 寸 295×413、2 寸 413×579，带比例锁定与人脸辅助线
- **换底色**：原色 / 白底 / 蓝底 / 红底，只替换接近边框主色的背景，不做人像分割，渐变墙也能换
- **导出**：300 DPI JPG；或按相纸实际尺寸直接打印
- **双语界面**：中英切换（`id_photo_intl*` 系列）
- **多端适配**：电脑、平板、手机同一份文件，窄屏自动收成单列

## 目录说明

| 文件 | 大小 | 说明 |
| :--- | ---: | :--- |
| `id_photo_intl.html` | 953 KB | 完整版（中英双语）。Bootstrap、图标字体、全部脚本内联，双击即用，零外链 |
| `id_photo_intl_lite.html` | 265 KB | 瘦身版（中英双语）。功能与完整版一致，Bootstrap 按用类裁剪、图标字体子集化、第三方 JS 压缩 |
| `docs/index.html` | 267 KB | GitHub Pages 发布页，从瘦身双语版复制而来（当前与 lite 文件有差异，更新页面后需重新覆盖） |
| `docs/screenshot-*.jpg` | 2.6 MB | 界面截图：电脑端（中 / 英）与手机端两屏，供 README 引用 |
| `id_photo.py` | 23 KB | 命令行排版算法 V2.10.3，300 DPI 出图，严格校验 + 退出码 |
| `证件照相纸排版工具-需求方案文档-v3.0.md` | 29 KB | 需求基线：像素标准、7 种版式与张数、列网格、页面流程、换底色、导出打印，含 ASCII 布局图 |
| `README_en.md` | 7.4 KB | 本 README 的英文版 |
| `LICENSE` | — | MIT |

完整版与瘦身版**功能完全一致**，只是打包方式不同：机器性能弱或想更快打开时用瘦身版。

## 网页版使用

1. 打开 `id_photo_intl_lite.html`（或完整版），点「上传照片」，也可以先点「载入示例照片」试手感
2. 裁剪 1 寸、2 寸（需要的版式才要裁；混排版式两个都要）
3. 选相纸尺寸与排版模板，右侧实时预览张数与像素
4. 需要时切底色
5. 「保存 JPG」或「打印」

**打印只有一个坑**：打印对话框里纸张要选 4×6（6 寸）/ 5 寸对应规格，缩放选「实际大小 / 100%」，否则浏览器会再缩放一次，成品尺寸就不对了。

## 命令行使用

依赖 Python 3 与 Pillow。

```text
python id_photo.py --help

# 先算坐标做校验，不生成图片
python id_photo.py -s 6 -m mix_2x2in_9x1in --img1 1寸.jpg --img2 2寸.jpg --dry-run

# 正式出图
python id_photo.py -s 6 -m mix_2x2in_9x1in --img1 1寸.jpg --img2 2寸.jpg -o 输出.jpg

# 批量导出全部版式预览图（5寸_模式名.png / 6寸_模式名.png）
python id_photo.py --export-layout-preview
```

输入图必须是标准像素：1 寸 295×413、2 寸 413×579（±2 px 容差），支持 JPG / PNG / BMP / TIFF。

| 参数 | 说明 |
| :--- | :--- |
| `--img1 PATH` | 1 寸照片（295×413） |
| `--img2 PATH` | 2 寸照片（413×579） |
| `-s {5,6}` | 相纸尺寸，5 = 127×89mm，6 = 152×102mm |
| `-m MODE` | 排版模式，见版式表 |
| `-o PATH` | 输出路径，默认 `排版输出.jpg`，按扩展名决定格式 |
| `--dry-run` | 只算坐标与越界校验，不出图（建议先跑） |
| `--export-layout-preview` | 批量导出全部版式预览图 |

退出码：

| 码 | 含义 |
| ---: | :--- |
| 0 | 成功 |
| 1 | 参数错误 |
| 2 | 文件不存在 |
| 3 | 图片解码失败 |
| 4 | 像素尺寸不符（超出 ±2px 容差） |
| 5 | 排版越界 |
| 6 | 输出写入失败 |
| 9 | 未知异常 |

## 版式一览

命名规则 `mix_{n2}x2in_{n1}x1in` = n2 张 2 寸 + n1 张 1 寸。

| 模式 | 5 寸 | 6 寸 | 说明 |
| :--- | ---: | ---: | :--- |
| `full_1` | 8 张 | 10 张 | 全 1 寸正放，4×2 / 5×2，整块居中 |
| `full_1h` | 9 张 | 12 张 | 全 1 寸横放，3×3 / 4×3 |
| `full_2` | 4 张 | 4 张 | 全 2 寸横放，2×2 |
| `mix_2x2in_4x1in` | 6 张 | — | 仅 5 寸：2 张横 2 寸 + 4 张竖 1 寸 |
| `mix_2x2in_9x1in` | — | 11 张 | 仅 6 寸：2 张 2 寸 + 1 张竖 1 寸 + 8 张横 1 寸 |
| `mix_5x2in_4x1in` | — | 9 张 | 仅 6 寸：5 张 2 寸 + 4 张 1 寸 |
| `mix_4x2in_6x1in` | — | 10 张 | 仅 6 寸：4 张 2 寸 + 6 张 1 寸 |

约束：混排版式必须同时具备 1 寸与 2 寸的裁剪结果；`full_1` / `full_1h` 只要 1 寸，`full_2` 只要 2 寸。

## 维护说明

- 两个 html 是**打包产物**，由前端源码生成（打包脚本 `build_idphoto_full.py` / `build_idphoto_lite.py` 在本地维护，不随仓库分发）。改界面要重新打包，改完记得同步一份到 `docs/index.html`，Pages 读的是它。
- `id_photo.py` 另有一份本地编辑源，与本仓库副本内容一致；改任何一处都要同步另一处，否则会分叉。
- 两者都以本仓库为发布出口，提交前建议跑一次 `--dry-run` 与「载入示例照片」手工点一遍。

## 许可

MIT License，见 [LICENSE](LICENSE)。问题与建议可在 [GitHub Issues](https://github.com/z3h-sd/id-photo/issues) 提，或到博客 <https://blog.csdn.net/z3h> 留言。