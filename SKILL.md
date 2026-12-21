---
name: 3d-build-assets
description: "开源 3D 模型资产与 3D Build 工具箱。适用于任何需要挑选、获取、生成、规范化、组合、展示 3D 模型与场景的任务：3D 场景搭建/布景（游戏关卡、电商展示、教育课件、建筑、机械 CAD、数字文博、角色、网页 3D、3D 打印）、按类别/许可证/运行时筛选开源模型库与工具（Blender、CC0 素材库、Hunyuan3D、TRELLIS、TripoSR、MakeHuman、SMPL-X、step.parts、three.js、model-viewer 等）、做 image-to-3D 与 AI 生成 3D 的方案选型、核对许可证与商用限制、glTF/GLB 格式与压缩优化、输出可验收的资产清单与场景构建计划。也用于回答“有哪些开源 3D 模型/资产/工具”“这个 3D 项目能不能商用”“用什么做 XX 的 3D 场景”。"
---

# 3d-build-assets · 开源 3D 模型资产整合与 3D Build 路由

把“开源 3D 模型资产”变成可执行的东西：**先定场景 → 查清单 → 过许可 → 选资产 → 生成/获取 → 规范化 → 组装 → 验收**。
本技能自带 53 条开源 3D 资产结构化清单、11 个场景的槽位/预算/步骤/坑、许可确认清单、格式规范、提示词处方和 4 个可运行脚本。

## 5 条核心原则

1. **不凭记忆推荐**：任何具体资产都先查 `data/assets.json`（可用 `scripts/search_assets.py`），给出 id / 仓库 / 许可 / 是否可商用。
2. **许可先行**：`research-only` 与 `commercial=no` 的资产不进商用方案；`conditional` 要写清条件（如 Hunyuan3D 社区许可、Stability 社区许可年收入阈值）；`unknown` 只能列为候选并提示核对。
3. **场景不是类别**：用户说的“场景”（教育/游戏/电商/建筑/机械/文博/角色/网页/AI原型/3D打印/大场景）先映射到 `data/scenarios.json` 的槽位、预算、步骤，再去找每个槽位的资产。
4. **先轻后重**：优先复用 CC0/permissive 现成资产 + 轻量脚本/程序化生成；只有现成资产凑不齐才上 AI 生成或重建。
5. **交付可验收**：每次交付都带 `asset-manifest`（见 `templates/asset-manifest.json`）、三角面/贴图预算、资源体积、许可证备注，并能用 `templates/viewer.html` 预览。

## 工作流（7 步）

### Step 0 · 写 Scene Brief（30 秒）

先固定这几项，缺的用默认值并在回复里说明：

- 用途/受众（教育课件？电商详情？游戏？打印？）
- 目标平台与性能上限（网页 ≤ 5 MB、移动端 30-60k tris、打印看精度、引擎看引擎）
- 风格（写实 / 低多边形 / Q 版 / 工业 / 二次元）
- 许可证要求（能商用否 / 是否必须 CC0 / 是否需要署名）
- 资产数量与交付物（.glb / .gltf / .usdz / .stl / .step / 网页 / 图片 / 文档）

模板：`templates/scene-brief.md`

### Step 1 · 选场景

```bash
python3 scripts/plan_scene.py --list
```

拿不准时用 `--scene scene`（通用场景）。场景 id 与开局话术见下方路由表。

### Step 2 · 查资产清单

```bash
python3 scripts/search_assets.py --query "image to 3d" --commercial allowed
python3 scripts/search_assets.py --category cad --commercial only
python3 scripts/search_assets.py --scene education --runtime web
python3 scripts/resolve_asset.py hunyuan3d-2.1
```

类别枚举：`ai-generation` `parametric-human` `asset-library` `cad` `modeling-tool` `reconstruction` `render-engine` `optimization` `dataset`。
筛选字段含义见 `data/assets.json` 的 `enums`；许可证细则见 `references/licensing.md`。

### Step 3 · 过许可闸门

对每个候选资产按 `data/assets.json` 的 `license_class` / `commercial` 三选一：

- `commercial=yes` → 可用，记下署名/回链要求。
- `commercial=conditional` → 先读 `references/licensing.md` 对应条款；写清条件能否满足。
- `commercial=no`（`research-only` 等）→ 不进商用方案；项目若属非商业研究可用，但要在清单里标注。
- `commercial=unknown` → 只能作为备选并提示用户核对官方 LICENSE。

### Step 4 · 获取或生成每个槽位

顺序：**G 级 CC0 库 > permissive 库/工具 > AI 生成 > 重建 > 采购**。

