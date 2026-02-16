# -*- coding: UTF-8 -*-
"""
WiFi钥匙侠 - 打包脚本
使用PyInstaller打包成EXE，自动清理无用文件
"""
import os
import sys
import shutil


def clean_build():
    """清理之前的构建文件"""
    dirs_to_remove = ['build', 'dist']
    for dir_name in dirs_to_remove:
        if os.path.exists(dir_name):
            print(f"清理 {dir_name} 目录...")
            shutil.rmtree(dir_name)
    
    # 删除spec文件
    for file in os.listdir('.'):
        if file.endswith('.spec'):
            print(f"删除 {file}...")
            os.remove(file)
    
    print("清理完成！")


def copy_plugins(src_dir, dst_dir):
    """复制插件目录，排除无用文件"""
    # 需要排除的文件和目录
    exclude_patterns = [
        '__pycache__',
        '*.pyc',
        '*.pyo',
        '*.pyd',
        '.git',
        '.gitignore',
        '*.md',
        'test_*.py',
        '*_test.py',
    ]
    
    if not os.path.exists(dst_dir):
        os.makedirs(dst_dir)
    
    for item in os.listdir(src_dir):
        src_path = os.path.join(src_dir, item)
        dst_path = os.path.join(dst_dir, item)
        
        # 检查是否需要排除
        should_exclude = False
        for pattern in exclude_patterns:
            if pattern.startswith('*'):
                if item.endswith(pattern[1:]):
                    should_exclude = True
                    break
            elif item == pattern or item.startswith(pattern):
                should_exclude = True
                break
        
        if should_exclude:
            print(f"  排除: {item}")
            continue
        
        if os.path.isdir(src_path):
            copy_plugins(src_path, dst_path)
        else:
            shutil.copy2(src_path, dst_path)
            print(f"  复制: {item}")


def build_exe():
    """打包EXE"""
    
    # 清理旧文件
    clean_build()
    
    # 打包命令 - 使用目录模式（非单文件），便于管理插件和配置
    cmd = [
        'pyinstaller',
        '--name=WiFi钥匙侠',
        '--windowed',
        '--onedir',  # 使用目录模式，不是单文件
        '--clean',
        '--noconfirm',
        '--icon=resources/icons/app_icon.ico',
        # 排除不必要的模块，减小体积
        '--exclude-module=matplotlib',
        '--exclude-module=numpy',
        '--exclude-module=pandas',
        '--exclude-module=scipy',
        '--exclude-module=tkinter',
        '--exclude-module=unittest',
        '--exclude-module=pytest',
        '--exclude-module=sphinx',
        '--exclude-module=docutils',
        '--exclude-module=jedi',
        '--exclude-module=IPython',
        '--exclude-module=pylint',
        '--exclude-module=flask',
        '--exclude-module=django',
        '--exclude-module=sqlalchemy',
        '--exclude-module=psycopg2',
        '--exclude-module=pymysql',
        '--exclude-module=cryptography',
        '--exclude-module=OpenSSL',
        '--exclude-module=bcrypt',
        '--exclude-module=argon2',
        # 包含必要的隐藏导入
        '--hidden-import=PySide6.QtCore',
        '--hidden-import=PySide6.QtGui',
        '--hidden-import=PySide6.QtWidgets',
        '--hidden-import=pywifi',
        '--hidden-import=pywifi.const',
        '--hidden-import=core',
        '--hidden-import=ui',
        '--hidden-import=utils',
        '--hidden-import=plugins',
        '--hidden-import=requests',
        '--hidden-import=pyperclip',
        # 添加数据文件
        '--add-data=passwords.txt;.',
        '--add-data=resources;resources',
        'main.py'
    ]
    
    print("\n开始打包...")
    print(f"执行命令: {' '.join(cmd)}\n")
    
    import subprocess
    result = subprocess.run(cmd, capture_output=False, text=True)
    
    if result.returncode == 0:
        print("\n✅ 主程序打包成功！")
        
        # 清理并复制插件目录
        print("\n📦 处理插件目录...")
        dist_plugins = os.path.join('dist', 'WiFi钥匙侠', '_internal', 'plugins')
        if os.path.exists(dist_plugins):
            shutil.rmtree(dist_plugins)
        
        # 重新复制插件（排除无用文件）
        if os.path.exists('plugins'):
            os.makedirs(dist_plugins, exist_ok=True)
            copy_plugins('plugins', dist_plugins)
            print("✓ 插件目录处理完成")
        
        # 复制其他必要文件到输出目录
        print("\n📋 复制其他文件...")
        output_dir = os.path.join('dist', 'WiFi钥匙侠')
        
        # 复制密码本到根目录（方便用户查看）
        if os.path.exists('passwords.txt'):
            shutil.copy('passwords.txt', output_dir)
            print("✓ 复制 passwords.txt")
        
        # 创建使用说明
        readme_content = """WiFi钥匙侠 v1.0
作者: 笑哈哈

使用说明:
1. 双击 WiFi钥匙侠.exe 运行程序
2. 首次运行会自动扫描无线网卡
3. 点击"扫描WiFi"搜索附近的WiFi网络
4. 选择要破解的WiFi和密码本
5. 点击"开始破解"开始破解

注意事项:
- 需要管理员权限运行
- 确保电脑有无线网卡
- 破解时间取决于密码复杂度和密码本大小

文件说明:
- WiFi钥匙侠.exe: 主程序
- passwords.txt: 密码本（可自行添加密码）
- plugins/: 插件目录
"""
        with open(os.path.join(output_dir, '使用说明.txt'), 'w', encoding='utf-8') as f:
            f.write(readme_content)
        print("✓ 创建使用说明.txt")
        
        # 清理_internal目录中的无用文件
        print("\n🧹 清理无用文件...")
        internal_dir = os.path.join('dist', 'WiFi钥匙侠', '_internal')
        
        # 删除不需要的文件和目录
        items_to_remove = [
            'tcl', 'tk', 'tcl8.6', 'tk8.6',
            'matplotlib', 'numpy', 'pandas',
            'test', 'tests', 'testing',
            'doc', 'docs', 'documentation',
            'example', 'examples',
            'demo', 'demos',
            'sample', 'samples',
        ]
        
        for item in items_to_remove:
            item_path = os.path.join(internal_dir, item)
            if os.path.exists(item_path):
                try:
                    if os.path.isdir(item_path):
                        shutil.rmtree(item_path)
                    else:
                        os.remove(item_path)
                    print(f"  删除: {item}")
                except:
                    pass
        
        print("\n" + "="*50)
        print("🎉 打包完成！")
        print("="*50)
        print(f"\n输出目录: {os.path.abspath(output_dir)}")
        print(f"主程序: {os.path.join(output_dir, 'WiFi钥匙侠.exe')}")
        print("\n可以复制整个 'WiFi钥匙侠' 文件夹进行分发")
        print("="*50)
        
    else:
        print("\n❌ 打包失败！")
        return False
    
    return True


if __name__ == '__main__':
    build_exe()
