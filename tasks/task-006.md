# Task-006: OCR 缓存键修复 + 信号量拆分

## Meta
- **status**: pending
- **branch**: feature/task-006
- **depends_on**: [task-004]
- **blocks**: []
- **shared_files**: [MomoMemoryPlugin-backend/Core/HttpApiService.cs]
- **needs_retest**: false
- **priority**: normal
- **created**: 2026-05-06
- **updated**: 2026-05-06
- **assignee**:
- **tester**:
- **reviewer**:

## Context

当前 OCR 管线有两个低效设计：

1. **缓存键包含秒级时间戳**：`OcrCacheService` 使用 `DateTime.Now.Second` 作为缓存键的一部分，导致缓存基本不会命中（每秒键不同），缓存形同虚设。

2. **全局 OCR 信号量过度串行**：`HttpApiService` 使用 `_ocrSemaphore = new SemaphoreSlim(1,1)` 串行化所有 OCR 请求，包括截图和识别两个阶段。但截图（`PrintWindow`）才需要串行（Windows API 限制），OCR 推理阶段已有 `QueuedPaddleOcrAll` 自己的队列管理，不需要外层再锁。

## Requirements

- [ ] **修复缓存键设计**：
  - 移除 `OcrCacheService` 中缓存键的时间戳部分
  - 改为基于图片内容哈希：对 Bitmap 的像素数据计算快速哈希（如 `xxHash` 或简单的 `GetHashCode` 组合）
  - 缓存键格式：`{hwnd}_{regionName}_{imageHash}_{language}`
  - 设置合理的缓存过期时间：5 秒（同一画面 5 秒内重复 OCR 直接返回缓存）

- [ ] **拆分信号量**：
  - 移除 `HttpApiService` 中的全局 `_ocrSemaphore`
  - 截图阶段：使用 `ScreenshotService` 内部的 `_captureLock`（已存在，串行截图）
  - OCR 推理阶段：不加外层锁（`QueuedPaddleOcrAll` / `WindowsOcrService` 各自管理并发）
  - 如果 task-005 尚未完成（PaddleOCR 仍用手写锁），保留 OCR 层面的锁，但去掉截图层面的外层锁

- [ ] **缓存查询时机优化**：
  - 在截图前查缓存（若命中，跳过截图和 OCR）
  - 但缓存键需要图片哈希……这有鸡生蛋问题
  - **方案 A**：缓存键不用图片哈希，改为 `{hwnd}_{regionName}_{language}`，TTL 5秒。简单直接。
  - **方案 B**：截图后、OCR 前查缓存。截图快（裁剪阶段，task-004 优化后）但 OCR 慢，仍有收益。
  - **推荐方案 A**，如果用户在短时间内对同一窗口同一区域重复 OCR，直接返回缓存。

## Boundaries

- 不要修改 OCR 引擎内部逻辑（`PaddleOcrService`, `WindowsOcrService`）
- 不要修改 `ScreenshotService` 的 `_captureLock` 实现
- 不要修改前端代码

## Interface

```csharp
// OcrCacheService 修改后
public class OcrCacheService
{
    private readonly ConcurrentDictionary<string, CacheEntry> _cache = new();
    private readonly TimeSpan _ttl = TimeSpan.FromSeconds(5);

    public string? Get(string key)
    {
        if (_cache.TryGetValue(key, out var entry) && DateTime.UtcNow - entry.CreatedAt < _ttl)
            return entry.Text;
        return null;
    }

    public void Set(string key, string text)
    {
        _cache[key] = new CacheEntry { Text = text, CreatedAt = DateTime.UtcNow };
    }

    // 缓存键生成（方案 A）
    public static string BuildKey(long hwnd, string regionName, string language)
        => $"{hwnd}_{regionName}_{language}";

    private record CacheEntry
    {
        public string Text { get; init; }
        public DateTime CreatedAt { get; init; }
    }
}

// HttpApiService 修改后的 OCR 处理（移除 _ocrSemaphore）
private async Task HandleSingleOcr(HttpListenerContext context)
{
    var cacheKey = OcrCacheService.BuildKey(hwnd, region.Name, region.Lang);
    var cached = _cacheService.Get(cacheKey);
    if (cached != null) { /* 直接返回缓存 */ return; }

    var screenshot = _screenshotService.CaptureWindow(hwnd);
    var text = await _ocrService.RecognizeAsync(screenshot, region.Lang);
    _cacheService.Set(cacheKey, text);
    // 返回 text
}
```

## Risk Assessment

- **领域风险**: 缓存键不含图片哈希意味着窗口内容变化后可能返回旧缓存（5 秒内）。对于游戏 HUD 等快速变化场景可能不理想。
- **备选方案**: 缩短 TTL 至 2 秒，或增加一个 `forceRefresh` 参数允许前端绕过缓存。

## References

- `MomoMemoryPlugin-backend/Core/OcrCacheService.cs` — 当前缓存实现（含秒级时间戳问题）
- `MomoMemoryPlugin-backend/Core/HttpApiService.cs` — `_ocrSemaphore` 定义和使用位置
- `MomoMemoryPlugin-backend/Core/ScreenshotService.cs` — `_captureLock` 已有串行截图保护

## Engineer Prompt

```
/engineer task-006

阅读任务文件 tasks/task-006.md 并实现所有需求。
依赖 task-004 已完成。在 feature/task-006 分支上工作。
推荐使用方案 A（简单缓存键 + TTL）。移除全局 _ocrSemaphore。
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
