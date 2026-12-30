# Live2D Agent Skills

[English](README.md) · **正體中文**

這套技能引導程式設計代理把原畫拆成圖層，再將各部位綁定到 Live2D Cubism 模型上。模型匯出後，代理可以直接讀取檔案，分析動作曲線與物理設定。若要檢查角色動起來的樣子，或測試 VTube Studio 的換裝快捷鍵，則需要在播放器中載入模型。

## 技能清單

### 原畫與服裝

- [live2d-art-separation](live2d-art-separation/SKILL.md) 引導代理拆分圖層，保留各部位在原畫中的位置。除了清除圖層邊緣的雜色，代理還會補畫角色活動時才露出的部分，例如瀏海下方的額頭。
- [live2d-svg-reconstruction](live2d-svg-reconstruction/SKILL.md) 說明如何把點陣圖中的各部位描成可編輯的向量圖。每個部位各自存成一組 SVG 圖形，保留原始位置與線條粗細。
- [live2d-outfit-generation](live2d-outfit-generation/SKILL.md) 說明如何用遮罩限定服裝的重繪範圍，保留已定稿的身體、臉部、頭髮與雙手。
- [live2d-art-validation](live2d-art-validation/SKILL.md) 提供工具檢查 SVG 元素之間的引用關係，並比對圖層重組後的畫面與原圖。代理也能平移前方的圖層，檢查後方的圖層有沒有漏畫。

### 模型製作與綁定

- [live2d-build](live2d-build/SKILL.md) 引導代理從插畫或 Photoshop 檔案（PSD）製作並匯出 Cubism 模型。若匯出的模型缺少貼圖，代理可依指引檢查材質圖集和封裝內容。
- [live2d-body-rig](live2d-body-rig/SKILL.md) 說明如何調整角色的站姿與手臂動作。角色變換姿勢時，代理會檢查手指是否仍貼著接觸點，以及衣物接縫是否因拉扯而露出空隙。
- [live2d-head-turn](live2d-head-turn/SKILL.md) 引導代理對照參考圖，校正角色轉頭時的五官位置與下顎輪廓，並修補髮際線附近的空隙。
- [live2d-facial-rig](live2d-facial-rig/SKILL.md) 說明如何設定視線與眨眼動作，也說明如何避免表情設定覆寫嘴形參數，讓角色微笑時仍能跟著語音開口。
- [live2d-mouth-design](live2d-mouth-design/SKILL.md) 以臺灣華語和日語為例，說明如何依角色定稿圖設計嘴形，再根據發音決定何時切換嘴形。
- [live2d-secondary-motion](live2d-secondary-motion/SKILL.md) 說明如何調整頭髮、衣物與飾品隨身體擺動的幅度，以及停止拖曳後回穩的速度。

### 動作播放與分析

- [live2d-performance-qa](live2d-performance-qa/SKILL.md) 引導代理製作待機動作與觸碰反應，再用播放器檢查匯出的模型，找出動作銜接不順或網格折疊的位置。
- [live2d-vtube-studio-linux](live2d-vtube-studio-linux/SKILL.md) 說明如何在 Linux 上設定 VTube Studio 的追蹤參數與快捷鍵。若按下快捷鍵後角色沒有換裝或切換表情，代理可依指引逐步檢查。
- [live2d-release-study](live2d-release-study/SKILL.md) 引導代理從匯出的 JSON 檔案解讀動作曲線與表情設定，並追查物理模擬的輸入來源，無須啟動播放器。

## 比對原畫與動作影格

拆圖後，代理可用[原畫檢查工具](live2d-art-validation/SKILL.md)依原始座標和圖層順序拼回整張插畫。工具會將重組後的插畫與原圖逐一比對像素，並在差異圖上標出兩者不同之處。若髮絲的輪廓出現兩條平行的細線，便可先檢查頭髮圖層的位置是否偏移。

檢查動作時，代理會先以固定的影格率擷取一連串畫面。[動作檢查工具](live2d-performance-qa/SKILL.md)中的 Python 腳本會比較相鄰影格的亮度變化，挑出變化特別大的片段，將前後幾格排在同一張圖上。

角色眨眼時，眼睛附近的亮度可能在一兩格內大幅改變。若腳本標出這段畫面，可對照前後幾格，判斷眼皮是否自然閉合，或是眼睛突然移位。

## 在播放器中檢查網格變形與快捷鍵效果

平移圖層時，圖層本身的形狀不會改變。角色彎曲手肘時，袖子的網格卻會跟著變形。即使原畫中的袖口蓋住了手腕，手臂彎到某個角度時，兩者之間仍可能露出空隙。

依照[身體綁定指南](live2d-body-rig/SKILL.md)，可以先在播放器中關閉待機動作、追蹤與物理模擬，再單獨彎曲一側的手肘，觀察袖口是否跟著手腕移動。[模型製作指南](live2d-build/SKILL.md)列出其他需要在播放器中驗證的項目，以及可直接從匯出檔案檢查的項目。

### 在 Linux 上測試 VTube Studio

在 VTube Studio 中，表情檔（`.exp3.json`）也能控制衣物是否顯示。以隱藏外套為例，按下快捷鍵後，VTube Studio 會啟用對應的表情檔，依照檔案中的設定調整模型參數。

若按鍵後角色仍穿著外套，可先查看 VTube Studio 的操作紀錄。若找不到這次觸發的紀錄，先確認視窗是否取得焦點，再核對按鍵組合。若紀錄顯示程式已啟用指定的表情檔，就要檢查檔案如何調整外套的顯示參數，以及其他啟用中的表情是否也會改動同一個參數。

取得使用者同意後，代理可在[隔離的 Wine 環境](live2d-vtube-studio-linux/references/runtime.md)中使用 VTube Studio 和模型的副本離線測試。測試限時表情時，`trace` 會標出工具讀到啟用和自動解除紀錄的時間。兩筆紀錄的時間差可用來估算表情持續了多久。

有些手勢很短，等到放開按鍵才擷取畫面，角色可能已經回到原本的姿勢。`burst` 會在送出按鍵訊號時開始連續擷取畫面，方便逐格查看動作過程。

隔離環境不會連接攝影機。若要驗證即時臉部追蹤，或確認切換到其他應用程式後快捷鍵是否仍有作用，需另行取得使用者同意，在實際使用環境中測試。

## 安裝方式

安裝套件包含技能指引與輔助腳本。原畫與所需的 Cubism 工具請自行準備。[工具安裝指南](live2d-build/references/toolchain.md)列出各項工作需要的工具與套件。

在專案目錄中執行下列指令，即可選擇要安裝的技能。

```sh
npx skills add jim60105/live2d-agent-skills
```

若要讓同一帳號下的所有專案共用這些技能，請加上 `-g`。

```sh
npx skills add jim60105/live2d-agent-skills -g
```

## 授權條款

著作權 © 2026 Jim Chen。

任何人均可依照自由軟體基金會發布的 [GNU 自由文件授權條款](LICENSE) 第 1.3 版或後續版本（`GFDL-1.3-or-later`），複製、散布或修改 Live2D Agent Skills，包含技能指引、參考文件與腳本。本專案未指定不可變更的章節，也未指定封面或封底必須刊載的文字。
