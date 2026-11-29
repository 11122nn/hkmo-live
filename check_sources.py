#!/usr/bin/env python3
"""逐源检测channels.json里的URL可达性,生成sources_status.md。
GitHub runner在美国:hk/cn限定源失败属预期,重点看global源。"""
import json
import subprocess
import datetime
from pathlib import Path

CFG = Path(__file__).parent / "channels.json"
OUT = Path(__file__).parent / "sources_status.md"
UA = "Mozilla/5.0 (Linux; Android 11) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"


def check(url: str) -> bool:
    try:
        r = subprocess.run(
            ["curl", "-sS", "-m", "10", "-o", "/dev/null", "-w", "%{http_code}", "-A", UA, url],
            capture_output=True, text=True, timeout=15,
        )
        return r.stdout.strip().startswith("2")
    except Exception:
        return False


def main():
    data = json.loads(CFG.read_text(encoding="utf-8"))
    lines = [
        "# 源状态报告(自动生成)",
        "",
        f"生成时间:{datetime.datetime.utcnow():%Y-%m-%d %H:%M} UTC",
        "",
        "> GitHub runner在美国:`hk`/`cn` 限定源显示失败属预期,只看 `global` 源即可。",
        "",
    ]
    ok = fail = 0
    for ch in data.get("channels", []):
        lines.append(f"## {ch['name']}")
        for s in ch.get("sources", []):
            alive = check(s["url"])
            ok += 1 if alive else 0
            fail += 0 if alive else 1
            mark = "✅" if alive else "❌"
            geo = s.get("geo", "global")
            note = " *(geo限定,runner失败属预期)*" if geo in ("hk", "cn") else ""
            lines.append(f"- {mark} [{geo}] {s.get('label', '')}{note}")
        lines.append("")
    lines.append(f"**汇总:可达 {ok} / {ok + fail}**")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"done: ok={ok} fail={fail}")


if __name__ == "__main__":
    main()
