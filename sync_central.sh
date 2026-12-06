#!/data/data/com.termux/files/usr/bin/bash
<<<<<<< HEAD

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
    rm -rf "$dir/$SKILL_NAME"
    ln -s "$REPO_DIR/$SKILL_NAME" "$dir/$SKILL_NAME"
done

echo "🧹 正在清理 npm 暫存空間..."
npm cache clean --force >/dev/null 2>&1

cd "$REPO_DIR" || exit 1
git add .
git commit -m "chore(skills): 一鍵部署 modern-web-guidance 技能與自動化工作流" >/dev/null 2>&1
git push origin main

echo "✅ 全部同步完成！空間已清理，GitHub 已更新。"
sleep 2
=======
set -e

CENTRAL_DIR="$HOME/.central-skills"
GITHUB_REPO_URL="https://github.com"
HERMES_SKILLS_DIR="$HOME/.hermes/skills"
OBSIDIAN_KB_DIR="$HOME/storage/shared/Obsidian/Vault/00_System_Skills"

echo "=== 步驟 1：為平板裝置極致精簡儲存空間 ==="
cd "$CENTRAL_DIR"

find "$CENTRAL_DIR" -mindepth 2 -type d \( -name ".git" -o -name "__pycache__" -o -name "node_modules" -o -name "tests" -o -name "test" -o -name ".github" \) -exec rm -rf {} + 2>/dev/null || true
find "$CENTRAL_DIR" -type f \( -name "*.mp4" -o -name "*.gif" -o -name "*.png" -o -name "*.jpg" -o -name "*.zip" -o -name "*.log" -o -name ".DS_Store" \) -delete 2>/dev/null || true
rm -rf /tmp/* "$HOME/.npm/_cacache" 2>/dev/null || true
echo "✓ 冗餘檔案與快取清理完成"

echo "=== 步驟 2：掛載至 Hermes 與本地知識庫 ==="
mkdir -p "$HERMES_SKILLS_DIR"
for skill_path in "$CENTRAL_DIR"/*; do
  [ -d "$skill_path" ] || continue
  s_name=$(basename "$skill_path")
  ln -sfn "$skill_path" "$HERMES_SKILLS_DIR/$s_name"
done
echo "✓ 已透過軟連結掛載所有 Skill 至 Hermes"

if [ -d "$(dirname "$OBSIDIAN_KB_DIR")" ]; then
  mkdir -p "$OBSIDIAN_KB_DIR"
  find "$CENTRAL_DIR" -name "SKILL.md" | while read -r md_file; do
    parent_name=$(basename "$(dirname "$md_file")")
    cp -f "$md_file" "$OBSIDIAN_KB_DIR/${parent_name}.md"
  done
  echo "✓ 已同步輕量化說明文件至本地知識庫"
fi

echo "=== 步驟 3：自動推送到 GitHub 中央倉庫 ==="
if [ ! -d "$CENTRAL_DIR/.git" ]; then
  git init -b main
  git remote add origin "$GITHUB_REPO_URL"
else
  git remote set-url origin "$GITHUB_REPO_URL"
fi

cat << 'GITIGNORE' > "$CENTRAL_DIR/.gitignore"
__pycache__/
*.pyc
node_modules/
.DS_Store
*.log
*.tmp
GITIGNORE

git add .
if ! git diff-index --quiet HEAD -- 2>/dev/null; then
  git commit -m "chore(skills): auto-sync central skills $(date +'%Y-%m-%d %H:%M')"
  git push -u origin main
  git gc --prune=now --aggressive >/dev/null 2>&1
  echo "✓ 已成功推送至 GitHub 並完成本地倉庫壓縮"
else
  echo "✓ 中央 Skill 庫無新變更，無需推送"
fi

echo "=== 全部作業完成！目前中央庫總佔用空間：$(du -sh "$CENTRAL_DIR" | cut -f1) ==="
>>>>>>> 64c2eac52e254907d2bdffe1cb81bc4faea9f5e8
