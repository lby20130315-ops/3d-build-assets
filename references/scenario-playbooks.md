# 场景打法（Playbooks）· 11 种 3D Build

> 与 `data/scenarios.json` 一一对应；脚本一键出计划：
> `python3 scripts/plan_scene.py --scene <id> --commercial allowed`
> 每个场景按「目标 → 资产槽位 → 流程 → 预算 → 许可/坑」组织。

## 1. `education` 教育课件 / 科普可视化

- **槽位**：hero（`hunyuan3d-2.1` / `trellis-2` / `triposr`）· character（`anny` / `mpfb2` / `makehuman`）· props（`kenney` / `quaternius` / `polypizza` / `polyhaven`）· science（`nasa-3d-resources`）· tooling（`blender` / `gltf-transform`）· viewer（`model-viewer` / `three.js` / `react-three-fiber`）
- **流程**：
  1. 先写 Scene Brief（`templates/scene-brief.md`）：知识点、学段、交互（旋转/热点/拆解）。
  2. 先用 CC0 包与 NASA 模型搭 70%，剩下 30% 专属物体用 AI 图生 3D。
  3. Blender 统一尺度/原点/材质 → GLB → `gltf-transform optimize`。
  4. 用 `model-viewer` 嵌入课件页（最省事），或 three.js 加 CSS2DRenderer 热点标注。
- **预算**：hero 5k–30k tris、props 300–3k、贴图 512–1024、GLB ≤ 3MB。
- **许可/坑**：AI 模型标“示意”；教材结构要人工核对；课堂设备弱，别上 4K 贴图。

## 2. `game` 游戏资产 / 低模与风格化

- **槽位**：character（`kaykit` / `quaternius` / `anny` / `makehuman`）· props（`kenney` / `quaternius` / `kaykit` / `polypizza`）· environment（`kaykit` / `kenney` / `quaternius` / `polyhaven`）· hero（`hunyuan3d-2.1` / `trellis-2` / `pixal3d` / `stable-fast-3d`）· tooling（`blender` / `gltf-transform` / `meshoptimizer`）
- **流程**：
  1. 定风格与视角（俯视/第三人称/第一人称），选**一套**主资产包（KayKit 或 Quaternius 或 Kenney）。
  2. AI 生成英雄道具 → Blender 重拓扑/减面/重 UV/统一图集。
  3. 合并材质、做 LOD；`gltf-transform` / `gltfpack` 压缩。
  4. 导出 GLB 或 FBX 进引擎；`CREDITS.md` 记录。
- **预算**：角色 3k–15k tris、道具 200–3k、贴图 512–2K atlas、材质 1–3 个/资产。
- **许可/坑**：AI 网格不能直接进游戏；Hunyuan/SF3D 条件许可；不同作者包的尺度/朝向不一致。

## 3. `ecommerce` 电商 / 产品 3D 展示

- **槽位**：hero（`hunyuan3d-2.1` / `trellis-2` / `stable-fast-3d` / `triposr`）· environment（`polyhaven`）· tooling（`blender` / `gltf-transform`）· viewer（`model-viewer` / `three.js` / `react-three-fiber`）
- **流程**：
  1. 拍 8–16 张（纯色背景、均匀光、多角度）或先用现有产品图。
  2. 快速原型：`stable-fast-3d` / `triposr`；高保真：`hunyuan3d-2.1` / `trellis-2`。
  3. Blender 修：去碎片、核对尺寸、材质金属度/粗糙度、贴 0 平面。
  4. `gltf-transform optimize` + Draco/KTX2 → GLB。
  5. `model-viewer`：`camera-controls auto-rotate ar` + poster + 懒加载。
- **预算**：30k–100k tris、1–2K PBR、GLB ≤ 8MB（压缩后）。
- **许可/坑**：颜色/Logo/结构必须与实物一致（AI 会编细节）；玻璃/镜面/线缆难生成；首屏 poster 先行。

## 4. `architecture` 建筑 / 室内 / 城市

- **槽位**：environment（`polyhaven` / `kenney`）· reconstruction（`meshroom` / `colmap` / `nerfstudio` / `supersplat`）· cad（`freecad`）· tooling（`blender` / `gltf-transform` / `meshlab`）· viewer（`cesium` / `three.js` / `model-viewer`）
- **流程**：
  1. 定尺度/坐标（米；glTF Y-up；CAD Z-up 注意转换）。
  2. 体块用 FreeCAD/Blender；重复构件实例化。
  3. 实景：Meshroom/COLMAP → MeshLab 清理；观感展示可 3DGS + SuperSplat。
  4. 环境光：Poly Haven HDRI。
  5. 大场景：CesiumJS + 3D Tiles；小场景：three.js/model-viewer。
