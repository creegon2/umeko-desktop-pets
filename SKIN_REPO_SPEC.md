# Umeko Skin Repository Specification (v2)

任何符合本规范的 Git 仓库（公网 GitHub/GitLab/Gitee 或企业内网 Git 服务）或 HTTPS 静态镜像，都可以作为 **Umeko 皮肤仓库（Skin Repository）** 在 Umeko Desktop 中直接切换接入。

本规范同时支持两类皮肤资源：
1. **桌面伴侣（Desktop Companion / `pets`）**：
   - `skinFormat: "v1"`：GIF / WebP 帧动画包（`pet.json` `version: 1`）
   - `skinFormat: "v2"`：Live2D / 2.5D 实时交互骨骼包（`pet.json` `version: 2`, `live: {...}`）
2. **主角色形象（Main Character / `mainCharacters`）**：
   - 符合 Umeko Desktop 主角色包规范的 ZIP（包含 `manifest.json`、立绘、头像等）。

## 目录结构

```text
<skin-repo-root>/
├── catalog.json                         # 必填：皮肤目录索引（v2 协议，向后兼容 v1）
├── preview/                             # 必填：所有皮肤的 PNG 预览图（<= 4 MiB, <= 2048x2048）
│   ├── labrador.png
│   ├── characters/<collection>/<id>.png
│   └── main-characters/<collection>/<id>.png
├── dist/                                # 必填：可直接导入的 ZIP 归档
│   ├── SHA256SUMS
│   ├── animals/umeko-pet-<slug>-<ver>.zip
│   ├── characters/<collection>/umeko-pet-<id>-<ver>.zip
│   └── main-characters/<collection>/umeko-character-<id>-<ver>.zip
├── pets/                                # 可选：桌宠包源文件（供构建脚本使用）
└── main-characters/                     # 可选：主角色包源文件（供构建脚本使用）
```

> **内网/私有 Git 仓库按需拉取说明**：Umeko Desktop 接入自定义 Git 皮肤仓库时，会自动使用 `git clone --depth 1 --filter=blob:none --no-checkout` + `git sparse-checkout` 按需仅拉取 `catalog.json`、单张预览图与用户点击安装的单个 ZIP，**绝不会全量克隆仓库中的美术原片或历史版本**，且全程禁用 Git Hooks 与可执行脚本。

## `catalog.json` 字段规范（v2）

```json
{
  "format": "umeko-desktop-pets-catalog",
  "version": 2,
  "repository": {
    "id": "my-intranet-skins",
    "name": "公司内网皮肤仓库",
    "englishName": "Intranet Skin Repository",
    "description": "团队内部统一维护的桌面伴侣与主角色形象"
  },
  "categories": [
    { "id": "memes", "name": "网络热梗", "englishName": "Memes" },
    { "id": "anime", "name": "动漫角色", "englishName": "Anime" },
    { "id": "animals", "name": "萌宠动物", "englishName": "Animals" },
    { "id": "original", "name": "原创形象", "englishName": "Original" }
  ],
  "collections": [
    { "id": "internet-memes", "category": "memes", "name": "抽象热梗", "englishName": "Internet Memes" }
  ],
  "pets": [
    {
      "id": "maodie-live",
      "kind": "pet",
      "name": "圆头耄耋（Live2D）",
      "englishName": "Maodie (Live2D)",
      "category": "memes",
      "collection": "internet-memes",
      "skinFormat": "v2",
      "format": "live2d",
      "tags": ["圆头耄耋", "Live2D", "哈气"],
      "version": "2.0.0",
      "description": "经典写实站姿圆头耄耋 Live2D 桌面伴侣",
      "preview": "preview/characters/internet-memes/maodie-live.png",
      "download": "dist/characters/internet-memes/umeko-pet-maodie-live-2.0.0.zip",
      "bytes": 1120294,
      "sha256": "<64-hex-sha256>"
    }
  ],
  "mainCharacters": [
    {
      "id": "custom-assistant",
      "kind": "character",
      "name": "自定义角色",
      "englishName": "Custom Assistant",
      "category": "original",
      "collection": "team-original",
      "tags": ["原创", "主角色"],
      "version": "1.0.0",
      "description": "团队原创主角色立绘与人设包",
      "preview": "preview/main-characters/team-original/custom-assistant.png",
      "download": "dist/main-characters/team-original/umeko-character-custom-assistant-1.0.0.zip",
      "bytes": 2457600,
      "sha256": "<64-hex-sha256>"
    }
  ]
}
```

### 安全与校验规则

- 所有 `id`、`category`、`collection` 必须匹配 `[a-z][a-z0-9-]{0,47}`，且不得与 Umeko 内置形象 ID 冲突。
- `preview` 必须位于 `preview/` 下且为合法 PNG（`<= 4 MiB`，尺寸 `1..2048`）。
- `download` 必须位于 `dist/` 下且为合法 ZIP，安装前强制校验 `bytes` 与 `sha256`。
- 路径段禁止 `..`、绝对路径、符号链接及非法字符。
- 客户端同时兼容 `version: 1` 与 `version: 2` 的 `catalog.json`：对于旧版 `version: 1` 仓库，客户端自动根据 `format === "live2d"` 推导 `skinFormat`（`"v2"` 或 `"v1"`）。
