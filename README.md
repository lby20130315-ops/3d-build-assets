# 3d-build-assets · 开源 3D 模型资产整合 Skill

把分散在 GitHub / 各资源站的开源 3D 模型、工具、素材库，整合成**一个大语言模型可直接使用的 Skill**：
结构化资产清单 + 场景槽位规划 + 许可证闸门 + 格式/优化规范 + 可运行脚本与模板。

> 目标：让 LLM 在“各种场景的 3D Build”里不再凭记忆瞎推荐，而是 **查清单 → 过许可 → 动手做 → 可验收**。

## 里面有什么

| 部分 | 内容 |
| --- | --- |
| `SKILL.md` | Skill 入口：7 步工作流、11 场景路由表、5 条核心原则、红线 |
| `data/assets.json` | 50+ 条资产的结构化清单：类别 · 许可 · commercial · stars · 运行时 · 输入输出 · 场景 · 标签 · 安装 · 备注 |
| `data/scenarios.json` | 11 个场景（教育/游戏/电商/建筑/机械/文博/角色/网页/AI 原型/3D 打印/大场景）的槽位、预算、步骤、坑 |
| `scripts/` | `search_assets.py` · `plan_scene.py` · `resolve_asset.py` · `validate_skill.py`（纯标准库 Python 3） |
| `references/` | 5 篇分类目录 + 许可证指南 + 格式与优化 + 场景打法 + 提示词处方 |
| `templates/` | Scene Brief、asset-manifest、`viewer.html`（model-viewer 预览页）、`blender_prepare_glb.py`（Blender 无头规范化） |

覆盖的资产类别：

- **AI 生成 3D**：TRELLIS.2 / TRELLIS、Hunyuan3D 2.0/2.1、WorldClaw、TripoSR、TripoSG、Pixal3D、InstantMesh、LGM、DreamGaussian、threestudio、Stable Fast 3D
- **参数化人体**：Anny（Apache-2.0）、MakeHuman、MPFB2、SMPL-X / FLAME / SMAL / STAR（仅研究）
- **CC0 资源库 / 平台**：Kenney、Quaternius、KayKit、Poly Haven、Poly Pizza、NASA 3D Resources、Sketchfab、glTF-Sample-Assets、Objaverse-XL
- **CAD / 工业 / 电子**：step.parts（12,000+ STEP 件）、KiCad 3D 库、FreeCAD、OpenSCAD、CadQuery、build123d、build123d-mcp
- **工具链**：Blender、Blockbench、MeshLab、COLMAP、Meshroom、Open3D、Nerfstudio、3DGS、SuperSplat、three.js、react-three-fiber、Babylon.js、model-viewer、CesiumJS、glTF-Transform、meshoptimizer、Draco

## 快速开始

### 1) 作为 Skill 使用

把整个目录复制到你的 Agent Skills 目录，并保证文件夹名为 `3d-build-assets`：

```bash
# 例：Claude Code / 兼容 Agent Skills 的客户端
cp -r 3d-build-assets ~/.claude/skills/3d-build-assets

# 例：本仓库所在环境（豆包工作模式 user skills）
cp -r 3d-build-assets ~/.doubao/agent_mode/workspace/.user_skills/3d-build-assets
```

`SKILL.md` 头部有标准 `name` / `description` frontmatter，模型会按描述自动路由到本技能。

### 2) 只用脚本

```bash
# 列出所有场景
python3 scripts/plan_scene.py --list

# 按场景出资产计划（只要可商用的）
python3 scripts/plan_scene.py --scene education --commercial allowed

# 搜索
python3 scripts/search_assets.py --query "image to 3d" --commercial allowed
python3 scripts/search_assets.py --category cad --json

# 看单个资产详情
python3 scripts/resolve_asset.py hunyuan3d-2.1

# 自检整个 skill
python3 scripts/validate_skill.py
```

### 3) 快速预览你的 GLB

```bash
python3 -m http.server 8000
# 浏览器打开 templates/viewer.html?src=你的模型.glb
```

### 4) Blender 无头规范化

```bash
blender -b --python templates/blender_prepare_glb.py -- \
  --input raw.glb --output out.glb \
  --apply-transforms --join --max-tris 60000 --texture-size 1024
```

## 目录结构

```
3d-build-assets/
├── SKILL.md                 # 技能入口（frontmatter + 工作流 + 路由）
├── README.md
├── LICENSE                  # MIT（仅覆盖本仓库原创内容）
├── data/
│   ├── assets.json          # 资产清单
│   └── scenarios.json       # 场景槽位
├── scripts/
│   ├── common.py
│   ├── search_assets.py
│   ├── resolve_asset.py
│   ├── plan_scene.py
│   └── validate_skill.py
├── references/
│   ├── catalog-ai-generation.md
│   ├── catalog-parametric.md
│   ├── catalog-asset-libraries.md
│   ├── catalog-cad.md
│   ├── catalog-tools-engines.md
│   ├── licensing.md
│   ├── formats-and-optimization.md
│   ├── scenario-playbooks.md
│   └── prompt-recipes.md
└── templates/
    ├── scene-brief.md
    ├── asset-manifest.json
    ├── viewer.html
    └── blender_prepare_glb.py
```

## 数据口径

- **stars**：2026-12-21 通过 GitHub API 实测（`stars_checked_at` 字段）。
- **许可证**：按仓库 LICENSE / 官方文档整理；`license_class` 与 `commercial` 是**筛选辅助**，不是法律意见；商用前请打开 LICENSE 原文确认。
- **场景与预算**：来自实践经验与公开文档的起点值，按项目调整。
- **不包含**：模型权重、贴图文件、商业素材（只收录索引与用法）；下载请走各自官方渠道并遵守其许可。

更新清单：直接编辑 `data/assets.json`（保持 `enums` 中的取值），再跑 `python3 scripts/validate_skill.py`。

## 许可

- 本仓库原创内容（SKILL.md、references、scripts、templates、data 的结构与说明）以 **MIT** 发布。
- 所有被收录的第三方项目、资产与模型，其版权与许可归各自作者所有；本仓库仅做索引与说明引用。
- 特别提醒：Hunyuan3D（腾讯社区许可，含地域/MAU/训练限制）、Stable Fast 3D（Stability 社区许可，年收入阈值）、SMPL 家族 / FLAME / SMAL / STAR 与原版 3DGS（仅非商业研究）——详见 `references/licensing.md`。

## 免责声明

本仓库内容不构成法律意见；许可证和项目信息可能随时间变化。商用前请自行核对对应仓库的最新 LICENSE 与官方文档。
