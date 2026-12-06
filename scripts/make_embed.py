#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_embed.py — 给演示页注入「iframe 嵌入模式」支持。

解决的问题：演示页被外层骨架（geo-teaching-hub）用 iframe 嵌入后，
自带的大标题 / 品牌框会与外层导航重复，手机上还白占竖向空间。

做法：注入一小段 CSS + JS，检测 window.self !== window.top 时给 <body>
加 class="embedded"，由各演示配置决定隐藏哪些元素、如何重新排布。

用法：
  python make_embed.py --src <页面> --out <页面> --profile solar
  python make_embed.py --src <页面> --out <页面> --profile crust

--in-place 可直接覆盖源文件。
"""
import argparse
import sys

# 各演示的嵌入态规则：hide 为需要隐藏的选择器
PROFILES = {
    # 太阳系：隐藏与外层重复的品牌框，其余悬浮控件保留
    'solar': {
        # 隐藏品牌框、贴图署名、比例提示小字、比例尺标题行（都属冗余）
        'hide': ['#brandbox', '#assetline', '#scalebox .hint', '#scalebox .cap'],
        'css': '''
  /* ---- 嵌入态（geo-teaching-hub）---- */
  body.embedded #topbar{top:8px;left:8px;right:8px;}
  body.embedded #scalebox{margin-top:0;}
  body.embedded #topright{top:0;}
  @media (max-width:900px){
    body.embedded #scalebox{display:none;}
    body.embedded #timebar{bottom:6px;}
    body.embedded #quickbar{display:none;}
  }
  /* 信息卡：更窄、贴边，减少对画面的遮挡 */
  body.embedded #info{width:264px;top:56px;bottom:112px;}
  body.embedded #info .bd{font-size:11.5px;}
  @media (max-width:640px){
    body.embedded #topright .iconbtn{width:36px;height:36px;}
    body.embedded #settings{width:min(88vw,260px);}
    body.embedded #info{max-height:42dvh;}
  }
''',
    },
    # 地壳运动：导航已由构建脚本剥离；右侧大信息卡占位太大，隐藏并由
    # 底部一行小字承接它的核心信息（年代 + 关键事件）
    'crust': {
        'hide': ['#card', '#hud'],   # #hud 是左上角「地壳的移动」标题，外层已有导航
        'css': '''
  /* ---- 嵌入态（geo-teaching-hub）---- */
  @media (max-width:900px){
    body.embedded #card{width:auto;left:10px;right:10px;top:auto;bottom:10px;max-height:36dvh;}
    body.embedded #legend{display:none;}
  }
  /* 信息压缩：原 #card 的核心摘录，贴时间轴上方一行，不遮挡画面 */
  #embed-agebar{
    position:absolute; left:50%; bottom:calc(100% + 8px); transform:translateX(-50%);
    max-width:min(86%, 720px); padding:5px 16px;
    font-size:11.5px; line-height:1.6; color:#c7d8e8;
    background:rgba(9,18,30,.72); border:1px solid rgba(120,170,210,.22);
    border-radius:999px; backdrop-filter:blur(6px);
    text-align:center; pointer-events:none;
    white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
  }
  #embed-agebar b{color:#7dd3fc; font-weight:600;}
  @media (max-width:900px){
    #embed-agebar{font-size:10.5px; padding:4px 11px; max-width:94%;}
  }
  @media (max-width:640px){
    body.embedded #timeline{padding:6px 10px 8px;}
    body.embedded .tk{display:none;}
    body.embedded #tl-ctl #speed{display:none;}
  }
''',
    },
}

BOOT = '''
<script>
/* 嵌入模式：被外层骨架 iframe 载入时压缩自身 UI，避免与外层导航重复 */
(function(){{
  var embedded = false;
  try {{ embedded = window.self !== window.top; }} catch (e) {{ embedded = true; }}
  if (!embedded) return;
  document.body.classList.add("embedded");
  var style = document.createElement("style");
  style.textContent = "{hide_css}";
  document.head.appendChild(style);
}})();
</script>
{agebar_js}
'''

# 地壳运动专用：把原 #card 的年代事件压缩成时间轴上方一行
AGEBAR_JS = '''
<script>
/* 信息压缩：隐藏 #card 后，用一行摘要承接它的核心内容（年代 + 关键事件） */
(function(){{
  var embedded = false;
  try {{ embedded = window.self !== window.top; }} catch (e) {{ embedded = true; }}
  if (!embedded) return;

  function mount(){{
    var tl = document.getElementById("timeline");
    if (!tl || document.getElementById("embed-agebar")) return;
    var bar = document.createElement("div");
    bar.id = "embed-agebar";
    tl.appendChild(bar);

    function sync(){{
      var ageEl = document.getElementById("ageBig");
      var age = ageEl ? (parseInt(ageEl.textContent, 10) || 0) : 0;
      var notes = (typeof AGE_NOTES !== "undefined" && AGE_NOTES) ? AGE_NOTES : [];
      var note = notes.filter(function(n){{ return age >= n.age; }})
                     .sort(function(a,b){{ return a.age - b.age; }})
                     .pop();
      var txt = note ? note.txt : "";
      // 只取第一句，保持单行
      var idx = txt.indexOf("。");
      if (idx > 0) txt = txt.slice(0, idx + 1);
      if (txt.length > 64) txt = txt.slice(0, 62) + "…";
      bar.innerHTML = "<b>" + age + " Ma 前</b> · " + txt;
      bar.title = txt;
    }}

    sync();
    setInterval(sync, 220);

    // 信息卡隐藏后画布需要重新适配，否则地球会偏小
    [80, 300, 900, 1800].forEach(function(d){{
      setTimeout(function(){{
        try {{ if (typeof resize === "function") resize(); }} catch (e) {{}}
        try {{ if (typeof resize2D === "function") resize2D(); }} catch (e) {{}}
        window.dispatchEvent(new Event("resize"));
      }}, d);
    }});
  }}

  if (document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", function(){{ setTimeout(mount, 600); }});
  else setTimeout(mount, 600);
}})();
</script>
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--profile', required=True, choices=sorted(PROFILES))
    a = ap.parse_args()

    prof = PROFILES[a.profile]
    with open(a.src, encoding='utf-8') as f:
        html = f.read()

    if 'body.classList.add("embedded")' in html:
        print('[skip] 已注入过嵌入脚本', file=sys.stderr)
        return

    hide_css = ''.join(
        'body.embedded %s{display:none !important;}\n' % sel for sel in prof['hide']
    )

    html = html.replace('</style>', prof['css'] + '</style>', 1)
    html = html.replace('</body>', BOOT.format(hide_css=hide_css.replace('\n', ' '),
                                          agebar_js=(AGEBAR_JS if a.profile == 'crust' else '')) + '</body>', 1)

    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'[ok] 已注入嵌入模式（{a.profile}）：{a.out}')


if __name__ == '__main__':
    main()
