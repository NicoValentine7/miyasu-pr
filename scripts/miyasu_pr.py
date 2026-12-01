#!/usr/bin/env python3
"""PR 本文に貼る図を FigCraft (figcraft-cli) で作り、PNG と .figcraft に書き出す。

使い方: python3 miyasu_pr.py <spec.json> <出力フォルダ> [--scale 2]
spec.json は {"figures": [...]} で、各図の kind は
flow / steps / scope / compare / checks / points / code のどれか。
出力フォルダに各図の PNG と編集用の figures.figcraft を書き出す。
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

VERSION = "0.1.0"

FIGCRAFT_CLI = os.environ.get(
    "FIGCRAFT_CLI",
    os.path.expanduser("~/work/tools/figcraft/target/release/figcraft-cli"),
)
W = 960
FONT = "Hiragino Sans"
MONO = "Menlo"

# 一般的なダークモード（Material の暗いテーマに近い色）
C = {
    "bg": "#121212",
    "card": "#1E1E1E",
    "card2": "#2A2A2A",
    "border": "#2E2E2E",
    "text": "#E8EAED",
    "muted": "#9AA0A6",
    "accent": "#8AB4F8",
    "accentBg": "#1C2B41",
    "ok": "#81C995",
    "okBg": "#1B2E22",
    "warn": "#FDD663",
    "warnBg": "#33301A",
    "ng": "#F28B82",
    "ngBg": "#3A1F1E",
}

TONES = {
    "accent": ("accent", "accentBg"),
    "ok": ("ok", "okBg"),
    "warn": ("warn", "warnBg"),
    "ng": ("ng", "ngBg"),
    None: ("muted", "card"),
}

ICON_GLYPHS = {
    "arrow-right": "→",
    "check-circle": "✓",
    "circle-slash": "⊘",
    "circle-dashed": "○",
    "x-circle": "×",
    "history": "↺",
    "sparkles": "★",
    "eye": "◎",
    "alert-triangle": "▲",
    "info": "i",
    "server": "■",
    "database": "◆",
    "phone": "☎",
    "phone-incoming": "☎",
    "phone-outgoing": "☎",
    "code": "<>",
    "git-branch": "◇",
    "file": "□",
    "clock": "◷",
    "shield": "◆",
    "zap": "★",
    "settings": "◎",
}


def color(c):
    return C.get(c, c)


class Builder:
    def __init__(self):
        self.cmds = []
        self._n = 0

    def _id(self, prefix="n"):
        self._n += 1
        return f"{prefix}{self._n}"

    def frame(
        self,
        parent=None,
        *,
        name=None,
        x=None,
        y=None,
        width=None,
        height=None,
        layout="vertical",
        gap=8,
        padding=16,
        bg="card",
        radius=12,
        sizing_h="fill",
        sizing_v="hug",
        main_align=None,
        cross_align=None,
        stroke=None,
    ):
        ref = self._id("f")
        props = {
            "layout": layout,
            "gap": gap,
            "padding": padding,
            "cornerRadius": radius,
            "fill": color(bg) if bg else "none",
            "sizingH": sizing_h,
            "sizingV": sizing_v,
        }
        if main_align:
            props["mainAlign"] = main_align
        if cross_align:
            props["crossAlign"] = cross_align
        if stroke:
            props["stroke"] = color(stroke)
            props["strokeWeight"] = 1
        params = {"type": "frame", "props": props}
        if parent is not None:
            params["parent"] = {"$ref": parent}
        if name is not None:
            params["name"] = name
        if x is not None:
            params["x"] = x
        if y is not None:
            params["y"] = y
        if width is not None:
            params["width"] = width
        if height is not None:
            params["height"] = height
        self.cmds.append({"command": "node.create", "as": ref, "params": params})
        return ref

    def text(
        self,
        parent,
        s,
        *,
        size=16,
        weight=400,
        col="text",
        grow=True,
        mono=False,
        align=None,
    ):
        ref = self._id("t")
        props = {
            "fontSize": size,
            "fontWeight": weight,
            "fontFamily": MONO if mono else FONT,
            "lineHeight": "150%",
            "fill": color(col),
            "textAutoResize": "height" if grow else "widthAndHeight",
            "sizingH": "fill" if grow else "hug",
            "sizingV": "hug",
        }
        if align:
            props["textAlign"] = align
        params = {
            "type": "text",
            "parent": {"$ref": parent},
            "text": s,
            "props": props,
        }
        self.cmds.append({"command": "node.create", "as": ref, "params": params})
        return ref

    def icon(self, parent, name, col="muted", size=22, badge_bg=None):
        glyph = ICON_GLYPHS.get(name, "●")
        if badge_bg is None and name == "arrow-right":
            return self.text(parent, glyph, size=size, weight=700, col=col, grow=False)
        box_size = max(size + 4, 24)
        bg = badge_bg if badge_bg is not None else "card2"
        f = self.frame(
            parent,
            width=box_size,
            height=box_size,
            layout="horizontal",
            gap=0,
            padding=0,
            bg=bg,
            radius=box_size / 2,
            sizing_h="fixed",
            sizing_v="fixed",
            main_align="center",
            cross_align="center",
        )
        self.text(
            f,
            glyph,
            size=max(size - 8, 12),
            weight=700,
            col=col,
            grow=False,
            align="center",
        )
        return f

    def card(self, parent, label, sub=None, ico=None, tone=None, sizing_v="fill"):
        fg, bg = TONES.get(tone, ("muted", "card"))
        c = self.frame(
            parent,
            layout="vertical",
            gap=6,
            padding=18,
            bg=bg if tone else "card",
            radius=12,
            sizing_h="fill",
            sizing_v=sizing_v,
        )
        head = self.frame(
            c,
            layout="horizontal",
            gap=10,
            padding=0,
            bg=None,
            radius=0,
            sizing_h="fill",
            sizing_v="hug",
            cross_align="center",
        )
        if ico:
            self.icon(head, ico, fg, 22, badge_bg="card2" if not tone else bg)
        self.text(head, label, size=17, weight=700)
        if sub:
            self.text(c, sub, size=14, weight=400, col="muted")
        return c

    def col(self, parent, title, items, ico, tone):
        fg, bg = TONES.get(tone, ("muted", "card"))
        c = self.frame(
            parent,
            layout="vertical",
            gap=10,
            padding=20,
            bg="card",
            radius=12,
            sizing_h="fill",
            sizing_v="hug",
        )
        head = self.frame(
            c,
            layout="horizontal",
            gap=8,
            padding=0,
            bg=None,
            radius=0,
            sizing_h="fill",
            sizing_v="hug",
            cross_align="center",
        )
        self.icon(head, ico, fg, 22, badge_bg=bg if tone else "card2")
        self.text(head, title, size=17, weight=700, col=fg)
        for it in items:
            row = self.frame(
                c,
                layout="horizontal",
                gap=4,
                padding=0,
                bg=None,
                radius=0,
                sizing_h="fill",
                sizing_v="hug",
                cross_align="min",
            )
            self.text(row, "・", size=15, weight=400, col=fg, grow=False)
            self.text(row, it, size=15, weight=400)
        return c


def build_flow(b, root, f):
    row = b.frame(
        root,
        layout="horizontal",
        gap=10,
        padding=0,
        bg=None,
        radius=0,
        sizing_h="fill",
        sizing_v="hug",
        cross_align="center",
    )
    for i, s in enumerate(f["steps"]):
        if i:
            b.icon(row, "arrow-right", "muted", 22)
        b.card(row, s["label"], s.get("sub"), s.get("icon"), s.get("tone"), sizing_v="hug")


def build_steps(b, root, f):
    for i, s in enumerate(f["items"], 1):
        fg, bg = TONES.get(s.get("tone", "accent"), ("accent", "accentBg"))
        row = b.frame(
            root,
            layout="horizontal",
            gap=14,
            padding=16,
            bg="card",
            radius=12,
            sizing_h="fill",
            sizing_v="hug",
            cross_align="min",
        )
        num = b.frame(
            row,
            width=36,
            height=36,
            layout="horizontal",
            gap=0,
            padding=0,
            bg=bg,
            radius=18,
            sizing_h="fixed",
            sizing_v="fixed",
            main_align="center",
            cross_align="center",
        )
        b.text(num, str(i), size=16, weight=700, col=fg, grow=False, align="center")
        body = b.frame(
            row,
            layout="vertical",
            gap=4,
            padding=0,
            bg=None,
            radius=0,
            sizing_h="fill",
            sizing_v="hug",
        )
        b.text(body, s["text"], size=16, weight=700)
        if s.get("sub"):
            b.text(body, s["sub"], size=14, weight=400, col="muted")


def build_scope(b, root, f):
    row = b.frame(
        root,
        layout="horizontal",
        gap=12,
        padding=0,
        bg=None,
        radius=0,
        sizing_h="fill",
        sizing_v="hug",
        cross_align="min",
    )
    b.col(row, "やること", f["do"], "check-circle", "ok")
    b.col(row, "やらないこと", f["dont"], "circle-slash", "ng")


def build_compare(b, root, f):
    before, after = f["before"], f["after"]
    row = b.frame(
        root,
        layout="horizontal",
        gap=12,
        padding=0,
        bg=None,
        radius=0,
        sizing_h="fill",
        sizing_v="hug",
        cross_align="center",
    )
    b.col(row, before.get("label", "変更前"), before["items"], "history", None)
    b.icon(row, "arrow-right", "muted", 24)
    b.col(row, after.get("label", "変更後"), after["items"], "sparkles", "accent")


CHECK = {
    "ok": ("check-circle", "ok", "okBg"),
    "todo": ("circle-dashed", "muted", "card2"),
    "ng": ("x-circle", "ng", "ngBg"),
}


def build_checks(b, root, f):
    for it in f["items"]:
        ico, fg, bg = CHECK.get(it.get("state", "ok"), ("check-circle", "ok", "okBg"))
        row = b.frame(
            root,
            layout="horizontal",
            gap=12,
            padding=[12, 16, 12, 16],
            bg="card",
            radius=12,
            sizing_h="fill",
            sizing_v="hug",
            cross_align="min",
        )
        b.icon(row, ico, fg, 22, badge_bg=bg)
        body = b.frame(
            row,
            layout="vertical",
            gap=2,
            padding=0,
            bg=None,
            radius=0,
            sizing_h="fill",
            sizing_v="hug",
        )
        b.text(body, it["text"], size=15, weight=400)
        if it.get("code"):
            b.text(body, it["code"], size=13, weight=400, col="muted", mono=True)


def build_points(b, root, f):
    for p in f["items"]:
        b.card(
            root,
            p["label"],
            p.get("sub"),
            p.get("icon", "eye"),
            p.get("tone", "warn"),
            sizing_v="hug",
        )


def build_code(b, root, f):
    box = b.frame(
        root,
        layout="vertical",
        gap=2,
        padding=20,
        bg="#0B0B0B",
        radius=12,
        sizing_h="fill",
        sizing_v="hug",
    )
    for line in f["lines"]:
        b.text(box, line, size=14, weight=400, col="text", mono=True)


KINDS = {
    "flow": build_flow,
    "steps": build_steps,
    "scope": build_scope,
    "compare": build_compare,
    "checks": build_checks,
    "points": build_points,
    "code": build_code,
}


def build_document(spec):
    b = Builder()
    for i, f in enumerate(spec["figures"]):
        name = f.get("name", f"{i + 1:02d}-{f.get('slug', f['kind'])}")
        root = b.frame(
            None,
            name=name,
            x=0,
            y=i * 1200,
            width=W,
            height=100,
            layout="vertical",
            gap=16,
            padding=32,
            bg="bg",
            radius=16,
            sizing_h="fixed",
            sizing_v="hug",
        )
        head = b.frame(
            root,
            layout="vertical",
            gap=4,
            padding=0,
            bg=None,
            radius=0,
            sizing_h="fill",
            sizing_v="hug",
        )
        b.text(head, f["title"], size=22, weight=700)
        if f.get("lead"):
            b.text(head, f["lead"], size=15, weight=400, col="muted")
        KINDS[f["kind"]](b, root, f)
    return b.cmds


def run_cli(*args):
    r = subprocess.run([FIGCRAFT_CLI, *args], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"figcraft-cli {' '.join(args[:1])} failed:\n{r.stdout}{r.stderr}")
    return r.stdout


def main():
    if "--version" in sys.argv or "-V" in sys.argv:
        print(f"miyasu-pr {VERSION}")
        return
    if len(sys.argv) < 3:
        raise SystemExit("Usage: miyasu_pr.py <spec.json> <output_dir> [--scale 2]")
    if not os.path.isfile(FIGCRAFT_CLI):
        raise SystemExit(
            f"figcraft-cli が見つかりません: {FIGCRAFT_CLI}\n"
            "cargo build --release -p figcraft-cli でビルドしてください。"
        )
    spec_path, out = sys.argv[1], sys.argv[2]
    scale = sys.argv[sys.argv.index("--scale") + 1] if "--scale" in sys.argv else "2"
    with open(spec_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    os.makedirs(out, exist_ok=True)
    fig_out = os.path.join(out, "figures.figcraft")
    tmp = tempfile.mkdtemp()
    try:
        script_path = os.path.join(tmp, "script.json")
        with open(script_path, "w", encoding="utf-8") as fh:
            json.dump(build_document(spec), fh, ensure_ascii=False)
        run_cli("run", script_path, "--out", fig_out)
        run_cli("export", fig_out, "-o", out, "--format", "png", "--scale", str(scale))
        pngs = sorted(f for f in os.listdir(out) if f.endswith(".png"))
        print(json.dumps({"figcraft": fig_out, "pngs": [os.path.join(out, p) for p in pngs]}, ensure_ascii=False, indent=2))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
