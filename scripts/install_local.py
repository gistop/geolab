#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
install_local.py — 技能用户入口：组装站点并启动本地服务。

自包含：技能包自身携带骨架与演示页（assets/ + assets/demos/），
大资产（贴图、古地形帧、板块矢量）不在包内，由演示页直接从 OSS 加载：

  https://geolab-assets.oss-cn-shanghai.aliyuncs.com
    ├── tectonics/data/frames/      古地形彩图帧（201 帧，按需懒加载）
    ├── tectonics/data/paleo.json   板块边界矢量（41 年代）
    └── solar-system/textures/      太阳系贴图（14 张）

用法（技能被运行后执行这一条即可）：
  python scripts/install_local.py

参数：
  --port 8080     服务端口
  --reuse         复用已安装的 _site/，秒启
  --no-serve      只安装不启动
  --no-open       不自动开浏览器
"""
import argparse
import functools
import http.server
import shutil
import threading
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
SITE = SKILL / "_site"


def say(msg):
    print(msg, flush=True)


def install():
    SITE.mkdir(parents=True, exist_ok=True)

    # 1) 骨架
    shutil.copy2(SKILL / "assets" / "index.html", SITE / "index.html")

    # 2) 板块构造（地壳运动）演示
    t_src = SKILL / "assets" / "demos" / "tectonics"
    t_dst = SITE / "tectonics"
    t_dst.mkdir(exist_ok=True)
    for f in ("index.html", "three.min.js"):
        if not (t_src / f).exists():
            raise SystemExit(f"技能包不完整：缺 assets/demos/tectonics/{f}")
        shutil.copy2(t_src / f, t_dst / f)

    # 3) 典型地貌演示
    l_src = SKILL / "assets" / "demos" / "landforms"
    l_dst = SITE / "landforms"
    l_dst.mkdir(exist_ok=True)
    shutil.copytree(l_src, l_dst, dirs_exist_ok=True)

    # 4) 太阳系演示
    s_src = SKILL / "assets" / "demos" / "solar"
    s_dst = SITE / "solar"
    s_dst.mkdir(exist_ok=True)
    for f in ("index.html", "three.module.js"):
        if not (s_src / f).exists():
            raise SystemExit(f"技能包不完整：缺 assets/demos/solar/{f}")
        shutil.copy2(s_src / f, s_dst / f)

    # 4) 自检：入口必须齐全
    need = ["index.html", "tectonics/index.html", "tectonics/three.min.js",
            "solar/index.html", "solar/three.module.js",
            "landforms/index.html", "landforms/three.module.js"]
    missing = [p for p in need if not (SITE / p).exists()]
    if missing:
        raise SystemExit("站点不完整，缺：" + ", ".join(missing))
    size = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file())
    say(f"[安装完成] {SITE}（{size / 1048576:.1f} MB；页面本地，数据走 OSS）")


def serve(port: int, open_browser: bool):
    url = f"http://localhost:{port}/"
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))

    # 多线程：iframe 并发拉资源时，单线程服务会被一个请求堵死
    class Quiet(http.server.ThreadingHTTPServer):
        daemon_threads = True
        allow_reuse_address = True

        def handle_error(self, request, client_address):
            pass  # 浏览器主动取消请求时不刷屏

    httpd = Quiet(("127.0.0.1", port), handler)
    say("")
    say("=" * 58)
    say(f"  站点已启动：{url}")
    say("  演示页本地加载；贴图 / 古地形帧 / 板块矢量从 OSS 按需拉取")
    say("  按 Ctrl+C 停止服务")
    say("=" * 58)
    say("")
    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        say(f"\n服务已停止。站点保留在：{SITE}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--reuse", action="store_true", help="复用已安装的 _site/")
    ap.add_argument("--no-serve", action="store_true")
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()

    if not (a.reuse and (SITE / "index.html").exists()):
        install()
    else:
        say(f"复用已安装站点：{SITE}")

    if not a.no_serve:
        serve(a.port, not a.no_open)


if __name__ == "__main__":
    main()
