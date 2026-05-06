# Project State

## Project Name
MomoMemoryPlugin — Rider 插件复刻 & OCR 性能优化

## Project Description
为 JetBrains Rider 复刻 VS Code 版 MomoMemoryPlugin 的前端功能（窗口选择、状态栏、点击控制、OCR 结果展示），同时优化后端 .NET 8 的 OCR 管线性能（速度和精度）。

## Architecture Overview
```
┌─────────────────────┐     ┌─────────────────────┐
│  VS Code Extension  │     │  Rider Plugin (新)   │
│  (TypeScript)       │     │  (Kotlin)            │
└────────┬────────────┘     └────────┬────────────┘
         │ HTTP localhost:5678       │
         ├───────────────────────────┤
         ▼                           ▼
┌─────────────────────────────────────────┐
│  .NET 8 Backend (C#)                    │
│  ┌──────────┐  ┌──────────────────────┐ │
│  │ Window   │  │ OCR Pipeline         │ │
│  │ Manager  │  │ ┌────────┐ ┌──────┐ │ │
│  │ + Mouse  │  │ │Paddle  │ │WinOCR│ │ │
│  │ Control  │  │ │OCR     │ │      │ │ │
│  │          │  │ └────────┘ └──────┘ │ │
│  └──────────┘  │ + Cache + Preproc   │ │
│                └──────────────────────┘ │
└─────────────────────────────────────────┘
```

## Module Dependency Map
```
Rider 插件轨道:
  task-001 (编译修复) ──→ task-002 (功能补齐)
  task-001 (编译修复) ──→ task-003 (多 Widget 状态栏)

OCR 优化轨道:
  task-004 (批量截图) ──→ task-006 (缓存+信号量)
  task-005 (QueuedPaddle) ──→ task-007 (GPU 加速)
  task-005 (QueuedPaddle) ──→ task-008 (精度提升)
  task-009 (Win OCR 零拷贝) ── 无依赖
```

## Task Status Board

| Task ID | Title | Status | Branch | Depends On | Blocks | Priority |
|---------|-------|--------|--------|------------|--------|----------|
| task-001 | Rider 编译级修复（StatusBar/API/Icon） | pending | feature/task-001 | - | task-002, task-003 | high |
| task-002 | Rider 功能补齐（通知/线程/参数/版本） | pending | feature/task-002 | task-001 | - | normal |
| task-003 | Rider 多 Widget 状态栏重构 | pending | feature/task-003 | task-001 | - | normal |
| task-004 | OCR 批量截图优化 | pending | feature/task-004 | - | task-006 | high |
| task-005 | QueuedPaddleOcrAll 替换手写锁 | pending | feature/task-005 | - | task-007, task-008 | high |
| task-006 | OCR 缓存键修复 + 信号量拆分 | pending | feature/task-006 | task-004 | - | normal |
| task-007 | PaddleOCR GPU 加速 | pending | feature/task-007 | task-005 | - | normal |
| task-008 | OCR 精度提升（IsAvailable/预处理/路由） | pending | feature/task-008 | task-005 | - | normal |
| task-009 | Windows OCR 零拷贝 | pending | feature/task-009 | - | - | low |

## Hot Files (热点文件)

| 文件 | 涉及任务 | 合并策略 |
|------|----------|----------|
| `MomoStatusBarWidgetFactory.kt` | task-001, task-003 | task-001 先修复，task-003 替换重写 |
| `HttpApiService.cs` | task-004, task-006 | task-004 先加批量截图，task-006 再改信号量 |
| `PaddleOcrService.cs` | task-005, task-007, task-008 | 严格按依赖序：005→007/008 |
| `MomoBackend.csproj` | task-005, task-007 | task-007 在 task-005 之后，只追加 CUDA 包 |

## Key Design Decisions

| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-05-06 | Rider 插件在现有代码框架上修复，不重写 | 已有 80% 完成度，重写浪费之前的工作量 |
| 2026-05-06 | StatusBar 采用多 Widget 方案（4 个 Factory） | 复刻 VS Code 的多项独立状态栏体验 |
| 2026-05-06 | OCR 缓存键使用简单键 + TTL，不用图片哈希 | 避免鸡生蛋问题（哈希需要先截图），5s TTL 足够 |
| 2026-05-06 | PaddleOCR 用 QueuedPaddleOcrAll 替换手写锁 | 库自带的并发管理更可靠，减少手写锁 bug |
| 2026-05-06 | GPU 支持作为可选配置（auto/gpu/cpu） | 不是所有用户有 NVIDIA GPU，需要 graceful fallback |
| 2026-05-06 | 图像预处理管线可通过配置开关 | 二值化对某些彩色 UI 可能有害，需要用户按场景选择 |

## Execution Order

**可并行启动的任务（无依赖）：**
1. task-001（Rider 编译修复）— Rider 轨道入口
2. task-004（批量截图）— OCR 轨道入口 A
3. task-005（QueuedPaddle）— OCR 轨道入口 B
4. task-009（Win OCR 零拷贝）— 独立，任何时候可做

**第二波（依赖完成后）：**
5. task-002（功能补齐）← 依赖 task-001
6. task-003（多 Widget）← 依赖 task-001
7. task-006（缓存+信号量）← 依赖 task-004
8. task-007（GPU 加速）← 依赖 task-005
9. task-008（精度提升）← 依赖 task-005

## History

| Date | Event |
|------|-------|
| 2026-05-06 | 项目初始化，图南（Architect）完成需求调研和方案设计 |
| 2026-05-06 | 分解为 9 个任务，更新 PROJECT_STATE |