- **预算**：LOD 分级；贴图 1–4K；按网格合并控制 draw call。
- **许可/坑**：城市级不能单 GLB 硬塞；3DGS 不能做精确碰撞；Inria 原版 3DGS 非商用。

## 5. `mechanical` 机械 / 工业 / 电子

- **槽位**：parts（`step-parts` / `kicad-packages3d`）· cad（`freecad` / `openscad` / `cadquery` / `build123d` / `build123d-mcp`）· tooling（`blender` / `gltf-transform` / `meshlab`）· viewer（`model-viewer` / `three.js`）
- **流程**：
  1. 先查 `step.parts`（12k+ STEP 标准件）与 KiCad 3D 库。
  2. 缺的零件用 `build123d` / `cadquery` / `openscad` 写脚本生成（LLM 最擅长），FreeCAD 装配/工程图。
  3. 制造交付保留 STEP/FCStd；展示版另导出 GLB（细分 → Blender → 减面）。
- **预算**：精确以 CAD 为准；展示 GLB 5k–200k 按用途。
- **许可/坑**：GLB ≠ STEP；`step.parts`/KiCad 逐文件署名要求；不要用 AI 生成替代精密 CAD。

## 6. `culture` 文博 / 文化遗产 / 科普展览

- **槽位**：reconstruction（`colmap` / `meshroom` / `supersplat` / `nerfstudio`）· hero（`hunyuan3d-2.1` / `trellis-2` / `pixal3d`）· props（`sketchfab` / `polyhaven` / `nasa-3d-resources`）· tooling（`blender` / `meshlab` / `gltf-transform`）· viewer（`model-viewer` / `three.js` / `cesium`）
- **流程**：
  1. **先拿授权**（文物本体扫描与公开需馆藏方许可）。
  2. 环形拍 30–100 张 → COLMAP/Meshroom 重建；观感展示可 3DGS。
  3. MeshLab/Blender 清理、补洞、减面、烘焙 AO/法线。
  4. 缺失部分 AI 辅助复原 → 页面明确标注“复原/推测”。
  5. `model-viewer` / three.js 加热点讲解；大场景 Cesium。
- **预算**：50k–300k tris、2–4K 贴图、GLB ≤ 15MB。
- **许可/坑**：严格区分“扫描实测”与“AI 复原”；Sketchfab 的 CC-BY-NC 不可商用；3DGS 体积大要压缩。

## 7. `character` 角色 / 虚拟人

- **槽位**：generator（`anny` / `mpfb2` / `makehuman` / `kaykit` / `quaternius`）· research（`smplx` / `flame` / `smal` / `star`）· tooling（`blender` / `gltf-transform`）· viewer（`three.js` / `model-viewer`）
- **流程**：
  1. 许可优先：`anny`（Apache-2.0）或 `mpfb2`/`makehuman`（核心资产 CC0）。
  2. Anny：Python 调体型 → 导出 mesh + 163 骨骼 → Blender 上材质/衣服/表情。
  3. MPFB2：Blender 4.2+ 扩展，滑块捏人 + 服装资产 + Rigify 绑定。
  4. 导出 GLB（含 skin + 动画），three.js `AnimationMixer` 播放。
- **预算**：5k–30k tris（网页）、1–2K 贴图、骨骼 ≤ 163（Anny）。
- **许可/坑**：SMPL 家族仅研究；Anny 的 SMPL-X 互操作拓扑仅非商用；多视角角色图生 3D 背面易崩。

## 8. `web` 网页 3D 展示 / 交互 / AR

- **槽位**：viewer（`model-viewer` / `three.js` / `react-three-fiber` / `babylonjs` / `cesium`）· tooling（`gltf-transform` / `meshoptimizer` / `draco`）· props（`kenney` / `polyhaven` / `quaternius`）
- **流程**：
  1. 选交付形态：`<model-viewer>` 一行嵌入 或 three.js/R3F 应用。
  2. `gltf-transform inspect` → `optimize`；贴图 KTX2/WebP，几何 Draco/Meshopt。
  3. 环境光：Poly Haven HDRI 或 `RoomEnvironment`。
  4. 加载体验：poster、进度、懒加载、移动端 LOD/低清。
  5. 可访问性：键盘控制、`prefers-reduced-motion`、文字替代。
