# Sticker Collage Generator

根据用户输入的关键词，自动生成可打印的A4贴纸拼图。

## 功能特点

- 支持输入11个关键词
- 4+3+4交错布局（左右各4列，中间3列错开）
- 圆形贴纸：直径65mm，分辨率300 DPI
- A4纸输出：210mm × 297mm
- 自动搜索或生成呆萌可爱的轻3D风格图片
- 输出PNG/JPEG格式，可直接打印

## 安装依赖

```bash
pip install Pillow requests
```

## 使用方法

### 命令行使用

```bash
# 使用占位图（带文字，测试用）
python sticker_collage.py 关键词1 关键词2 ... 关键词11 -p -o output.png

# 搜索网络图片
python sticker_collage.py 猫咪 星星 爱心 蝴蝶 云朵 月亮 花朵 蜜蜂 彩虹 气泡 草莓 -o my_stickers.png
```

### 参数说明

- `keywords`: 11个关键词（必需）
- `-o, --output`: 输出文件名（默认：sticker_collage.png）
- `-d, --output-dir`: 输出目录（默认：output）
- `-p, --placeholders`: 使用占位图片而非搜索真实图片

## 布局示意

```
左列        中列        右列
[图片1]    [图片5]    [图片9]
[图片2]              [图片10]
[图片3]    [图片6]    [图片11]
[图片4]              [图片12]
           [图片7]
```

## 技术规格

| 项目 | 规格 |
|------|------|
| 纸张尺寸 | A4 (210mm × 297mm) |
| 分辨率 | 300 DPI |
| 圆形直径 | 65mm |
| 圆形数量 | 11个 |
| 布局 | 4+3+4 交错排列 |
| 输出格式 | PNG / JPEG |

## 文件说明

- `sticker_collage.py` - 主程序
- `SKILL.md` - Claude技能定义
- `LICENSE.txt` - MIT许可证

## License

MIT License
