# 图形、地图和三维资源

## 图片和海报

- 单图裁剪选 [Cropper.js](../components/cropperjs.md)，按 2.x 自定义元素 API 获取裁剪区域。图层编辑选 [Konva](../components/konva.md)，保存图像标识、文字、变换和层次顺序，选框单独放在交互层。导出时暂时隐藏交互层，再以指定 pixelRatio 生成 Canvas 或 PNG。先等字体和图片解码，再测量文字。
- 图集缩放选 [PhotoSwipe](../components/photoswipe.md)，本地 UMD 核心在灯箱之前加载，传入 PhotoSwipe 模块对象和图片原始宽高，不使用公网动态 import。关闭后恢复焦点。
- 跨域图像要在赋值 src 前设置 crossOrigin，并确认服务端允许读取。画布受污染时改用同源素材，或对可见区域执行 Chromium 截图。大画布按像素预算控制倍率。透明输出检查四角 alpha。

## 地图

[Leaflet](../components/leaflet.md) 可直接加载本地 GeoJSON。保持 CSS 与 images 目录的相对路径。用数据边界 fitBounds，不添加公网瓦片 URL。需要底图时使用已有授权内网图源，核对坐标系和归属标注。只有行政区统计时可继续使用 ECharts 已有地图。

## 三维

[Three.js](../components/three.md) 只提供 ES 模块。先在 importmap 中将裸名 three 指向 `{BASE_URL}/libs/graphics/three/build/three.module.js`，再按需 import 下列模块。

- 环绕控制器位于 `{BASE_URL}/libs/graphics/three/controls/OrbitControls.js`。
- glTF 加载器位于 `{BASE_URL}/libs/graphics/three/loaders/GLTFLoader.js`。保留相邻 utils 和 build 目录。使用普通 GLB 或携带本地纹理、缓冲区的 glTF。当前包不含 Draco、KTX2 或 Meshopt 解码器。

检查 WebGL 2 和模型加载状态。无法创建上下文时展示静态替代图或可读提示。渲染完成再发出 ready 信号。窗口变化时同步相机投影与画布大小，销毁时释放纹理、几何与控制器。
