<div align="center">

# 帧刻 GIF

**把视频里的精彩片段，轻松变成 GIF。**

<p>
  <a href="https://github.com/luckymaomi/video-to-gif"><img alt="GitHub Repo" src="https://img.shields.io/badge/GitHub-luckymaomi%2Fvideo--to--gif-181717?logo=github"></a>
  <a href="https://www.python.org/"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white"></a>
  <img alt="Local processing" src="https://img.shields.io/badge/Processing-local-087F5B">
  <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-blue"></a>
</p>

</div>

帧刻 GIF 是一个在本机运行的视频转换工具。选择视频、裁剪片段、调整输出效果，然后就能预览并下载 GIF。

## 它能做什么

- 选择或拖入 MP4、MOV、WebM、MKV、AVI、M4V、MPEG、MPG 视频。
- 在视频完整时长内自由选择片段，不限制文件大小和片段时长。
- 调整输出宽度、帧率和颜色质量。
- 查看转换进度，预览并下载生成的 GIF。
- 修改参数后保留原视频重新生成，或者重新上传另一个视频。
- 全程在本机处理文件，不会上传到远端。

## 用户指南

1. 选择或拖入一个视频。
2. 设置片段的开始和结束时间。
3. 选择输出尺寸、帧率和颜色质量。
4. 点击“生成 GIF”，预览满意后下载。
5. 效果不满意时，调整参数并点击“重新生成”。
6. 需要换视频时，点击“重新上传视频”重新选择文件。

## 启动

需要 Python 3.10 或更高版本：

```powershell
python -m pip install -r requirements.txt
python run.py
```

浏览器打开 [http://127.0.0.1:5000](http://127.0.0.1:5000)。

## License

本项目遵循 [MIT License](./LICENSE)。
