# 配套资源维护

Skill 与同级 `web-resources-server` 是一套。首次部署只改 SKILL.md 的 BASE_URL；Nginx 说明见 [nginx.md](nginx.md)。不要从组件文件名推断可用入口。

维护顺序：固定上游版本和依赖 → 校验下载内容 → 更新 `scripts/resource_metadata.json` → 重建组件文档与服务器清单 → 浏览器回归 → 更新锁文件。

```text
python scripts/build_component_index.py
python scripts/build_inventory.py
python scripts/validate_resources.py --node-check
python scripts/validate_bundle.py
```

命令从 Skill 目录执行；脚本根据自身位置定位同级服务器。`build_component_index.py` 保留原有参数，人工维护的 v6 版本/入口覆盖项在 `scripts/resource_metadata.json`，不要只改会被重建覆盖的组件文档。索引 schema_version 保持 2。kind 为 module 的条目走模块导入，svg 条目用作图片。普通脚本不能替代两者。

服务器 `resources.lock.json` 记录每个文件的 SHA-256、来源、版本和打包路径。它用于部署核对而不是自动联网更新。锁文件与内容不符时先调查差异，不通过重写锁文件掩盖失败。

维护者确认变更后，准备本地维护的逐文件来源 JSON（路径键映射到来源字段），运行 `python scripts/build_lock.py --sources /path/to/reviewed-sources.json` 重建锁文件；来源 JSON 不随公开仓库提交。该步骤属于发布维护，普通页面生成不需要运行。

浏览器回归脚本为 `scripts/browser_check.cjs`，维护环境需安装 Playwright，并使用 `--browser` 指定本机 Chromium/Chrome 可执行文件；不会把 Node 或 Playwright 依赖放入部署资源目录。可用 `--filter` 仅复测受影响项，完整发布应保留总报告。

`copy_resources.py` / `copy_additional.py` 只从指定离线镜像的锁定版本复制，预检全部文件和校验值后才写入。找不到准确版本或附属资源时明确失败，不取“目录第一个版本”，不退化为只复制 `.min` 文件。

联网升级属于维护工作；运行生成的页面不需要公网。未纳入推荐入口的 ESM、开发文件或插件片段不保证可以作为独立经典脚本使用。

本地验证与真实内网 TLS、CORS、MIME 的部署验证分开记录；验证输出保存在本地，不随公开仓库提交。需要回滚时重新部署保留的旧配套包。

## v6 发布检查

1. 在干净副本工作。先验证旧锁，再按包身份、发布版本和发行文件校对，核查 npm dist.integrity、包内许可和 CSS 附属文件。上游的 latest 标签不直接写入运行时。Fontsource 分发版本与字体内部版本分别记录。
2. 先更新 resource_metadata.json，再生成索引和 inventory。用 `python3 scripts/test_maintenance.py` 检查复制预检、校验和可重复生成。生成新锁之前可用 `python3 scripts/validate_bundle.py --skip-lock` 排查引用。发布必须再次运行不带该选项的完整校验。
3. 运行 `node scripts/browser_check.cjs --browser "$BROWSER_PATH"`。Node 可从同级 render-web-artifacts 读取锁定的 Playwright。完整运行不传 --filter，避免沿用旧结果。复测编辑后另存、字体分片、模块和新窗口。检查 PDF 的页数与公式，复测原有网页。
4. 给每个变化文件提供真实来源、版本或归档成员和转换描述。未变化文件仅在哈希一致时沿用上一版来源。distribution.py 列出的本地测试文件和 .DS_Store 不入包；不要直接发布含本地文件的工作目录。部署前在干净副本核对锁内全部路径，再将配套版本一起切换。
5. 字体 CSS 在现有完整声明上维护。旧的 download_fonts.py 和 generate_font_css.py 不覆盖本版新增字体、字重与分片配置，不直接用于重建发布目录。更新中文分片后按实际 cmap 重建 unicode-range，核验字体来源与回退。