| 槽位来源 | 首选 | 备选 |
| --- | --- | --- |
| 角色 | Kenney / Quaternius / KayKit / MakeHuman / MPFB2 / Anny | TripoSR、TRELLIS、Hunyuan3D（有许可限制） |
| 建筑/场景 | Poly Haven、Kenney、KayKit、Objaverse-XL 采样 | COLMAP/Meshroom 重建 |
| 机械/零件 | step.parts、KiCad、CadQuery/build123d/OpenSCAD 脚本 | FreeCAD |
| 实物/文物 | 拍摄照片 → COLMAP/Meshroom/Open3D | TripoSR/TRELLIS/Hunyuan3D |
| 纯图片→3D | TripoSR（快） / TRELLIS / TRELLIS.2 / Hunyuan3D 2.1 | SF3D、InstantMesh、LGM |

AI 生成提示词与参数：`references/prompt-recipes.md`。

### Step 5 · 规范化与优化

- 统一 glTF 2.0 / GLB，坐标系 Y-up、单位米、原点落地、应用变换。
- 三角面/贴图/文件大小按平台预算裁剪：`references/formats-and-optimization.md`。
- 网页优化：glTF-Transform → meshoptimizer / Draco → KTX2；按需 LOD。
- Blender 无头批处理：`templates/blender_prepare_glb.py`。

### Step 6 · 组装与展示

- 场景组装按 `data/scenarios.json` 的 `slots` 对号入座，写 `asset-manifest`（`templates/asset-manifest.json`）。
- 网页预览/嵌入：`templates/viewer.html`（`<model-viewer>`，支持 `?src=`、拖拽、自动旋转、重置、背景切换）；工程化用 three.js / react-three-fiber / Babylon.js / model-viewer / CesiumJS（大场景地理）。

### Step 7 · 验收交付

输出：① 资产清单（含许可与来源）② 预算达成（tris / 贴图 / 体积）③ 预览或渲染图 ④ 许可证备注（CREDITS 模板见 `references/licensing.md`）⑤ 还缺什么。
检查清单：

- [ ] 每个 manifest 条目的 id 能在 `data/assets.json` 找到，或注明“自建/生成”
- [ ] 无 `research-only` / `commercial=no` 资产混入商用清单
- [ ] `conditional` 资产已写明条件
- [ ] 体积 ≤ 平台预算；关键物体有 LOD 或压缩
- [ ] 已在 viewer 或目标引擎里打开展示

## 场景路由表

| 场景 id | 典型触发 | 开局先用 |
| --- | --- | --- |
| `education` | 课件、科普、教学演示、student project | `--scene education --commercial allowed`；强调 Poly Haven / NASA / Kenney + model-viewer 嵌入 |
| `game` | 游戏角色、关卡、道具、低模、风格化 | `--scene game`；Kenney / Quaternius / KayKit 低模 + Blender 规范化 |
| `ecommerce` | 商品 3D 展示、旋转看货、详情页 | `--scene ecommerce`；AI image-to-3D + viewer/model-viewer |
| `architecture` | 建筑、室内、城市、园区、数字孪生 | `--scene architecture`；Poly Haven + Blender + Cesium/three.js |
| `mechanical` | 机械臂、齿轮、零件、产品结构、CAD | `--scene mechanical --commercial allowed`；step.parts / CadQuery / build123d / OpenSCAD / FreeCAD |
| `culture` | 文物、博物馆、非遗、古建 | `--scene culture`；照片重建（COLMAP/Meshroom/Open3D）+ 谨慎用 AI 生成 |
| `character` | 人物、角色、虚拟形象、人体姿态 | `--scene character`；MakeHuman / MPFB2 / Anny（商用）＋游戏低模库 |
| `web` | 网页 3D、H5、加载性能 | `--scene web`；three.js / model-viewer + glTF-Transform / Draco / KTX2 |
| `rapid-prototype` | 概念验证、白模、原型、体素风 | `--scene rapid-prototype`；TripoSR / OpenSCAD / Blockbench |
| `maker` | 3D 打印、手办、模型文件 | `--scene maker`；STL/3MF + Blender 修复 + Cura/PrusaSlicer |
| `scene` | 大场景、环境、布景、通用 | `--scene scene`；Poly Haven / Objaverse-XL 采样 + 分区 LOD |

每个场景的槽位、预算、步骤与坑：`references/scenario-playbooks.md`。

## 资产目录速查

