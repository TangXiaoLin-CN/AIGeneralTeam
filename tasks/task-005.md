# Task-005: QueuedPaddleOcrAll 替换手写锁

## Meta
- **status**: pending
- **branch**: feature/task-005
- **depends_on**: []
- **blocks**: [task-007, task-008]
- **shared_files**: [MomoMemoryPlugin-backend/Core/PaddleOcrService.cs]
- **needs_retest**: false
- **priority**: high
- **created**: 2026-05-06
- **updated**: 2026-05-06
- **assignee**:
- **tester**:
- **reviewer**:

## Context

当前 `PaddleOcrService` 使用手写 `SemaphoreSlim(1,1)` 串行化每种语言的推理（`_chineseLock`、`_englishLock`）。`Sdcb.PaddleOCR` 库自带 `QueuedPaddleOcrAll` 类，它内部维护了线程安全的推理队列，支持多消费者模式，语义更清晰、性能更好。同时项目中存在一个 `PaddleOcrPool.cs` 多实例池实现但从未在 `HttpApiService` 中使用，应该清理掉以消除混淆。

## Requirements

- [ ] **替换 PaddleOcrService 中的手写锁为 QueuedPaddleOcrAll**：
  - 移除 `_chineseLock`、`_englishLock` 两个 `SemaphoreSlim`
  - 将 `PaddleOcrAll` 实例替换为 `QueuedPaddleOcrAll` 实例
  - `QueuedPaddleOcrAll` 构造时传入 `consumerCount: 1`（CPU 模式下单消费者最安全）
  - 调用方式从 `lock + paddleOcr.Run(bitmap)` 改为 `await queuedPaddle.Run(bitmap)`

- [ ] **初始化改为延迟加载**：
  - 当前在构造函数中同步初始化 PaddleOCR（下载模型等），较慢
  - 改为首次调用时 `Lazy<QueuedPaddleOcrAll>` 延迟初始化
  - 初始化失败时记录日志并返回空结果，不抛异常

- [ ] **删除 PaddleOcrPool.cs**：
  - 该文件未在 `HttpApiService` 中使用，是废弃代码
  - 删除文件并移除相关的 DI 注册（如果有）

- [ ] **保持公开方法签名不变**：
  - `RecognizeAsync(Bitmap image, string language)` 签名不变
  - 确保 `OcrService` 不需要修改

## Boundaries

- 不要修改 `OcrService.cs`（路由逻辑）
- 不要修改 `WindowsOcrService.cs`
- 不要修改 `HttpApiService.cs` 的信号量逻辑（留给 task-006）
- 不要添加 GPU 支持（留给 task-007）
- 不要修改 `IsAvailable` 逻辑（留给 task-008）

## Interface

```csharp
public class PaddleOcrService : IDisposable
{
    private Lazy<QueuedPaddleOcrAll> _chineseOcr;
    private Lazy<QueuedPaddleOcrAll> _englishOcr;

    public PaddleOcrService()
    {
        _chineseOcr = new Lazy<QueuedPaddleOcrAll>(() =>
        {
            var model = LocalFullModels.ChineseV4;
            return new QueuedPaddleOcrAll(model, consumerCount: 1);
        });

        _englishOcr = new Lazy<QueuedPaddleOcrAll>(() =>
        {
            var model = LocalFullModels.EnglishV4;
            return new QueuedPaddleOcrAll(model, consumerCount: 1);
        });
    }

    // 公开接口不变
    public async Task<string> RecognizeAsync(Bitmap image, string language)
    {
        var ocr = language == "en" ? _englishOcr.Value : _chineseOcr.Value;
        var result = await Task.Run(() => ocr.Run(image));
        return result?.Text ?? "";
    }

    // IsAvailable 逻辑暂不修改（task-008 处理）
    public bool IsAvailable(string language) { ... }

    public void Dispose()
    {
        if (_chineseOcr.IsValueCreated) _chineseOcr.Value.Dispose();
        if (_englishOcr.IsValueCreated) _englishOcr.Value.Dispose();
    }
}
```

## Risk Assessment

- **领域风险**: `QueuedPaddleOcrAll` 的 API 可能在 `Sdcb.PaddleOCR` 不同版本间有差异。需确认项目当前使用的 v3.0 版本是否包含此类。如果不包含，需要升级 NuGet 包。
- **备选方案**: 若 `QueuedPaddleOcrAll` 不可用，保留手写锁方案但改用 `Channel<T>` 实现生产者-消费者模式。

## References

- `MomoMemoryPlugin-backend/Core/PaddleOcrService.cs` — 当前实现（手写锁 + PaddleOcrAll）
- `MomoMemoryPlugin-backend/Core/PaddleOcrPool.cs` — 废弃代码（待删除）
- `MomoMemoryPlugin-backend/MomoBackend.csproj` — NuGet 包版本确认
- Sdcb.PaddleOCR 文档: https://github.com/sdcb/PaddleSharp

## Engineer Prompt

```
/engineer task-005

阅读任务文件 tasks/task-005.md 并实现所有需求。
在 feature/task-005 分支上工作。
关键：先确认 Sdcb.PaddleOCR 当前版本是否包含 QueuedPaddleOcrAll。如果不包含，根据 Risk Assessment 选择备选方案。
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
