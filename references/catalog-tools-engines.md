# 目录 E · 建模 / 重建 / 渲染 / 优化工具链

> 查询：`python3 scripts/search_assets.py --category modeling-tool`（以及 `reconstruction` / `render-engine` / `optimization`）

## 1. 建模与网格处理

| id | 工具 | 许可 | ★ | 何时用 |
| --- | --- | --- | --- | --- |
| `blender` | Blender | GPL-3.0-or-later | 24069 | 一切：建模/雕刻/UV/烘焙/绑定/动画；无头脚本 `blender -b -P script.py` |
| `blockbench` | Blockbench | GPL-3.0 | 6393 | 低模/像素/方块风（Minecraft 风格） |
| `meshlab` | MeshLab | GPL-3.0 | 5981 | 网格修复/简化/点云转网格（扫描后处理） |

要点：
- **Blender 许可只约束软件本身**：你用 Blender 做的模型、渲染图归你，可商用（不是 GPL 传染）。
- 无头批处理是 LLM 的好朋友：`blender -b --python templates/blender_prepare_glb.py -- --input in.glb --output out.glb --max-tris 60000 --texture-size 1024`
- Blender 4.x 的 glTF 导出：`bpy.ops.export_scene.gltf(filepath=..., export_format='GLB', export_yup=True, export_apply=True)`。

## 2. 重建 / 扫描 / 3DGS

| id | 工具 | 许可 | 商用 | ★ | 输入 → 输出 |
| --- | --- | --- | --- | --- | --- |
| `colmap` | COLMAP | BSD-3-Clause | ✅ | 13498 | 多视角照片 → 相机位姿 + 点云/网格 |
| `meshroom` | Meshroom (AliceVision) | MPL-2.0 | ✅ | 13219 | 照片 → 带贴图网格（节点式 GUI，需 NVIDIA CUDA） |
| `open3d` | Open3D | MIT | ✅ | 14367 | 点云/网格处理 Python 库 |
| `nerfstudio` | Nerfstudio | Apache-2.0 | ✅ | 12381 | 照片/视频 → NeRF / 3DGS / 网格 |
| `gaussian-splatting` | 3DGS 原版（Inria） | 非商业研究许可 | ⛔ | 24755 | 照片 → 3DGS（不可商用） |
| `supersplat` | SuperSplat (PlayCanvas) | MIT | ✅ | 10864 | 浏览器内清理/裁剪/导出 3DGS |

选路：
- **要精确几何/可编辑网格** → COLMAP 或 Meshroom → MeshLab/Blender 清理。
- **只要高观感、不要求网格** → Nerfstudio / 3DGS → SuperSplat 清理 → 导出 SOG/PLY 网页展示。
- **要商用 3DGS** → 避开 Inria 原版实现；用 Nerfstudio 等 Apache-2.0 代码训练，并核对所用预训练权重/数据的许可。
- 3DGS 文件体积：原始 PLY 可达数百 MB；网页发布务必用 SuperSplat 的压缩格式（SOG）并做分块/降质。

## 3. Web 渲染与展示

| id | 引擎 | 许可 | ★ | 适用 |
| --- | --- | --- | --- | --- |
| `three.js` | three.js | MIT | 121862 | 自定义交互场景、教学演示、游戏化页面 |
| `react-three-fiber` | react-three-fiber | MIT | 34534 | React 项目里的 3D（配 drei） |
| `babylonjs` | Babylon.js | Apache-2.0 | 26734 | 完整引擎：物理、XR、较大场景 |
| `model-viewer` | Google model-viewer | Apache-2.0 | 8444 | 一行嵌入 GLB、自动相机、AR |
| `cesium` | CesiumJS | Apache-2.0 | 16104 | 地球/地图/城市级 3D Tiles |

### model-viewer 最小示例

```html
<script type="module" src="https://unpkg.com/@google/model-viewer/dist/model-viewer.min.js"></script>
<model-viewer src="model.glb" camera-controls auto-rotate ar shadow-intensity="1"
  environment-image="neutral" style="width: 100%; height: 480px"></model-viewer>
```

### three.js 最小示例（含 Draco / KTX2 装载思路）

```js
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.01, 1000);
camera.position.set(1.6, 1.2, 2.2);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;

const loader = new GLTFLoader();
loader.setDRACOLoader(new DRACOLoader().setDecoderPath('https://www.gstatic.com/draco/versioned/decoders/1.5.7/'));
loader.setKTX2Loader(new KTX2Loader().setTranscoderPath('https://unpkg.com/three@latest/examples/jsm/libs/basis/').detectSupport(renderer));

const gltf = await loader.loadAsync('model.glb');
scene.add(gltf.scene);
renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });
```

（`three/addons` 需通过 import map 或打包器解析；示例给的是核心 API 组合。）

## 4. 优化与压缩

| id | 工具 | 许可 | ★ | 作用 |
| --- | --- | --- | --- | --- |
| `gltf-transform` | glTF-Transform | MIT | 2201 | GLB 一站式优化 CLI（去重、减面、Draco/Meshopt、WebP/KTX2） |
| `meshoptimizer` | meshoptimizer / gltfpack | MIT | 9589 | 网格简化 + 压缩 + 顶点缓存优化 |
| `draco` | Draco | Apache-2.0 | 7597 | 几何压缩（需 DRACOLoader 解码） |

常用命令：

```bash
npx @gltf-transform/cli inspect in.glb            # 看面数/贴图/材质/draw calls
npx @gltf-transform/cli optimize in.glb out.glb   # 默认组合优化
npx @gltf-transform/cli resize --width 1024 --height 1024 in.glb out.glb
npx @gltf-transform/cli draco in.glb out.glb
npx @gltf-transform/cli webp in.glb out.glb       # 或 ktx2（需 toktx）
gltfpack -i in.glb -o out.glb -cc                  # meshoptimizer 压缩
```

注意：
- 先 `inspect` 再优化；贴图通常是体积大头，**先压贴图再加 Draco**。
- Draco 需要加载器端配置 `DRACOLoader`；KTX2 需要 `KTX2Loader` + basis 转码器；Meshopt 需要 `MeshoptDecoder`。
- 减面会破坏 UV/轮廓，hero 资产减面前后都要目视检查。

## 工具链组合（按场景）

- **网页展示**：model-viewer（或 three.js） + glTF-Transform + Poly Haven HDRI
- **游戏**：Blender + glTF-Transform/meshoptimizer → Unity/Godot/Unreal（或 three.js/Babylon）
- **扫描/文博**：COLMAP / Meshroom → MeshLab → Blender → glTF-Transform
- **3DGS 展示**：Nerfstudio → SuperSplat → three.js（PlayCanvas engine）或导出视频
- **CAD**：FreeCAD / build123d / OpenSCAD → STEP/STL → Blender → GLB
