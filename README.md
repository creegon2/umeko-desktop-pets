# Umeko Desktop Pets

可直接导入 [Umeko Desktop](https://github.com/umeiko/umeko-desktop) 的桌宠资源。

## 动物

| 宠物 | 预览 | 下载 |
| --- | --- | --- |
| 拉布拉多 | ![拉布拉多](pets/animals/labrador/idle.gif) | [拉布拉多 ZIP](dist/animals/umeko-pet-labrador-1.1.0.zip) |
| 布偶猫 | ![布偶猫](pets/animals/ragdoll/idle.gif) | [布偶猫 ZIP](dist/animals/umeko-pet-ragdoll-1.1.0.zip) |
| 罗威纳 | ![罗威纳](pets/animals/rottweiler/idle.gif) | [罗威纳 ZIP](dist/animals/umeko-pet-rottweiler-1.1.0.zip) |

三只动物的 `1.1.0` 包提供待机、思考、工作、等待、完成、出错六段 512×512 透明循环 GIF，每段 56 帧。动作由 MiniMax H3 原生视频生成，绿幕抠像后保留全部正序帧。工作状态为四足原地走路。原片、控制图和实际提示词见[美术说明](art/README.md)。

## 人物

### BanG Dream!

| 宠物 | 预览 | 下载 |
| --- | --- | --- |
| 丰川祥子 / Sakiko Togawa | ![丰川祥子](preview/characters/bang-dream/sakiko-togawa.png) | [祥子 ZIP](dist/characters/bang-dream/umeko-pet-sakiko-togawa-1.0.1.zip) |
| 丰川祥子（语音版） / Sakiko Togawa (Voice) | ![祥子语音版](preview/characters/bang-dream/sakiko-ournotes.png) | [祥子语音版 ZIP](dist/characters/bang-dream/umeko-pet-sakiko-ournotes-1.0.0.zip) |
| 若叶睦 / Mutsumi Wakaba | ![若叶睦](preview/characters/bang-dream/mutsumi-wakaba.png) | [睦 ZIP](dist/characters/bang-dream/umeko-pet-mutsumi-wakaba-1.0.1.zip) |
| 薇欧拉 / Viola | ![薇欧拉](preview/characters/bang-dream/viola.png) | [薇欧拉 ZIP](dist/characters/bang-dream/umeko-pet-viola-1.0.1.zip) |

语音版 `sakiko-ournotes` 独立于原版，可同时安装。它包含七段 480×560 透明循环 WebP 动画和 88 句合成语音（Ogg/Opus）。

原版三人各含六种常规状态及一段稀有待机，共 21 段 **512×512 透明循环 GIF**。动画来自独立 H3 原生视频生成后的绿幕/洋红幕抠像，打包时逐字节保留交付 GIF，不从单张静图制造动作。角色资源位于 `pets/characters/bang-dream/`，美术出处、实际生成提示词和人设依据见 [人物说明](pets/characters/README.md)。

BanG Dream! 人物包 `1.0.1` 将工作状态更新为在实体笔记本电脑上打字，电脑与小桌贯穿整个循环。其余动作与人设保留。

### Hyouka / 冰菓

| 宠物 | 预览 | 下载 |
| --- | --- | --- |
| 千反田爱瑠 / Eru Chitanda | ![千反田爱瑠](preview/characters/hyouka/eru-chitanda.png) | [爱瑠 ZIP](dist/characters/hyouka/umeko-pet-eru-chitanda-1.0.0.zip) |

爱瑠 `1.0.0` 包含待机、思考、工作、等待、完成、出错与稀有待机七段 **512×512 透明循环 GIF**。工作时在有支撑的小桌上使用实体笔记本电脑。独立生成的 H3 原生视频经绿幕抠像后交付，包内 GIF 保持原始交付字节。设计图、实际提示词、来源与校验记录保存在 [爱瑠美术目录](art/characters/hyouka/eru-chitanda/)。

### Piapro / 初音未来

| 宠物 | 预览 | 下载 |
| --- | --- | --- |
| 初音未来 / Hatsune Miku | ![初音未来](preview/characters/piapro/hatsune-miku.png) | [初音 ZIP](dist/characters/piapro/umeko-pet-hatsune-miku-1.0.0.zip) |

初音 `1.0.0` 是已验收的**单待机版**：新造型参考图生成的一段 512×512、39 帧、1.8 秒透明循环 GIF。仅声明 `idle`，其他状态由客户端回退显示待机；不包含旧造型动作，也不提供彩蛋。H3 原生视频经蓝幕抠像后转换为 GIF，保留原生正序帧和交付字节。新图、实际提示词、原片、来源与验收记录见 [初音美术目录](art/characters/piapro/hatsune-miku/)。

### Yuexin Meow / 月薪喵

| 宠物 | 预览 | 下载 |
| --- | --- | --- |
| 月薪喵 / Yuexin Meow | ![月薪喵](preview/characters/yuexin-meow/yuexin-meow.png) | [月薪喵 ZIP](dist/characters/yuexin-meow/umeko-pet-yuexin-meow-1.0.0.zip) |

月薪喵 `1.0.0` 包含待机、思考、工作、等待、完成、出错及捂鼻扇风的稀有待机七段 **512×512 透明循环 GIF**，内嵌人设与原创互动台词。工作时使用实体笔记本和带支撑脚的小桌。动作由 MiniMax H3 原生参考图视频生成，绿幕经 CPU 抠像得到透明背景；GIF 保留交付原字节。设计、作者出处、原片、实际提示词与验收校验记录见 [月薪喵美术目录](art/characters/yuexin-meow/yuexin-meow/)。

### ONIMAI / 别当欧尼酱了！

| 宠物 | 预览 | 下载 |
| --- | --- | --- |
| 绪山真寻 / Mahiro Oyama | ![绪山真寻](preview/characters/onimai/mahiro-oyama.png) | [真寻 ZIP](dist/characters/onimai/umeko-pet-mahiro-oyama-1.0.0.zip) |

真寻 `1.0.0` 采用居家服造型，有六个常规状态与捂嘴打哈欠的稀有待机。工作时使用有支撑的小桌和实体笔记本，包内附人设与互动台词。详情见[真寻美术目录](art/characters/onimai/mahiro-oyama/)。

### Internet Memes / 网络表情

| 宠物 | 预览 | 下载 |
| --- | --- | --- |
| 奶蛙 / Milk Frog | ![奶蛙](preview/characters/internet-memes/milk-frog.png) | [奶蛙 ZIP](dist/characters/internet-memes/umeko-pet-milk-frog-1.0.0.zip) |
| 奶蛙（Live2D） / Milk Frog (Live2D) | ![奶蛙 Live2D](preview/characters/internet-memes/milk-frog-live.png) | [奶蛙 Live2D ZIP](dist/characters/internet-memes/umeko-pet-milk-frog-live-2.0.0.zip) |
| 圆头耄耋（Live2D） / Maodie (Live2D) | ![圆头耄耋 Live2D](preview/characters/internet-memes/maodie-live.png) | [圆头耄耋 Live2D ZIP](dist/characters/internet-memes/umeko-pet-maodie-live-2.0.0.zip) |

奶蛙 `1.0.0` 含六个常规状态和一段捧腹大笑的稀有待机。大笑为 512×512、107 帧、4 秒的透明循环。工作时用有支撑的小桌和实体笔记本，包内含人设和互动台词。[大笑 GIF](pets/characters/internet-memes/milk-frog/idle-rare.gif) · [奶蛙美术目录](art/characters/internet-memes/milk-frog/)

奶蛙 Live2D（`2.0.0`）与圆头耄耋 Live2D（`2.0.0`）采用 Umeko Desktop 2.0 实时交互骨骼格式（`format: umeko-pet`、`version: 2`），支持鼠标视线追踪、眨眼、2.5D 歪头、拖拽四肢/尾巴物理摆动、招牌捧腹大笑 / 眯眼双犬牙哈气表情，默认关闭鼠标交互提示气泡，仅保留任务完成与出错提示。

部分人物包已内嵌专属 `persona` 和互动台词。Python v0.7.3 支持导入这些动画及彩蛋；人设生效需要支持悬浮小助手 `persona` 字段的新版客户端（当前 `main` 已支持）。

## 导入

1. 下载上表中的单只宠物 ZIP，无需解压。
2. 在 Umeko 中打开 **设置 → Agent → 插件管理 → 桌面小宠物**。
3. 点击导入形象，选择 ZIP，再选中已导入的宠物。

资源使用 `format: umeko-pet`（`version: 1` 为 GIF/WebP 帧动画，`version: 2` 为 Live2D/2.5D 实时交互骨骼），ZIP 内仅包含 `pet.json`、许可说明及声明的图像、骨骼或语音数据，不含脚本或远程依赖。帧动画包可通过 `voice` 声明 `umeko-pet-voice` v1，包含语音清单（如 `voice/manifest.json`）及相对清单路径列出的 `.ogg` 或 `.wav` 文件。每个版本一份 ZIP，可直接导入。每个包的校验值见 [SHA256SUMS](dist/SHA256SUMS)。重复导入相同 id 会被宿主拒绝；升级前可先删除旧的自定义形象。

## 预览与重新打包

用任意静态文件服务器打开 [交互预览](preview/index.html)，可以切换动作、查看浅色/深色背景并下载 ZIP。

```bash
python -m pip install -r requirements.txt
python scripts/build_packs.py
python -m http.server 43465 --bind 127.0.0.1
```

打包脚本从各包的 `pet.json` 读取动画并原样写入 ZIP。仅更新指定宠物可用 `python scripts/build_packs.py --pet-id sakiko-ournotes`，可重复传入 `--pet-id`。只重打包人物时使用 `python scripts/build_packs.py --characters-only`。预览页提供 ONIMAI 等作品分类、状态切换和浅深背景。

生成后用准备好 PySide6 的 Umeko Python 环境验证：

```bash
python scripts/validate_packs.py --desktop-source /path/to/umeko-desktop
```

验证语音包需要支持语音导入的客户端源码及可用的原生 Opus 解码器。可追加 `--pet-id sakiko-ournotes` 单独验证。验证会调用宿主原有的 `import_pack` 和 `QImageReader`，真实解压到临时目录，检查全部动画帧、透明度、循环与格式限制；不会修改用户的形象库。

`art/animals/*/atlas.png` 保存旧版原画，当前 H3 动画的制作记录在对应的 `h3/` 目录。资源出处见[美术说明](art/README.md)，分类和下载信息见 `catalog.json`。

预览图导出使用 Pillow。相同环境下重复打包得到相同的 ZIP 校验值。

本仓库原创动物资源与工具按 MIT 许可证提供。BanG Dream!、Hyouka、初音未来、月薪喵、ONIMAI 与奶蛙人物包属于非官方同人改编，原角色与系列权利归相应权利人，具体说明见各包 `LICENSE.txt`。
