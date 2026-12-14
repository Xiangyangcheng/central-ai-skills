#!/usr/bin/env bash
set -euo pipefail

MAIN_REPO=$(git worktree list | head -n 1 | awk '{print $1}')
CUR_DIR=$(pwd -P)
SKILLS_REPO="$HOME/central-ai-skills"

echo "正在同步記憶與技能至平行工作區..."

# 1. 確保中央技能庫為最新狀態（先拉取最新變更）
if [ -d "$SKILLS_REPO" ]; then
  git -C "$SKILLS_REPO" pull --quiet || true
fi

# 2. 建立核心記憶檔案軟連結（確保所有 Agent 讀寫同一份進度；主工作區略過避免自我連結錯誤）
if [ -n "$MAIN_REPO" ] && [ "$MAIN_REPO" != "$CUR_DIR" ]; then
  if [ -e "$MAIN_REPO/AGENTS.md" ]; then
    ln -sf "$MAIN_REPO/AGENTS.md" ./AGENTS.md
  fi
  if [ -e "$MAIN_REPO/PROGRESS.md" ]; then
    ln -sf "$MAIN_REPO/PROGRESS.md" ./PROGRESS.md
  fi
fi

# 3. 連結中央技能庫（排除標記為紅燈的風險技能）
mkdir -p .agents/skills
if [ -d "$SKILLS_REPO/skills" ]; then
  for skill_dir in "$SKILLS_REPO/skills"/*; do
    [ -e "$skill_dir" ] || continue
    skill_name=$(basename "$skill_dir")
    if [[ "$skill_name" != *"REDFLAG"* ]] && [ ! -f "$skill_dir/.redflag" ]; then
      ln -sfn "$skill_dir" ".agents/skills/$skill_name"
    fi
  done
fi

echo "Worktree 環境準備完成。"
