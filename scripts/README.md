# 照片提纯说明

从 AI 海报中裁切舞者主体，保留舞台实拍原片。

## 运行

```bash
python shengxue-invitation/scripts/extract_photos.py
```

## 输出

| 文件 | 来源 |
|---|---|
| `clean-seated.png` | poster-red-gold 裁切 |
| `clean-fan.png` | poster-fan 裁切 |
| `clean-green.png` | poster-green 裁切 |
| `clean-kick.png` | poster-kick 裁切 |
| `stage-split-1/2/3.png` | dance-collage 三格拆分 |
| `dance-1.png` | 原始舞台照（无后期文字） |

封面与主视觉优先使用 `dance-1.png`；提纯图用于画廊与成就页。
