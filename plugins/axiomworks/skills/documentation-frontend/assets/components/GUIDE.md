# 在文档站复用 Reed 组件

双击 [index.html](index.html) 可离线查看中英文示例。把它和 [components.css](components.css)、[components.js](components.js) 放在同一目录。示例按仓库中的 `examples/reed/parts.csv` 编写，表格数据直接保存在 HTML 里。查询命令需在 AxiomWorks 仓库根目录运行。

## 静态站

直接复制三个文件，或将示例中的 `[data-aw-docs]` 容器放入已有页面，并引入下列资源。嵌入正文时可把外层 `main` 改为 `div`，沿用站点现有的一级标题。有固定顶栏时，在容器设置 `--aw-site-offset`，值为顶栏高度。

```html
<link rel="stylesheet" href="./components.css">
<script src="./components.js" defer></script>
```

- **筛选表**　同一容器内的译文表共享筛选条件。`data-aw-filter="board"` 读取表格行的 `data-board`，`port` 同理。新增板号时同步更新两张表的行属性和可见单元格。
- **语言跳转**　每个小节有唯一的 HTML ID。两份译文共用 `data-aw-section` 的值，如 `zh-lookup` 和 `en-lookup` 共用 `lookup`。ID 使用稳定的 ASCII 字符串。语言链接仅指向配对成功的小节。
- **复制命令**　把命令放进 `[data-aw-command]`，预期输出放在独立的 `samp` 中。复制失败时，页面选中命令文本并提示手动复制。

脚本自动挂载已有容器。动态插入后调用 `const dispose = window.AxiomDocs.mount(root)`，移除节点前调用 `dispose()`。禁用脚本时，两种语言的完整表格、命令和结果均可直接阅读。

## VitePress

将三个文件复制到站点源码的 `public/reed/`。在 Markdown 中用 `withBase` 保留部署前缀，下面的链接直接打开英文查询小节。

```vue
<script setup>
import { withBase } from 'vitepress'
</script>

<a :href="withBase('/reed/index.html#en-lookup')" target="_blank" rel="noopener">Reed · Local lookup</a>
```

## 回归检查

1. 在 360 px 和桌面宽度下，选 RD-B 和 J2，应只显示 Bridge-2 与 Plus。改选 H1 应出现空结果提示。重置后应恢复两行。
2. 用 Tab 和 Enter 进入本地查询，再切换英文。地址应以 `#en-lookup` 结束，标题能获得焦点。测试刷新、后退、前进及 `#zh-missing` 直达。
3. 复制 RD-B 命令，核对纯文本为 `python examples/reed/lookup.py RD-B`。拒绝剪贴板访问后检查选区和反馈。关闭脚本后检查两张表和全部命令。
4. 在带路径前缀的 VitePress 构建产物中打开入口。确认 CSS、JS 和语言链接都从该前缀加载。
