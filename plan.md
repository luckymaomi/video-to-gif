# video-to-gif 当前任务

## 需求文档

- owner 要求完整交付一个视频转 GIF 的 Python Web 工具，并授权在既定目标内自主确定产品细节。
- 用户在浏览器选择本地视频，设置裁剪区间、输出宽度、帧率和质量后发起转换。
- 转换过程应显示状态，成功后可预览并下载 GIF；输入无效或转换失败时显示可执行的错误信息。
- 本次从空白目录完成项目骨架、实现、自动测试、核心路径实测和使用文档。
- owner 后续明确要求取消 250 MB 限制；应用不得设置上传请求体大小上限。
- owner 后续明确要求取消 30 秒片段限制；应用不得设置任何转换片段时长上限。
- owner 后续明确要求项目采用 MIT License，并参考同级仓库重写 README，删除面向用户无必要的技术细节。

## 当前事实

- 项目根目录最初只有初始化入口 `skill.md`，没有代码、依赖、测试或 Git 仓库。
- Python 3.12.10 和 Node.js 22.19.0 可用。
- 系统 PATH 中没有 `ffmpeg` 或 `ffprobe`。
- PowerShell 执行策略会阻止 `npm.ps1`；如需 Node 工具，应通过 `cmd /c npm` 或 `cmd /c npx` 调用。
- 项目阶段已从需求确认、项目骨架和实现执行推进到 `verification`（验证验收）。
- 后端、前端、事实文档和自动测试已实现；当前阶段为 `closure`（交付收口）。
- `python -m pytest` 最终为 8 项通过；Python 编译、JavaScript 语法和独立 HTTP 烟雾检查均通过。
- Chromium 桌面 1440x900 和移动端 390x844 已完成浏览器检查，无横向溢出或控制台错误；桌面真实转换结果已加载。
- 应用层上传文件大小限制已移除；Flask 的 `MAX_CONTENT_LENGTH` 保持为 `None`，前端不按文件大小拒绝选择。
- 后端和前端的 30 秒片段限制已经移除；60 秒片段已通过参数与 API 回归测试，完整 pytest、编译、JavaScript 语法和真实 HTTP 烟雾测试均已通过。
- Git 远端仓库属于 `luckymaomi/video-to-gif`，当前提交作者与本地 Git 用户均为 `luckymaomi`；同级 `2fa`、`vocabulary` 等仓库的 MIT License 使用 `Copyright (c) 2026 luckymaomi`。
- 根目录已添加与同级仓库标准文本一致的 MIT `LICENSE`，署名为 `Copyright (c) 2026 luckymaomi`；README 已重写为面向用户的简洁结构，`spec.md` 已同步授权事实，本轮完整验证已经通过。

## 失败测试

- 应用无法启动或首页不能在浏览器中加载。
- 上传非视频、空文件或提交非法参数时未返回明确的 4xx 错误。
- 有效短视频不能转换为可识别且非空的 GIF。
- 转换失败后临时输入未清理，或下载接口可读取任务目录以外的文件。
- 源视频超过 30 秒时，用户无法选择并提交任意合法的完整片段。
- 仓库缺少标准 MIT License，README 仍展示开发验证和内部数据生命周期等过多技术细节。

## 目标

- 提供可直接安装并启动的本地 Flask Web 应用。
- 使用 `imageio-ffmpeg` 定位 FFmpeg，不依赖系统 PATH 中预装 FFmpeg。
- 完成上传、元数据读取、参数校验、异步转换、状态轮询、预览、下载和过期任务清理。
- 自动测试与真实 FFmpeg 核心路径均通过，桌面和移动端界面无明显布局问题。
- 转换片段只受起止顺序和源视频实际时长约束，不受应用设置的固定时长上限约束。
- 根目录提供署名为 `Copyright (c) 2026 luckymaomi` 的标准 MIT License；README 聚焦用途、主要能力、使用流程和最短启动入口。

## 不做范围

- 不提供账号、多用户隔离、云存储、远程 URL 抓取、批量队列或生产环境部署。
- 不永久保存上传视频或转换结果，不对公网部署。

## 设计

