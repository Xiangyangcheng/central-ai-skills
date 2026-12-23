#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

REPO_DIR="$HOME/central-ai-skills"
SKILL_NAME="modern-web-guidance"

echo "🔄 正在同步技能庫至各 AI 代理..."

TARGET_DIRS=(
    "$HOME/.hermes/skills"
    "$HOME/.claude/skills"
    "$HOME/.gemini/skills"
)

for dir in "${TARGET_DIRS[@]}"; do
    mkdir -p "$dir"
    ln -sfn "$REPO_DIR/$SKILL_NAME" "$dir/$SKILL_NAME"
done

echo "🧹 正在清理 npm 暫存空間..."
if command -v npm >/dev/null 2>&1; then
    npm cache clean --force >/dev/null 2>&1 || true
fi

cd "$REPO_DIR" || exit 1
git add .
if ! git diff-index --quiet HEAD -- 2>/dev/null; then
    git commit -m "chore(skills): 一鍵部署 modern-web-guidance 技能與自動化工作流" >/dev/null 2>&1
    git push origin main
    echo "✅ 全部同步完成！空間已清理，GitHub 已更新。"
else
    echo "✅ 技能連結已更新，倉庫無新增變更可推送。"
fi
sleep 2
