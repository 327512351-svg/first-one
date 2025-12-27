#!/usr/bin/env python3
"""
格斗游戏打包脚本 - 使用PyInstaller打包成Windows可执行文件
"""
import os
import sys
import subprocess
import shutil

def check_pyinstaller():
    """检查PyInstaller是否已安装"""
    try:
        import PyInstaller
        print(f"✅ PyInstaller已安装 (版本: {PyInstaller.__version__})")
        return True
    except ImportError:
        print("❌ PyInstaller未安装")
        print("正在安装PyInstaller...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("✅ PyInstaller安装成功")
            return True
        except Exception as e:
            print(f"❌ 安装失败: {e}")
            return False

def clean_build_dirs():
    """清理之前的构建文件"""
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            print(f"清理目录: {dir_name}")
            try:
                shutil.rmtree(dir_name)
            except Exception as e:
                print(f"警告: 无法清理 {dir_name}: {e}")

def build_game():
    """构建游戏"""
    print("=" * 50)
    print("开始打包格斗游戏...")
    print("=" * 50)
    
    # 检查PyInstaller
    if not check_pyinstaller():
        return False
    
    # 清理旧文件
    clean_build_dirs()
    
    # 检查入口文件
    if not os.path.exists('fighting_game.py'):
        print("❌ 错误: 找不到 fighting_game.py")
        return False
    
    # 检查spec文件
    if not os.path.exists('build_fighting_game.spec'):
        print("❌ 错误: 找不到 build_fighting_game.spec")
        return False
    
    # 使用spec文件构建
    print("\n使用build_fighting_game.spec配置文件构建...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "PyInstaller",
            "build_fighting_game.spec",
            "--noconfirm",
            "--clean"
        ])
        print("\n✅ 打包成功！")
        print("\n可执行文件位置:")
        if sys.platform == 'win32':
            print("  dist/双人横版格斗游戏.exe (Windows)")
        elif sys.platform == 'darwin':
            print("  dist/双人横版格斗游戏 (macOS)")
        else:
            print("  dist/双人横版格斗游戏 (Linux)")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ 打包失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 打包出错: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_distribution_package():
    """创建分发包"""
    print("\n" + "=" * 50)
    print("创建Windows分发包...")
    print("=" * 50)
    
    dist_dir = "dist"
    if not os.path.exists(dist_dir):
        print("❌ dist目录不存在，请先打包游戏")
        return False
    
    # 查找可执行文件
    exe_name = "双人横版格斗游戏.exe" if sys.platform == 'win32' else "双人横版格斗游戏"
    exe_path = os.path.join(dist_dir, exe_name)
    
    if not os.path.exists(exe_path):
        print(f"❌ 找不到可执行文件: {exe_path}")
        print("尝试查找其他可能的文件名...")
        # 列出dist目录中的所有文件
        if os.path.exists(dist_dir):
            files = os.listdir(dist_dir)
            print(f"dist目录中的文件: {files}")
        return False
    
    # 创建分发包目录
    package_dir = "双人横版格斗游戏_Windows分发包"
    if os.path.exists(package_dir):
        try:
            shutil.rmtree(package_dir)
        except Exception as e:
            print(f"警告: 无法删除旧目录: {e}")
    os.makedirs(package_dir, exist_ok=True)
    
    # 复制可执行文件
    final_exe_path = os.path.join(package_dir, exe_name)
    shutil.copy2(exe_path, final_exe_path)
    print(f"复制可执行文件: {exe_name}")
    
    # 创建游戏说明文件
    readme_content = """双人横版格斗游戏 - Windows使用说明
========================================

【快速开始】
1. 双击运行"双人横版格斗游戏.exe"
2. 如果Windows提示"Windows已保护你的电脑"，点击"更多信息" → "仍要运行"

【游戏模式】
1. 单人游戏：与AI对战，无需网络
2. 创建主机：作为服务器等待其他玩家加入
3. 加入游戏：连接到其他玩家的服务器

【操作说明】
- A/D 或 ←/→：左右移动
- W 或 ↑：跳跃
- S 或 ↓：下蹲
- J：轻攻击（伤害10）
- K：重攻击（伤害20）
- L：防御（按住，减少50%伤害）
- U：技能1（消耗30能量，伤害30）
- I：技能2（消耗50能量，伤害50）
- ESC：返回菜单

【局域网联机】
1. 确保所有人在同一局域网（同一WiFi）
2. 主机启动游戏，选择"创建主机"
3. 主机查看控制台显示的IP地址（通常是192.168.x.x）
4. 其他玩家选择"加入游戏"，输入主机IP地址
5. 双方都准备后，主机按空格开始游戏

【常见问题】

Q: Windows提示"无法验证发布者"或"Windows已保护你的电脑"？
A: 
- 点击"更多信息"
- 点击"仍要运行"
- 这是正常的，因为程序未签名

Q: 被杀毒软件拦截？
A: 
- 添加到杀毒软件白名单
- 或临时关闭实时保护（不推荐）

Q: 无法连接其他玩家？
A: 
- 确保所有人在同一局域网
- 检查Windows防火墙设置，允许程序访问网络
- 确认主机IP地址正确

Q: 游戏窗口无法显示？
A: 
- 确保系统支持图形界面
- 检查显卡驱动是否最新

【系统要求】
- Windows 7 或更高版本
- 无需安装Python
- 无需安装其他依赖

【技术支持】
如有问题，请查看游戏文件夹中的说明文件
"""
    
    readme_path = os.path.join(package_dir, "游戏说明.txt")
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print("创建游戏说明文件: 游戏说明.txt")
    
    # 创建压缩包
    print("\n创建压缩包...")
    import zipfile
    zip_name = "双人横版格斗游戏_Windows.zip"
    
    # 如果压缩包已存在，先删除
    if os.path.exists(zip_name):
        try:
            os.remove(zip_name)
        except Exception as e:
            print(f"警告: 无法删除旧压缩包: {e}")
    
    try:
        with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(package_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, package_dir)
                    zipf.write(file_path, arcname)
        
        file_size_mb = os.path.getsize(zip_name) / 1024 / 1024
        print(f"✅ 分发包创建完成: {zip_name}")
        print(f"\n可以发送以下文件给Windows用户:")
        print(f"  - {zip_name} (压缩包，推荐)")
        print(f"  - 或直接发送 {package_dir}/ 文件夹")
        print(f"\n文件大小约: {file_size_mb:.1f} MB")
        return True
    except Exception as e:
        print(f"❌ 创建压缩包失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("双人横版格斗游戏 - Windows打包工具")
    print("=" * 50)
    
    # 检查当前目录
    if not os.path.exists('fighting_game.py'):
        print("❌ 错误: 请在游戏根目录运行此脚本")
        print("当前目录:", os.getcwd())
        return
    
    # 构建游戏
    if build_game():
        # 创建分发包
        create_distribution_package()
        print("\n" + "=" * 50)
        print("✅ 打包完成！")
        print("=" * 50)
        print("\n下一步:")
        if sys.platform == 'win32':
            print("1. 测试可执行文件: dist/双人横版格斗游戏.exe")
        else:
            print("1. 在Windows系统上测试可执行文件")
        print("2. 发送 双人横版格斗游戏_Windows.zip 给Windows用户")
        print("3. Windows用户解压后直接运行即可")
        print("\n注意:")
        print("- 如果在macOS/Linux上打包，需要在Windows系统上测试")
        print("- Windows用户首次运行可能需要允许安全警告")
    else:
        print("\n❌ 打包失败，请检查错误信息")

if __name__ == "__main__":
    main()

