---
name: 3d-build-assets
description: 开源 3D 模型资产统一目录 + 3D Build 决策路由。用于按场景（教育课件、游戏资产、电商展示、建筑室内、机械 CAD、文博、角色、网页/AR、AI 快速原型、3D 打印、大场景）选择、获取、生成、规范化与组合开源 3D 模型和工具，并完成许可证核验、格式优化、预算控制与交付清单。当用户提到 3D 模型/资产/模型库、3D 场景搭建、建模工具、image-to-3D、CC0 模型、glTF/GLB、Blender 流程、3D 打印、CAD 零件或许可证时使用。
---

# 3D Build Assets · 开源 3D 模型资产整合技能

**一句话流程**：写清场景约束 → 查资产清单 → 过许可证闸门 → 获取/生成 → 规范化 → 组装展示 → 验收交付。

## 何时使用

- 用户要“做 / 搭 / 选一个 3D 模型或场景”，问“用什么开源模型、工具、素材库”。
- 问“这张图怎么变 3D”“网页怎么放 GLB”“Blender 怎么批处理”“机械零件怎么建模”。
- 问“这个模型能不能商用 / 什么许可”。
- 不适用：纯 3D 数学或图形学概念问答、海报/Logo 等平面设计、与 3D 资产无关的编程任务。

## 核心原则（5 条）

1. **先查后建**：不要凭记忆推荐资产或许可证。先跑 `scripts/search_assets.py` / `scripts/plan_scene.py` / `scripts/resolve_asset.py`。清单 `data/assets.json` 更新于 **2026-12-21**（stars 为当日实测）。
2. **许可证先行**：`research-only` 不可商用；`conditional` 必须逐条读条件（Hunyuan3D 地域/MAU/训练限制、SF3D 年收入阈值、NASA 媒体规范）；`mixed` 逐文件核验；`unknown` 默认不用。详见 [references/licensing.md](references/licensing.md)。
3. **槽位思维**：先定 `hero / props / environment / character / lighting / tooling / viewer` 槽位，再为每个槽位选“现成 CC0 / AI 生成 / 自建 / 扫描”。免费 CC0 能解决 70% 就别硬上 AI。
4. **资产必须规范化**：GLB、1 单位 = 1 米、+Y up、原点在底部中心、PBR metallic-roughness、贴图 2 的幂且 ≤ 预算。详见 [references/formats-and-optimization.md](references/formats-and-optimization.md)。
5. **诚实交付**：AI 生成标“示意”，不冒充实测；交付附 `asset-manifest.json` + `CREDITS.md` + 验收清单。

## 工作流（7 步）

### Step 0 · 写 Scene Brief

用 [templates/scene-brief.md](templates/scene-brief.md) 把目标、平台、视觉方向、预算、许可要求写清；缺的信息给合理默认值并标注“默认”。

### Step 1 · 选场景路线

对照下方路由表，或直接读 [references/scenario-playbooks.md](references/scenario-playbooks.md)。

### Step 2 · 查清单（必跑）

```bash
python3 scripts/search_assets.py --scene education --commercial allowed
python3 scripts/plan_scene.py --scene education --commercial allowed
python3 scripts/resolve_asset.py hunyuan3d-2.1
python3 scripts/search_assets.py --query "pbr image to 3d" --json
```

- `--commercial any`（全部）/ `allowed`（可商用：yes + conditional）/ `only`（仅无条件 yes）。
- `--json` 输出结构化结果，方便继续处理。
- 场景 id 列表：`python3 scripts/plan_scene.py --list`。

### Step 3 · 过许可证闸门

逐资产问 5 个问题：代码许可还是权重许可？产出物能否商用？有无规模/地域/收入限制？要不要署名/相同方式共享？AI 生成物有无额外约束？详见 [references/licensing.md](references/licensing.md)。

### Step 4 · 获取 / 生成

- **现成资产**：按 `data/assets.json` 的 `homepage` / `repo` / `install` 获取（CC0 包直接下；GitHub 仓库 clone；Poly Haven/Poly Pizza 有 API）。
- **AI 生成**：按 [references/catalog-ai-generation.md](references/catalog-ai-generation.md) 选模型；输入图与提示词见 [references/prompt-recipes.md](references/prompt-recipes.md)。
- **参数化人体**：`anny`（Apache-2.0 可商用）/ `mpfb2` / `makehuman`（CC0 资产）；研究用 SMPL-X/FLAME 见 [references/catalog-parametric.md](references/catalog-parametric.md)。
- **CAD/零件**：`step-parts` + `build123d` / `cadquery` / `openscad` / `freecad`，见 [references/catalog-cad.md](references/catalog-cad.md)。
- **扫描/重建/3DGS**：`colmap` / `meshroom` / `nerfstudio` / `supersplat`，见 [references/catalog-tools-engines.md](references/catalog-tools-engines.md)。

