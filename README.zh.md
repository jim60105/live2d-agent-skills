# Live2D Agent Skills

[English](README.md) · **正體中文**

這套技能引導程式設計代理拆分原畫、製作 Live2D Cubism 模型，並在播放器中檢查模型的動作。手邊已有匯出的模型時，也能請代理分析動作曲線與物理設定。

## 技能清單

### 原畫與服裝

- [live2d-art-separation](live2d-art-separation/SKILL.md)：將插畫拆成位置對齊的圖層，清除邊緣雜色，補畫活動部位遮住的區域。
- [live2d-svg-reconstruction](live2d-svg-reconstruction/SKILL.md)：將點陣圖中的部位描成可編輯的 SVG 群組，保留原始位置與線條粗細。
- [live2d-outfit-generation](live2d-outfit-generation/SKILL.md)：用遮罩限定服裝重繪範圍，保留已定稿的身體、臉部、頭髮與雙手。
- [live2d-art-validation](live2d-art-validation/SKILL.md)：檢查 SVG 引用關係，比對圖層重組結果與原圖，找出部位移動時露出的空隙。

### 模型製作與綁定

- [live2d-build](live2d-build/SKILL.md)：引導代理從插畫或 PSD 製作並匯出 Cubism 模型，排查材質圖集與檔案封裝問題。
- [live2d-body-rig](live2d-body-rig/SKILL.md)：調整站姿、手臂彎曲方式、手部接觸點與衣物接縫，讓各部位在不同姿勢下保持銜接。
- [live2d-head-turn](live2d-head-turn/SKILL.md)：對照參考圖校正頭部轉動時的五官位置與下顎輪廓，修補髮際線附近的空隙。
- [live2d-facial-rig](live2d-facial-rig/SKILL.md)：協調視線、眨眼、表情與嘴形同步，避免切換表情時蓋過說話的嘴形。
- [live2d-mouth-design](live2d-mouth-design/SKILL.md)：依照角色定稿圖設計說話時的嘴形，並以臺灣華語和日語為例，說明如何根據實際發音安排嘴形變化與切換時機。
- [live2d-secondary-motion](live2d-secondary-motion/SKILL.md)：調整頭髮、衣物與飾品跟隨身體擺動的幅度，以及放開拖曳後回穩的速度。

### 動作播放與分析

- [live2d-performance-qa](live2d-performance-qa/SKILL.md)：引導代理製作待機動作與觸碰反應，再用播放器檢查匯出的模型有沒有動作跳接或網格折疊。
- [live2d-release-study](live2d-release-study/SKILL.md)：直接分析匯出的 JSON，解讀動作曲線、比對表情並追蹤物理模擬的輸入來源，無須執行模型。

## 比對原畫與動作影格

拆圖後，代理可以用[原畫檢查工具](live2d-art-validation/SKILL.md)把各部位依原始座標拼回去，再與原圖比對。從差異圖就能看出哪裡漏畫、哪個部位偏移，省去逐一開關圖層的工夫。

[動作檢查工具](live2d-performance-qa/SKILL.md)中的 Python 腳本會逐格比對算繪結果，把畫面變化劇烈的影格彙整成一張圖，方便你優先檢查。腳本量的是畫面變化幅度，刻意設計的快速手勢也可能出現在圖中。

## 在播放器中確認網格變形

[身體綁定指南](live2d-body-rig/SKILL.md)說明如何安排關節位置，讓相鄰部位在活動時保持銜接。綁定前，平移圖層就能找出部分破綻，但看不出網格彎曲時會露出哪些空隙。[模型製作指南](live2d-build/SKILL.md)分別說明哪些檔案可以離線檢查，哪些動作要在播放器中驗證。

安裝內容包含技能指引與輔助腳本。原畫與所需的 Cubism 工具請自行準備。[工具安裝指南](live2d-build/references/toolchain.md)列出各項工作需要的工具與套件。

## 安裝方式

執行下列指令，為目前的專案選擇要安裝的技能。

```sh
npx skills add jim60105/live2d-agent-skills
```

加上 `-g` 即可安裝到使用者層級，讓不同專案共用。

```sh
npx skills add jim60105/live2d-agent-skills -g
```

## 授權條款

著作權 © 2026 Jim Chen。

任何人均可依照自由軟體基金會發布的 [GNU 自由文件授權條款](LICENSE) 第 1.3 版或後續版本（`GFDL-1.3-or-later`），複製、散布或修改 Live2D Agent Skills，包含技能指引、參考文件與腳本。本專案未指定不可變更的章節，也未指定封面或封底必須刊載的文字。
