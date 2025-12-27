#!/usr/bin/env python3
"""
游戏打包脚本 - 使用PyInstaller打包成可执行文件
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
            shutil.rmtree(dir_name)
    
    # 清理spec文件中的缓存
    if os.path.exists('4人坦克大战.spec'):
        os.remove('4人坦克大战.spec')

def build_game():
    """构建游戏"""
    print("=" * 50)
    print("开始打包游戏...")
    print("=" * 50)
    
    # 检查PyInstaller
    if not check_pyinstaller():
        return False
    
    # 清理旧文件
    clean_build_dirs()
    
    # 使用spec文件构建
    print("\n使用build_game.spec配置文件构建...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "PyInstaller",
            "build_game.spec",
            "--noconfirm"
        ])
        print("\n✅ 打包成功！")
        print("\n可执行文件位置:")
        if sys.platform == 'darwin':
            print("  dist/4人坦克大战 (macOS)")
            print("  注意：分发包中会重命名为 4人坦克大战.command")
        elif sys.platform == 'win32':
            print("  dist/4人坦克大战.exe (Windows)")
        else:
            print("  dist/4人坦克大战 (Linux)")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ 打包失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 打包出错: {e}")
        return False

def create_distribution_package():
    """创建分发包"""
    print("\n" + "=" * 50)
    print("创建分发包...")
    print("=" * 50)
    
    dist_dir = "dist"
    if not os.path.exists(dist_dir):
        print("❌ dist目录不存在，请先打包游戏")
        return False
    
    # 查找可执行文件
    exe_name = None
    final_exe_name = None
    if sys.platform == 'darwin':
        exe_name = "4人坦克大战"
        final_exe_name = "4人坦克大战.command"  # macOS上使用.command扩展名
    elif sys.platform == 'win32':
        exe_name = "4人坦克大战.exe"
        final_exe_name = "4人坦克大战.exe"
    else:
        exe_name = "4人坦克大战"
        final_exe_name = "4人坦克大战"
    
    exe_path = os.path.join(dist_dir, exe_name)
    if not os.path.exists(exe_path):
        print(f"❌ 找不到可执行文件: {exe_path}")
        return False
    
    # 创建分发包目录
    package_dir = "4人坦克大战_分发包"
    if os.path.exists(package_dir):
        shutil.rmtree(package_dir)
    os.makedirs(package_dir)
    
    # 复制可执行文件（macOS上重命名为.command）
    if sys.platform == 'darwin':
        final_exe_path = os.path.join(package_dir, final_exe_name)
        shutil.copy2(exe_path, final_exe_path)
        # 确保有执行权限
        os.chmod(final_exe_path, 0o755)
        print(f"复制可执行文件: {final_exe_name} (已添加.command扩展名)")
    else:
        final_exe_path = os.path.join(package_dir, final_exe_name)
        shutil.copy2(exe_path, final_exe_path)
        if sys.platform != 'win32':
            os.chmod(final_exe_path, 0o755)
        print(f"复制可执行文件: {final_exe_name}")
    
    # 创建游戏说明文件
    readme_content = """4人坦克大战游戏 - 使用说明
================================

【快速开始】
1. 双击运行"4人坦克大战.command"（macOS）或"4人坦克大战.exe"（Windows）
2. 如果无法运行，请查看下面的"常见问题"

【游戏玩法】
1. 一人选择"创建主机"
2. 其他人选择"加入游戏"，输入主机IP地址
3. 所有人准备后，主机按空格开始游戏

【操作说明】
- W/↑ : 向上移动
- S/↓ : 向下移动  
- A/← : 向左移动
- D/→ : 向右移动
- 空格 : 射击
- ESC : 返回菜单

【局域网联机】
1. 确保所有人在同一局域网（同一WiFi）
2. 主机启动游戏，选择"创建主机"
3. 主机查看控制台显示的IP地址（通常是192.168.x.x）
4. 其他玩家选择"加入游戏"，输入主机IP地址

【常见问题】

Q: 双击无法运行？
A: 
- macOS: 右键点击，选择"打开"，然后在安全设置中允许
- Windows: 检查是否被杀毒软件拦截，添加到白名单
- Linux: 可能需要添加执行权限: chmod +x 坦克大战

Q: 提示"找不到文件"或"模块错误"？
A: 这是打包问题，请联系开发者重新打包

Q: 无法连接其他玩家？
A: 
- 确保所有人在同一局域网
- 检查防火墙设置，允许程序访问网络
- 确认主机IP地址正确

Q: 游戏窗口无法显示？
A: 确保系统支持图形界面，不是通过SSH远程连接

【技术支持】
如有问题，请查看游戏文件夹中的README文件
"""
    
    readme_path = os.path.join(package_dir, "游戏说明.txt")
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print("创建游戏说明文件: 游戏说明.txt")
    
    # 创建压缩包
    print("\n创建压缩包...")
    import zipfile
    zip_name = "4人坦克大战_可执行文件.zip"
    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(package_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, package_dir)
                zipf.write(file_path, arcname)
    
        print(f"✅ 分发包创建完成: {zip_name}")
        print(f"\n可以发送以下文件给朋友:")
        print(f"  - {zip_name} (压缩包，推荐)")
        print(f"  - 或直接发送 {package_dir}/ 文件夹")
        print(f"\n文件大小约: {os.path.getsize(zip_name) / 1024 / 1024:.1f} MB")
    
    return True

def main():
    """主函数"""
    print("=" * 50)
    print("4人坦克大战游戏 - 打包工具")
    print("=" * 50)
    
    # 检查当前目录
    if not os.path.exists('main.py'):
        print("❌ 错误: 请在游戏根目录运行此脚本")
        return
    
    # 构建游戏
    if build_game():
        # 创建分发包
        create_distribution_package()
        print("\n" + "=" * 50)
        print("✅ 打包完成！")
        print("=" * 50)
        print("\n下一步:")
        if sys.platform == 'darwin':
            print("1. 测试可执行文件: dist/4人坦克大战")
            print("2. 分发包中的文件: 4人坦克大战_分发包/4人坦克大战.command")
        else:
            print("1. 测试可执行文件: dist/4人坦克大战" + (".exe" if sys.platform == 'win32' else ""))
        print("2. 发送 4人坦克大战_可执行文件.zip 给朋友")
        print("3. 朋友解压后直接运行即可")
    else:
        print("\n❌ 打包失败，请检查错误信息")

if __name__ == "__main__":
    main()

