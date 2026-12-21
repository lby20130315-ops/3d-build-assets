# 目录 A · AI 生成 3D（图生 3D / 文生 3D / 世界生成）

> 数据截至 2026-12-21（stars 来自 GitHub connector 实测；许可证以仓库 LICENSE 为准）。
> 查询命令：`python3 scripts/search_assets.py --category ai-generation --commercial allowed`
> 查看单条：`python3 scripts/resolve_asset.py trellis-2`

## 速览表

| id | 模型 | 输入 → 输出 | 许可（商用） | ★ | 最适合 |
| --- | --- | --- | --- | --- | --- |
| `trellis-2` | Microsoft TRELLIS.2 (2025-11, 4B) | 图/文 → 网格 + PBR + 高斯 | MIT（✅） | 13857 | 质量与许可最均衡，新项目首选 |
| `trellis` | Microsoft TRELLIS (CVPR'25) | 图/文 → 网格 + PBR + 高斯 | MIT（✅） | 14637 | 生态成熟、教程/ComfyUI 节点多 |
| `hunyuan3d-2.1` | 腾讯 Hunyuan3D 2.1 | 图 → 网格 + PBR 贴图 | 社区许可（⚠️ 有条件） | 4815 | 中文生态、PBR 贴图好 |
| `hunyuan3d-2` | 腾讯 Hunyuan3D 2.0 | 图/文 → 网格 + 贴图 | 社区许可（⚠️ 有条件） | 15992 | 社区最大、Windows 整合包 |
| `pixal3d` | TencentARC Pixal3D (SIGGRAPH 2026) | 图 → 网格 + 贴图 | MIT（✅） | 2847 | 像素对齐、与输入图一致性好 |
| `triposr` | TripoSR (VAST/Stability) | 图 → 网格 | MIT（✅） | 7746 | 最快最轻的基线（~0.5s） |
| `triposg` | TripoSG (VAST) | 图 → 高保真形状 | MIT（✅） | 2039 | 只做形状，需另配贴图 |
| `stable-fast-3d` | Stability AI SF3D | 图 → 带 UV 网格 + 贴图 | Stability 社区许可（⚠️ 年收入 ≤$1M 可商用） | 2030 | 批量快速原型、UV 已展开 |
| `instantmesh` | InstantMesh (Tencent ARC) | 图 → 网格 + 贴图 | Apache-2.0（✅） | 4675 | 稀疏视图 LRM 基线 |
| `dreamgaussian` | DreamGaussian (ICLR'24) | 图/文 → 高斯 → 网格 | MIT（✅） | 4365 | 高斯路线、生成快 |
| `lgm` | LGM (ECCV'24 Oral) | 图/文 → 高斯 + 网格 | MIT（✅） | 2128 | 多视图高斯研究 |
| `threestudio` | threestudio | 文/图 → 3D（SDS 框架） | Apache-2.0（✅） | 7074 | 算法实验，不是生产工具 |
| `hunyuan3d-worldclaw` | Hunyuan3D WorldClaw (2026-08) | 文/图 → 开放世界场景 | 未声明（⛔ 先确认） | 1499 | Agentic 世界生成实验 |

图例：✅ 可商用；⚠️ 附条件可商用；⛔ 未授权/仅研究。**商用前必须打开仓库 LICENSE 原文**。

## 按需求选（决策树）

1. **要可商用 + 质量好** → `trellis-2`（MIT）；生态兼容问题多 → `trellis`（MIT）。
2. **要快、机器小** → `triposr`（~0.5s，MIT）；要有贴图且快 → `stable-fast-3d`（注意年收入阈值）。
3. **中文项目 / 要现成 PBR 贴图 / 不介意社区许可** → `hunyuan3d-2.1`；老教程/整合包 → `hunyuan3d-2`。
4. **输入图细节多、要求“像原图”** → `pixal3d`（MIT）。
5. **只要形状，贴图另做** → `triposg`。
6. **做 3DGS 研究/玩高斯** → `dreamgaussian`、`lgm`；生产展示用 3DGS 请看 `references/catalog-tools-engines.md`。
7. **想生成整片场景/世界（实验性）** → `hunyuan3d-worldclaw`（无许可证声明，不要直接商用）。

## 许可证重点（最容易踩坑）

### Hunyuan3D（2.0 / 2.1）— 不是 Apache 2.0！
- 许可名：**Tencent Hunyuan 3D Community License**（GitHub 识别为 `Other`）。
- 已知条款（以仓库 LICENSE 为准）：
  - 地域：2.0 文本的 Territory 排除 **欧盟、英国、韩国**；
  - 规模：产品/服务月活超过 **100 万** 需向腾讯申请单独授权；
  - 使用：**不得用其产出/衍生去改进其他 AI 模型**（不能拿生成资产训练你自己的模型）；
  - 分发衍生需附带许可文本并标注修改。
- 结论：个人/教研/中小项目通常可以用；面向上述地区或大规模商业化要谨慎。

### Stability AI SF3D
- **Stability AI Community License**：个人/组织年收入（无论来源）**≤ 100 万美元** 可免费商用；超过需向 Stability AI 申请 Enterprise License。
- 输出物可用于商业项目，但许可随公司收入终止——成长型团队要提前规划。

### 其余 MIT / Apache 系列
- `trellis-2`、`trellis`、`pixal3d`、`triposr`、`triposg`、`dreamgaussian`、`lgm`：**MIT**（保留版权与许可声明即可）。
- `instantmesh`、`threestudio`：**Apache-2.0**（保留声明、附带 NOTICE）。
- 注意：**代码许可 ≠ 权重许可**。上表已按“代码+权重”整体判断；遇到 fork / 量化 / 第三方整合包（如 WinPortable、ComfyUI 节点）要另看它们的许可。

## 通用生成流水线

```
输入图准备 → 模型推理（本地 GPU / 在线）→ 多角度检查 → 网格清理 → 贴图/材质统一 → 减面 → glTF 导出 → 记录许可
```

1. **输入图**：单物体、居中、占画面 60–80%、纯色或透明背景、均匀光、无遮挡、≥512px；多图/多视角更好。
2. **推理**：按仓库 README 配置环境（多数需 CUDA GPU）；显存要求随模型规模差异大（`trellis-2` 的 4B 版本明显高于 `triposr`）。
3. **检查**：转一圈看背面、底面、浮空碎片、法线翻转、贴图拉伸、比例。
4. **清理**：Blender 删除碎片 / 补洞 / 重算法线 / 重拓扑（游戏用）。
5. **导出**：GLB（Y-up、米制、PBR metallic-roughness、贴图 ≤1–2K）。
6. **记录**：在项目的 `asset-manifest.json` 记录模型 id、许可证、是否修改。

## 常见坑

- 单图生成永远“猜背面”：对称物体还行，角色/建筑背面常崩。
- 生成网格三角面通常很多且 UV 混乱，**不能直接进游戏/小程序**，要减面/重拓扑。
- 文字、Logo、机械螺纹、透明玻璃是弱项：需人工修或换建模路线。
- 生成前把图片里的水印/版权角色/真人脸处理掉，避免版权与肖像问题。
- 不要把 AI 生成物当“实测文物/精确解剖图”交付；注明“AI 示意”。
