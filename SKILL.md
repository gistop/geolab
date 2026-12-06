---
name: geo-teaching-hub
description: 地学实验室（GeoLab）——面向地理与地球科学教学的交互演示集成站。产出单文件 HTML 骨架，以文档站式外壳承载「地壳运动（板块构造/古地理重建）」与「太阳系运动」两个交互演示（iframe 内嵌、可沉浸全屏、四套配色切换）。侧边导航是唯一导航：桌面可收拢展开、窄屏为汉堡抽屉，演示自带的导航与说明面板会被剥离。演示页随技能包分发，贴图（76MB）、古地形帧（272MB）与板块矢量（6.8MB）全部外置到 OSS 按需加载。当用户提到地学实验室、GeoLab、地理教学演示站、把地壳运动或太阳系演示集成到一个页面、教学演示导航壳、板块构造/古地理教学、太阳系天文教学，或基于本骨架扩展新的地学演示（如地质模拟、水文模拟）时使用本技能。
agent_created: true
---

# Geo Teaching Hub — 地理教学演示集成站

把已有的交互演示（地壳运动、太阳系运动）收进一个**统一外壳**：
一套导航、一套明暗主题、一套响应式规则，演示本身只管画布与交互。

## 核心原则

1. **唯一导航在外壳**。演示页自带的侧边栏必须剥离，否则会出现双层导航。
2. **重资产全部外置 OSS**（geolab-assets，上海，公共读）：
   - 太阳系贴图 76 MB → `solar-system/textures/`
   - 古地形帧 272 MB → `tectonics/data/frames/`
   - 板块矢量 6.8 MB → `tectonics/data/paleo.json`
   技能包只带页面与引擎（约 2.2 MB）：骨架 + 两个演示 HTML + 两个 three.js。
   更新资源只动 OSS，不重发技能。
3. **单文件、零依赖**。骨架不含 CDN、框架、图标库；图标一律内联 SVG。
4. **演示 HTML 不能放 OSS**：阿里云默认域名强制 `Content-Disposition: attachment`
   （`x-oss-force-download: true`），浏览器直接下载不渲染。页面必须随技能包本地分发。

## 工作流

## 运行方式（关键：用户必须能直接看到效果）

**技能被触发后，第一件事就是执行下面这一条命令**，不要只展示 HTML、也不要让用户自己开服务器：

```bash
python scripts/install_local.py
```

它会：组装站点到 `_site/` → 起本地服务 → 自动打开浏览器。用户立刻看到两个可交互演示。

> 绝不要用「单文件预览 / 面板静态预览」验收或交付——预览只托管单个 HTML，
> `/crust/`、`/solar/` 子目录会 403，用户看到的是一片黑。
> 演示必须由同一个 http 服务同时提供骨架与子目录。

常用参数：

| 参数 | 用途 |
|---|---|
| `--reuse` | 复用已装的 `_site/`，秒启（第二次起用这个） |
| `--port 9000` | 换端口 |
| `--crust <目录>` | 指定地壳数据包 |
| `--no-serve` | 只安装不启动（准备发布到 OSS 时用） |

安装后实际占用约 **8.5 MB**（大资源用软链指向本地资产库，不重复占空间）。

## 工作流

### A. 首次部署（把两个演示接进来）

1. **跑 `python scripts/install_local.py`**，确认两个演示都能跑通。
2. 读 `references/deployment.md`，按其目录结构准备线上 `crust/` 与 `solar/`。
3. 用 `scripts/build_embed.py` 处理地壳运动：剥离 `aside#nav`、改单列、本地化 three.js。
4. 用 `scripts/make_embed.py` 给两个演示注入 `embedded` 模式（隐藏重复品牌框、压缩移动端 UI）。
5. 修改 `assets/index.html` 顶部唯一的配置块：填 `ASSET_HOST`。
6. 按 `references/deployment.md` 第 4 节开 CORS，否则 WebGL 贴图会失败。

### B. 新增一个演示

1. 在骨架的 `META` 里加一项（`label` / `icon` / `subs[]`），子项即演示内的预设视图。
2. 在 `#views` 里复制一个 `.view` 块，改 `data-demo`，填标题、`tagline`、说明卡片。
3. 在 `GEO_HUB_CONFIG.DEMOS` 里登记 `page`（相对 `ASSET_HOST` 的路径），
   需要贴图基址的再加 `assets`。
4. 若该演示自带侧边导航，先跑 `build_embed.py`；若自带大标题栏，
   在 `make_embed.py` 的 `PROFILES` 里加一条 profile。

### C. 调整导航分组

导航由 `META` 驱动渲染，**不要手写 HTML**。子项 `q` 字段是拼在演示 URL 后的查询串，
用于直达某个预设状态（如 `?tier=adv&scale=real`）。

## 布局规则（不可破坏）

| 场景 | 行为 |
|---|---|
| 桌面 ≥1024px | 侧栏 284px 常驻；顶栏汉堡键收拢至 0，演示占满；收拢态存 localStorage |
| 平板 768–1023px | 左侧抽屉固定 320px |
| 手机竖屏 | 抽屉 `min(80vw, 340px)` |
| 手机横屏 ≤920px | 抽屉 `min(58vw, 320px)`，标题区压缩，舞台贴底 |
| 沉浸模式 | `body.immersive` 隐藏全部外层 UI，演示 100dvh；浮动返回条吸底居中，避开演示控件 |

沉浸模式通过 `#immersive` 哈希恢复，可直接分享「全屏演示」链接。
Esc 依次退出：沉浸 → 抽屉。

## 交互约定

- 切演示时 iframe 仅在查询串变化时重载，避免无谓刷新。
- 手机点选导航项后自动收起抽屉。
- `pointer: coarse` 下导航与搜索目标 ≥44px。
- 尊重 `prefers-reduced-motion` 与系统明暗偏好。

## 资源清单

| 资源 | 用途 |
|---|---|
| `assets/index.html` | 站点骨架（唯一交付物，约 40 KB） |
| `scripts/install_local.py` | **用户入口**：一键安装 + 启动 + 开浏览器 |
| `scripts/build_embed.py` | 剥离演示自带导航 + 本地化 three.js |
| `scripts/make_embed.py` | 注入 `embedded` 模式（按 profile 配置） |
| `references/deployment.md` | 目录结构、CORS、体积预算、故障排查 |
| `references/design-spec.md` | 设计令牌、响应式矩阵、组件与验证清单 |

## 重要：不要用单文件预览验收

预览面板只托管单个 HTML，iframe 访问 `/crust/`、`/solar/` 会返回 **403**。
演示必须由同一个 http 服务同时提供骨架与子目录。验收一律用：

```bash
python scripts/install_local.py        # 然后打开 http://localhost:8080
```

骨架已内置识别：检测到预览沙箱时，舞台显示「请用 install_local.py」提示，而非黑洞。

## 约束

- 不把演示源码复制进本技能；只保留改造脚本与配置。
- 不引入构建工具链，脚本仅需 Python 3 标准库。
- 不改动演示的业务逻辑与着色器；改造只涉及：导航剥离、UI 压缩、资源基址。
- 新增演示同样要满足「唯一导航在外壳」与「资源外置」两条。
