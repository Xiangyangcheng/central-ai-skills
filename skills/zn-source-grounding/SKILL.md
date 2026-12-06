---
name: zn-source-grounding
source_repo: ZeKaiNie/universal-examprep-skill
source_domain: Grounded Tutoring & Anti-Hallucination Guardrails
role: locked-supplement-4-of-5
primary_skill: edu-exam-master
exam_scope:
  - IPMVP
  - iPAS 淨零碳規劃管理師（中級）
description: 鎖定補充 Skill 4/5（ZeKaiNie／講義溯源防幻覺／依據本地講義出題）：強制所有考點、公式與試題溯源本地講義，超綱或不確定一律標「待查核」，範圍鎖死 IPMVP 與 iPAS 中級，不得覆蓋主 Skill。
---

# ZeKaiNie｜講義溯源防幻覺與依據本地講義出題（鎖定補充 4／5）

> **位階約束**：本 Skill 僅作 `edu-exam-master` 之補充方法論，**不得覆蓋主 Skill**。
> **考試範圍鎖死**：僅限 **IPMVP** 與 **iPAS 中級**（淨零碳規劃管理師中級），其他考科一律排除。

## 一、核心方法（取自 ZeKaiNie Exam Cram Coach 溯源防幻覺機制）

1. **100% 本地講義優先溯源（Strict Local Grounding）**
   - 整理講義與命題時，所有定義、計算係數、法規條號、門檻數據與標準版本，必須優先取自本地知識庫檢索段落或使用者提供之講義。
   - 後端保留來源檔名／段落定位供核對；呈現給平板與 TTS 朗讀介面時保持版面乾淨無雜亂符號。
2. **超綱拒答與不確定標記（Out-of-Scope Abstention）**
   - 凡本地講義未涵蓋之具體數字、版本年份、條文細則或法規費率，**嚴禁憑記憶編造**，必須明確標註「**待查核**」並說明缺少哪一項原始依據。
   - 若檢索資料之間存在版本差異或矛盾（例如 ISO 14064-1:2006 與 2018 類別劃分差異），必須並列呈現並標示版本差異，不得擅自混寫。
3. **依據本地講義出題原則**
   - 出題所需之情境條件、公式常數（如電力排碳係數、基期耗電量、調整因子）必須能回指本地教材或由題幹完整自足宣告，杜絕無依據的懸空題。

## 二、與主 Skill 串接位置
- 貫穿 `edu-exam-master` **核心原則二（嚴格溯源防幻覺）** 及 **01～07 全階段**。
