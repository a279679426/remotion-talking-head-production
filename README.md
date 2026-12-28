# Remotion 口播制作工作流

**简体中文** · [English](README.en.md) · [项目详情](https://a279679426.github.io/remotion-talking-head-production.html)

## 渲染长口播前，怎么检查 SRT 字幕有没有超出视频时长？

先检查媒体和字幕，再做短样片、整片预览和最终导出，减少长视频反复渲染的成本。

```mermaid
flowchart LR
  A["媒体检查"] --> B["字幕校验"] --> C["短样片"] --> D["全片预览"] --> E["最终导出"]
```

## 快速开始

使用 Python 3、FFmpeg 和 ffprobe。把下面的文件名替换为自己的视频和 SRT 字幕。

```sh
python3 scripts/media_preflight.py input.mp4 --pretty
python3 scripts/validate_captions.py captions.srt
```

先看视频时长与音轨，再检查字幕重叠和行长。用第一段带字幕的样片确认字号、画面遮挡和切换节奏。

## 使用说明

用一秒钟的本地测试片与一条 SRT 字幕检查两个脚本。

两个脚本负责检查。制作成片需要自己的 Remotion 工程和素材。可用 `--decode-scan` 做耗时更长的完整解码检查。

## 相关文件

[SKILL.md](SKILL.md) · [scripts/media_preflight.py](scripts/media_preflight.py) · [scripts/validate_captions.py](scripts/validate_captions.py) · [references/workflow.md](references/workflow.md)
