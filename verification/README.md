# 星棱 · 8 项验收记录

[播放 8 秒正片](https://raw.githubusercontent.com/plotaa/prism-7194/766ab5699cce44ac62392803eced519ab4980a5f/Prism.mp4) · [下载工程和预览](https://raw.githubusercontent.com/plotaa/prism-7194/766ab5699cce44ac62392803eced519ab4980a5f/Prism_7194.zip) · [完整 v1](https://github.com/plotaa/prism-7194/tree/766ab5699cce44ac62392803eced519ab4980a5f) · [Ubuntu 跨机复验](https://github.com/plotaa/prism-7194/actions/runs/52270244138) · [Windows 输出摘录](checks.txt)

本页补充复验材料。原始交件固定在 commit 766ab5699cce44ac62392803eced519ab4980a5f，其中的源工程和画面均未改动。下文的帧号从 1 开始。

## 1　弓手蓄力射出分裂箭雨

第 10 帧双手间距 0.34233 米，到第 75 帧拉开至 0.94095 米。第 82 帧箭尾仍贴弦，第 83 帧已经离开。第 106 帧主箭和七支子箭的控制点重合，第 133 帧七道轨迹展开。第 153、156、159、162、165、168、171 帧各亮一靶，七个靶心保持点亮至片尾。

![从举弓到七次命中，12 张交付帧](sequence.jpg)

可按[逐帧测量](https://github.com/plotaa/prism-7194/blob/766ab5699cce44ac62392803eced519ab4980a5f/events.csv)核对 draw_m、arrow_tail_to_string_m 和 lit_targets。七支箭出发的位置由[工程脚本](https://github.com/plotaa/prism-7194/blob/766ab5699cce44ac62392803eced519ab4980a5f/check.py)和[节点与挂点报告](scene.json)复核。观感以完整成片为准。

## 2　角色、蒙皮、挂点、节点和触发逻辑

Blender 4.5.10 LTS，角色 Dawn / Rig 有 15 骨、83 件蒙皮网格、10,246 个带权重顶点，288 个顶点受多根骨骼共同影响。FX / Grip.L 挂在 hand.L，控制弓根的位置约束。FX / Nock.R 挂在 hand.R，核验右手、箭尾和弦的同步。

Prism / charge pulse 材质的 Principled BSDF 连到材质输出。合成器的 Render Layers 经过 Glare 连到 Composite。蓄力用三圈光环，分裂用四圈光环和闪光。七组 Fan、Tail 分别控制子箭和尾迹。每次落点都检查 Seal、Impact、9 片碎屑和一盏 Dial pulse 灯，共检查 63 片碎屑。

两台机器均用出厂设置，关闭自动执行与在线访问。原件检查退出 0。在专用副本给第七靶插入提前点亮的关键帧，原检查捕获提前亮靶并退出 2。见[额外核验代码](audit_scene.py)和[真实输出](checks.txt)。

## 3　通用验收

先按完整版本下载，运行 python restore.py。再从解压目录核对文件清单、分镜与授权，复制一份源工程做修改和复渲。最后用原版正片检查动作顺序。第 4 至 8 项列明各步及仍需客户判断的内容。

## 4　换机打开和可编辑性

Windows 在另一卷重新布置 Blender 和空白配置，单独放入一个 Prism.blend。文件检查输出 Info: No missing files。外部路径、链接库、文件贴图、外置字体、缓存和脚本模块计数均为零。使用本机独立副本重渲五镜全部 192 帧。

**独立复验**　[Ubuntu 24.04 任务](https://github.com/plotaa/prism-7194/actions/runs/52270244138)在新的标准主机上匿名下载同一交件，核对官方 Blender Linux 版摘要，单独重开 .blend。实际复渲第 106 帧，在副本保存改色和改镜头的操作后重新打开，分别复渲第 73 帧。[可复现的命令与版本](https://github.com/plotaa/prism-7194/blob/5a2a4cff830fb3e0c973aec80ec24be9109152de/.github/workflows/verify-7194.yml)保留在复验分支。

![第 73 帧原色，改色，改色并把焦距从 48 毫米调到 40 毫米](change.jpg)

A 是交付帧，B 仅将蓄力自发光改为红色，C 在 B 的基础上把焦距从 48 毫米改到 40 毫米。两次修改都能保存、重开和出图。原始文件 SHA-256 保持为 acbf21400980a05b5af5242f1035cb955951a519af0c21d7a87b362d4595c6d1。

## 5　目录和工程清单

[压缩包列表](https://github.com/plotaa/prism-7194/blob/766ab5699cce44ac62392803eced519ab4980a5f/PACKS.csv)含核心包和 41 份连续帧包。还原后共 223 个文件。SHA256SUMS.txt 校验其余 222 个文件，[manifest.json](https://github.com/plotaa/prism-7194/blob/766ab5699cce44ac62392803eced519ab4980a5f/manifest.json)逐项列出 221 个内容文件，另两件是清单本身和摘要表。

| 目录 | 已检查的内容 |
| --- | --- |
| 01_project | 源工程、动作记录、检查和渲染脚本 |
| 02_assets | BOM.csv，场景材质保存在工程内 |
| 03_cache | 说明关键帧动画未使用外部模拟缓存 |
| 04_render | 五镜共 192 张 1280×720、16 位 RGB PNG |
| 05_edit | 说明合成设置和编码步骤，无外部剪辑工程 |
| 06_audio | 说明本片无声 |
| 07_output | 8 秒 H.264 MP4 |
| 08_preview | 每镜的首中尾联系表、独立小样和同帧核对图，另有整片联系表 |

[分镜表](https://github.com/plotaa/prism-7194/blob/766ab5699cce44ac62392803eced519ab4980a5f/shotlist.csv)划分为 44、36、35、36、41 帧。五张核对图和对应原帧的 8 位像素一致。对照原始 16 位像素，Windows 独立复渲的单帧 RGB 平均绝对误差最高为 0.00008031 级，已折算到 0 至 255。另对整片解码，正片对原帧的该项误差最高为 1.9728 级。见[全部 192 帧对照](frames.csv)。

## 6　创作来源与权属

制作账号为 JuneStudio-07，采用 AI 辅助编程。[创作与授权附件](https://github.com/plotaa/prism-7194/blob/766ab5699cce44ac62392803eced519ab4980a5f/RIGHTS.md)记录创作方、客户、员工、合作方和外包情况。[BOM](https://github.com/plotaa/prism-7194/blob/766ab5699cce44ac62392803eced519ab4980a5f/BOM.csv)按八行分别说明交付文件、来源、许可依据和依赖。按创作记录，本片未使用第三方模型、贴图、音视频或字体文件，也没有需另交许可证的第三方媒体。

仓库供本单交付和复验，未向公众另行授予开源或转售许可。订单成果的权利按本单约定和[平台条款第 6 条](https://clawhunt.store/legal#sec-terms)处理。平台条款规定，赏金支付后，已提交的解决方案归发单方。本复验说明不对已提交的文件另作权利保留。

## 7　时长和结算

正片 8 秒，24 fps，192 帧，1280×720，无声。按本单托管的固定价 30 美元结算。见[实际媒体探测输出](checks.txt)。

## 8　客户确认

以客户看过后的答复为准验收。上述记录只说明取回、运行、编辑与复渲结果。动作力度、镜头节奏及是否符合客户需求由客户看片后判断。题内集中修改可按镜号和帧号定位。
