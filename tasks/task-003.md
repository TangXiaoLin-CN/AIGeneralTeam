# Task-003: Rider 多 Widget 状态栏重构

## Meta
- **status**: pending
- **branch**: feature/task-003
- **depends_on**: [task-001]
- **blocks**: []
- **shared_files**: [MomoMemoryPlugin-rider/src/main/kotlin/com/momo/rider/ui/MomoStatusBarWidgetFactory.kt]
- **needs_retest**: false
- **priority**: normal
- **created**: 2026-05-06
- **updated**: 2026-05-06
- **assignee**:
- **tester**:
- **reviewer**:

## Context

VS Code 版本在状态栏有多个独立的可点击项目（窗口选择、点击按钮、OCR 结果、刷新按钮），而 Rider 版本只有一个聚合的 JLabel 显示所有信息。需要重构为多个独立的 StatusBarWidget，复刻 VS Code 的多项独立状态栏体验。

## Requirements

- [ ] **创建 4 个 StatusBarWidgetFactory**，替换现有的单一 `MomoStatusBarWidgetFactory`：

  1. **MomoWindowWidgetFactory** — 显示 `[窗口名]`，点击触发选窗口 Action
  2. **MomoClickButtonsWidgetFactory** — 显示动态点击按钮 `[按钮1][按钮2]...`，根据后端配置的 clickPoints 动态生成，每个按钮点击后执行对应的点击操作
  3. **MomoOcrWidgetFactory** — 显示动态 OCR 结果 `[区域1: 文本][区域2: 文本]...`，根据后端配置的 ocrRegions 动态生成
  4. **MomoRefreshWidgetFactory** — 显示 `[🔄]` 刷新按钮，点击触发 OCR

- [ ] **每个 Widget 实现 `CustomStatusBarWidget`**，通过 `getComponent()` 返回自定义 `JPanel`

- [ ] **在 plugin.xml 中注册 4 个 Factory**，使用 `order` 属性控制排列顺序：
  ```xml
  <statusBarWidgetFactory id="MomoWindowWidget" implementation="..." order="first"/>
  <statusBarWidgetFactory id="MomoClickButtonsWidget" implementation="..." order="after MomoWindowWidget"/>
  <statusBarWidgetFactory id="MomoOcrWidget" implementation="..." order="after MomoClickButtonsWidget"/>
  <statusBarWidgetFactory id="MomoRefreshWidget" implementation="..." order="after MomoOcrWidget"/>
  ```

- [ ] **动态内容更新**：监听 `MomoProjectService` 的 `changeListener`，当配置或 OCR 结果变化时重建子组件

- [ ] **删除旧的 `MomoStatusBarWidgetFactory.kt`**，新建 4 个文件或在一个文件中包含 4 个类（推荐后者以保持简洁）

## Boundaries

- 不要修改 `MomoProjectService.kt` 的业务逻辑
- 不要修改 `BackendClient.kt`
- 不要修改后端 C# 代码
- 不要修改 Tool Window 的实现

## Interface

```kotlin
// 4 个 Factory 的统一模式
class MomoWindowWidgetFactory : StatusBarWidgetFactory {
    override fun getId(): String = "MomoWindowWidget"
    override fun getDisplayName(): String = "Momo: Window"
    override fun createWidget(project: Project): StatusBarWidget = MomoWindowWidget(project)
}

// 每个 Widget 实现 CustomStatusBarWidget
class MomoWindowWidget(private val project: Project) : CustomStatusBarWidget {
    override fun ID(): String = "MomoWindowWidget"
    override fun install(statusBar: StatusBar) { ... }
    override fun getComponent(): JComponent {
        // 返回包含窗口名的 JPanel，点击触发 SelectWindowAction
    }
    override fun dispose() { ... }
}

// 动态按钮 Widget 示例
class MomoClickButtonsWidget(private val project: Project) : CustomStatusBarWidget {
    private val panel = JPanel(FlowLayout(FlowLayout.LEFT, 2, 0))

    override fun getComponent(): JComponent = panel

    fun rebuildButtons(clickPoints: List<BackendClient.ClickPoint>) {
        panel.removeAll()
        clickPoints.forEach { cp ->
            panel.add(JLabel("▶ ${cp.alias}").apply {
                cursor = Cursor.getPredefinedCursor(Cursor.HAND_CURSOR)
                addMouseListener(object : MouseAdapter() {
                    override fun mouseClicked(e: MouseEvent?) {
                        ApplicationManager.getApplication().executeOnPooledThread {
                            project.service<MomoProjectService>().performClick(cp)
                        }
                    }
                })
            })
        }
        panel.revalidate()
        panel.repaint()
    }
}
```

## Risk Assessment

- **领域风险**: IntelliJ Platform 对 `CustomStatusBarWidget` 的 `getComponent()` 返回的 JComponent 有尺寸限制，过长的面板可能被截断。需要测试多个按钮/OCR 区域时的显示效果。
- **备选方案**: 如果多个独立 Widget 导致布局问题，退回为"3 个 Widget"方案（窗口独立、按钮+OCR 合并为一个、刷新独立）。

## References

- `MomoMemoryPlugin-rider/src/main/kotlin/com/momo/rider/ui/MomoStatusBarWidgetFactory.kt` — 当前实现（将被替换）
- `MomoMemoryPlugin-rider/src/main/kotlin/com/momo/rider/services/MomoProjectService.kt` — 数据源（backendConfig, ocrResults）
- `MomoMemoryPlugin/src/statusBarManager.ts` — VS Code 版状态栏实现（参考功能和布局）
- `MomoMemoryPlugin-rider/src/main/resources/META-INF/plugin.xml` — Widget 注册
- IntelliJ Platform SDK: https://plugins.jetbrains.com/docs/intellij/status-bar-widgets.html

## Engineer Prompt

```
/engineer task-003

阅读任务文件 tasks/task-003.md 并实现所有需求。
依赖 task-001 已完成。在 feature/task-003 分支上工作。
重点：CustomStatusBarWidget + 动态内容更新 + plugin.xml 注册顺序。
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
