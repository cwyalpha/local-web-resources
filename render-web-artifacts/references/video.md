# 动画导出与本地剪辑

在本 Skill 根目录执行。先用 ffmpeg -version、ffprobe -version 以及 ffmpeg -encoders 和 ffmpeg -filters 检查实际工具。MP4 需要 libx264，WebM 需要 libvpx-vp9，有声输出还需 AAC 或 libopus。合成脚本使用 Python 3 标准库。浏览器环境说明见 [options.md](options.md)。输入均须可信，素材由用户提供或已获使用授权。输出使用新路径，所在文件系统须支持硬链接。

## 从 HTML 确定性采帧

```bash
node scripts/video.mjs --input scene.html --seconds 15 --fps 30 --width 1920 --height 1080 --output scene.mp4
```

1. 页面在初始脚本里置 `window.__RENDER_READY__ = false`。等待字体、图像、数据和布局完成，设置 `window.__RENDER_AT__ = async seconds => { /* 按绝对时间完成绘制 */ }` 后再置 ready 为 true。不存在该函数时导出失败。
2. 使用暂停的 GSAP 时间轴 seek、Lottie goToAndStop 或按时间计算画面。禁用依赖实时钟的补间，固定随机种子。视频元素需等待 seeked，图表要关闭独立自动动画。先手动定位到首、中、末帧核对。每次调用返回时必须已提交完整画面。
3. 宽高为偶数像素，竖屏可用 1080 × 1920。按四舍五入后的秒数乘帧率总帧数，从第 0 帧采到最后一帧。MP4 与 WebM 可加 --audio voice.wav，短音轨补静音，长音轨随画面结束。不会自动录制浏览器声音。GIF 无声音，适合短小预览，帧间隔受百分之一秒精度限制。
4. 输出后缀 .frames 会创建八位编号的透明 PNG 目录。适合用中文网页字体制作字幕、标题、水印和遮罩，页面背景保持透明。帧序列本身无帧率，合成时需使用相同 fps。失败时检查残留帧，换新目录重试。普通视频直接流式编码。

## 合成已有素材

将项目另存为 UTF-8 JSON，执行 `python3 scripts/compose.py timeline.json output.mp4`。相对路径以该 JSON 所在目录为准。下列结构说明剪辑参数，不需要安装编辑应用。

```json
{
  "width": 1920, "height": 1080, "fps": 30,
  "clips": [
    {"file":"opening.png", "duration":2},
    {"file":"source.mp4", "start":1, "duration":10, "speed":1.25, "fade":0.5, "saturation":0.9},
    {"file":"ending.png", "duration":2}
  ],
  "overlays": [
    {"file":"inset.mp4", "start":0, "at":2, "duration":4, "x":1360, "y":60, "width":480, "height":270, "mask":"mask.png"},
    {"file":"captions.frames", "at":0, "duration":11.5}
  ],
  "audio": [
    {"file":"voice.wav", "at":0.5, "volume":1},
    {"file":"ambience.wav", "at":0, "volume":0.18}
  ]
}
```

- clips 按顺序拼接，源内截取从 start 起算 duration 秒，输出时长为 duration / speed。fade 是与前一片段重叠的秒数，须短于相邻可用片段。片头片尾可用静态 PNG、JPEG 或视频。所有主画面等比缩放并补黑边。brightness 范围为 -1 到 1，contrast 与 saturation 为 0 到 4。
- overlays 按顺序覆盖。at 是成片时间，x 和 y 是左上角，宽高默认为成片尺寸，设置时保持素材比例。mask 为灰度图，白色显示，黑色隐藏，替换原 alpha。含透明字幕的序列直接叠加即可。
- 主轨和叠加轨只取画面。需要保留源音频时在 audio 明确引用源文件，指定 start、duration、at、volume 和 speed。音频变速支持 0.5 到 2，调整各轨音量后混合并限幅。画面转场不会自动对音频做交叉淡化。仅使用可用的本地素材。
- 检查退出码、JSON 和成片。用 `ffprobe -v error -count_frames -show_streams -show_format -of json output.mp4` 核对帧数、时长、方向、编码和音轨。检查转场前后、字幕边缘、口型同步、画中画边界与片尾。所有依赖在本地执行，Nginx 仅提供静态资源。
