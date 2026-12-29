# 静态页面模式

## 目录

- [页面间跳转](#页面间跳转)
- [加载静态 JSON](#加载静态-json)
- [支持双击打开](#支持双击打开)
- [表单和选择框](#表单和选择框)
- [图表尺寸](#图表尺寸)
- [图标](#图标)
- [导出](#导出)

## 页面间跳转

使用相对地址并保留普通链接行为：

```html
<a href="./detail.html?id=42">查看详情</a>
<a href="../index.html">返回首页</a>
```

用 `URLSearchParams` 读取查询参数。不要依赖 History API 服务端回退规则。

## 加载静态 JSON

```html
<p id="status" role="status">正在加载数据……</p>
<div id="content" hidden></div>
<script>
async function loadPageData() {
  const status = document.getElementById('status');
  try {
    const response = await fetch('./data/report.json', { cache: 'no-cache' });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    status.textContent = data.length ? '' : '暂无数据';
    document.getElementById('content').hidden = false;
    renderPage(data);
  } catch (error) {
    console.error(error);
    status.textContent = '数据加载失败，请确认页面通过 HTTP 打开且 JSON 文件存在。';
  }
}
loadPageData();
</script>
```

始终处理空数组、缺字段、404 和非法 JSON。外部文本用 `textContent`，不要直接赋给 `innerHTML`。

## 支持双击打开

浏览器通常不允许 `file://` 页面使用 `fetch()` 读取旁边的 JSON。必须支持双击打开时，二选一：

1. 数据量小时直接内嵌 `<script type="application/json" id="page-data">`。
2. 使用 `data.js`：

```js
window.PAGE_DATA = [{"name": "示例", "value": 1}];
```

然后用普通 `<script src="./data.js"></script>` 加载。不要通过动态代码执行解析数据。

## 表单和选择框

- 普通单选、多选和少量选项：原生 `<select>`、checkbox、radio。
- 可搜索、多选标签、选项很多：Choices.js。
- 多组筛选条件、显示隐藏、计算属性：Alpine.js。
- 可访问性：每个控件关联 `<label>`，动态结果区域使用 `aria-live`。
- 筛选结果应显示“共 N 条”，无结果时提供清晰空状态。

Alpine.js 必须这样加载：

```html
<script defer src="{BASE_URL}/libs/js-core/alpinejs/cdn.min.js"></script>
```

## 图表尺寸

```css
.chart-box { width: 100%; height: 460px; min-height: 320px; }
.card-body, .tab-pane { min-width: 0; }
```

```js
const charts = [];
function resizeCharts() {
  requestAnimationFrame(() => charts.forEach(chart => chart.resize()));
}
window.addEventListener('resize', resizeCharts);
document.querySelectorAll('[data-bs-toggle="tab"]').forEach(tab => {
  tab.addEventListener('shown.bs.tab', resizeCharts);
});
setTimeout(resizeCharts, 0);
setTimeout(resizeCharts, 250);
```

图表处于初始隐藏容器时，优先在首次显示后初始化。

## 图标

```html
<i data-lucide="chart-no-axes-combined" aria-hidden="true"></i>
<script src="{BASE_URL}/libs/icons/lucide/lucide.min.js"></script>
<script>lucide.createIcons();</script>
```

动态更新 DOM 后再次调用 `lucide.createIcons()`。有文字标签的装饰图标使用 `aria-hidden="true"`。

## 导出

- CSV：PapaParse 或手工生成简单 CSV。
- Excel：SheetJS `xlsx.full.min.js`，浏览器全局为 `XLSX`。
- 图片：优先 html-to-image；导出前等待字体加载 `await document.fonts.ready`。
- PDF：现有 jsPDF 适合程序化文档；复杂中文页面优先浏览器打印为 PDF。

文件名需清理 `/\:*?"<>|` 等非法字符，并提供导出失败提示。

## 编辑后另存为 HTML

默认直接生成成品。只有用户需要可视化调整时，才给本次页面添加编辑区。另存创建新 HTML，原文件保持不变。它仍依赖内网资源地址，不等于把整个站点打包成单文件。

1. 用一个可序列化对象保存标题、颜色、图层、布局和数据。把初始值放入 `<script id="page-state" type="application/json">`，序列化时将小于号转义为 `\u003c`。只写入可交付的数据，排除凭据、文件句柄和本机路径。
2. 在正文末尾保留一段常规初始化代码，从该元素的 `textContent` 解析状态，调用同一个绘制函数恢复界面与交互。动态文本用 `textContent`。不要序列化图表实例、DOM 或事件监听器。
3. 编辑专用控件、样式和脚本标记 `data-editor`。将 [保存逻辑](../scripts/save-html.js) 原样内联在带此标记的脚本中，放在完整页面结构和初始化脚本之后。初始化必须延后到 DOMContentLoaded，确保快照早于图表、画布、第三方组件挂载。编辑时更新状态并重绘，保存按钮调用 `saveEditedHTML(state, "报告-修订.html")`。
4. 共享库和字体使用真实的绝对内网地址。少量 JSON 和本地选取的小图可以内嵌。逐项处理 CSS url、srcset、子页面和模型路径，去除临时 blob 地址。大型相对资源应保持可迁移的目录结构并说明依赖。文件双击需要浏览器允许字体和模块跨域，受限时改用内网 HTTP。
5. 把新文件移到另一目录，在新浏览器会话中打开。核对标题、颜色、图表数据和交互；检查原文件未被写入，编辑区消失，无公网请求或重复挂载，再执行静态导出。
