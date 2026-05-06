# Task-008: OCR 精度提升

## Meta
- **status**: pending
- **branch**: feature/task-008
- **depends_on**: [task-005]
- **blocks**: []
- **shared_files**: [MomoMemoryPlugin-backend/Core/PaddleOcrService.cs]
- **needs_retest**: false
- **priority**: normal
- **created**: 2026-05-06
- **updated**: 2026-05-06
- **assignee**:
- **tester**:
- **reviewer**:

## Context

当前 OCR 精度存在三个问题：
1. `PaddleOcrService.IsAvailable()` 只检查中文模型，导致英文永远被标记为不可用，所有英文 OCR 都 fallback 到精度较差的 Windows OCR。
2. 缺少图像预处理，低对比度、小字体等场景直接送入 OCR 引擎效果差。
3. `OcrService` 的语言路由逻辑过于简单，中英混合内容没有优化策略。

## Requirements

- [ ] **修复 IsAvailable**：
  - 当前 `IsAvailable(string language)` 不区分语言，只检查 `_chineseOcr != null`
  - 修改为：`language == "en"` 时检查英文模型，其他检查中文模型
  - 确保英文模型初始化正常时返回 `true`

- [ ] **添加图像预处理管线**：
  - 新建 `ImagePreprocessor.cs`（或在 `OcrService` 中添加方法）
  - 预处理步骤（使用 OpenCvSharp4，项目已有依赖）：
    1. **灰度化**：`Cv2.CvtColor(src, gray, ColorConversionCodes.BGR2GRAY)`
    2. **对比度增强**：`Cv2.CLAHE` 自适应直方图均衡化
    3. **二值化**：`Cv2.Threshold` 使用 `ThresholdTypes.Otsu` 自动阈值
    4. **降噪**：`Cv2.FastNlMeansDenoising` 轻量降噪
    5. **缩放**：如果区域高度 < 32px，按比例放大到 32px（PaddleOCR 推荐最小高度）
  - 预处理是可选的：通过配置开关 `ocrPreprocess: true/false`

- [ ] **优化语言路由**：
  - 在 `OcrService.RecognizeAsync` 中：
    - 如果 `language == "auto"`：先用 PaddleOCR 中文模型识别（中文模型也能识别英文），若置信度低于阈值，再用英文模型重试
    - 如果 `language == "zh"` 或 `language == "en"`：直接使用对应模型
    - Windows OCR 作为最终 fallback（仅当 PaddleOCR 不可用时）

- [ ] **在 momo-config.json 中添加配置**：
  ```json
  {
    "ocrPreprocess": true,
    "ocrConfidenceThreshold": 0.6
  }
  ```

## Boundaries

- 不要修改 `PaddleOcrService` 的 `QueuedPaddleOcrAll` 初始化逻辑（task-005 已处理）
- 不要修改 `WindowsOcrService.cs` 的内部实现（留给 task-009）
- 不要修改截图逻辑
- 不要修改前端代码

## Interface

```csharp
// ImagePreprocessor.cs
public static class ImagePreprocessor
{
    public static Bitmap Process(Bitmap input)
    {
        using var mat = OpenCvSharp.Extensions.BitmapConverter.ToMat(input);
        using var gray = new Mat();
        Cv2.CvtColor(mat, gray, ColorConversionCodes.BGR2GRAY);

        // CLAHE 自适应对比度增强
        using var clahe = Cv2.CreateCLAHE(clipLimit: 2.0, tileGridSize: new Size(8, 8));
        using var enhanced = new Mat();
        clahe.Apply(gray, enhanced);

        // 二值化
        using var binary = new Mat();
        Cv2.Threshold(enhanced, binary, 0, 255, ThresholdTypes.Binary | ThresholdTypes.Otsu);

        // 轻量降噪
        using var denoised = new Mat();
        Cv2.FastNlMeansDenoising(binary, denoised, h: 10);

        // 如需缩放
        if (denoised.Height < 32)
        {
            var scale = 32.0 / denoised.Height;
            Cv2.Resize(denoised, denoised, new Size(), scale, scale, InterpolationFlags.Cubic);
        }

        return OpenCvSharp.Extensions.BitmapConverter.ToBitmap(denoised);
    }
}

// PaddleOcrService.IsAvailable 修复
public bool IsAvailable(string language)
{
    return language switch
    {
        "en" => _englishOcr.IsValueCreated || TryInitialize("en"),
        _ => _chineseOcr.IsValueCreated || TryInitialize("zh")
    };
}

// OcrService 路由优化
public async Task<string> RecognizeAsync(Bitmap image, string language)
{
    var processed = config.OcrPreprocess ? ImagePreprocessor.Process(image) : image;
    try
    {
        if (language == "auto")
            return await RecognizeAuto(processed);
        if (_paddleOcr.IsAvailable(language))
            return await _paddleOcr.RecognizeAsync(processed, language);
        return await _windowsOcr.RecognizeAsync(processed, language);
    }
    finally
    {
        if (processed != image) processed.Dispose();
    }
}
```

## Risk Assessment

- **领域风险**: 图像预处理（二值化）可能对彩色 UI 中的某些文本反而有害（如红字绿底）。需要实际测试不同场景。
- **领域风险**: CLAHE + Otsu 链式处理会增加约 5-10ms 延迟，需要权衡。
- **备选方案**: 预处理只做缩放和灰度化（最安全的两步），跳过二值化和降噪。

## References

- `MomoMemoryPlugin-backend/Core/PaddleOcrService.cs` — IsAvailable 和识别逻辑
- `MomoMemoryPlugin-backend/Core/OcrService.cs` — 语言路由逻辑
- `MomoMemoryPlugin-backend/MomoBackend.csproj` — 确认 OpenCvSharp4 已在依赖中
- `MomoMemoryPlugin-backend/Models/Models.cs` — AppConfig（需添加 ocrPreprocess, ocrConfidenceThreshold）

## Engineer Prompt

```
/engineer task-008

阅读任务文件 tasks/task-008.md 并实现所有需求。
依赖 task-005 已完成。在 feature/task-008 分支上工作。
关键：IsAvailable 修复是最重要的（影响英文识别能力），预处理管线需要实际效果验证。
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
