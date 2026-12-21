# 目录 B · 参数化人体 / 动物模型

> 参数化模型 = 用少量参数（体型、姿态、表情）驱动一个标准拓扑网格，适合做可控角色，而不是“一次生成一个网格”。
> 查询：`python3 scripts/search_assets.py --category parametric-human`

## 速览

| id | 名称 | 许可 | 商用 | ★ | 适用 |
| --- | --- | --- | --- | --- | --- |
| `anny` | Anny (NAVER LABS) | **Apache-2.0** | ✅ | 695 | 开源可商用的现代参数化人体（婴幼儿→老年） |
| `makehuman` | MakeHuman | 代码 AGPL-3.0 / 核心资产 CC0 | ✅（导出的模型 CC0） | 1716 | 桌面滑块捏人、导出网格 |
| `mpfb2` | MPFB2（Blender 插件） | 代码 GPL-3.0 / 核心资产 CC0 | ✅（导出的模型 CC0） | 898 | 在 Blender 里捏人 + 穿衣 + Rigify 绑定 |
| `smplx` | SMPL-X | 研究许可（非商用） | ⛔ | 2801 | 学术界事实标准（身体+手+脸） |
| `flame` | FLAME | 研究许可（非商用） | ⛔ | — | 头/面部参数化、表情 |
| `smal` | SMAL | 研究许可（非商用） | ⛔ | — | 四足动物 |
| `star` | STAR | 研究许可（非商用） | ⛔ | — | 更紧凑的 SMPL 替代 |

## 1. Anny（首选可商用）

- 仓库：https://github.com/naver/anny ；演示：https://anny-demo.europe.naverlabs.com/
- 定位：**可微、可解释、开放**的人体参数化模型；基于 MakeHuman 的 CC0 数据与 MPFB2 资产，NAVER 以 Apache-2.0 发布。
- 关键数字（来自论文/官方说明）：14,718 顶点；163 骨骼；11 项语义体型参数（性别、年龄、身高、体重、肌肉、比例等）+ 256 个局部 blendshape；覆盖婴幼儿到老年；支持 LBS 蒙皮与 Blender 兼容骨架。
- 安装：`pip install anny`（PyTorch）。
- 用法要点：
  1. 设置体型参数（gender / age / height / weight / muscle / proportions…）得到 mesh + skeleton；
  2. 设置姿态（或接 MediaPipe 等姿态输入）驱动骨骼；
  3. 导出：写 OBJ/GLB 到磁盘，或导入 Blender 继续做衣服/材质/动画。
- 注意：仓库里与 **SMPL-X 互操作的拓扑仅限非商用**（单独下载的非商业包）；Apache-2.0 覆盖的是 Anny 自己的拓扑与代码。

## 2. MakeHuman + MPFB2（CC0 角色管线）

- MakeHuman（独立桌面应用，Python/Qt）：滑块捏人、年龄/性别/体型/种族混合、服装/皮肤/发型资产库、导出 FBX/OBJ 等。
  - **2020 年许可澄清**：应用代码 AGPL-3.0；**核心资产（基网格、targets、proxies、贴图）与导出模型均为 CC0**。
  - 第三方社区资产（社区皮肤、衣服、发型）各自许可不同，商用前逐个核对。
- MPFB2（MakeHuman for Blender，Blender 4.2+ 扩展）：
  - 在 Blender 里实现大部分 MakeHuman 功能（捏人、穿衣、骨骼、Rigify、程序化皮肤/眼睛材质）；
  - 代码 GPL-3.0，核心资产 CC0——**导出模型和贴图是 CC0**，不会传染 GPL。
  - 安装：`extensions.blender.org` 搜索 MPFB，或从 GitHub `makehumancommunity/mpfb2` 本地安装。
- 适用：教育/游戏/课件中需要“可解释、可控制、完全合法”的通用人物时，优先 Anny 或 MPFB2。

## 3. 研究系（SMPL 家族：⛔ 仅研究，商用走 Meshcapade）

| 模型 | 覆盖 | 入口 |
| --- | --- | --- |
| SMPL | 裸体人体（无脸/手关节） | https://smpl.is.tue.mpg.de/ |
| MANO | 手 | https://mano.is.tue.mpg.de/ |
| SMPL-X | 身体 + 手 + 脸 | https://smpl-x.is.tue.mpg.de/ |
| FLAME | 头 / 脸 | https://flame.is.tue.mpg.de/ |
| STAR | 稀疏关键点人体 | https://star.is.tue.mpg.de/ |
| SMAL | 四足动物 | https://smal.is.tue.mpg.de/ |

- 许可：Max Planck 的 **Software Copyright License for non-commercial scientific research purposes**——仅限非商业科研、非商业教育、非商业艺术；禁止商用产品/服务、禁止用于军事/监控/色情等。
- 商用：通过 **Meshcapade** 获取商业授权（SMPL、SMPL+H、SMPL-X、STAR 等）。
- 研究场景下它们是顶点对应、动作捕捉、HMR 的事实标准；做产品原型请换 `anny` / `mpfb2` / `makehuman`。
- 只装 Python 包（`pip install smplx`）不等于拿到权重；权重必须在官网注册下载并同意许可。

## 推荐工作流（可商用路线）

```
需求：可控体型角色
 ├─ 快速、代码驱动 → Anny（PyTorch 参数 → OBJ/GLB → Blender 修材质）
 ├─ 要穿衣/发型/绑定 → MPFB2（Blender 4.2+）→ Rigify → 导出 GLB
 └─ 要独立桌面捏人 → MakeHuman → 导出 FBX/OBJ → Blender
```

导出前检查：
- 比例（1 单位 = 1 米；Anny 默认 y-up/单位见文档）、原点在脚底中心；
- 骨骼命名与层级（导入 Unity/Godot 前测试动画）；
- 面数（网页端 ≤ 30k，游戏 ≤ 15k；可用 Blender Decimate 或 meshoptimizer）；
- 材质从 Principled BSDF 转 glTF PBR（防止导出后变黑/发光）；
- 记录 CREDITS（Anny 需保留 Apache 声明；CC0 无需署名但建议记录来源）。
