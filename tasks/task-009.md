# Task-009: Windows OCR 零拷贝优化

## Meta
- **status**: pending
- **branch**: feature/task-009
- **depends_on**: []
- **blocks**: []
- **shared_files**: []
- **needs_retest**: false
- **priority**: low
- **created**: 2026-05-06
- **updated**: 2026-05-06
- **assignee**:
- **tester**:
- **reviewer**:

## Context

当前 `WindowsOcrService` 将 `Bitmap` 转换为 `SoftwareBitmap` 时使用了低效的编码-解码路径：Bitmap → 内存流(BMP 编码) → BitmapDecoder → SoftwareBitmap。这个序列化-反序列化过程引入了不必要的内存分配和 CPU 开销。可以通过 `LockBits` 直接访问像素数据构造 `SoftwareBitmap`，跳过编码步骤。

## Requirements

- [ ] **替换 BMP 编码路径为 LockBits 零拷贝**：
  - 使用 `Bitmap.LockBits()` 获取像素指针
  - 使用 `SoftwareBitmap.CreateCopyFromBuffer()` 从内存缓冲区构造 `SoftwareBitmap`
  - 注意像素格式转换：`System.Drawing.Bitmap` 默认 BGR，`SoftwareBitmap` 需要 BGRA8 或 Gray8

- [ ] **处理像素格式不匹配**：
  - 如果输入 Bitmap 是 24bpp BGR，需要转换为 32bpp BGRA（添加 alpha 通道）
  - 或者使用 `SoftwareBitmap` 的 `Convert` 方法进行格式转换
  - 确保最终传给 `OcrEngine.RecognizeAsync` 的格式正确

- [ ] **添加性能日志**：
  - 记录转换耗时：`[WindowsOCR] SoftwareBitmap conversion: {X}ms`
  - 对比优化前后（优化前约 20-50ms，优化后应 < 5ms）

- [ ] **保持 fallback**：
  - 如果 LockBits 路径失败（某些特殊 PixelFormat），fallback 到原有的 BMP 编码路径
  - 记录 fallback 事件

## Boundaries

- 不要修改 OCR 识别逻辑（只改 Bitmap→SoftwareBitmap 的转换路径）
- 不要修改 `PaddleOcrService`
- 不要修改 `OcrService` 路由逻辑

## Interface

```csharp
// WindowsOcrService 中的转换方法
private SoftwareBitmap ConvertToSoftwareBitmap(Bitmap bitmap)
{
    try
    {
        return ConvertViaLockBits(bitmap);
    }
    catch (Exception ex)
    {
        Console.WriteLine($"[WindowsOCR] LockBits conversion failed, falling back: {ex.Message}");
        return ConvertViaBmpEncoding(bitmap); // 原有路径
    }
}

private SoftwareBitmap ConvertViaLockBits(Bitmap bitmap)
{
    var sw = Stopwatch.StartNew();

    // 确保是 32bpp BGRA
    Bitmap bgra;
    if (bitmap.PixelFormat != PixelFormat.Format32bppArgb)
    {
        bgra = new Bitmap(bitmap.Width, bitmap.Height, PixelFormat.Format32bppArgb);
        using var g = Graphics.FromImage(bgra);
        g.DrawImage(bitmap, 0, 0, bitmap.Width, bitmap.Height);
    }
    else
    {
        bgra = bitmap;
    }

    var bitmapData = bgra.LockBits(
        new Rectangle(0, 0, bgra.Width, bgra.Height),
        ImageLockMode.ReadOnly,
        PixelFormat.Format32bppArgb);

    try
    {
        var length = bitmapData.Stride * bitmapData.Height;
        var buffer = new byte[length];
        Marshal.Copy(bitmapData.Scan0, buffer, 0, length);

        var softwareBitmap = new SoftwareBitmap(
            BitmapPixelFormat.Bgra8,
            bgra.Width,
            bgra.Height,
            BitmapAlphaMode.Premultiplied);

        softwareBitmap.CopyFromBuffer(buffer.AsBuffer());

        sw.Stop();
        Console.WriteLine($"[WindowsOCR] LockBits conversion: {sw.ElapsedMilliseconds}ms");

        return softwareBitmap;
    }
    finally
    {
        bgra.UnlockBits(bitmapData);
        if (bgra != bitmap) bgra.Dispose();
    }
}
```

## Risk Assessment

- **领域风险**: `SoftwareBitmap.CopyFromBuffer` 在 .NET 8 WinRT 互操作中可能有兼容性问题。需要确认 `Windows.Graphics.Imaging` 命名空间在项目的 TargetFramework (`net8.0-windows10.0.19041.0`) 下是否可用。
- **领域风险**: BGR vs BGRA 的 stride 计算可能因行对齐（4 字节对齐）而出错。
- **备选方案**: 使用 `WriteableBitmap`（WPF）作为中间层，虽然多一次拷贝但 API 更稳定。

## References

- `MomoMemoryPlugin-backend/Core/WindowsOcrService.cs` — 当前的 BMP 编码路径实现
- `MomoMemoryPlugin-backend/MomoBackend.csproj` — 确认 TargetFramework 和 WinRT 支持
- Microsoft 文档: SoftwareBitmap.CopyFromBuffer https://learn.microsoft.com/en-us/uwp/api/windows.graphics.imaging.softwarebitmap.copyfrombuffer

## Engineer Prompt

```
/engineer task-009

阅读任务文件 tasks/task-009.md 并实现所有需求。
在 feature/task-009 分支上工作。
关键：注意 stride 对齐和像素格式转换。确保 fallback 路径可靠。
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
