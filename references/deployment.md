# 部署说明（Deployment）

本仓库是**最终形态**：骨架与两个演示页随包分发，只有大体积数据外置在 OSS。

```
本仓库（约 2.2 MB）                     OSS: geolab-assets（约 355 MB）
├── assets/index.html        骨架         ├── tectonics/data/paleo.json      6.8 MB
└── assets/demos/                        ├── tectonics/data/frames/         272 MB
    ├── tectonics/                       │   ├── ages.js
    │   ├── index.html    ~52 KB         │   └── 0.js … 200.js
    │   └── three.min.js  670 KB         └── solar-system/textures/          76 MB
    └── solar/                               ├── earth_day.jpg
        ├── index.html    111 KB             ├── earth_night.jpg
        └── three.module.js  1.28 MB         └── …
```

## 0. 一键运行（用户入口）

```bash
python scripts/install_local.py
```

组装 `_site/` → 起本地服务 → 打开浏览器。

| 参数 | 说明 |
|---|---|
| `--port 8080` | 指定端口 |
| `--reuse` | 复用已组装的 `_site/`，秒启 |
| `--no-serve` | 只组装不启动 |
| `--no-open` | 不自动开浏览器 |

组装结果约 **2.1 MB**，只含页面与引擎；数据全部从 OSS 按需拉取。

> **注意**：预览面板只能托管单个 HTML 文件，无法访问 `tectonics/`、`solar/` 子目录。
> 演示必须由同一个 HTTP 服务同时提供骨架与子目录——用本脚本启动即可。

## 1. 为什么页面不能放 OSS

阿里云 OSS 默认域名（`*.aliyuncs.com`）对 HTML 强制返回：

```
Content-Disposition: attachment
x-oss-force-download: true
```

浏览器会**直接下载而不是渲染**，iframe 里同样空白。因此：

- **HTML 页面随技能包分发**（本仓库）
- **只有数据（图片、JSON、JS 数据块）放 OSS**

若要页面也上云，需绑定自定义域名或 CDN 加速域名。

## 2. OSS 目录与上传清单

Bucket：`geolab-assets`（地域：华东2 上海，读写权限：公共读）

| 上传内容 | 目标路径 | 体积 |
|---|---|---|
| `paleo.json` | `tectonics/data/paleo.json` | 6.8 MB |
| `frames/*.js`（202 个） | `tectonics/data/frames/` | 272 MB |
| 14 张贴图 | `solar-system/textures/` | 76 MB |

### 必需的 CORS 配置

```
来源 Origin        : *
允许 Methods       : GET, HEAD
允许 Headers       : *
暴露 Headers       : Content-Length   ← 太阳系基址探测依赖
运行时间           : 600
```

> `Content-Length` 漏配会导致太阳系判定贴图失败，退回程序化贴图。

### 建议的缓存头

| 目录 | Cache-Control |
|---|---|
| `solar-system/textures/` | `max-age=31536000, immutable` |
| `tectonics/data/frames/` | `max-age=31536000, immutable` |
| `tectonics/data/paleo.json` | `max-age=86400` |

## 3. 更换资源域名

演示页内的 OSS 地址是常量，集中在两处：

**`assets/demos/tectonics/index.html`**（搜索 `geolab-assets`）：

```js
var OSS = "https://<你的域名>/tectonics/data";
```

**`assets/demos/solar/index.html`**：

```js
return 'https://<你的域名>/solar-system/textures/';
```

改完重新运行 `install_local.py` 即可。

## 4. 更新流程

| 改什么 | 需要做什么 |
|---|---|
| 页面 / 交互逻辑 | 改 `assets/` 下文件，重新发布技能 |
| 贴图、帧数据、矢量 | 只传 OSS，**不用重发技能**（缓存头保证用户端自动更新） |

## 5. 新增一个演示

以「地球内部圈层」为例：

1. 把演示页放进 `assets/demos/interior/index.html`（连同其依赖）
2. 在 `assets/index.html` 的 `GEO_HUB_CONFIG.DEMOS` 里登记：

```js
DEMOS: {
  tectonics: { page: "tectonics/index.html" },
  solar:     { page: "solar/index.html" },
  interior:  { page: "interior/index.html" }   // 新增
}
```

3. 在 `META` 里加上名称、图标与子项
4. 大体积数据按同样方式放 OSS，页面内写死地址

## 6. 数据来源与许可

| 内容 | 来源 |
|---|---|
| 板块重建矢量 | GPlates Portal / EarthByte，Seton et al. (2012) 板块模型 |
| 古地形彩图 | 同上，每 1 Ma 一帧 |
| 古地理教学数据包 | gistop（本项目维护） |
| 太阳系贴图 | Solar System Scope（CC BY 4.0） |
| Three.js | MIT，r160 |
