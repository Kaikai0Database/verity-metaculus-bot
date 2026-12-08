# Metaculus FutureEval AI 預測 Bot 副線 (`verity-forecast-bot`, ID `314624`) — 補齊與全自動排程指南

## 1. 目前已完成項目（100% 就緒）
- ✅ 官方 `metac-bot-template` 最新版已完整部署至 [`C:\python\metaculus-bot`](file:///C:/python/metaculus-bot)，`uv` 虛擬環境（`forecasting-tools==0.3.5` + `litellm`）已安裝完畢。
- ✅ 你的專屬主 Bot 金鑰 `METACULUS_TOKEN` 已安全同步至本地 `.env`（且 `.env` / `.env.local` 已加入 `.gitignore` 嚴格防洩漏）。
- ✅ **免搜尋 API Key 自動檢索**：已接通 5 天前官方剛合併的 **`KeenableSearcher` 免金鑰即時網頁檢索**（$0、免註冊即可抓最新新聞），若日後填入免費 `ASKNEWS_CLIENT_ID` / `ASKNEWS_SECRET` 會自動無縫升級為 AskNews。
- ✅ **支援完全免費的 Google AI Studio `GEMINI_API_KEY` 或官方贊助 `OPENROUTER_API_KEY`**：`main.py` 已升級自動偵測金鑰與對數勝算微幅極端化校準（Log-Odds Extremizing `d=1.15`）。
- ✅ 已寫好一鍵推上 GitHub Actions（每 20 分鐘自動巡題預測）腳本：[`deploy_github_actions.ps1`](file:///C:/python/metaculus-bot/deploy_github_actions.ps1)。

## 2. 啟動雲端 24 小時全自動參賽只需最後 1 步（補 1 把免費 LLM Key！）
因為目前 `.env` 裡只有 `METACULUS_TOKEN`，還缺 **1 把 LLM 推論金鑰**（二選一，皆 $0 免費）：
- **方案 A（最快，1 分鐘免費拿）**：去 Google AI Studio（https://aistudio.google.com/apikey）點一下產生免費 `GEMINI_API_KEY`，加進 `C:\python\metaculus-bot\.env`：
  ```env
  GEMINI_API_KEY=你的免費Gemini金鑰
  ```
- **方案 B（官方白送 $100~$250 頂級模型額度，強烈建議同時申請為 1 月春季賽備彈！）**：
  重新填一次官方表單 https://forms.gle/aQdYMq9Pisrf1v7d8 勾選申請 **Spring 2027 免費 OpenRouter 額度**（收到後在 `.env` 填入 `OPENROUTER_API_KEY=...` 即可自動切換 `gemini-2.5-pro` / frontier 模型！）。

填好 `.env` 後，在終端機跑這一行（或直接跟我說「Key 填好了幫我推上去」），就會自動建立公開 Repo（享無限免費 GitHub Actions 分鐘數 + 官方 2.5 倍開源額度加碼資格）、自動同步 GitHub Secrets 並啟動每 20 分鐘自動預測：
```powershell
powershell -ExecutionPolicy Bypass -File C:\python\metaculus-bot\deploy_github_actions.ps1
```