### Step 5 · 规范化与优化

```bash
# Blender 无头：导入 → 应用变换/合并 → 减面 → 贴图 ≤1024 → 导出 GLB
blender -b --python templates/blender_prepare_glb.py -- \
  --input raw.glb --output out.glb --apply-transforms --join --max-tris 60000 --texture-size 1024

# 体检 → 优化
npx @gltf-transform/cli inspect out.glb
npx @gltf-transform/cli optimize out.glb out.opt.glb
```

- 规范、预算表、故障排查：[references/formats-and-optimization.md](references/formats-and-optimization.md)。

### Step 6 · 组装与展示

- **最快预览 / 课件嵌入**：`templates/viewer.html`（基于 `<model-viewer>`；把 GLB 拖进去即可看）。示例：`python3 -m http.server 8000` → 打开 `templates/viewer.html?src=model.glb`。
- **交互场景**：three.js / react-three-fiber / Babylon.js / CesiumJS（大场景 3D Tiles）。
- **引擎**：导出 GLB/FBX 进 Unity/Godot/Unreal。
- 代码片段与提示词模板：[references/prompt-recipes.md](references/prompt-recipes.md)。

### Step 7 · 验收与交付

- 逐项打勾 Scene Brief 的验收清单；用 `gltf-transform inspect` 的数字说话。
- 填 [templates/asset-manifest.json](templates/asset-manifest.json)（来源 / 许可 / 修改 / 输出路径）并生成 `CREDITS.md`。
- 交付物：模型文件（GLB/STEP/STL…）+ 展示页 + 许可清单 + 复现步骤。

## 路由表（场景 → 首选资产 → 交付）

