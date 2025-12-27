#!/usr/bin/env python3
"""
创建Windows源代码分发包
在macOS上运行此脚本，生成包含所有源代码和打包说明的压缩包
Windows用户收到后可以在Windows上打包成exe文件
"""
import os
import sys
import shutil
import zipfile

def create_windows_source_package():
    """创建Windows源代码分发包"""
    print("=" * 60)
    print("创建Windows源代码分发包")
    print("=" * 60)
    
    # 创建临时目录
    package_dir = "双人横版格斗游戏_Windows源代码包"
    if os.path.exists(package_dir):
        print(f"清理旧目录: {package_dir}")
        shutil.rmtree(package_dir)
    
    os.makedirs(package_dir, exist_ok=True)
    print(f"创建目录: {package_dir}")
    
    # 需要包含的文件和目录
    items_to_copy = [
        # 源代码文件
        'fighting_game.py',
        # 目录
        'engine',
        'network',
        'ui',
        'ai',
        'config',
        # 配置文件
        'requirements.txt',
        'build_fighting_game.py',
        'build_fighting_game.spec',
        # 说明文件
        'Windows打包说明.md',
        'Windows打包快速指南.txt',
    ]
    
    # 复制文件
    print("\n复制文件...")
    for item in items_to_copy:
        src_path = item
        dst_path = os.path.join(package_dir, item)
        
        if not os.path.exists(src_path):
            print(f"⚠️  警告: 文件不存在，跳过: {src_path}")
            continue
        
        try:
            if os.path.isdir(src_path):
                # 复制目录（排除__pycache__）
                shutil.copytree(src_path, dst_path, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.DS_Store'))
                print(f"✅ 复制目录: {item}")
            else:
                # 复制文件
                os.makedirs(os.path.dirname(dst_path), exist_ok=True)
                shutil.copy2(src_path, dst_path)
                print(f"✅ 复制文件: {item}")
        except Exception as e:
            print(f"❌ 复制失败 {item}: {e}")
    
    # 创建Windows用户使用说明
    print("\n创建Windows用户使用说明...")
    windows_readme = """双人横版格斗游戏 - Windows打包说明
========================================

【重要提示】
本包包含游戏源代码，需要在Windows系统上打包成exe文件。

【快速打包步骤】

1. 安装Python 3.8或更高版本
   - 下载：https://www.python.org/downloads/
   - 安装时勾选"Add Python to PATH"

2. 安装依赖
   打开命令提示符（CMD），运行：
   pip install pygame pyinstaller

3. 运行打包脚本
   在解压后的文件夹中运行：
   python build_fighting_game.py

4. 获取可执行文件
   - dist/双人横版格斗游戏.exe
   - 双人横版格斗游戏_Windows分发包/（包含exe和说明）

【详细说明】
查看 "Windows打包说明.md" 获取完整文档

【游戏运行】
打包完成后，双击运行 "双人横版格斗游戏.exe" 即可

【操作说明】
- A/D：左右移动
- W：跳跃
- J：轻攻击
- K：重攻击
- L：防御
- U/I：技能

【游戏模式】
- 单人游戏：与AI对战
- 创建主机：等待其他玩家加入
- 加入游戏：连接到其他玩家

【注意事项】
- 首次运行Windows会提示安全警告，点击"仍要运行"
- 可能被杀毒软件拦截，需要添加到白名单
- 确保Windows防火墙允许程序访问网络（用于联机）

【技术支持】
如有问题，请查看 "Windows打包说明.md"
"""
    
    readme_path = os.path.join(package_dir, "Windows用户使用说明.txt")
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(windows_readme)
    print("✅ 创建说明文件: Windows用户使用说明.txt")
    
    # 创建压缩包
    print("\n创建压缩包...")
    zip_name = "双人横版格斗游戏_Windows源代码包.zip"
    
    if os.path.exists(zip_name):
        os.remove(zip_name)
    
    try:
        with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(package_dir):
                # 排除不需要的文件
                dirs[:] = [d for d in dirs if d not in ['__pycache__', '.git']]
                files = [f for f in files if not f.endswith(('.pyc', '.DS_Store'))]
                
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, package_dir)
                    zipf.write(file_path, arcname)
        
        file_size_mb = os.path.getsize(zip_name) / 1024 / 1024
        print(f"✅ 压缩包创建完成: {zip_name}")
        print(f"   文件大小: {file_size_mb:.1f} MB")
        
        print("\n" + "=" * 60)
        print("✅ 源代码分发包创建完成！")
        print("=" * 60)
        print(f"\n可以发送以下文件给Windows用户:")
        print(f"  📦 {zip_name}")
        print(f"\nWindows用户收到后:")
        print(f"  1. 解压文件")
        print(f"  2. 按照 'Windows用户使用说明.txt' 中的步骤打包")
        print(f"  3. 运行生成的exe文件")
        
        return True
    except Exception as e:
        print(f"❌ 创建压缩包失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    if not os.path.exists('fighting_game.py'):
        print("❌ 错误: 请在游戏根目录运行此脚本")
        print("当前目录:", os.getcwd())
        return
    
    create_windows_source_package()

if __name__ == "__main__":
    main()

