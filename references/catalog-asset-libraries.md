# 目录 C · 现成模型资源库（CC0 / 开放平台 / 测试资产 / 数据集）

> 查询：`python3 scripts/search_assets.py --category asset-library`，以及 `--category dataset`
> 原则：**能用 CC0 就不碰混合许可**；混合许可平台必须逐模型看 license 字段。

## 速览

| id | 来源 | 许可 | 规模/风格 | 格式 | 最适合 |
| --- | --- | --- | --- | --- | --- |
| `kenney` | kenney.nl | **CC0** | 200+ 包、6 万+ 资产，统一卡通低模 | GLB/glTF/OBJ/FBX | 原型、小游戏、课件 |
| `quaternius` | quaternius.com | **CC0** | 低模角色/怪物/自然/载具 + 动画库 | GLB/FBX/OBJ | 角色、动物、场景植被 |
| `kaykit` | KayKit-Game-Assets（GitHub）/ itch.io | **CC0**（按包确认） | 模块化地牢/城市/冒险者/骷髅，带绑定动画 | glTF/GLB/FBX/OBJ/.blend | 可玩的低模游戏场景 |
| `polyhaven` | polyhaven.com | **CC0** | HDRI + PBR 贴图 + 模型 | hdr/exr/png/glb/blend/fbx/usd | 灯光环境、地面材质 |
| `polypizza` | poly.pizza | **CC0 / CC-BY** 逐模型 | 低多边形聚合（含 Google Poly 归档），有 API | GLB/FBX/OBJ | 找单个低模道具 |
| `nasa-3d-resources` | github.com/nasa/NASA-3D-Resources | NASA 媒体规范（非 CC0） | 航天器/星球/设备 | 3ds/obj/lwo/blend | 科普、太空主题 |
| `sketchfab` | sketchfab.com | 逐模型（CC0/CC-BY/CC-BY-NC…） | 海量，含遗产扫描 | GLB/OBJ/FBX/USDZ | 文博、特定实物扫描 |
| `gltf-sample-assets` | KhronosGroup/glTF-Sample-Assets | 逐资产（多为 CC-BY/CC0） | glTF 特性测试模型 | GLB/glTF | 测试加载器/渲染器 |
| `objaverse-xl` | allenai/objaverse-xl | 代码 Apache-2.0；数据逐对象 | 1000 万+ 物体 | GLB | 研究/检索/训练 |

## 1. Kenney（最快铺满一个场景）

- 入口：https://kenney.nl/assets （ZIP 直接下，无需账号）
- 典型 3D 包：Shapez、Space Kit、Nature Kit、Furniture Kit、City Kit、Platformer Kit、Tower Defense Kit、Blocky Characters 等。
- 风格：统一卡通/低模/平涂，比例一致，适合“一次下载一套风格走到底”。
- 许可：CC0 1.0（免署名、可商用）；仍建议在 `CREDITS.md` 记录来源（不强制）。

## 2. Quaternius（低模角色 + 动画）

- 入口：https://quaternius.com
- 典型包：Ultimate Modular Men/Women、Universal Animation Library、Animals、Nature、Vehicles、Medieval/Fantasy 等。
- 提供 GLB/glTF，Blender 可直接导入；动画可重定向到同类人形骨架上。
- 许可：CC0 1.0。

## 3. KayKit（模块化 + 含 .blend 源文件）

- GitHub 组织：https://github.com/KayKit-Game-Assets
  - `KayKit-Character-Pack-Adventures-1.0`
  - `KayKit-Dungeon-Remastered-1.0`
  - `KayKit-City-Builder-Bits-1.0`
  - `KayKit-Character-Pack-Skeletons-1.0`
- 特点：模块化瓦片/道具（同一网格吸附），角色带绑定与动画；单个 1024×1024 渐变图集，可降到 128×128 给移动端/网页。
- 许可：CC0 1.0（每个包页面确认；不要转卖未修改原件）。

## 4. Poly Haven（环境光 + PBR 贴图，网页必备）

- 入口：https://polyhaven.com ；API：`https://api.polyhaven.com/`
- 资产：HDRI（室内/室外/影棚）、PBR 贴图（木、砖、金属、织物）、部分模型。
- 网页用法：
  - three.js：`RGBELoader` 加载 1K/2K `.hdr` 作为 `scene.environment`，或 `RoomEnvironment`；
  - `<model-viewer environment-image="...hdr" shadow-intensity="1">`。
- 许可：CC0 1.0（无需署名、可商用）。

## 5. Poly Pizza（找单个小道具）

- 入口：https://poly.pizza ；API 文档：https://poly.pizza/docs/api/v1.1 （`license=1` 只筛 CC0）
- 聚合了 Quaternius、Kenney 等作者的低模，也包含原 Google Poly 归档。
- **许可按模型不同**（CC0 与 CC-BY 3.0 混合）：页面 `Licence` 字段为准；同一作者在 Poly Pizza 的许可可能与其官网不同——**要 CC0 就回原作者的包下载**。
- CC-BY 模型需在成品中署名（作者 + 链接 + 许可）。

## 6. NASA 3D Resources

- 仓库：https://github.com/nasa/NASA-3D-Resources （体量大，建议 `git clone --depth 1` 或 sparse-checkout）
- 内容：航天器、火箭、星球、探测器、宇航服等（3ds/obj/blend/贴图）。
- 许可：不是 CC0，属 NASA 媒体使用规范——免费使用，但不得暗示 NASA 背书、不得滥用 NASA 标识；用于教育/科普很合适。

## 7. Sketchfab（混合许可，先筛选再下载）

- 入口：https://sketchfab.com
- 筛选：Downloadable ✓ + License = CC0 / CC-BY（商用不建议 CC-BY-NC/ND）。
- 用途：文博扫描、雕像、建筑、特定实物。
- 注意：下载时保留作者、模型页面链接、许可文本；CC-BY 必须署名。

## 8. Khronos glTF-Sample-Assets（测试专用）

- 仓库：https://github.com/KhronosGroup/glTF-Sample-Assets
- 用途：验证加载器是否支持 PBR、动画、Skinned、Morph、Draco、KTX2、透明、双面等特性。
- 许可逐资产标注（多数 CC-BY/CC0）。

## 9. Objaverse-XL（研究数据集）

- 仓库：https://github.com/allenai/objaverse-xl
- 1000 万+ 开放 3D 物体（GLB），代码 Apache-2.0，数据逐对象许可（CC-BY 等混合）。
- 适合：检索灵感、训练/评测（需构建许可过滤）、批量分析；**不要直接抽一个就商用**。

## 下载与入库建议

1. 建目录：`assets/raw/<source>/<pack>/`（原始下载）+ `assets/ready/`（规范化后的 GLB）。
2. 每个包留一份 `LICENSE.txt` / 来源 URL；在 `asset-manifest.json` 记录。
3. 批量查许可能用：
   - Poly Pizza：API `license=1`；
   - Poly Haven：API 返回 JSON 元数据；
   - NASA / KayKit / glTF-Sample-Assets：仓库内 LICENSE 文件。
4. 风格统一：Kenney 与 Quaternius/KayKit 的比例与色板不同，**同一场景别混用超过两套风格**（除非刻意做分区）。

## 常见坑

- “免费下载” ≠ “可商用”：Sketchfab/Poly Pizza 上大量 CC-BY-NC。
- 低模包的坐标系/缩放不一致（有的 1 单位 = 1 厘米）→ 导入后统一到米。
- 低模图集贴图通常是 1024 或 512，别盲目放大到 4K。
- NASA 不是 CC0：别写“CC0 NASA”。
