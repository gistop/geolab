# GeoLab · 地学实验室

面向中小学地理与地球科学教学的**交互演示集成站**。一个文档站式外壳，承载多个可交互的地学演示。

当前包含两个演示：

| 演示 | 内容 | 交互 |
|---|---|---|
| **地壳运动** | 0–200 Ma 板块重建与古地形 | 三维地球 / 二维地图 / 拖时间轴回放大陆漂移 |
| **太阳系运动** | 太阳、八大行星、黄赤交角与四季 | 初中 / 高中 / 大学三档深度，真实比例与示意比例切换 |

## 快速开始

```bash
python scripts/install_local.py
```

自动组装站点并启动本地服务，浏览器打开即可使用。首次加载会从 OSS 拉取数据。

| 参数 | 说明 |
|---|---|
| `--port 8080` | 端口 |
| `--reuse` | 复用已组装的 `_site/`，秒启 |
| `--no-serve` | 只组装不启动 |
| `--no-open` | 不自动开浏览器 |

## 设计要点

- **唯一导航在外壳**：演示页自带的侧边栏与说明面板会被剥离，只保留画布与交互
- **演示铺满全屏**：无顶栏、无留白、无演示内标题
- **三套配色**：纯黑白 / 黑+橙 / 黑+蓝，由 `<html data-theme>` 切换，默认黑+橙
- **侧栏开合**：桌面「‹ / 左缘把手」，窄屏汉堡抽屉，`Ctrl/Cmd + B` 全局快捷键
- **包体 2.2 MB**：页面与引擎随包，贴图（76 MB）、古地形帧（272 MB）、板块矢量（6.8 MB）外置 OSS

## 目录结构

```
.
├── SKILL.md                    技能说明（触发条件与工作流）
├── assets/
│   ├── index.html              外壳骨架（单文件，零依赖）
│   └── demos/
│       ├── tectonics/          地壳运动演示 + three.min.js
│       └── solar/              太阳系演示 + three.module.js
├── scripts/
│   ├── install_local.py        用户入口：组装站点并启动服务
│   ├── make_embed.py           把演示页改造成嵌入紧凑版
│   └── build_embed.py          剥离演示自带导航
└── references/
    ├── design-spec.md          设计规范（令牌、组件、断点）
    └── deployment.md           OSS 部署、CORS、缓存与更新流程
```

## 数据来源

| 内容 | 来源 |
|---|---|
| 板块重建矢量与古地形 | GPlates Portal / EarthByte，Seton et al. (2012) |
| 太阳系贴图 | Solar System Scope（CC BY 4.0） |
| Three.js | MIT，r160 |

## 许可

代码采用 MIT 许可。演示数据的版权与引用要求见 `references/deployment.md` 第 6 节。

## 备注

**演示 HTML 不能托管在 OSS**：阿里云默认域名对 HTML 强制 `Content-Disposition: attachment`，
浏览器会直接下载而非渲染。页面随仓库分发，仅数据放 OSS。