- **预算**：GLB ≤ 3–8MB、≤100k tris（桌面）/ ≤30k（移动）、贴图 ≤ 2K、draw call ≤ 50。
- **许可/坑**：Draco/KTX2 要配 loader；本地 `file://` 被 CORS 拦；别为减面把轮廓减没。

## 9. `rapid-prototype` AI 快速概念原型

- **槽位**：generator（`trellis-2` / `trellis` / `hunyuan3d-2.1` / `triposr` / `triposg` / `pixal3d` / `stable-fast-3d` / `instantmesh`）· tooling（`blender` / `gltf-transform` / `meshlab`）· viewer（`model-viewer` / `three.js`）
- **流程**：
  1. 输入图：单物体、居中 60–80%、纯背景、均匀光、≥512px。
  2. 快 → TripoSR / SF3D；质量+可商用 → TRELLIS.2 / Pixal3D；中文生态+PBR → Hunyuan3D 2.1。
  3. 多角度检查（背面/底面/碎片/法线/比例）。
  4. Blender 快修 → GLB → `templates/viewer.html` 预览。
- **预算**：10k–100k tris、贴图 1–2K。
- **许可/坑**：单图看不到背面；别当精确复刻；商用优先 MIT/Apache 模型。

## 10. `maker` 创客 / 3D 打印

- **槽位**：cad（`openscad` / `cadquery` / `build123d` / `freecad` / `build123d-mcp`）· parts（`step-parts` / `kicad-packages3d`）· tooling（`blender` / `meshlab`）· viewer（`model-viewer`）
- **流程**：
  1. 参数化建模（OpenSCAD 快 / build123d 精确）。
  2. STEP 进 FreeCAD 检查干涉；检查壁厚、悬垂、公差。
  3. 导出 STL/3MF；展示另出 GLB。
- **预算**：FDM 壁厚 ≥ 1.2mm（经验值）；导出前查水密。
- **许可/坑**：Blender 不是 CAD；STL 无单位（确认 mm）；AI 网格别直接打印。

## 11. `scene` 大场景 / 世界生成 / 数字孪生

- **槽位**：generator（`hunyuan3d-worldclaw` / `trellis-2` / `hunyuan3d-2.1`）· props（`kenney` / `quaternius` / `kaykit` / `polyhaven`）· reconstruction（`colmap` / `meshroom` / `nerfstudio` / `supersplat`）· tooling（`blender` / `gltf-transform` / `meshoptimizer`）· viewer（`cesium` / `babylonjs` / `three.js`）
- **流程**：
  1. 灰盒（blockout）：体量、道路、动线 → 再换细节。
  2. 模块化资产拼装 + 重点建筑单独建/生成。
  3. 分块（50–100m）/ 3D Tiles / LOD / 视锥剔除。
  4. 写实环境：Poly Haven HDRI + 雾/天空盒。
- **预算**：单块 ≤ 200k tris、贴图 1–2K、单块 ≤ 5MB。
- **许可/坑**：WorldClaw 未声明许可（仅实验）；draw call 与贴图内存是瓶颈；数字孪生保留地理坐标与尺度基准。

## 快速对照：场景 → 首选资产 id

| 场景 | 首选生成/重建 | 首选现成资产 | 交付 |
| --- | --- | --- | --- |
| education | hunyuan3d-2.1 / trellis-2 | kenney / quaternius / nasa-3d-resources | model-viewer |
| game | trellis-2 / pixal3d | kaykit / quaternius / kenney | GLB/FBX → 引擎 |
| ecommerce | hunyuan3d-2.1 / stable-fast-3d | polyhaven | model-viewer |
| architecture | meshroom / colmap / nerfstudio | polyhaven | cesium / three.js |
| mechanical | build123d / cadquery / openscad | step-parts / kicad-packages3d | STEP + GLB |
| culture | colmap / meshroom / 3dgs | sketchfab(CC0/CC-BY) / polyhaven | model-viewer |
| character | anny / mpfb2 | kaykit（低模角色） | GLB（含骨骼） |
| web | — | kenney / polyhaven | three.js / model-viewer |
| rapid-prototype | trellis-2 / triposr / hunyuan3d-2.1 | — | GLB + viewer |
| maker | openscad / build123d / freecad | step-parts | STL/3MF/STEP |
| scene | hunyuan3d-worldclaw(实验) / trellis-2 | kenney / quaternius / kaykit | 3D Tiles / 分块 |
