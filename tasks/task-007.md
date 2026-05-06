# Task-007: PaddleOCR GPU 加速

## Meta
- **status**: pending
- **branch**: feature/task-007
- **depends_on**: [task-005]
- **blocks**: []
- **shared_files**: [MomoMemoryPlugin-backend/Core/PaddleOcrService.cs, MomoMemoryPlugin-backend/MomoBackend.csproj]
- **needs_retest**: false
- **priority**: normal
- **created**: 2026-05-06
- **updated**: 2026-05-06
- **assignee**:
- **tester**:
- **reviewer**:

## Context

当前 PaddleOCR 使用 CPU + MKL 推理（`PaddleDevice.Mkldnn()`），在大量 OCR 区域或高分辨率图片场景下成为性能瓶颈。项目目标用户面向的是 Windows 桌面环境，大多数用户有独立 GPU。启用 CUDA 推理可以将 OCR 延迟降低 3-5 倍。

## Requirements

- [ ] **添加 CUDA NuGet 包**：
  - 在 `MomoBackend.csproj` 中添加 `Sdcb.PaddleInference.runtime.win64.cuda11_cudnn8.6` 或对应最新版本
  - 保留现有的 `Sdcb.PaddleInference.runtime.win64.mkl` 作为 fallback

- [ ] **添加 GPU 设备选择逻辑**：
  - 在 `PaddleOcrService` 初始化时尝试检测 CUDA 可用性
  - 如果 CUDA 可用，使用 `PaddleDevice.Gpu()`
  - 如果 CUDA 不可用，fallback 到 `PaddleDevice.Mkldnn()`
  - 通过后端配置（`momo-config.json`）添加 `ocrDevice` 字段：`"auto"` / `"gpu"` / `"cpu"`

- [ ] **GPU 推理时增加 consumerCount**：
  - 当使用 GPU 时，`QueuedPaddleOcrAll` 的 `consumerCount` 可设为 2-4（GPU 支持并发推理）
  - CPU 时保持 `consumerCount: 1`

- [ ] **在 momo-config.json 中添加配置**：
  ```json
  {
    "ocrDevice": "auto",
    "gpuConsumerCount": 2
  }
  ```

- [ ] **启动日志**：
  - 记录最终使用的设备：`[PaddleOCR] Using device: GPU (CUDA)` 或 `[PaddleOCR] Using device: CPU (MKLDNN)`

## Boundaries

- 不要修改 `OcrService.cs` 的路由逻辑
- 不要修改 `WindowsOcrService.cs`
- 不要修改前端代码
- 不要修改 `IsAvailable` 逻辑（留给 task-008）

## Interface

```csharp
// PaddleOcrService 初始化逻辑修改
private PaddleDevice GetDevice(string configValue)
{
    if (configValue == "cpu") return PaddleDevice.Mkldnn();

    if (configValue == "auto" || configValue == "gpu")
    {
        try
        {
            // 尝试检测 CUDA 环境
            if (PaddleDevice.TryGpu(out var gpu))
            {
                Console.WriteLine("[PaddleOCR] Using device: GPU (CUDA)");
                return gpu;
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[PaddleOCR] GPU detection failed: {ex.Message}");
        }
    }

    Console.WriteLine("[PaddleOCR] Using device: CPU (MKLDNN)");
    return PaddleDevice.Mkldnn();
}

// QueuedPaddleOcrAll 初始化
_chineseOcr = new Lazy<QueuedPaddleOcrAll>(() =>
{
    var device = GetDevice(config.OcrDevice);
    var model = LocalFullModels.ChineseV4;
    var consumerCount = device is GpuDevice ? config.GpuConsumerCount : 1;
    return new QueuedPaddleOcrAll(model, device, consumerCount);
});
```

## Risk Assessment

- **领域风险**: CUDA NuGet 包约 500MB，会显著增加项目体积。用户如果没有 NVIDIA GPU，这些 DLL 是浪费空间。考虑是否作为单独的"GPU 版"发行包。
- **领域风险**: `PaddleDevice.TryGpu()` 方法是否存在需确认。Sdcb.PaddleOCR 可能需要用 try-catch + `PaddleDevice.Gpu()` 来检测。
- **备选方案**: 不打包 CUDA runtime，改为在文档中说明用户自行安装 CUDA toolkit，然后配置 `ocrDevice: "gpu"` 启用。

## References

- `MomoMemoryPlugin-backend/Core/PaddleOcrService.cs` — 当前 CPU 初始化逻辑
- `MomoMemoryPlugin-backend/MomoBackend.csproj` — NuGet 包配置
- `MomoMemoryPlugin-backend/Models/Models.cs` — AppConfig 模型（需添加 ocrDevice 字段）
- Sdcb.PaddleOCR GPU 使用: https://github.com/sdcb/PaddleSharp#gpu-support

## Engineer Prompt

```
/engineer task-007

阅读任务文件 tasks/task-007.md 并实现所有需求。
依赖 task-005 已完成。在 feature/task-007 分支上工作。
关键：先确认 Sdcb.PaddleOCR 的 GPU 检测 API（TryGpu 还是 try-catch Gpu()），然后实现 auto/gpu/cpu 切换。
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
