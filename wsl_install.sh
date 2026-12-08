#!/usr/bin/env bash
# WSL2（Ubuntu-24.04）に Claude Code を公式のインストーラーで入れる（2026-09-22）
set -e
curl -fsSL https://claude.ai/install.sh -o /tmp/claude_install.sh
echo "インストーラー $(wc -c < /tmp/claude_install.sh) バイト"
bash /tmp/claude_install.sh
export PATH="$HOME/.local/bin:$PATH"
echo "---"
command -v claude && claude --version
