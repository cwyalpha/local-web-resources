# monaco-editor

- 版本：0.53.0
- 分类：编辑器
- 推荐级别：specialized
- 状态：unverified
- 说明：VS Code 编辑器
- 注意：当前离线副本只有重命名的 AMD 分片，不能确保 Worker 和语言分包路径有效。编辑代码优先选 CodeMirror。

## 推荐入口

未验证普通 `<script>` / `<link>` 入口。仅在明确需要此库时，从下方文件清单选择并做浏览器验证。

以下是文件库存，不代表独立浏览器入口。优先使用上面的推荐入口；ESM、CommonJS、内部插件源码可能需要构建工具及额外依赖，不要作为普通 script 直接引用。

## 目录

- [CSS 文件](#css-文件)
- [JS 文件](#js-文件)
- [其他文件](#其他文件)

## CSS 文件

- `{BASE_URL}/libs/editors/monaco-editor/min/vs/style.min.css` (250.1 KB)

## JS 文件

- `{BASE_URL}/libs/editors/monaco-editor/min/vs/abap.57cfd48a.min.js` (13.8 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/apex.6678db96.min.js` (3.8 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/assets/css.worker.4040859e.min.js` (1006.2 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/assets/editor.worker.50c051c0.min.js` (257.9 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/assets/html.worker.1a3caaf3.min.js` (677.2 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/assets/json.worker.32db31cb.min.js` (371.3 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/assets/ts.worker.77b7bdc2.min.js` (5741.6 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/azcli.fc692699.min.js` (0.8 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/basic-languages/monaco.contribution.min.js` (0.1 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/bat.90dc8220.min.js` (1.8 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/bicep.8971e114.min.js` (2.4 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/cameligo.2fafdc9f.min.js` (2.1 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/clojure.b61e1803.min.js` (9.4 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/coffee.e77cde95.min.js` (3.5 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/cpp.7e583a05.min.js` (5.1 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/csharp.3abdfafa.min.js` (4.4 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/csp.e0fcfb69.min.js` (1.3 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/css.2db598c5.min.js` (4.4 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/cssMode.71dc3162.min.js` (3.7 KB)
- `{BASE_URL}/libs/editors/monaco-editor/min/vs/cypher.a7170d54.min.js` (3.3 KB)
- ……其余 91 个文件可通过 `components/index.json` 或服务器目录检索。

## 其他文件

- `{BASE_URL}/libs/editors/monaco-editor/LICENSE` (1.1 KB)