| 场景 id | 典型需求 | 首选资产 id | 交付 | 打法 |
| --- | --- | --- | --- | --- |
| `education` | 课件、科普可视化 | `hunyuan3d-2.1` `trellis-2` · `kenney` `quaternius` `nasa-3d-resources` · `anny` | model-viewer 页面 | [教育](references/scenario-playbooks.md#1-education-教育课件--科普可视化) |
| `game` | 低模游戏角色/道具/场景 | `kaykit` `quaternius` `kenney` · `trellis-2` `pixal3d` | GLB/FBX → 引擎 | [游戏](references/scenario-playbooks.md#2-game-游戏资产--低模与风格化) |
| `ecommerce` | 商品 3D 展示、AR | `hunyuan3d-2.1` `stable-fast-3d` `triposr` · `polyhaven` | model-viewer | [电商](references/scenario-playbooks.md#3-ecommerce-电商--产品-3d-展示) |
| `architecture` | 建筑、室内、城市 | `meshroom` `colmap` `nerfstudio` · `polyhaven` · `freecad` | Cesium / three.js | [建筑](references/scenario-playbooks.md#4-architecture-建筑--室内--城市) |
| `mechanical` | 机械、电子、零件 | `step-parts` `kicad-packages3d` · `build123d` `cadquery` `openscad` `freecad` | STEP + GLB | [机械](references/scenario-playbooks.md#5-mechanical-机械--工业--电子) |
| `culture` | 文博、扫描、展览 | `colmap` `meshroom` `supersplat` · `hunyuan3d-2.1` | model-viewer / 3DGS | [文博](references/scenario-playbooks.md#6-culture-文博--文化遗产--科普展览) |
| `character` | 虚拟人、NPC、角色 | `anny` `mpfb2` `makehuman`（可商用）· `smplx`（仅研究） | 含骨骼 GLB | [角色](references/scenario-playbooks.md#7-character-角色--虚拟人) |
| `web` | 网页 3D / AR | `model-viewer` `three.js` `react-three-fiber` · `gltf-transform` | 单页 HTML | [网页](references/scenario-playbooks.md#8-web-网页-3d-展示--交互--ar) |
| `rapid-prototype` | 图/文生 3D 概念稿 | `trellis-2` `triposr` `pixal3d` `hunyuan3d-2.1` `stable-fast-3d` | GLB + viewer | [原型](references/scenario-playbooks.md#9-rapid-prototype-ai-快速概念原型) |
| `maker` | 3D 打印、创客 | `openscad` `build123d` `cadquery` `freecad` · `step-parts` | STL/3MF/STEP | [创客](references/scenario-playbooks.md#10-maker-创客--3d-打印) |
| `scene` | 大场景、世界生成 | `hunyuan3d-worldclaw`(实验) `trellis-2` · `kenney` `kaykit` | 3D Tiles / 分块 | [大场景](references/scenario-playbooks.md#11-scene-大场景--世界生成--数字孪生) |

## 资产目录速查

| 类别 `category` | 内容 | 代表 id | 详细目录 |
| --- | --- | --- | --- |
| `ai-generation` | 图/文生 3D、世界生成 | `trellis-2` `hunyuan3d-2.1` `triposr` `pixal3d` `stable-fast-3d` | [catalog-ai-generation.md](references/catalog-ai-generation.md) |
| `parametric-human` | 参数化人体/动物 | `anny` `mpfb2` `makehuman` · `smplx` `flame` `smal` `star` | [catalog-parametric.md](references/catalog-parametric.md) |
| `asset-library` / `dataset` | CC0 资源库、混合平台、测试资产、数据集 | `kenney` `quaternius` `kaykit` `polyhaven` `polypizza` `nasa-3d-resources` `sketchfab` `gltf-sample-assets` `objaverse-xl` | [catalog-asset-libraries.md](references/catalog-asset-libraries.md) |
| `cad` | CAD 软件、Python CAD、零件库 | `freecad` `openscad` `cadquery` `build123d` `build123d-mcp` `step-parts` `kicad-packages3d` | [catalog-cad.md](references/catalog-cad.md) |
| `modeling-tool` / `reconstruction` / `render-engine` / `optimization` | 建模、重建、渲染、优化 | `blender` `blockbench` `meshlab` · `colmap` `meshroom` `open3d` `nerfstudio` `supersplat` · `three.js` `model-viewer` `cesium` · `gltf-transform` `meshoptimizer` `draco` | [catalog-tools-engines.md](references/catalog-tools-engines.md) |

## 脚本与数据

| 文件 | 作用 |
| --- | --- |
| [data/assets.json](data/assets.json) | 53 条开源 3D 模型资产结构化清单（id、类别、许可、commercial、stars、runtime、scenes、tags、install、note） |
| [data/scenarios.json](data/scenarios.json) | 11 个场景的槽位计划、预算、步骤、坑 |
| [scripts/search_assets.py](scripts/search_assets.py) | 关键词/类别/场景/许可/运行时检索，`--json` 输出 |
| [scripts/plan_scene.py](scripts/plan_scene.py) | 按场景生成槽位资产计划（含许可过滤） |
| [scripts/resolve_asset.py](scripts/resolve_asset.py) | 查看单个资产详情（支持模糊匹配） |
| [scripts/validate_skill.py](scripts/validate_skill.py) | 自检：清单 schema、场景引用、文件链接、脚本语法 |
| [scripts/common.py](scripts/common.py) | 脚本共用函数（无需直接调用） |
| [templates/scene-brief.md](templates/scene-brief.md) | 场景任务书模板 |
| [templates/asset-manifest.json](templates/asset-manifest.json) | 项目资产/许可清单模板 |
| [templates/viewer.html](templates/viewer.html) | 零依赖配置的 `<model-viewer>` 快速预览页 |
| [templates/blender_prepare_glb.py](templates/blender_prepare_glb.py) | Blender 无头规范化脚本（变换/合并/减面/贴图/GLB 导出） |
| [references/licensing.md](references/licensing.md) | 许可证分类、5 个问题、CREDITS 模板、误区 |
| [references/formats-and-optimization.md](references/formats-and-optimization.md) | 格式矩阵、规范化 8 件事、预算、优化命令、故障排查 |
| [references/scenario-playbooks.md](references/scenario-playbooks.md) | 11 个场景的完整打法 |
| [references/prompt-recipes.md](references/prompt-recipes.md) | 提示词模板、代码处方、交付结构、反模式 |

## 红线与常见坑

- **代码开源 ≠ 权重开源**：SMPL-X / FLAME / SMAL / STAR 仅研究用途；Hunyuan3D 是腾讯社区许可（非 Apache）；SF3D 有年收入阈值。
- **3DGS 原版实现（Inria）非商用**；商用走 Nerfstudio/SuperSplat 链路并核验。
- **Sketchfab / Poly Pizza 逐模型看许可**；CC-BY 必须署名；CC-BY-NC 不要商用。
- **NASA 不是 CC0**；**WorldClaw 未声明许可**（默认不用）。
- **AI 生成不是精确复刻**：文物/解剖/机械结构要核对并标注“示意/复原”；单图看不到背面。
- **不要跳过检查**：每次交付前必须 `inspect` + 浏览器里真实打开看一眼 + 填写许可清单。
- 更多坑见 [references/licensing.md](references/licensing.md) 与各目录文档末尾的“常见坑”。