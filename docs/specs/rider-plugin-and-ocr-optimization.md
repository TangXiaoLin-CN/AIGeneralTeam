# 设计文档：Rider 插件复刻 & OCR 性能优化

**作者**: 图南（Architect）
**日期**: 2026-05-06
**状态**: 已确认

---

## 1. 目标

### 1.1 Rider 插件复刻
在 JetBrains Rider IDE 中实现与 VS Code 版 MomoMemoryPlugin 相同的用户体验：
- 窗口选择和管理
- 状态栏多项显示（窗口状态、点击按钮、OCR 结果、刷新）
- 点击控制
- OCR 区域识别和结果展示
- 后端 GUI 配置启动

### 1.2 OCR 性能优化
提升后端 OCR 管线的速度和精度：
- 速度：减少截图次数、移除不必要的锁、支持 GPU 加速
- 精度：修复英文识别路由、添加图像预处理、优化语言自动路由

---

## 2. 现状分析

### 2.1 Rider 插件现状
- **完成度**: ~80%，框架完整但有编译错误和功能缺失
- **关键问题**:
  - `MomoStatusBarWidget` 使用了错误的接口方法 `getComponent()`
  - `BackendClient.getWindowRect()` 用 POST 调后端的 GET 接口
  - 插件图标文件缺失
  - 缺少用户操作反馈（通知）
  - 部分代码有 EDT 阻塞风险

### 2.2 OCR 管线现状
- **截图**: 批量 OCR 每个区域截一次完整窗口（N 区域 = N 次 PrintWindow）
- **并发**: 全局 `SemaphoreSlim(1,1)` 串行化所有 OCR（含截图），过度串行
- **PaddleOCR**: 手写 `SemaphoreSlim` 管理推理并发，库自带 `QueuedPaddleOcrAll` 未使用
- **缓存**: 键包含秒级时间戳，基本不命中
- **精度**: `IsAvailable` 只检查中文模型，英文永远 fallback 到 Windows OCR
- **Windows OCR**: Bitmap → BMP 编码 → BitmapDecoder → SoftwareBitmap 路径低效

---

## 3. 技术方案

### 3.1 Rider 插件方案

#### 3.1.1 编译修复
- StatusBarWidget 改用 `CustomStatusBarWidget`（提供 `getComponent()` 方法）或 `TextPresentation`
- BackendClient.getWindowRect 改 GET + query 参数
- 新增 16x16 SVG 图标

#### 3.1.2 功能补齐
- 使用 IntelliJ `NotificationGroupManager` 实现操作反馈
- 线程模型统一：UI 更新在 EDT，网络/OCR 在 `executeOnPooledThread`
- OpenBackendConfigAction 传递 hwnd/title/process 参数

#### 3.1.3 多 Widget 状态栏
将单一聚合 Widget 拆为 4 个独立 `StatusBarWidgetFactory`：

```
[🔲 窗口名]  [▶ 按钮1] [▶ 按钮2]  [区域1: 文本] [区域2: 文本]  [🔄]
 Window       Click Buttons         OCR Results                Refresh
```

### 3.2 OCR 优化方案

#### 3.2.1 截图优化（task-004）
```
优化前: foreach(region) { PrintWindow + Crop + OCR }  // N 次 PrintWindow
优化后: PrintWindow x1 → foreach(region) { Clone.Crop + OCR }  // 1 次 PrintWindow
```
预期提升：N 个区域时减少 (N-1) × 50-100ms

#### 3.2.2 PaddleOCR 并发管理（task-005）
```
优化前: SemaphoreSlim(1,1) + PaddleOcrAll.Run()  // 手写锁
优化后: QueuedPaddleOcrAll(consumerCount: 1)       // 库内置队列
```
语义更清晰，且为后续 GPU 多消费者打基础。

#### 3.2.3 缓存 + 信号量（task-006）
```
缓存键优化前: {hwnd}_{region}_{DateTime.Now.Second}_{lang}  // 每秒变化
缓存键优化后: {hwnd}_{region}_{lang}  + TTL 5s                // 简单可靠

信号量优化前: 全局 _ocrSemaphore 串行一切
信号量优化后: 截图用 _captureLock（已有），OCR 不加外层锁
```

#### 3.2.4 GPU 加速（task-007）
```
配置项 ocrDevice: "auto" | "gpu" | "cpu"
auto: 检测 CUDA → GPU 可用则用，否则 CPU
gpu:  强制 GPU（不可用则报错）
cpu:  强制 CPU + MKLDNN
```
GPU 模式下 QueuedPaddleOcrAll 可设 consumerCount=2-4。

#### 3.2.5 精度提升（task-008）
```
IsAvailable 修复: language=="en" → 检查英文模型
预处理管线: 灰度 → CLAHE → Otsu → 降噪 → 缩放（<32px）
路由优化: auto 模式先中文模型 → 置信度低 → 英文模型重试
```

#### 3.2.6 Windows OCR 零拷贝（task-009）
```
优化前: Bitmap → MemoryStream(BMP) → BitmapDecoder → SoftwareBitmap  // ~30ms
优化后: Bitmap.LockBits → Marshal.Copy → SoftwareBitmap.CopyFromBuffer  // ~2ms
```

---

## 4. 依赖关系图

```
          ┌─ task-002 (功能补齐)
task-001 ─┤
          └─ task-003 (多 Widget)

          ┌─ task-006 (缓存+信号量)
task-004 ─┘

          ┌─ task-007 (GPU)
task-005 ─┤
          └─ task-008 (精度)

task-009 ── 独立
```

**最大并行度**: 4 个任务可同时启动（001, 004, 005, 009）

---

## 5. 风险矩阵

| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|----------|
| IntelliJ SDK 版本不兼容 | 中 | 高 | 提供 TextPresentation / CustomStatusBarWidget 两种备选 |
| QueuedPaddleOcrAll 在当前 NuGet 版本不可用 | 低 | 中 | 备选：Channel\<T\> 生产者-消费者模式 |
| CUDA NuGet 包过大（~500MB） | 高 | 低 | 文档引导用户自行安装 CUDA toolkit |
| 图像预处理对彩色 UI 有害 | 中 | 中 | 配置开关 ocrPreprocess 可关闭 |
| Bitmap.Clone 裁剪越界 | 低 | 高 | CropRegion 内做边界检查 |
| SoftwareBitmap.CopyFromBuffer WinRT 兼容性 | 低 | 中 | 保留原有 BMP 编码作为 fallback |

---

## 6. 验收标准概要

### Rider 插件
- 插件可在 Rider 2025.1 中正常加载，无编译错误
- 状态栏显示 4 个独立可点击项
- 窗口选择、点击、OCR 功能与 VS Code 版对等
- 所有后端交互有用户反馈通知
- 无 EDT 阻塞（后端不可达时 UI 仍响应）

### OCR 性能
- 3 区域批量 OCR 时间减少 ≥ 30%（对比优化前）
- 缓存命中率 > 50%（5 秒内重复请求）
- 英文识别使用 PaddleOCR 而非 fallback 到 Windows OCR
- GPU 模式可通过配置开关切换
- Windows OCR 转换耗时 < 5ms

---

— By 图南。「纲举目张，一览无余」
