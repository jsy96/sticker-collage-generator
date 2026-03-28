#!/usr/bin/env python3
"""
贴纸拼图生成器 (Sticker Collage Generator)

根据用户输入的关键词，搜索或生成呆萌可爱的轻3D风格图片，
并将它们排列成A4纸大小的圆形贴纸拼图（4+3+4交错布局）。
"""

import os
import sys
import math
import json
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    import requests
    from io import BytesIO
except ImportError as e:
    print(f"缺少依赖库: {e}")
    print("请运行: pip install Pillow requests")
    sys.exit(1)


class StickerCollageGenerator:
    """贴纸拼图生成器"""

    # A4纸尺寸 @ 300 DPI
    A4_WIDTH_MM = 210
    A4_HEIGHT_MM = 297
    DPI = 300
    A4_WIDTH_PX = int(A4_WIDTH_MM * DPI / 25.4)  # ~2480 pixels
    A4_HEIGHT_PX = int(A4_HEIGHT_MM * DPI / 25.4)  # ~3508 pixels

    # 圆形贴纸尺寸
    STICKER_DIAMETER_MM = 65
    STICKER_DIAMETER_PX = int(STICKER_DIAMETER_MM * DPI / 25.4)  # ~767 pixels

    def __init__(self, output_dir="output"):
        """初始化生成器

        Args:
            output_dir: 输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def calculate_grid_positions(self):
        """计算4+3+4交错网格布局的位置（中间列错开，最大化间距）

        布局示意：
        列1(4个)  列2(3个)  列3(4个)
           ●         ●         ●      <- 第1行
           ●                   ●      <- 第2行
           ●         ●         ●      <- 第3行
           ●                   ●      <- 第4行
                     ●                       <- 第5行(仅中间)

        Returns:
            list: [(x, y), ...] 11个圆心的像素坐标（按左列4个+中列3个+右列4个顺序）
        """
        circle_diam = self.STICKER_DIAMETER_PX
        radius = circle_diam // 2
        canvas_width = self.A4_WIDTH_PX
        canvas_height = self.A4_HEIGHT_PX

        # 横向布局：3列圆形刚好填满A4宽度(195mm)，剩余15mm作为左右边距
        margin_x = int(7.5 * self.DPI / 25.4)  # 7.5mm边距转换为像素

        # 计算每列的x坐标（3列圆心位置）
        col_x_left = margin_x + radius
        col_x_mid = margin_x + circle_diam + radius
        col_x_right = margin_x + circle_diam * 2 + radius

        # 纵向布局：让所有圆形都在画布内
        # 左列和右列各4个，均匀分布在A4高度范围内
        # 上下留出边距，确保圆形不超出

        # 计算可用的垂直空间（留出上下边距）
        margin_top = int(20 * self.DPI / 25.4)    # 20mm上边距
        margin_bottom = int(20 * self.DPI / 25.4) # 20mm下边距
        available_height = canvas_height - margin_top - margin_bottom

        # 左列和右列：4个圆形
        # 圆心位置：将可用空间分成5等份（上边距 + 4个圆心位置 + 下边距）
        # 但更简单的方式：圆心均匀分布
        left_col_positions = []
        for i in range(4):
            # 将4个圆心均匀分布在可用空间内
            y = margin_top + radius + i * (available_height - circle_diam) // 3
            left_col_positions.append((col_x_left, y))

        # 中列：3个圆形，放在左列圆形之间的间隙中心
        mid_col_positions = []
        for i in range(3):
            # 中列第i个圆形位于左列第i和第i+1个圆形的中间
            y1 = left_col_positions[i][1]
            y2 = left_col_positions[i + 1][1]
            y = (y1 + y2) // 2
            mid_col_positions.append((col_x_mid, y))

        # 右列：4个圆形，与左列相同的高度
        right_col_positions = []
        for i in range(4):
            y = left_col_positions[i][1]
            right_col_positions.append((col_x_right, y))

        # 按顺序组合：左列4个 + 中列3个 + 右列4个
        positions = left_col_positions + mid_col_positions + right_col_positions

        # 调试：打印位置信息
        print(f"布局位置计算完成，共 {len(positions)} 个圆形")
        print(f"左列(4个): y坐标={[int(p[1]) for p in left_col_positions]}")
        print(f"中列(3个): y坐标={[int(p[1]) for p in mid_col_positions]}")
        print(f"右列(4个): y坐标={[int(p[1]) for p in right_col_positions]}")

        return positions

    def create_circular_image(self, image, diameter):
        """将图片裁剪为圆形

        Args:
            image: PIL Image对象
            diameter: 圆形直径（像素）

        Returns:
            PIL Image: 圆形裁剪后的图片（带透明通道）
        """
        # 如果图片已经是目标大小，直接应用圆形遮罩
        if image.size[0] == diameter and image.size[1] == diameter:
            # 创建圆形遮罩
            mask = Image.new('L', (diameter, diameter), 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse([(0, 0), (diameter - 1, diameter - 1)], fill=255)

            # 应用遮罩
            result = Image.new('RGBA', (diameter, diameter), (255, 255, 255, 0))
            result.paste(image, (0, 0), mask=mask)

            # 添加白色边框
            draw_result = ImageDraw.Draw(result)
            draw_result.ellipse([(0, 0), (diameter - 1, diameter - 1)],
                               outline=(255, 255, 255, 255), width=8)
            return result

        # 调整图片大小，使其适配圆形（保持长宽比）
        img_size = max(image.size)
        square = Image.new('RGBA', (img_size, img_size), (255, 255, 255, 0))

        # 将图片居中粘贴（不使用遮罩，直接粘贴）
        paste_x = (img_size - image.size[0]) // 2
        paste_y = (img_size - image.size[1]) // 2
        if image.mode == 'RGBA':
            square.paste(image, (paste_x, paste_y), image)
        else:
            square.paste(image, (paste_x, paste_y))

        # 调整到目标直径
        square = square.resize((diameter, diameter), Image.Resampling.LANCZOS)

        # 创建圆形遮罩
        mask = Image.new('L', (diameter, diameter), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse([(0, 0), (diameter - 1, diameter - 1)], fill=255)

        # 应用遮罩
        result = Image.new('RGBA', (diameter, diameter), (255, 255, 255, 0))
        result.paste(square, (0, 0), mask=mask)

        # 添加白色边框
        draw_result = ImageDraw.Draw(result)
        draw_result.ellipse([(0, 0), (diameter - 1, diameter - 1)],
                           outline=(255, 255, 255, 255), width=8)

        return result

    def search_image(self, keyword, style="cute 3D", max_results=5):
        """搜索图片（使用Unsplash API或图床搜索）

        Args:
            keyword: 搜索关键词
            style: 图片风格
            max_results: 最大结果数

        Returns:
            list: 图片URL列表
        """
        # 这里可以接入实际的图片搜索API
        # 例如：Unsplash API、Pexels API、百度图片等

        # 示例：使用Unsplash搜索
        # 注意：实际使用需要API key
        api_urls = [
            f"https://source.unsplash.com/600x600/?{keyword},cute,3d",
            f"https://loremflickr.com/600/600/{keyword}?random=1",
        ]

        return api_urls[:max_results]

    def download_image(self, url, timeout=30):
        """下载图片

        Args:
            url: 图片URL
            timeout: 超时时间

        Returns:
            PIL Image: 下载的图片，失败返回None
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()

            image = Image.open(BytesIO(response.content))
            # 确保图片有alpha通道
            if image.mode != 'RGBA':
                image = image.convert('RGBA')

            return image
        except Exception as e:
            print(f"下载图片失败 {url}: {e}")
            return None

    def generate_placeholder_image(self, keyword, diameter):
        """生成占位图片（当无法获取真实图片时）

        Args:
            keyword: 关键词
            diameter: 直径

        Returns:
            PIL Image: 占位图片（已经是圆形）
        """
        # 创建方形画布
        img = Image.new('RGBA', (diameter, diameter), (255, 200, 220, 255))
        draw = ImageDraw.Draw(img)

        # 绘制渐变背景效果的圆形（使用同心圆模拟）
        center = diameter // 2
        for i in range(diameter // 2, 0, -5):
            alpha = int(255 * (1 - i / (diameter / 2)))
            color = (255, 180 - i // 5, 200 - i // 10, alpha)
            draw.ellipse([(center - i, center - i), (center + i - 1, center + i - 1)],
                        fill=color)

        # 尝试加载字体
        try:
            # 尝试使用系统字体
            font_size = diameter // 6
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            try:
                font = ImageFont.truetype("msyh.ttc", font_size)  # 微软雅黑
            except:
                font = ImageFont.load_default()

        # 绘制关键词文字（居中，竖向排列以更好适应圆形）
        text = keyword[:6] if len(keyword) > 6 else keyword

        # 获取文字边界框
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # 居中位置
        x = (diameter - text_width) // 2
        y = (diameter - text_height) // 2

        # 绘制文字阴影
        draw.text((x + 2, y + 2), text, fill=(200, 100, 150, 200), font=font)
        # 绘制主文字
        draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)

        # 转换为圆形
        return self.create_circular_image(img, diameter)

    def create_collage(self, keywords, output_path="sticker_collage.png",
                       use_placeholders=False):
        """创建贴纸拼图

        Args:
            keywords: 关键词列表（11个）
            output_path: 输出文件路径
            use_placeholders: 是否使用占位图片

        Returns:
            str: 输出文件完整路径
        """
        if len(keywords) < 11:
            raise ValueError(f"需要11个关键词，当前只有{len(keywords)}个")

        keywords = keywords[:11]
        positions = self.calculate_grid_positions()

        # 创建A4画布
        canvas = Image.new('RGB',
                          (self.A4_WIDTH_PX, self.A4_HEIGHT_PX),
                          (255, 255, 255))

        # 获取/生成每个关键词的图片
        circular_images = []

        for keyword in keywords:
            if use_placeholders:
                # 使用占位图片
                circular_img = self.generate_placeholder_image(
                    keyword, self.STICKER_DIAMETER_PX
                )
            else:
                # 尝试搜索并下载图片
                urls = self.search_image(keyword)
                image = None

                for url in urls:
                    image = self.download_image(url)
                    if image:
                        break

                if image:
                    circular_img = self.create_circular_image(
                        image, self.STICKER_DIAMETER_PX
                    )
                else:
                    # 下载失败，使用占位图
                    print(f"警告: 无法获取 '{keyword}' 的图片，使用占位图")
                    circular_img = self.generate_placeholder_image(
                        keyword, self.STICKER_DIAMETER_PX
                    )

            circular_images.append(circular_img)

        # 将圆形图片放置到画布上
        for circular_img, (center_x, center_y) in zip(circular_images, positions):
            paste_x = center_x - self.STICKER_DIAMETER_PX // 2
            paste_y = center_y - self.STICKER_DIAMETER_PX // 2

            # 确保图片有alpha通道用于粘贴
            if circular_img.mode != 'RGBA':
                circular_img = circular_img.convert('RGBA')

            canvas.paste(circular_img, (paste_x, paste_y), circular_img)

        # 保存结果
        output_full_path = self.output_dir / output_path
        canvas.save(output_full_path, quality=95, DPI=(self.DPI, self.DPI))

        print(f"✓ 贴纸拼图已生成: {output_full_path}")
        print(f"  尺寸: {canvas.size[0]} x {canvas.size[1]} 像素")
        print(f"  分辨率: {self.DPI} DPI")
        print(f"  纸张: A4 ({self.A4_WIDTH_MM} x {self.A4_HEIGHT_MM} mm)")

        return str(output_full_path)


def main():
    """主函数 - 命令行接口"""
    import argparse

    parser = argparse.ArgumentParser(description='贴纸拼图生成器')
    parser.add_argument('keywords', nargs='+', help='关键词列表（11个）')
    parser.add_argument('-o', '--output', default='sticker_collage.png',
                       help='输出文件名')
    parser.add_argument('-d', '--output-dir', default='output',
                       help='输出目录')
    parser.add_argument('-p', '--placeholders', action='store_true',
                       help='使用占位图片而非搜索真实图片')

    args = parser.parse_args()

    generator = StickerCollageGenerator(output_dir=args.output_dir)

    try:
        result_path = generator.create_collage(
            args.keywords,
            output_path=args.output,
            use_placeholders=args.placeholders
        )
        return 0
    except Exception as e:
        print(f"错误: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
