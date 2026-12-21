# 格式、规范化与性能优化

> 目标：任何来源的资产（CC0 包、AI 生成、扫描、CAD）→ 统一的、可上线的 GLB。
> 相关命令见 `references/catalog-tools-engines.md`；脚本模板见 `templates/blender_prepare_glb.py`。

## 1. 格式选择矩阵

| 格式 | 用途 | 单位/轴向 | 备注 |
| --- | --- | --- | --- |
| **GLB / glTF 2.0** | Web、引擎、AR 首选交付 | 米；+Y up；正面 +Z | PBR metallic-roughness；可含动画/蒙皮/形态键 |
| FBX | Unity/Unreal/Blender 交换 | 厘米/米、Z-up 混杂 | 会带额外材质/相机/灯光，需清理 |
| OBJ (+MTL) | 老式交换、打印 | 无统一单位 | 不支持 PBR/动画；文件多 |
| USD / USDZ | Apple AR、影视管线 | 米；Z-up（USD 常见） | iOS Quick Look 需 USDZ |
| STL / 3MF | 3D 打印 | 毫米（约定） | 不含单位/颜色；3MF 可含颜色/多材料 |
| STEP / IGES | CAD 精确交换 | 毫米 | 制造/装配用，不能直接上网页 |
| PLY / SPLAT / SOG | 3D 高斯泼溅 | — | 观感驱动，不可编辑；网页需压缩 |

**统一交付：GLB**（可再压成 Draco/Meshopt + KTX2/WebP）。

## 2. 规范化 8 件事（导入后先做）

1. **单位**：1 单位 = 1 米；来源于低模包/扫描/STEP 的先量包围盒确认（人高 ≈ 1.7）。
2. **轴向**：glTF 是 +Y up；Blender 是 +Z up（导出时自动转）；CAD/扫描常 Z-up。
3. **原点/枢轴**：放在模型底面中心（落地）或关节处（角色）；避免偏心导致旋转乱飞。
4. **变换应用**：Apply Rotation & Scale（`bpy.ops.object.transform_apply`），避免缩放 0.01 之类的坑。
5. **法线**：重算外侧法线；检查背面剔除是否导致破洞（双面材质尽量少用）。
6. **材质**：统一 Principled BSDF → glTF PBR；删除未使用材质；限制材质数量（1–3 个/资产）。
7. **贴图**：2 的幂尺寸（512/1024/2048）；合并/图集；检查 sRGB（颜色贴图）vs 线性（法线/粗糙度/AO）。
8. **命名**：对象/材质/贴图语义化（`hero_artifact`, `MAT_metal`），方便脚本与引擎管理。

## 3. 性能预算（起点，不是铁律）

| 场景 | 单件三角面 | 贴图 | 压缩后 GLB | 备注 |
| --- | --- | --- | --- | --- |
| 网页 hero 展示 | 30k–100k | 1–2K PBR | ≤ 5–10 MB | 首屏 poster + 懒加载 |
| 教育/移动端互动 | 5k–30k | 512–1K | ≤ 2–3 MB | 低端平板/手机 |
| 低模/像素风游戏 | 300–3k（角色 3k–15k） | 128–1K 图集 | — | 1–3 材质 |
| 网页中大型场景 | 单块 ≤ 200k | 1024–2048 | 单块 ≤ 5 MB | 分块/3D Tiles/LOD |
| 文博扫描展示 | 50k–300k | 2048–4096 | ≤ 15 MB | 可减面 + 法线烘焙 |

- draw call 比三角面更常成为瓶颈：合并网格、合并材质、用实例化（InstancedMesh）。
- 3DGS 另算：原始 PLY 数十至数百 MB，网页必须用 SOG/压缩并分块。

## 4. 优化流水线（GLB）

```bash
# 1) 看体检报告
npx @gltf-transform/cli inspect model.glb

# 2) 一键优化（去重、实例化、减面、贴图压缩等）
npx @gltf-transform/cli optimize model.glb model.opt.glb

# 3) 需要更激进：先缩贴图，再压几何
npx @gltf-transform/cli resize --width 1024 --height 1024 model.glb model.1k.glb
npx @gltf-transform/cli draco model.1k.glb model.draco.glb
# 或 Meshopt / gltfpack
gltfpack -i model.1k.glb -o model.pack.glb -cc

# 4) 校验（Khronos glTF Validator，可在线 https://github.khronos.org/glTF-Validator/）
npx gltf-validator model.pack.glb
```

加载端配套：
- Draco → `DRACOLoader`（设 decoderPath）
- Meshopt → `MeshoptDecoder`（`loader.setMeshoptDecoder(MeshoptDecoder)`）
- KTX2 → `KTX2Loader` + basis 转码器
- WebP → 浏览器原生支持，无需额外 loader

## 5. Blender 无头规范化（推荐模板）

```bash
blender -b --python templates/blender_prepare_glb.py -- \
  --input raw.glb --output out.glb \
  --apply-transforms --join --max-tris 60000 --texture-size 1024
```

脚本会打印摘要（三角面前后、材质数、输出大小）。渲染后仍要目视检查：轮廓、贴图、动画是否损坏。

## 6. 3DGS 路线（观感优先）

1. 拍摄：绕物体一圈（60–150 张）或视频抽帧，避免运动模糊。
2. 训练：`nerfstudio`（`ns-process-data` → `ns-train splatfacto`）或 Meshroom/COLMAP 出位姿再训。
3. 清理：`supersplat` 浏览器编辑（裁掉浮空、压扁地面、调色），导出 SOG/压缩 PLY。
4. 网页：PlayCanvas / three.js 的 splat 渲染方案；大场景分块。

限制：不能当精确几何用于 CAD/碰撞；商用注意训练代码与数据的许可（避开 Inria 原版非商业实现）。

## 7. 常见故障排查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 网页打不开本地模型 | `file://` CORS | 用 `python3 -m http.server` 或内嵌 |
| 模型全黑/发光 | 材质节点不是 Principled，或贴图未打包 | Blender 检查材质；导出前 `img.pack()`；glTF 用标准 PBR |
| 模型小到看不见 / 巨大 | 单位不对（cm/m/mm） | 量包围盒，统一到米 |
| 旋转中心乱飞 | 原点偏心 / 未应用变换 | 设原点到几何中心或底部中心；apply transforms |
| 法线像“翻面” | 法线朝内 / 负缩放 | 重算法线；apply scale |
| Draco 模型加载失败 | 没配 DRACOLoader / wasm 路径错 | 配置 decoderPath |
| KTX2 加载失败 | 没配 KTX2Loader/basis | 配置 transcoderPath |
| 面数骤降后破洞 | 减面过度 | 调高比例或分部件减面，保留轮廓边 |
| 贴图糊 | 压缩多次或分辨率选太低 | 从原始资产重新导出，别链式压缩 |

## 8. 交付前自检表

- [ ] `gltf-transform inspect` 面数/材质/贴图符合预算
- [ ] GLB 在浏览器（`templates/viewer.html`）与目标引擎里都打开过
- [ ] 多角度（正面/背面/底面/近景）无破面、无浮空、无缺贴图
- [ ] 原点、尺度、朝向正确
- [ ] 动画/交互/AR 正常（如有）
- [ ] `asset-manifest.json` + `CREDITS.md` 已记录来源与许可
- [ ] 首屏体验：poster、加载进度、移动端降级
