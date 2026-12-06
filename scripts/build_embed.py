#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_embed.py — 把「自带左侧导航」的演示页改造成「无导航、可 iframe 嵌入」版本。

适用：geo-teaching-globe 的模板（aside#nav + #main 双列 grid）。
做法：
  1. 删除 <aside id="nav">…</aside> 整块
  2. #app 的 grid 改为单列，#main 占满
  3. initMenu() 降级为空实现（导航元素已不存在）
  4. 注入 embed 检测：被 iframe 嵌入时隐藏自带品牌 HUD，避免与外层重复

用法：
  python build_embed.py --src <模板/index.html> --out <输出/index.html>
"""
import argparse
import re
import sys


def localize_three(html: str, three_js: str) -> str:
    """把 CDN 引用的 three.js 换成同目录本地文件（离线可用）。"""
    if not three_js:
        return html
    pat = re.compile(r'<script\s+src="https://[^"]*three[^"]*\.js"\s*>\s*</script>', re.I)
    new, n = pat.subn('<script src="./three.min.js"></script>', html)
    if n:
        print(f'[ok] three.js 已本地化（{n} 处）')
    else:
        print('[warn] 未找到 three.js 的 CDN 引用', file=sys.stderr)
    return new


def strip_nav(html: str) -> str:
    # 1) 删除 <aside id="nav"> ... </aside>（非贪婪，模板中只有一个）
    html, n = re.subn(r'<aside id="nav">.*?</aside>\s*', '', html, flags=re.S)
    if n == 0:
        print('[warn] 未找到 <aside id="nav">，可能已改造过', file=sys.stderr)

    # 2) 双列 grid -> 单列
    html = html.replace(
        '#app{display:grid;grid-template-columns:272px 1fr;height:100vh;}',
        '#app{display:grid;grid-template-columns:1fr;height:100vh;height:100dvh;}'
    )

    # 3) initMenu 降级：元素不存在时直接返回
    html = re.sub(
        r'function initMenu\(\)\{',
        'function initMenu(){\n  if(!document.getElementById("menu")) return;  /* 嵌入版无导航 */\n  ',
        html, count=1
    )
    return html


def inject_embed_css(html: str) -> str:
    css = """
  /* ---------- iframe 嵌入模式（由 build_embed.py 注入） ---------- */
  body.embedded #hud{left:14px;top:12px;max-width:240px;}
  body.embedded #card{top:12px;right:14px;}
  body.embedded #ageBig{top:6px;}
  /* 触摸目标：移动端放大时间轴按钮 */
  @media (pointer:coarse){
    #play{width:44px;height:44px;}
    .btn{padding:9px 13px;font-size:12.5px;}
    #speed{padding:8px 8px;}
  }
  @media (max-width:640px){
    #card{position:absolute;width:auto;left:10px;right:10px;top:auto;bottom:10px;max-height:38dvh;}
    #legend{display:none;}
    #hud{max-width:none;}
    #hud .title{font-size:15px;}
    #ageBig{font-size:30px;}
  }
"""
    html = html.replace('</style>', css + '</style>', 1)

    boot = """
<script>
/* 嵌入模式标记：被 iframe 载入时切换紧凑布局 */
try{ if (window.self !== window.top) document.body.classList.add('embedded'); }catch(e){}
</script>
</body>"""
    html = html.replace('</body>', boot, 1)
    return html


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True, help='源模板 index.html')
    ap.add_argument('--out', required=True, help='输出文件')
    ap.add_argument('--three', default='', help='three.js 本地文件路径；给出则把 CDN 引用改为 ./three.min.js')
    a = ap.parse_args()

    with open(a.src, encoding='utf-8') as f:
        html = f.read()

    html = localize_three(html, a.three)
    html = strip_nav(html)
    html = inject_embed_css(html)

    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f'[ok] 已生成嵌入版：{a.out}（{len(html):,} 字节）')
    if a.three:
        import shutil
        import os
        dst = os.path.join(os.path.dirname(os.path.abspath(a.out)), 'three.min.js')
        if os.path.abspath(a.three) != os.path.abspath(dst):
            shutil.copy2(a.three, dst)
        print(f'[ok] three.js 已复制到 {dst}')


if __name__ == '__main__':
    main()
