# Task-004: OCR 批量截图优化

## Meta
- **status**: pending
- **branch**: feature/task-004
- **depends_on**: []
- **blocks**: [task-006]
- **shared_files**: [MomoMemoryPlugin-backend/Core/HttpApiService.cs, MomoMemoryPlugin-backend/Core/ScreenshotService.cs]
- **needs_retest**: false
- **priority**: high
- **created**: 2026-05-06
- **updated**: 2026-05-06
- **assignee**:
- **tester**:
- **reviewer**:

## Context

当前批量 OCR 接口 (`/api/ocr/batch`) 对每个 OCR 区域分别调用 `CaptureWindow()` 截取整个窗口，N 个区域截 N 次，每次都有 Win32 `PrintWindow` 调用开销（约 50-100ms/次）。实际上只需要截取一次完整窗口，然后裁剪出各区域即可。这是性能优化的低 hanging fruit。

## Requirements

- [ ] **新增 `ScreenshotService.CaptureWindowOnce(long hwnd)` 方法**：
  - 调用一次 `PrintWindow` 截取完整窗口 Bitmap
  - 返回 `Bitmap` 对象（由调用方负责 dispose）
  - 保持现有 `_captureLock` 串行截图行为（`PrintWindow` 不支持并发）

- [ ] **新增 `ScreenshotService.CropRegion(Bitmap fullCapture, OcrRegion region)` 方法**：
  - 使用 `Bitmap.Clone(Rectangle, PixelFormat)` 裁剪指定区域
  - 不需要加锁（Clone 是线程安全的读操作）

- [ ] **修改 `HttpApiService.HandleBatchOcr()` 方法**：
  - 将当前的 `foreach(region) { capture + ocr }` 循环改为：
    1. 调用 `CaptureWindowOnce()` 一次
    2. `foreach(region) { CropRegion + ocr }` 使用同一张截图裁剪
    3. 截图失败时提前返回错误
    4. 最后 dispose 完整截图

- [ ] **保持 `HandleSingleOcr()` 不变**（单区域 OCR 仍然走原有逻辑）

- [ ] **添加性能日志**：
  - 在 batch OCR 开始和结束时记录耗时
  - 格式：`[OCR Batch] {N} regions, capture: {X}ms, total: {Y}ms`

## Boundaries

- 不要修改 OCR 引擎逻辑（`OcrService`, `PaddleOcrService`, `WindowsOcrService`）
- 不要修改信号量逻辑（留给 task-006）
- 不要修改缓存逻辑（留给 task-006）
- 不要修改 VS Code 前端代码

## Interface

```csharp
// ScreenshotService 新增方法
public class ScreenshotService
{
    // 现有方法保持不变
    public Bitmap CaptureWindow(long hwnd) { ... }

    // 新增：一次截取完整窗口
    public Bitmap CaptureWindowOnce(long hwnd)
    {
        lock (_captureLock)
        {
            // 调用 PrintWindow 截取，返回完整 Bitmap
            // 调用方负责 Dispose
        }
    }

    // 新增：从完整截图裁剪区域
    public static Bitmap CropRegion(Bitmap fullCapture, OcrRegion region)
    {
        var rect = new Rectangle(region.X, region.Y, region.Width, region.Height);
        return fullCapture.Clone(rect, fullCapture.PixelFormat);
    }
}

// HttpApiService.HandleBatchOcr 修改后的核心逻辑
private async Task HandleBatchOcr(HttpListenerContext context)
{
    // 1. 截图一次
    var fullCapture = _screenshotService.CaptureWindowOnce(hwnd);
    if (fullCapture == null) { /* 返回错误 */ }

    try
    {
        var results = new List<OcrResult>();
        foreach (var region in regions)
        {
            using var cropped = ScreenshotService.CropRegion(fullCapture, region);
            var text = await _ocrService.RecognizeAsync(cropped, region.Lang);
            results.Add(new OcrResult { Region = region.Name, Text = text });
        }
        // 返回 results
    }
    finally
    {
        fullCapture.Dispose();
    }
}
```

## Risk Assessment

- **领域风险**: `Bitmap.Clone` 裁剪区域如果超出原始图片范围会抛 `OutOfMemoryException`（命名历史遗留）。需要在 `CropRegion` 中做边界检查。
- **备选方案**: 如果 `Bitmap.Clone` 性能不理想，改用 `Graphics.DrawImage` 裁剪。

## References

- `MomoMemoryPlugin-backend/Core/ScreenshotService.cs` — 当前截图实现，包含 `_captureLock`、`PrintWindow` 调用
- `MomoMemoryPlugin-backend/Core/HttpApiService.cs` 第 100-178 行 — HandleBatchOcr 和 HandleSingleOcr 实现
- `MomoMemoryPlugin-backend/Models/Models.cs` — OcrRegion 数据结构

## Engineer Prompt

```
/engineer task-004

阅读任务文件 tasks/task-004.md 并实现所有需求。
在 feature/task-004 分支上工作。
关键：CaptureWindowOnce 只截一次，CropRegion 做边界检查防止 OutOfMemoryException。
```

---

## Implementation Notes


## Acceptance Criteria


## Test Feedback


## Review Comments


## Merge Notes

## Staff History

| Employee | Role | Action | Date |
|----------|------|--------|------|
| - | - | - | - |
