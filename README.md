# 帧刻 GIF

在本机浏览器中把视频片段转换为 GIF 的 Python 工具。

## 当前能力

- 选择或拖入 MP4、MOV、WebM、MKV、AVI、M4V、MPEG、MPG 视频，不设置应用层文件大小上限。
- 预览视频并裁剪最长 30 秒的片段。
- 设置输出宽度、帧率和颜色质量。
- 查看转换进度，预览并下载生成的 GIF。
- 使用项目依赖提供的 FFmpeg，不要求系统预装 `ffmpeg` 命令。

## 开始使用

需要 Python 3.10 或更高版本。

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python run.py
```

浏览器打开 [http://127.0.0.1:5000](http://127.0.0.1:5000)。

macOS 或 Linux 使用 `.venv/bin/python` 代替 `.venv\Scripts\python`。

## 数据处理

- 文件只保存在操作系统临时目录中，不会上传到远端。
- 转换结束后立即删除源视频；结果和未开始的上传在任务过期后清理。
- 任务过期时间为最后更新时间后 1 小时，应用重启不会保留任务状态。

## 验证

安装开发依赖：

```powershell
python -m pip install -r requirements-dev.txt
```

运行完整检查：

```powershell
python -m pytest
python -m compileall app tests scripts
node --check app/static/app.js
python scripts/smoke_test.py
```

烟雾测试会生成临时测试视频，启动临时 HTTP 服务，完成上传、转换和 GIF 下载后自动退出。

## 授权

项目当前没有开源协议。未经版权人许可，不应推定获得复制、修改或分发授权。
