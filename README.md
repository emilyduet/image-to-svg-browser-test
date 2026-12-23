# 圖片變成可以改字的 SVG：免費、不用安裝，用瀏覽器就能做（實測）

> **English:** Hands-on test of Baidu's Unlimited-SVG (MIT) running fully in the browser with WebGPU: 6 test images, timings, a text-accuracy check (26/30 in the browser, 29/30 with the full Python version), and how to fix the wrong words.

把圖示、圖表、海報的圖片丟進網頁，大約 8～10 秒變成 SVG：放大不會糊，上面的字是真的文字，打開就能改。圖片在自己的電腦上處理，網頁說明不會上傳。

![六張圖的轉換前後，左邊原圖、右邊結果](screenshots/0_all_before_after.jpg)

## 3 步驟使用

1. 用電腦版 Chrome 打開 <https://huggingface.co/spaces/linoyts/Unlimited-SVG-WebGPU>，等它下載模型（約 2.5 GB，只有第一次要等）。
   ![打開網頁](screenshots/1_open_and_download.png)
2. 按 **Upload** 選圖片，再按 **Convert to SVG**。圖示、圖表、海報的 Temperature 用 0；照片用 0.5～0.8。
   ![上傳](screenshots/2_upload.png)
3. **一定要對字**。按 **Download** 存檔，用記事本打開，用「取代」把錯字改掉，再用瀏覽器打開看。
   ![轉好了，但是有錯字](screenshots/3_done_wrong_words.png)
   ![改好的版本](screenshots/5_fixed.png)

需要支援 WebGPU 的瀏覽器和顯示卡。我們只在一台 RTX 5090 桌機測過，較弱的電腦會慢多少、能不能跑，我們沒有測。

## 測試結果（2026-12-23，每張只算一次結果）

環境：Windows 11、RTX 5090、Chromium 160。第一次下載模型花了約 200 秒，之後打開約 6 秒就能用。

| 圖片 | 網頁版時間 | 字對幾組 | 發現 |
|---|---|---|---|
| 珍奶圖示 | 9.2 秒 | 沒有字 | 幾乎一樣 |
| 中文長條圖 | 7.2 秒 | 9／9 | 字和數字全對 |
| 中文流程圖 | 7.2 秒 | 5／6 | 「包裝商品」變成「包裹商品」 |
| 英文折線圖 | 8.3 秒 | 11／11 | 全對 |
| 中文海報 | 8.6 秒 | 1／4 | 「冬至湯圓」變成「冬宝湯園」，右上角的太陽不見了 |
| 夜景照片（溫度 0.6） | 141.7 秒 | 沒有字 | 一排紅燈籠不見了，不適合照片 |

- 網頁版 30 組字對 26 組；完整的 Python 版（官方腳本）同樣的圖對 29 組，錯的那組是「包裝」變簡體「包装」，另外中文長條圖的柱子凸出底線。
- 「一組」是圖上的一行字或一個數字，要完全一樣才算對。
- 照片是裁自我們用 AI 產生的圖，其他五張是程式畫的。

## 踩到的坑

| 坑 | 解法 |
|---|---|
| 中文字會認錯，常變成長得像的字 | 對照原圖檢查一次；SVG 裡每個字會出現兩次（`data-ocr` 和文字本身），用「全部取代」 |
| 圖上的東西會漏掉（太陽、燈籠） | 轉完跟原圖並排看 |
| 雲端版（ZeroGPU）沒登入時出現 `ZeroGPUIllegalDuration`，改成最小的 4,096 也一樣 | 改用上面的 WebGPU 版 |
| Python 版在 Windows 下載模型出現 `WinError 1314` | 用 `snapshot_download(..., local_dir="model")`，不建立符號連結 |
| Python 版載入模型出現 `'NoneType' object has no attribute 'get'` | 照官方腳本用 `load_file` 傳 `state_dict`，不要省略那段 |
| Python 版轉照片 8 分鐘還沒跑完（溫度 0 和 0.6 都試過） | 我們停掉了；照片不建議用 |

![雲端版的額度錯誤](screenshots/8_cloud_quota_error.png)

## 檔案

| 位置 | 內容 |
|---|---|
| [`input/`](input) | 6 張測試圖 |
| [`output/browser/`](output/browser) | 網頁版的結果，`5_poster_zh_fixed.svg` 是改好字的 |
| [`output/python/`](output/python) | Python 版的結果 |
| [`screenshots/`](screenshots) | 每一步的完整視窗 |
| [`tools/score.py`](tools/score.py) | 對字程式：`python tools/score.py` |
| [`tools/run_test.py`](tools/run_test.py) | Python 版批次測試，改自官方 `infer_hf.py`（MIT） |

## 影片

1 分鐘實測影片：<https://www.youtube.com/shorts/eJMf1pgRNtk>

EmilyDuet 頻道：<https://www.youtube.com/channel/UC3T-DiCgDp4_JdcTGE6ZIFQ>

## 原專案與授權

- 模型：[baidu/Unlimited-SVG](https://github.com/baidu/Unlimited-SVG)（MIT）
- 網頁版：[linoyts/Unlimited-SVG-WebGPU](https://huggingface.co/spaces/linoyts/Unlimited-SVG-WebGPU)（MIT）
- 本專案的測試圖、紀錄、截圖和文字：[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.zh-hant)，分享請標示 EmilyDuet 並附上本專案連結，不可以商業使用。`tools/run_test.py` 改自 MIT 授權的官方程式，那部分維持 MIT（Copyright (c) Baidu）。
- 我們和上面兩個專案沒有關係。
