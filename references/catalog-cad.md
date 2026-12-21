# 目录 D · CAD / 工业 / 电子 / 3D 打印

> 查询：`python3 scripts/search_assets.py --category cad`
> 场景规划：`python3 scripts/plan_scene.py --scene mechanical --commercial allowed`

## 速览

| id | 类型 | 许可 | 商用 | ★ | 说明 |
| --- | --- | --- | --- | --- | --- |
| `step-parts` | 零件库（12,000+ STEP） | MIT（原创）+ 第三方 CC-BY/CC-BY-SA 逐文件 | ⚠️ 逐文件 | 487 | 螺丝/轴承/型材/开发板/电机/机器人关节；含 API、llms.txt、agent skill |
| `kicad-packages3d` | 电子元件 3D 库 | CC-BY-SA-4.0 + KiCad 例外 | ✅（署名+同享） | 510 | 电阻/连接器/芯片座；主库在 GitLab |
| `freecad` | 参数化 CAD | LGPL-2.1 | ✅ | 36757 | 零件/装配/BIM/FEM/工程图 |
| `openscad` | 代码 CAD（CSG） | GPL-2.0 | ✅ | 10948 | 脚本建模 + CLI 批处理 |
| `cadquery` | Python CAD（OCCT） | Apache-2.0 | ✅ | 6346 | 精确尺寸、STEP/STL |
| `build123d` | Python CAD 库 | Apache-2.0 | ✅ | 4215 | 现代 API，适合 LLM 生成 |
| `build123d-mcp` | MCP Server | Apache-2.0 | ✅ | 206 | 让 agent 直接建/改/截图 build123d 模型 |

## 选型建议

- **找现成标准件** → `step-parts`（先搜 `https://www.step.parts/`）；电子元件 → `kicad-packages3d`。
- **写代码建精确零件** → `build123d` 或 `cadquery`（Python）；更轻的 CSG → `openscad`。
- **做装配/工程图/BIM/有限元** → `freecad`。
- **让 LLM/agent 直接迭代 CAD** → `build123d-mcp`（MCP）。
- **3D 打印** → `openscad` / `build123d` 导出 STL/3MF，切片软件确认单位 mm 与水密性。

## 代码示例

### OpenSCAD（一个带螺纹孔的参数化支架）

```scad
// bracket.scad
w = 40; d = 30; h = 6; hole = 4.2;
difference() {
  cube([w, d, h], center = false);
  for (x = [8, w - 8], y = [8, d - 8])
    translate([x, y, -1]) cylinder(h = h + 2, d = hole, $fn = 32);
}
```
CLI：`openscad -o bracket.stl bracket.scad`

### build123d（Python）

```python
from build123d import *

with BuildPart() as part:
    Box(40, 30, 6)
    with Locations((0, 0, 6)):
        with GridLocations(24, 14, 2, 2):
            Hole(4.2)

export_step(part.part, "bracket.step")
export_stl(part.part, "bracket.stl")
```

### CadQuery（Python）

```python
import cadquery as cq

result = (
    cq.Workplane("XY")
    .box(40, 30, 6)
    .faces(">Z").workplane()
    .rect(24, 14, forConstruction=True).vertices()
    .hole(4.2)
)
cq.exporters.export(result, "bracket.step")
```

## 从 CAD 到展示（STL/STEP → GLB）

CAD 模型是 B-Rep 精确几何，不能直接上网页。展示版走：

1. 用 FreeCAD / CadQuery 细分（tessellate）导出 STL 或 OBJ；或在 FreeCAD 里导出 glTF（新版支持）。
2. Blender 导入 STL/OBJ → 合并、重算法线、加材质（金属度/粗糙度）→ 导出 GLB。
3. `npx @gltf-transform/cli optimize in.glb out.glb` 压体积。
4. 展示与制造分离：**交付源文件用 STEP/FCStd/SCAD，展示用 GLB**。

## 许可注意

- `step.parts`：顶层 MIT 只覆盖“原创部分”；KiCad 派生 → CC-BY-SA-4.0（带 KiCad 例外）、FreeCAD-library 派生 → CC-BY-3.0、SparkFun → CC-BY-4.0 / CC-BY-SA-4.0、Adafruit → MIT。再分发零件文件时保留 `THIRD_PARTY_NOTICES.md` 与署名。
- `kicad-packages3d`：CC-BY-SA-4.0 WITH KiCad-libraries-exception；用于 PCB 设计无碍，单独再分发模型文件需署名 + 相同方式共享。
- FreeCAD（LGPL-2.1）、OpenSCAD（GPL-2.0）：对**软件本身**的修改有开源义务；用它们产出的模型/工程文件不属于软件衍生，可自由使用。

## 常见坑

- 单位：STEP/STL 默认毫米，glTF 默认米 → Blender 里确认 `Unit Scale`。
- 不要把渲染用减面网格拿去开模。
- FreeCAD 的 `.FCStd` 是 zip 工程，别只拷其中单个文件。
- 机械场景不需要 AI 图生 3D；精度要求高时**优先 CAD 参数化**。
