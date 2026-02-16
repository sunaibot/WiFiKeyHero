# -*- coding: UTF-8 -*-
"""
创建WiFi钥匙侠的ICO图标
"""
from PIL import Image, ImageDraw, ImageFont
import os


def create_wifi_icon():
    """创建WiFi风格的图标"""
    # 创建目录
    if not os.path.exists('resources/icons'):
        os.makedirs('resources/icons')
    
    # 图标尺寸
    sizes = [(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)]
    images = []
    
    for size in sizes:
        # 创建图像
        img = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 背景 - 紫色渐变效果
        bg_color = (102, 126, 234)  # #667eea
        
        # 绘制圆形背景
        margin = size[0] // 8
        draw.ellipse([margin, margin, size[0]-margin, size[1]-margin], 
                     fill=bg_color, outline=(118, 75, 162), width=2)
        
        # 绘制WiFi信号图案
        center_x = size[0] // 2
        center_y = size[1] // 2
        
        # 根据尺寸调整线条粗细
        line_width = max(2, size[0] // 32)
        
        # 绘制WiFi弧线
        arc_color = (255, 255, 255)
        
        # 小弧线
        arc_radius = size[0] // 6
        draw.arc([center_x - arc_radius, center_y - arc_radius//2,
                  center_x + arc_radius, center_y + arc_radius],
                 start=200, end=340, fill=arc_color, width=line_width)
        
        # 中弧线
        arc_radius = size[0] // 4
        draw.arc([center_x - arc_radius, center_y - arc_radius//2,
                  center_x + arc_radius, center_y + arc_radius],
                 start=200, end=340, fill=arc_color, width=line_width)
        
        # 大弧线
        arc_radius = size[0] // 3
        draw.arc([center_x - arc_radius, center_y - arc_radius//2,
                  center_x + arc_radius, center_y + arc_radius],
                 start=200, end=340, fill=arc_color, width=line_width)
        
        # 底部圆点
        dot_radius = size[0] // 12
        draw.ellipse([center_x - dot_radius, center_y + size[0]//8,
                      center_x + dot_radius, center_y + size[0]//8 + dot_radius*2],
                     fill=arc_color)
        
        images.append(img)
    
    # 保存为ICO文件
    icon_path = 'resources/icons/app_icon.ico'
    images[0].save(icon_path, format='ICO', sizes=[(s[0], s[1]) for s in sizes])
    
    print(f"✅ 图标已创建: {icon_path}")
    return icon_path


if __name__ == '__main__':
    create_wifi_icon()
