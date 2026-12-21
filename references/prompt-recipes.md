# LLM 提示词与代码处方

> 给“使用本 skill 的大语言模型”看的操作手册：怎样问、怎样选、怎样写脚本、怎样交付。

## 1. 接到 3D Build 请求时的标准动作

```
1) 读 SKILL.md → 判断场景 id（education / game / ecommerce / architecture / mechanical /
   culture / character / web / rapid-prototype / maker / scene）
2) python3 scripts/plan_scene.py --scene <id> --commercial <any|allowed|only>
3) python3 scripts/search_assets.py --query "<关键词>" --scene <id>
4) python3 scripts/resolve_asset.py <候选 id>   # 核对许可、运行时、安装方式
5) 写 Scene Brief（templates/scene-brief.md）→ 给槽位表
6) 执行：下载/生成 → 规范化（Blender 脚本）→ 优化（gltf-transform）→ 展示（model-viewer）
7) 交付：文件 + asset-manifest.json + CREDITS.md + 验收清单
```

**回答里必须包含**：所选资产 id 与许可、为什么选它、获取/安装步骤、规范化与预算、验收方式。
**回答里不要有**：凭记忆编造的 star 数/许可；未在清单中的资产 id；跳过许可证检查的“可商用”。

## 2. 开工前的澄清问题（最多 4 个）

- 这个 3D 场景用在哪里？（课件网页 / 游戏引擎 / 电商详情页 / 打印 / 展馆大屏）
- 是否商用、是否需要免署名？（决定能不能用 conditional / CC-BY / research-only）
- 要“现成资产拼装”还是“AI 生成新模型”，还是“代码程序化建模”？
- 交付格式与性能上限？（GLB ≤ ? MB、面数、贴图、是否要动画/AR）

其余细节用合理默认值并注明“默认”。

## 3. 让文生图模型画出“适合图生 3D 的输入图”

图生 3D 的质量 80% 取决于输入图。写图生图提示词时套这个结构：

```
[主体]，[风格/材质]，single object, centered, full object visible,
front view, orthographic projection, plain white background, soft even studio lighting,
no shadow, no text, no watermark, high detail, 1024x1024
```

示例（中文场景 → 英文提示词更好用）：

- 川剧脸谱摆件：
  `A stylized Sichuan opera mask ornament, low-poly stylized, matte painted material, single object, centered, front view, orthographic, plain white background, soft even studio lighting, no shadow, no text, 1024x1024`
- 竹子（教学模型）：
  `A single bamboo stalk with leaves, stylized educational model, game-ready, single object, centered, full length visible, front view, orthographic, white background, even lighting`
- 恐龙骨架：
  `A T-rex skeleton model, museum exhibit style, single object, side view, orthographic, plain white background, even lighting, no shadow`

禁忌：多物体、手持、透视夸张、强逆光/强投影、文字 Logo、透明玻璃、被遮挡。

## 4. 让 LLM 生成 3D 代码的提示词模板

### 用 three.js 搭展示页

```
用 three.js 写一个单文件 HTML 查看器：
- 加载 ./model.glb（GLTFLoader + DRACOLoader + KTX2Loader）
- 环境光用 RoomEnvironment（PMREMGenerator），OrbitControls 带阻尼
- 画布铺满窗口，DPR 上限 2，窗口 resize 自适应
- 加一个“自动旋转”开关和“重置视角”按钮
- 不要用任何构建工具，用 importmap 引 three
```

### 用 Blender 无头脚本做规范化

```
写一个 Blender 4.x 的 bpy 脚本：
- 导入 raw.glb，打印三角面数、包围盒、材质数、贴图列表
- 应用旋转和缩放；把原点设到包围盒底面中心
- 若三角面 > 60000 则加 Decimate 修改器按比例减面
- 把所有贴图缩到最长边 ≤1024 并 pack
- 导出 out.glb（export_format='GLB', export_yup=True, export_apply=True）
```

（可先直接用 `templates/blender_prepare_glb.py`。）

### 用 build123d 参数化建模

```
用 build123d 写一个参数化支架：
- 长 40mm 宽 30mm 厚 6mm 的底板，四角各一个 4.2mm 通孔（孔距 24x14）
- 中间开一个 12x8mm 的方孔
- 导出 bracket.step 和 bracket.stl
- 打印尺寸与包围盒尺寸
```

## 5. 交付回答的推荐结构

```markdown
**结论**：一句话（选了什么路线，产出什么）

**资产选型**
| 槽位 | 资产 id | 许可 / 商用 | 用途 |
| --- | --- | --- | --- |

**执行步骤**
1. …
2. …

**规范化与预算**
- 面数 / 贴图 / GLB 体积 / 压缩命令

**验收清单**
- [ ] …

**许可记录**
- CREDITS.md / asset-manifest.json 摘要
```

## 6. 本地预览与检查命令速查

```bash
# 启动本地服务器（避免 file:// CORS）
python3 -m http.server 8000
# 打开 templates/viewer.html?src=model.glb

# 体检 + 优化
npx @gltf-transform/cli inspect model.glb
npx @gltf-transform/cli optimize in.glb out.glb

# Blender 无头预处理
blender -b --python templates/blender_prepare_glb.py -- --input raw.glb --output out.glb --apply-transforms --join --max-tris 60000 --texture-size 1024
```

## 7. 反模式（不要这样写）

- ❌ “Hunyuan3D 是 Apache 2.0 可以随便商用” → 错，社区许可有地域/MAU/训练限制。
- ❌ “SMPL-X 代码在 GitHub，所以可以商用” → 错，权重是研究许可。
- ❌ “Kenney 的模型太简单，用 AI 重生成一套写实角色更省事” → 风格统一 + 许可干净的低模往往更快上线。
- ❌ 在没运行 `inspect` 的情况下声称“已优化到 2MB”。
- ❌ 只给文字方案、不给可运行的文件/命令/脚本。
- ❌ 把 AI 生成的文物/解剖模型描述为“精确复原”。

## 8. 常见追问的快捷回答

- **“有没有免费可商用的模型库？”** → Kenney / Quaternius / KayKit / Poly Haven（CC0）；混合平台见 licensing.md。
- **“一张图怎么变 3D？”** → `rapid-prototype` 场景；快用 `triposr`，质量用 `trellis-2`，中文生态用 `hunyuan3d-2.1`。
- **“网页怎么放 3D 模型？”** → GLB + `model-viewer`（最简）或 three.js；压缩用 glTF-Transform。
- **“怎么做人物？”** → 可商用：`anny` / `mpfb2` / `makehuman`；研究：SMPL-X / FLAME。
- **“机械零件怎么建？”** → `build123d` / `cadquery` / `openscad` + `step-parts`；别用 AI 图生 3D。
