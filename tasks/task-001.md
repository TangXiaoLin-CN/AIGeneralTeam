# Task-001: Rider 插件编译级问题修复

## Meta
- **status**: testing
- **branch**: feature/task-001
- **depends_on**: []
- **blocks**: [task-002, task-003]
- **shared_files**: [MomoMemoryPlugin-rider/src/main/kotlin/com/momo/rider/ui/MomoStatusBarWidgetFactory.kt]
- **needs_retest**: false
- **priority**: high
- **created**: 2026-05-06
- **updated**: 2026-05-06
- **assignee**: 铁匠
- **tester**:
- **reviewer**:

## Context

Rider 插件代码框架已有约 80% 完成度，但存在三个会导致编译失败或运行时异常的关键问题，必须优先修复后才能进行后续功能开发。这三个问题分别是：状态栏 Widget 接口使用错误、后端 API 调用方式不一致、插件图标缺失。

## Requirements

- [x] **修复 StatusBarWidget 接口**：`MomoStatusBarWidget` 当前实现了 `StatusBarWidget` + `StatusBarWidget.WidgetPresentation`，但定义的 `getComponent()` 不属于任何已实现接口。需要让 Widget 正确显示内容。具体方案：将类改为实现 `CustomStatusBarWidget` 接口（该接口声明了 `getComponent(): JComponent`），或改用 `StatusBarWidget.TextPresentation` 接口通过 `getText()` 返回显示文本。选择后者更简单，因为当前功能只是显示一行文本。
- [x] **修复 getWindowRect API 调用**：`BackendClient.getWindowRect()` 当前使用 `httpPost("/api/window/rect", mapOf("hwnd" to hwnd))`，但后端 `HttpApiService.HandleGetWindowRect` 只接受 GET 请求 + query 参数 `?hwnd=xxx`。需要改为 `httpGet("/api/window/rect?hwnd=$hwnd")`。
- [x] **添加插件图标**：`plugin.xml` 中 Tool Window 引用了 `icon="/META-INF/pluginIcon_dark.svg"` 但文件不存在。需要创建一个简单的 16x16 SVG 图标文件放到 `src/main/resources/META-INF/pluginIcon_dark.svg`。

## Boundaries

- 不要修改 `MomoToolWindowFactory.kt` 的线程模型（留给 task-002）
- 不要重构多 Widget 状态栏（留给 task-003）
- 不要修改后端 C# 代码
- 不要修改 `build.gradle.kts` 的 `untilBuild`（留给 task-002）

## Interface

```kotlin
// MomoStatusBarWidget 修复后应实现的接口
class MomoStatusBarWidget(private val project: Project) : StatusBarWidget, StatusBarWidget.TextPresentation {
    override fun ID(): String = WIDGET_ID
    override fun getText(): String  // 返回状态栏显示文本
    override fun getAlignment(): Float = Component.LEFT_ALIGNMENT
    override fun getTooltipText(): String?
    override fun getClickConsumer(): Consumer<MouseEvent>?  // 点击事件处理
}

// BackendClient.getWindowRect 修复后的签名不变，内部实现改为 GET
fun getWindowRect(hwnd: Long): WindowRect?
// 内部调用: httpGet("/api/window/rect?hwnd=$hwnd")
```

## Risk Assessment

- **领域风险**: IntelliJ Platform StatusBarWidget API 在不同版本间有变化，需确认 Rider 2025.1 SDK 中 `TextPresentation` 接口是否可用。若不可用，使用 `CustomStatusBarWidget` 方案。
- **备选方案**: 如果 `TextPresentation` 不兼容当前 SDK 版本，改用 `CustomStatusBarWidget` + `JLabel` 方案（当前代码的思路，只需补上接口声明）。

## References

- `MomoMemoryPlugin-rider/src/main/kotlin/com/momo/rider/ui/MomoStatusBarWidgetFactory.kt` — 当前状态栏实现
- `MomoMemoryPlugin-rider/src/main/kotlin/com/momo/rider/services/BackendClient.kt` — HTTP 客户端
- `MomoMemoryPlugin-rider/src/main/resources/META-INF/plugin.xml` — 插件声明
- `MomoMemoryPlugin-backend/Core/HttpApiService.cs` 第 179-213 行 — 后端 HandleGetWindowRect 的实现（GET + query）
- IntelliJ Platform SDK 文档: https://plugins.jetbrains.com/docs/intellij/status-bar-widgets.html

## Engineer Prompt

```
/engineer task-001

阅读任务文件 tasks/task-001.md 并实现所有需求。
在 feature/task-001 分支上工作。
关键：先确认 Rider 2025.1 SDK 中 StatusBarWidget.TextPresentation 是否可用，选择合适的实现方案。
```

---

## Implementation Notes

### 实际修复内容

1. **StatusBarWidget 接口修复**：代码已经正确实现了 `StatusBarWidget.TextPresentation`（而非任务描述中提到的 `WidgetPresentation`）。唯一的编译错误来源是 `getPresentation()` 方法——在 IntelliJ Platform 2025.1 SDK 中此方法已从 `StatusBarWidget` 接口中移除。修复：删除 `override fun getPresentation(): StatusBarWidget.WidgetPresentation = this`。平台现在通过 `instanceof` 自动识别 TextPresentation。

2. **getWindowRect API 调用**：经验证，代码已经使用正确的 `httpGet("/api/window/rect?hwnd=$hwnd")` 调用方式（第 125 行），与后端 `HandleGetWindowRect` 的 GET + query 参数方式一致。无需修改。

3. **插件图标**：`pluginIcon.svg`（40x40）和 `pluginIcon_dark.svg`（16x16）文件已存在于 `META-INF/` 目录。Tool Window 使用 `AllIcons.Actions.Preview` 内置图标，不存在文件缺失问题。无需修改。

### 修改文件清单

| 文件 | 操作 | 说明 |
|------|------|------|
| `MomoStatusBarWidgetFactory.kt` | 修改 | 删除 `getPresentation()` 方法（第 111 行） |

— By 铁匠。「代码如铁，千锤百炼」

## Acceptance Criteria


## Test Feedback


## Review Comments


## Merge Notes

## Staff History

| Employee | Role | Action | Date |
|----------|------|--------|------|
| 铁匠 | Engineer | 实施修复：移除 getPresentation()，验证其余两项已正确 | 2026-05-06 |
