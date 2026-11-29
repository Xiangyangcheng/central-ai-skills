#!/data/data/com.termux/files/usr/bin/bash
echo "=========================================="
echo "📊 【清理前】平板硬體空間狀態："
df -h "$HOME" | awk 'NR==2 {print "已用: "$3" / 總容量: "$2" (剩餘可用: "$4", 使用率: "$5")"}'
echo "=========================================="
echo "🧹 正在安全清理開源套件快取與殘留暫存..."

pkg clean 2>/dev/null
apt autoremove -y 2>/dev/null
pip cache purge 2>/dev/null
command -v uv >/dev/null 2>&1 && uv cache clean 2>/dev/null
command -v npm >/dev/null 2>&1 && npm cache clean --force 2>/dev/null
find "$HOME/.hermes/logs" -type f -mtime +7 -delete 2>/dev/null
rm -rf "$HOME/.cache/pip" "$HOME/.cache/uv" "$HOME/.npm/_cacache" 2>/dev/null

# 對所有本機 Git 倉庫執行無損壓縮瘦身
for repo in "$HOME"/*/.git "$HOME"/.*/*.git; do
  if [ -d "$repo" ]; then
    git --git-dir="$repo" gc --prune=now --quiet 2>/dev/null
  fi
done

echo "✅ 安全清理完成！"
echo "=========================================="
echo "📊 【清理後】平板硬體空間狀態："
df -h "$HOME" | awk 'NR==2 {print "已用: "$3" / 總容量: "$2" (剩餘可用: "$4", 使用率: "$5")"}'
echo "=========================================="
