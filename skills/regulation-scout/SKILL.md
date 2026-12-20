---
name: regulation-scout
description: 追蹤台灣淨零碳排與能源管理最新法規動態，產出情報草稿至 01_Inbox_Raw/ (v7.3)
version: 7.3.0
---
# 法規搜集員技能規範
- 僅允許寫入 `01_Inbox_Raw/`（格式：`RAW-<YYYYMMDD>-<主題代碼>-<簡短標題>.md`）。
".hermes/skills/exam-creator/SKILL.md",
".hermes/skills/ops-triage/SKILL.md",
"gas/Config.gs"
]
md_lines = [
"# my-knowledge-base v7.3 完整系統設計、防護架構與部署手冊",
"",
"## 一、 系統定案前提與核心架構",
"- 硬性配額：Gemini 每日硬性上限 20 次（台灣時間 00:00 重置）。週五 GAS 出題日分配為 Hermes 17 次 ＋ GAS 1 次 ＋ 緩衝 2 次；週六～週四為 Hermes 18 次 ＋ 緩衝 2 次。",
"- 週考時序：每週五 09:00 GAS 出題並預存備用卷；每週六 09:00 雙源組卷（錯題 40% + Excel 30% + Obsidian 30%）並寄出線上模擬試題連結（立即考試、交卷、批改）；每週六 22:00 未交卷零分稽核；每週日 09:00 寄出弱點診斷報告。",
"- 20 欄一對一契約：Obsidian frontmatter、questions_latest.csv 與 Google Sheets 題庫分頁第 1 列標題完全一致，GAS 透過比對標題列自動偵測題庫分頁。",
"",
"## 二、 三層防護體系（預防 P-01~P-14 / 檢核 V-01~V-09 / 保險 S-01~S-09）",
"- 預防機制：全域停機開關 (HERMES_ENABLED)、冪等性 request_id 計數器、全域 concurrency 鎖定、Actions 95% 分鐘預算自動停機、SHA-256 manifest.json 交接驗證、GAS LockService 暫存分頁原子切換、計算題數字集合保護去重、Mac 單向 Git 同步邊界。",
"- 檢核機制：提交前必填與唯一 ID 驗證、每日跨庫筆數與雜湊對帳、每 6 小時 Oracle CouchDB / Cloudflare Tunnel 健康探針、憑證與容量巡檢。",
"- 崩潰保險：交接點斷路器、硬配額觸頂自動降級、最後已知良好版本 (LKG)、週五預存備用試卷、3-2-1 異地備份。",
"",
"## 三、 完整程式碼與技能檔附錄",
]
for rel in target_files:
p = Path(rel)
if p.exists():
md_lines.append(f"### 檔案：{rel}")
md_lines.append("") md_lines.append(p.read_text(encoding="utf-8").strip()) md_lines.append("")
md_lines.append("")
md_out = Path("docs/my-knowledge-base_v7.3_完整系統手冊.md")
md_out.write_text("\n".join(md_lines), encoding="utf-8")
doc = Document()
style = doc.styles['Normal']
style.font.name = 'Noto Sans CJK TC'
style.font.size = Pt(10.5)
style._element.rPr.rFonts.set(qn('w:eastAsia'), 'Noto Sans CJK TC')
in_code = False
for line in md_lines:
if line.startswith("```"):
in_code = not in_code
continue
if in_code:
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(1)
p.paragraph_format.space_after = Pt(1)
run = p.add_run(line)
run.font.name = 'Courier New'
run.font.size = Pt(8.5)
run.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
elif line.startswith("# "):
doc.add_heading(line[2:], level=0)
elif line.startswith("## "):
doc.add_heading(line[3:], level=1)
elif line.startswith("### "):
doc.add_heading(line[4:], level=2)
elif line.startswith("- "):
doc.add_paragraph(line[2:], style='List Bullet')
elif line.strip():
doc.add_paragraph(line)
docx_out = Path("docs/my-knowledge-base_v7.3_完整系統手冊.docx")
doc.save(str(docx_out))
dl_dir = Path.home() / "storage" / "downloads"
if dl_dir.exists():
shutil.copy2(md_out, dl_dir / md_out.name)
shutil.copy2(docx_out, dl_dir / docx_out.name)
print(f"[OK] 已匯出至手機下載目錄: {dl_dir / docx_out.name}")
else:
print(f"[OK] 已匯出至: {docx_out.resolve()}")
PY
echo "=== [3/5] 執行 shellcheck 檢查 ==="
shellcheck scripts/*.sh
echo "=== [4/5] 執行 D-01 ~ D-12 保險演練 ==="
python3 scripts/run_insurance_drills.py
echo "=== [5/5] 全部部署與驗收完成！ ==="