- Flask 负责页面和 JSON API；服务仅面向本地开发服务器。
- 上传接口将允许的视频扩展名写入应用专属临时目录，不设置应用层请求体大小上限，并通过 FFmpeg 读取真实媒体元数据。
- 裁剪控件允许在源视频完整时长内自由选择起止点；后端验证区间格式、顺序和源视频边界，不设置固定片段时长上限。
- 内存任务仓库保存生命周期状态；线程池执行 FFmpeg 命令，输入文件在任务完成或失败后立即删除，输出在过期清理时删除。
- FFmpeg 使用调色板生成与应用的单条滤镜链，以兼顾 GIF 颜色和体积；裁剪、缩放、帧率和抖动参数均由后端白名单校验后拼装。
- 前端以单页工作台组织上传、视频预览、裁剪范围、输出设置、进度、结果预览和下载，状态变更不触发布局跳动。
- API 只接受生成的任务 ID；下载路径由服务端任务记录解析，不接受任意文件路径。
- `LICENSE` 使用未经改写的标准 MIT License 正文；README 沿用同级用户工具仓库的简洁产品文档结构，不承载开发验证合同和实现细节。

## 实施任务

- [x] 确认需求、边界与当前阶段。
- [x] 调查当前环境、目录和验证前置条件。
- [x] 建立项目依赖、应用骨架和验证入口。
- [x] 建立参数校验、任务状态和转换命令测试。
- [x] 完成后端上传、转换、轮询、下载与清理。
- [x] 完成响应式前端和交互状态。
- [x] 同步 `spec.md`、`README.md`、`AGENTS.md` 与项目开发 skill。
- [x] 运行自动测试、真实转换、浏览器桌面/移动端检查和完整验证。
- [x] 回填收口并完成授权范围内的交付。
- [x] 移除上传文件大小限制并同步测试与文档。
- [x] 建立超过 30 秒片段可通过参数校验的回归测试。
- [x] 移除后端和前端的 30 秒片段限制。
- [x] 同步页面文案、`spec.md`、`README.md` 与当前产品事实。
- [x] 添加标准 MIT License 并同步授权事实。
- [x] 参考同级仓库重写面向用户的 README。
- [x] 运行局部检查、完整验证和核心路径检查并回填收口。

## 验证计划

- `python -m pytest`：单元、API 和真实 FFmpeg 集成测试全部通过。
- `python -m compileall app tests`：Python 源文件可编译。
- `python scripts/smoke_test.py`：生成短测试视频，通过真实 HTTP 核心路径得到有效 GIF。
- 启动本地服务后，通过浏览器检查 1440x900 与 390x844 视口，验证页面非空、无重叠且关键控件可操作。
- `python -m pytest tests/test_converter.py tests/test_routes.py`：超过 30 秒且未超出源视频的区间可提交，越过源视频时长的区间仍被拒绝。
- 静态检查前端裁剪逻辑和页面文案不再包含 30 秒限制，并通过 JavaScript 语法检查。
- 核对 `LICENSE` 为标准 MIT 正文且版权行为 `Copyright (c) 2026 luckymaomi`；核对 README 只保留用户用途、能力、使用和授权入口。

## 收口

- 完成事实：本地 Flask Web 工具已完成上传、探测、无限制片段时长的裁剪参数、异步 FFmpeg 转换、进度、预览、下载、错误反馈和过期清理；README 已重写为面向用户的简洁入口，项目已采用署名为 `Copyright (c) 2026 luckymaomi` 的 MIT License，事实文档已同步。
- 实际命令：`python -m pytest tests/test_converter.py::test_options_apply_defaults_and_validate_bounds -q`（修改前失败证据）；`python -m pytest tests/test_converter.py tests/test_routes.py`；`python -m pytest`；`python -m compileall app tests scripts`；`node --check app/static/app.js`；`python scripts/smoke_test.py`；MIT License 规范化换行逐行比对；`git diff --check`。
- 通过项：60 秒片段参数与 API 回归测试通过，越过源视频时长仍会被拒绝；最终 8 项 pytest 测试通过；全部源码编译/语法检查通过；HTTP 烟雾测试生成 126,616 字节有效 GIF；LICENSE 与同级仓库标准 MIT 文本一致；既有桌面和移动端检查无横向溢出或控制台错误。
- 未验证项：未在 macOS、Linux、Safari 或 Firefox 上实测；未用超过 30 秒的真实视频执行完整 GIF 编码。
- 剩余风险：超大或高分辨率片段的实际转换时间和内存占用取决于设备性能；工具按当前边界只监听本机，不具备公网多用户部署所需隔离。
- 外部操作：owner 已明确授权本次 commit 与 push，目标为 `master` 到 `origin/master`；未授权也未执行部署或发布。
