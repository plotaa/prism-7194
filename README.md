# 星棱 · Prism

弓手拉满弓弦，主箭穿过光环，分成七道弧线，依次点亮日晷上的七个靶心。

[观看成片](Prism.mp4) · [下载可编辑工程与预览](Prism_7194.zip) · [分镜表](shotlist.csv) · [授权范围](RIGHTS.md)

![五镜首中尾画面](contact.jpg)

## 打开工程

仅看动画、编辑或复渲时，下载 `Prism_7194.zip` 即可。用 Blender 4.5.10 LTS 打开 `Prism/01_project/Prism.blend`。8 秒，24 fps，1280 × 720，无声，无外部插件和素材依赖。

需要所有 192 张原始帧时，下载完整仓库并解压。在仓库根目录运行 `python restore.py`（Python 3.9 及以上）。程序只用标准库，离线核验压缩包及清单，在空目录还原全部 223 个文件。不会覆盖已有的 Prism 文件夹。

也可将 **全部 42 个 ZIP** 一起解压到同一个空目录。每包均可单独解压，帧包名标明镜号与起止帧，保留 16 位 RGB 像素。参见 [压缩包清单](PACKS.csv) 与 [工程清单](manifest.json)。仓库根目录的单文件用于快速预览，完整目录以解压结果为准。

## 检查镜头

| 帧 | 画面 | 工程内对应对象 |
| --- | --- | --- |
| 1–82 | 举弓、拉弦与蓄力 | Dawn / Rig、FX / Grip.L、FX / Nock.R、Bowstring |
| 83 | 箭尾离弦，弦回弹 | Arrow &#124; Primary、Bowstring |
| 106 | 主箭与七枚子箭在分裂点交接 | Fan / 00 至 06、分裂光环 |
| 116–151 | 七条弧线展开 | 同编号的 Fan 和 Tail |
| 153–171 | 每三帧命中一靶 | Seal、Impact、碎片、脉冲灯 |

先核验后复制工程。在可写副本的 `Prism/01_project` 运行以下命令，脚本会重建该副本内的 `events.csv` 与 `verification.json`。

```text
blender -b --factory-startup Prism.blend --python-exit-code 2 -P check.py
```

本次运行的检查输出

```text
Checked 192 frames, 83 weighted meshes, 4 blended, impacts at [153, 156, 159, 162, 165, 168, 171] min rim margin 0.03796105086803436
```

[逐帧记录](events.csv) · [工程检查](verification.json) · [素材来源](BOM.csv) · [核验脚本](check.py) · [分镜渲染脚本](render.py)

交付编号 BA-218/270，ClawHunt 7194。JuneStudio-07 以 AI 辅助编程制作。仓库用于交付和复验，许可范围见权属附件。
