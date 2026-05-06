# Task-002: Rider 插件功能补齐

## Meta
- **status**: pending
- **branch**: feature/task-002
- **depends_on**: [task-001]
- **blocks**: []
- **shared_files**: []
- **needs_retest**: false
- **priority**: normal
- **created**: 2026-05-06
- **updated**: 2026-05-06
- **assignee**:
- **tester**:
- **reviewer**:

## Context

Rider 插件框架基本可用（task-001 修复编译级问题后），但缺少用户体验关键功能：无操作反馈通知、线程模型有 EDT 阻塞风险、OpenBackendConfig 不传递窗口上下文、版本兼容范围过窄。这些问题会导致用户体验显著低于 VS Code 版本。

## Requirements

- [ ] **添加 IntelliJ Notification 反馈**：
  - 后端连接成功/失败时显示通知
  - 点击操作完成后显示成功/失败通知
  - OCR 完成后如果有错误区域，显示警告通知
  - 使用 `NotificationGroupManager.getInstance().getNotificationGroup("Momo")` + `Notification.notify(project)`
  - 在 `plugin.xml` 中注册 `<notificationGroup id="Momo" displayType="BALLOON"/>`

- [ ] **修复线程模型**：
  - `OcrResultPanel.performOcr()` 中移除多余的 `SwingUtilities.invokeLater` 包装，直接用 `ApplicationManager.getApplication().executeOnPooledThread` 执行 OCR
  - `MomoStatusBarWidget` 的 2s 刷新定时器改为：定时器在 EDT 触发时，通过 `executeOnPooledThread` 获取数据，完成后 `invokeLater` 回 EDT 更新 UI，避免后端不可达时阻塞 UI 线程
  - `ClickPanel` 中点击按钮的 `Thread { ... }.start()` 改为 `executeOnPooledThread`

- [ ] **OpenBackendConfigAction 传递窗口参数**：
  - 读取 `MomoSettingsState` 中的 `targetHwnd`、`targetWindowTitle`、`targetProcessName`
  - 构建命令行参数：`--hwnd`, `--title`, `--process`（参考 VS Code 版 extension.ts 第 288-300 行）
  - 传递给 `ProcessBuilder`

- [ ] **更新 untilBuild 兼容范围**：
  - `build.gradle.kts` 中将 `untilBuild.set("253.*")` 改为 `untilBuild.set("261.*")` 以支持到 Rider 2026.1

## Boundaries

- 不要重构状态栏为多 Widget（留给 task-003）
- 不要修改 `BackendClient.kt` 的 API 方法（task-001 已处理）
- 不要修改后端 C# 代码

## Interface

```kotlin
// Notification 工具方法（建议在新建 NotificationHelper.kt 或直接在 MomoProjectService 中添加）
object MomoNotification {
    private const val GROUP_ID = "Momo"

    fun info(project: Project, content: String) {
        NotificationGroupManager.getInstance()
            .getNotificationGroup(GROUP_ID)
            .createNotification(content, NotificationType.INFORMATION)
            .notify(project)
    }

    fun warn(project: Project, content: String) { ... }
    fun error(project: Project, content: String) { ... }
}

// OpenBackendConfigAction 修改后的启动逻辑
ProcessBuilder(
    exe.absolutePath,
    "--hwnd", settings.targetHwnd.toString(),
    "--title", settings.targetWindowTitle,
    "--process", settings.targetProcessName
).directory(exe.parentFile).start()
```

## Risk Assessment

- **领域风险**: `NotificationGroupManager` API 在不同 IntelliJ 版本间可能有变化。需确认 Rider 2025.1 SDK 中的可用性。
- **备选方案**: 若 `NotificationGroupManager` 不可用，使用 `Notifications.Bus.notify()` + 手动构造 `NotificationGroup`。

## References

- `MomoMemoryPlugin-rider/src/main/kotlin/com/momo/rider/ui/MomoToolWindowFactory.kt` — OcrResultPanel, ClickPanel 线程模型
- `MomoMemoryPlugin-rider/src/main/kotlin/com/momo/rider/ui/MomoStatusBarWidgetFactory.kt` — 定时器线程模型
- `MomoMemoryPlugin-rider/src/main/kotlin/com/momo/rider/actions/OpenBackendConfigAction.kt` — 缺少参数传递
- `MomoMemoryPlugin-rider/build.gradle.kts` — untilBuild 配置
- `MomoMemoryPlugin/src/extension.ts` 第 277-323 行 — VS Code 版 OpenBackendConfig 的参数传递逻辑
- `MomoMemoryPlugin-rider/src/main/resources/META-INF/plugin.xml` — 需添加 notificationGroup

## Engineer Prompt

```
/engineer task-002

阅读任务文件 tasks/task-002.md 并实现所有需求。
依赖 task-001 已完成。在 feature/task-002 分支上工作。
重点关注线程模型修复和 Notification API 的正确用法。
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
