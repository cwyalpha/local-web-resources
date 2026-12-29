# 图片导出和批量处理

以下命令从本 Skill 根目录执行。HTML 导出仍走原有 render.mjs。画布或图层的透明导出可先用 Konva 的 toCanvas 或 toDataURL 得到 PNG，再批量处理。截图会包含页面背景。

## 高清网页截图

```bash
node scripts/render.mjs html --input report.html --selector '#poster' --width 1440 --height 960 --strict --output poster.png
```

桌面渲染使用 2 倍像素密度。视口宽高用 CSS 像素，实际图片像素以输出文件为准。先等中文字体、图像解码、Canvas 绘制和图表布局完成，再置 ready。选择器只匹配一个可见元素，导出前关闭浮层、调整手柄和编辑控件。

## 本地批处理

需要 Python 3 和 Pillow，已验证 Pillow 12.1.0。部署到离线机器前为目标 Python 与平台准备对应 wheel，使用 `python3 -m pip install --no-index --find-links ./wheels Pillow==12.1.0`。先用 `python3 -m PIL` 确认目标格式可用。

```bash
python3 scripts/images.py --out-dir converted --max-edge 1920 --format webp --quality 90 ./*.png
```

- 接受多个本地静态图片路径，默认 WebP。输出名为原完整文件名追加目标扩展名，输出目录须不同于输入目录。已有同名文件报告失败，避免覆盖。输出目录所在文件系统须支持硬链接。
- 自动校正 EXIF 朝向。max-edge 等比例缩小，不放大。PNG 保留透明度，JPEG 用 --background 指定背景色，默认白色。WebP 质量 100 采用无损模式。AVIF 依赖当前 Pillow 构建。多帧输入需先明确选帧。
- JSON 中 failed 为失败数量，files 逐项记录路径、尺寸、字节或失败原因。有任何失败则退出码非零，其余项目继续执行。检查透明区域、色彩、字形和细节，保留原图。