| 类别 | 代表资产（完整见 `data/assets.json`） | 许可要点 |
| --- | --- | --- |
| AI 生成 3D | TRELLIS.2、TRELLIS、Hunyuan3D 2.1 / 2.0、TripoSR、TripoSG、Pixal3D、InstantMesh、LGM、DreamGaussian、threestudio、Stable Fast 3D、WorldClaw | TRELLIS 系列 MIT、TripoSR/TripoSG MIT、InstantMesh Apache-2.0、LGM MIT、DreamGaussian MIT、threestudio Apache-2.0；**Hunyuan3D 腾讯社区许可（非 OSI）、SF3D Stability 社区许可、WorldClaw 无 LICENSE** |
| 参数化人体 | Anny、MakeHuman、MPFB2、SMPL-X、FLAME、SMAL、STAR | Anny Apache-2.0；MakeHuman 应用 AGPL-3.0 / 资产 CC0；MPFB2 代码 GPL-3.0 / 资产 CC0；**SMPL 家族、FLAME、SMAL、STAR 仅非商业研究** |
| 资源库 | Kenney、Quaternius、KayKit、Poly Haven、Poly Pizza、NASA 3D Resources、Sketchfab、glTF-Sample-Assets、Objaverse-XL | Kenney/Quaternius/KayKit/Poly Haven CC0；Poly Pizza CC0+CC-BY 混合；NASA 媒体规范；Sketchfab 混合；Objaverse-XL 逐对象 |
| CAD / 工业 | step.parts、KiCad Packages3D、FreeCAD、OpenSCAD、CadQuery、build123d、build123d-mcp | step.parts 原创 MIT + 第三方 CC-BY-SA/CC-BY 逐文件；KiCad CC-BY-SA-4.0 + 例外；FreeCAD LGPL-2.1；OpenSCAD GPL-2.0；CadQuery / build123d / build123d-mcp Apache-2.0 |
| 工具 / 引擎 | Blender、Blockbench、MeshLab、COLMAP、Meshroom、Open3D、Nerfstudio、3DGS、SuperSplat、three.js、react-three-fiber、Babylon.js、model-viewer、CesiumJS、glTF-Transform、meshoptimizer、Draco | BSD-3（COLMAP）/ MPL-2.0（Meshroom）/ MIT（Open3D、SuperSplat）/ Apache-2.0（Nerfstudio、three.js、Babylon.js、model-viewer、glTF-Transform、Draco）/ GPL/MIT（Blender）；**原版 3DGS 非商业研究** |

## 数据、脚本与模板

| 文件 | 用途 |
| --- | --- |
| `data/assets.json` | 53 条资产：类别、许可、commercial、stars、运行时、输入输出、格式、场景、标签、安装、备注 |
| `data/scenarios.json` | 11 个场景：槽位、预算、步骤、坑 |
| `scripts/search_assets.py` | 搜索/筛选：`--query --category --scene --runtime --license-class --commercial --sort --limit --json` |
| `scripts/plan_scene.py` | 场景计划：`--scene --commercial --platform --list --json` |
| `scripts/resolve_asset.py` | 单个资产详情/模糊匹配：`<id|关键词> [--json]` |
| `scripts/validate_skill.py` | 自检：frontmatter、本地链接、schema、枚举、脚本语法 |
| `references/catalog-ai-generation.md` | AI 生成 3D 选型、输入输出、速度/显存、提示词、许可 |
| `references/catalog-parametric.md` | 参数化人体对比、拓扑、商用路径 |
| `references/catalog-asset-libraries.md` | CC0 与混合许可素材库：风格、规模、获取方式 |
| `references/catalog-cad.md` | 零件库与程序化 CAD（含 CadQuery / build123d / OpenSCAD 代码） |
| `references/catalog-tools-engines.md` | 工具与渲染/浏览引擎对比与集成 |
| `references/licensing.md` | 许可证分类、商用闸门、特殊条款、署名模板 |
| `references/formats-and-optimization.md` | 格式选择、glTF/GLB、压缩、Blender 优化工作流 |
| `references/scenario-playbooks.md` | 11 场景槽位/预算/步骤/坑 |
| `references/prompt-recipes.md` | image-to-3D 提示词与 API 调用处方 |
| `templates/scene-brief.md` | 场景需求速写表 |
| `templates/asset-manifest.json` | 场景资产清单（带 category / license / commercial / status / source） |
| `templates/viewer.html` | `<model-viewer>` 单文件预览页（`?src=`、拖拽、自动旋转、重置、背景切换） |
| `templates/blender_prepare_glb.py` | Blender 无头批处理：导入 → 应用变换 → 合并 → 减面 → 贴图缩放 → 导出 GLB |

## 红线

- 不把 `research-only`（SMPL 家族 / FLAME / SMAL / STAR / 原版 3DGS 等）交付给商用项目；必要时才用，且明确告知限制。
- 不把 Hunyuan3D、Stable Fast 3D 等“社区许可”说成 Apache/MIT；不省略月活、收入、地域、训练用途等条件。
- 不伪造许可证结论：`unknown` 老实标 `unknown` 并让用户核对。
- 不虚构下载链接或资产文件；只给仓库/主页地址与获取命令。
- 不生成盗版/未授权角色 IP 模型；不绕过登录/付费墙。
