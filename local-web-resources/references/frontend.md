# HTML 前端选型

先看页面内容、已有技术栈和展示设备。用 [组件目录](../components/catalog.md) 选择已验证入口，按 [机器索引](../components/index.json) 的依赖顺序加载，每个依赖只载入一次。保留原页面的视觉语言和交互。避免在同一页叠加多套全局 CSS。

## 排版与图标

- 统一加载 `{BASE_URL}/fonts/fonts.css`。常规中文用 Noto Sans SC，长文用 Noto Serif SC。英文界面可将 Geist Variable 或 Manrope Variable 放在中文回退之前。Space Grotesk Variable 适合数字和英文标题。指标列用 tabular-nums，检查小数点和负号对齐。
- ZCOOL XiaoWei、ZCOOL QingKe HuangYou 只用于短标题，400 字重。LXGW WenKai 和 LXGW WenKai Mono 使用 400、500。旧文件名中的 bold 对应新 Medium，避免合成粗体。检查中文标点、数字和罕见字回退。
- 线性界面优先 Lucide 或 Tabler，双色图标选 Phosphor。Font Awesome Free 用实际收录的样式。Material Symbols Outlined 使用连字文本和可变轴。SVG 静态图标见 [Heroicons](../components/heroicons.md)，名称从 `{BASE_URL}/libs/icons/heroicons/icons.json` 查。外部 img 不继承页面颜色，要动态改色可内联可信 SVG。
- 同一组控件统一图标粗细、视觉尺寸与对齐。纯装饰图标对读屏隐藏，只有图标的按钮用 aria-label 明确动作。文字连字和 CSS 伪元素要在字体加载后检查，避免只看到图标名或空方框。

## 页面与交互

- 静态内容优先语义 HTML、Grid、Flex 和少量 CSS。常规页面可选 Bootstrap、Bulma 或 Pico。Tailwind 浏览器构建只用于原型。规范化样式选一套，并在组件样式之前加载。
- 有大量筛选、校验或联动表单时，按 [Element Plus](../components/element-plus.md) 载入 Vue 全局生产构建、组件包和中文语言包。应用挂载前注册组件和语言。复用现有 Vue 实例，避免重复挂载。旧页 Select2、jsTree、toastr 依赖 jQuery。
- 浮层用 Floating UI Core 后接 DOM，滚动或尺寸变化时重新定位，卸载时停止 autoUpdate。网格面板用 GridStack，任意元素缩放或吸附用 Interact.js，列表排序用 Sortable。为触控和键盘提供等价操作。
- 入场效果可选 AOS、Animate.css。复杂时间轴用 GSAP，插件在核心之后显式注册。Lottie 的 JSON、图片及字体需全部本地化。启用 Lenis 时保留键盘滚动和锚点行为，遵循 prefers-reduced-motion，静态导出前固定画面。
- 以 390px 和 1366px 视口检查导航折叠、表格滚动、键盘焦点、弹层逃逸、图表 resize。检查文字对比度、断行、空状态和加载失败反馈。界面无需访问公网。
