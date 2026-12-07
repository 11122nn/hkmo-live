# hkmo-live — 港澳台直播 · 远程源清单

"港澳台直播"Android TV 自用 App 的**远程清单载体**。改这里的 `channels.json`，App 自动拉取，不用重装 APK。

## App 怎么拉

`config.json` 里配了 4 条地址，按顺序挑活的：

| 顺序 | 地址 | 适用 |
|---|---|---|
| 1 | `raw.githubusercontent.com/11122nn/hkmo-live/main/channels.json` | 香港 / 海外 |
| 2 | `testingcf.jsdelivr.net/gh/11122nn/hkmo-live@main/channels.json` | 大陆 |
| 3 | `fastly.jsdelivr.net/gh/11122nn/hkmo-live@main/channels.json` | 大陆备用 |
| 4 | `gh-proxy.com/https://raw.githubusercontent.com/...` | 大陆兜底 |

启动时拉一次，之后每 `refreshMinutes`（当前 120 分钟）后台拉一次。

**回退链**：远程成功 → 缓存到电视本地；失败用上一次缓存；再失败用 APK 内置清单。任何一环出问题都不会黑屏。

**采用前有三重校验**，坏清单不会污染电视上的缓存：

1. JSON 结构 + 字段合法性校验；
2. 抽样预检（随机 5 条源，全死就判定为坏清单，整份丢弃）；
3. ETag 只在内容被采用之后才记录 —— 被丢弃的清单不会留下 ETag，避免下次拿到 304 而本地其实没有对应缓存。

`version` 低于 APK 内置版本时，这份清单**只用来补充线路**，不会覆盖台名与编排名。

## 怎么改源

网页打开仓库 → 点 `channels.json` → 铅笔图标 → 改 → Commit changes。

App 最迟 2 小时内拿到；重启 App 立即生效。**保存前确认 JSON 合法**（逗号、引号），写坏了 App 会自动忽略并继续用缓存。

## channels.json 格式

```json
{
  "version": 5,
  "comment": "给人看的说明，App 忽略",
  "channels": [
    {
      "name": "翡翠台",
      "group": "香港·TVB",
      "aliases": ["Jade (1080p)", "無綫翡翠台"],
      "logo": "jade.png",
      "sources": [
        { "url": "http://.../index.m3u8", "geo": "cn", "label": "移动IPTV·翡翠HD" },
        { "url": "https://.../fct/",       "geo": "global", "label": "indevs中转" }
      ]
    }
  ]
}
```

- `name`：频道唯一标识，App 的收藏、最近观看、失败记忆都按它存 —— **不要随意改名**。
- `aliases`：繁体/别名，用于和公共池（gist / iptv-org）里的条目匹配，可省略。
- `logo`：APK 内置台标文件名（`assets/logos/`）。这里填了也不会去下载，仅作标注。
- `geo`：`cn` = 仅大陆移动网络可播且最快 / `global` = 两地实测可用 / `hk` = 仅香港 IP（大陆侧超时或 403，App 会自动跳过并在列表里标灰）。
- `sources`：按顺序探测。App 起播前会预检"清单可读 + 末切片可取 + fMP4 初始化段可取"，不是只看 HTTP 200 —— `#EXTM3U` 之外看不到切片会直接判死。
- 地址不带 `.m3u8` 后缀的（如 hidns / indevs 的中转）是正常的，App 会按响应内容判断 HLS，不靠后缀。

## 注意

- 这里只放**精选源**。公共池（gist、iptv-org）由 App 运行时另行注入，不用搬进来。
- 已实测确认死掉的源站列在 App 的 `config.json` → `poolBlockHosts`，池源注入时会被丢弃；写进本清单也只会白耗预检时间。
- `check_sources.py` 是逐源测活脚本（读本目录的 `channels.json`，输出 `sources_status.md`）。它从 GitHub 美国 runner 跑，`hk` / `cn` 限定源显示失败属正常，只看 `global` 源。
- 自用仓库，不上架、不分发。
