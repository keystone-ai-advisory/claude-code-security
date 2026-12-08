# -*- coding: utf-8 -*-
"""全サンプル共通の土台。

講座の方針（1章・5章）をここで固定する:
  ・setting_sources=[]  … 動かした人の個人設定（~/.claude/CLAUDE.md 等）を読み込まない。
                          読み込むと振る舞いも費用も人によって変わる（講座の中で実測）
  ・max_budget_usd       … 1回あたりの費用の上限
  ・cwd                  … サンプルごとの専用フォルダ。エージェントが触れる範囲をここに絞る
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ResultError, ResultMessage,
                              TextBlock, ToolUseBlock, query)

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
MODEL = "sonnet"          # サンプルは軽いモデルで十分。本番で変えるときは1か所で済む


def workdir(name: str, fresh: bool = True) -> Path:
    """サンプル専用の作業フォルダ。既定では毎回まっさらにする。"""
    d = HERE / "work" / name
    if fresh and d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)
    return d


def options(cwd: Path, **kw) -> ClaudeAgentOptions:
    base = dict(setting_sources=[], model=MODEL, max_budget_usd=0.50, cwd=str(cwd))
    base.update(kw)
    return ClaudeAgentOptions(**base)


async def run(prompt, opts: ClaudeAgentOptions, show: bool = True) -> dict:
    """1回実行して、使った道具・最終結果・費用などをまとめて返す。"""
    tools, texts, res, err = [], [], None, None
    try:
        async for msg in query(prompt=prompt, options=opts):
            if isinstance(msg, AssistantMessage):
                for b in msg.content:
                    if isinstance(b, ToolUseBlock):
                        tools.append(b.name)
                    elif isinstance(b, TextBlock):
                        texts.append(b.text)
            elif isinstance(msg, ResultMessage):
                res = msg
    except ResultError as e:
        # 【実測 2026-09-21】往復の上限などで止まると、結果が返るのではなく例外になる（SDK 0.2.157）
        err = str(e)
    out = {
        "tools": tools,
        "result": getattr(res, "result", None),
        "cost": getattr(res, "total_cost_usd", None),
        "turns": getattr(res, "num_turns", None),
        "session_id": getattr(res, "session_id", None),
        "is_error": getattr(res, "is_error", None),
        "subtype": getattr(res, "subtype", None),
        "ctx_tokens": sum((getattr(res, "usage", None) or {}).get(k) or 0 for k in
                          ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
    }
    if err:
        out.update(is_error=True, subtype="例外: " + err[:80])
    if show:
        print(f"  使った道具: {tools or 'なし'}")
        print(f"  結果: {(out['result'] or '').strip()[:160]}")
        print(f"  往復 {out['turns']} / 費用の推定 {out['cost']} USD / エラー {out['is_error']} ({out['subtype']})")
    return out
