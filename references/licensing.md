# 许可证指南 · 把“能不能用”变成 5 个问题

> 本文件是筛选与合规流程的辅助，不构成法律意见；**商用前以仓库 LICENSE 原文为准**。

## 1. 五个 class 一眼看懂

| license_class | 含义 | 商用 | 义务 | 典型 |
| --- | --- | --- | --- | --- |
| `cc0` | 公共领域贡献 | ✅ 无条件 | 无（建议记录来源） | Kenney、Quaternius、KayKit、Poly Haven |
| `permissive` | MIT / Apache-2.0 / BSD | ✅ 无条件 | 保留版权与许可声明（Apache 还有 NOTICE） | three.js、TRELLIS.2、TripoSR、Anny、Blender 输出 |
| `copyleft` | GPL / AGPL / LGPL / MPL | ✅（用工具产出的作品没问题） | 修改/分发**软件代码**时开源；不影响你用软件做出来的模型 | Blender、FreeCAD、OpenSCAD、MeshLab、COLMAP(BSD)、Meshroom(MPL) |
| `attribution` | CC-BY / CC-BY-SA | ✅ | 署名；SA 还要求衍生同许可 | KiCad 3D 库（CC-BY-SA+例外）、Poly Pizza 的 CC-BY 模型 |
| `conditional` | 自定义“社区许可”或平台条款 | ⚠️ 有条件 | 地域/规模/收入/用途限制需逐条读 | Hunyuan3D（地域+MAU+训练限制）、SF3D（年收入 $1M）、NASA 媒体规范 |
| `research-only` | 非商业科研/教育/艺术 | ⛔ | 不得商用 | SMPL-X、FLAME、SMAL、STAR、3DGS 原版实现 |
| `mixed` | 逐文件/逐模型不同 | ⚠️ 逐项核验 | 看每个文件的许可 | Poly Pizza、Sketchfab、step.parts、Objaverse-XL、glTF-Sample-Assets |
| `unknown` | 仓库未声明 | ⛔ 默认不用 | 联系作者 | WorldClaw（截至 2026-12 未附 LICENSE） |

## 2. 商用前必须回答的 5 个问题

1. **代码许可还是权重许可？**
   代码 MIT ≠ 模型权重 MIT。例：SMPL-X 的 GitHub 代码可下载，但权重是研究许可；Hunyuan3D 代码在 GitHub 但许可是社区协议。
2. **产出物（模型/贴图/渲染图）能不能商用？**
   - Blender / FreeCAD / OpenSCAD 等工具：产出物归你，可商用。
   - MakeHuman / MPFB2：核心资产与导出模型是 CC0，可商用。
   - SMPL 家族：产出物也受非商用限制。
3. **有没有规模/地域/收入/用途限制？**
   - Hunyuan3D 2.0 社区许可：Territory 排除欧盟/英国/韩国；MAU > 100 万需单独授权；不得用输出训练其他模型。
   - SF3D：年收入 > 100 万美元需企业授权。
   - NASA：不得暗示 NASA 背书。
4. **要不要署名 / 相同方式共享？**
   - CC-BY：必须署名（作者、来源链接、许可名、是否修改）。
   - CC-BY-SA：署名 + 衍生同样 CC-BY-SA。
   - MIT/Apache：保留版权声明文本（放进 `CREDITS.md` 或关于页）。
5. **AI 生成物有没有额外约束？**
   - 模型许可是否限制“用输出训练其他模型”（Hunyuan3D 明确禁止）。
   - 输入图片本身是否有版权/肖像/商标问题；不要让模型复刻受保护角色。
   - 平台 ToS（在线生成服务）可能比模型许可更严。

## 3. 推荐的合规动作

1. **`asset-manifest.json`**（见 `templates/asset-manifest.json`）：每个资产记录 `id / source_url / license / license_class / commercial / attribution / downloaded_at / modified`。
2. **项目根目录 `CREDITS.md`**（建议模板）：

```markdown
# Credits & Licenses

## 3D Assets
- <Asset name> — <author> — <source URL> — <license> — modified: yes/no
  - e.g. "KayKit Adventurers 1.0 — Kay Lousberg — https://kaylousberg.itch.io/kaykit-adventurers — CC0 1.0 — unmodified"

## Tools
- Blender (GPL-3.0-or-later) — used for modeling/export (output belongs to the project)
- glTF-Transform (MIT) — optimization

## AI-generated content
- <file> — generated with <model id + version> on <date> — license: <model license> — note: AI-assisted, not a measured artifact
```

3. **保留原始 LICENSE 文本**：随资产目录存一份 `LICENSE.txt`。
4. **混合许可时选最严的约束**：一个场景里有 CC0 + CC-BY，整包发布需满足 CC-BY（署名）。
5. **定期复核**：`data/assets.json` 里的 `updated_at` 是 2026-12-21；使用前可 `resolve_asset.py <id>` 看 note，并打开仓库确认最新 LICENSE。

## 4. 常见误区

- ❌ “GitHub 上能下就能商用” → 看 LICENSE。
- ❌ “CC-BY-NC 只要不赚钱就行” → 公司内部培训、带广告的免费产品都可能算商用，避免。
- ❌ “GPL 会传染我的模型/游戏” → 工具（Blender）不会；但**把 GPL 代码打进闭源产品**会。
- ❌ “Hunyuan3D 是 Apache 2.0” → 不是，是腾讯社区许可（有地域/MAU/训练限制）。
- ❌ “NASA 是公共领域” → 是 NASA 媒体规范，不是 CC0。
- ❌ “AI 生成的就没人有版权” → 模型许可仍可能约束输出用途；输入素材版权仍需你负责。
- ❌ “Poly Pizza 上都是 CC0” → 逐模型 CC0 / CC-BY；要 CC0 请回原作者包下载。

## 5. 数据字段说明（`data/assets.json`）

- `license`：人类可读的许可名（含条件摘要）。
- `license_class`：见上表，用于脚本过滤 `--license-class`。
- `commercial`：`yes`（无条件可商用）/ `conditional`（有条件）/ `no`（仅研究等）/ `unknown`。
- 脚本的 `--commercial allowed` = `yes + conditional`；`--commercial only` = 仅 `yes`。
- 这些字段是**筛选辅助**，不替代 README/LICENSE 原文。
