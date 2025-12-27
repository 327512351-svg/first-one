#!/usr/bin/env python3
"""
环境检查脚本 - 检查游戏运行所需的环境
"""
import sys

def check_python_version():
    """检查Python版本"""
    print("=" * 50)
    print("环境检查")
    print("=" * 50)
    
    version = sys.version_info
    required = (3, 8)
    
    print(f"Python版本: {version.major}.{version.minor}.{version.micro}")
    print(f"要求版本: {required[0]}.{required[1]}+")
    
    if version >= required:
        print("✅ Python版本检查通过")
        return True
    else:
        print("❌ Python版本过低，需要升级到3.8+")
        print("\n请参考 安装说明.md 了解如何升级Python")
        return False

def check_pygame():
    """检查pygame"""
    try:
        import pygame
        print(f"\n✅ pygame已安装 (版本: {pygame.version.ver})")
        return True
    except ImportError:
        print("\n❌ pygame未安装")
        print("请运行: pip3 install pygame")
        return False

def check_modules():
    """检查其他必要模块"""
    modules = ['socket', 'threading', 'json', 'math', 'random']
    all_ok = True
    
    print("\n检查Python标准库模块:")
    for module in modules:
        try:
            __import__(module)
            print(f"  ✅ {module}")
        except ImportError:
            print(f"  ❌ {module} (缺失)")
            all_ok = False
    
    return all_ok

def check_game_files():
    """检查游戏文件"""
    import os
    required_dirs = ['network', 'engine', 'ui', 'ai']
    required_files = ['main.py']
    
    print("\n检查游戏文件:")
    all_ok = True
    
    for dir_name in required_dirs:
        if os.path.isdir(dir_name):
            print(f"  ✅ {dir_name}/")
        else:
            print(f"  ❌ {dir_name}/ (缺失)")
            all_ok = False
    
    for file_name in required_files:
        if os.path.isfile(file_name):
            print(f"  ✅ {file_name}")
        else:
            print(f"  ❌ {file_name} (缺失)")
            all_ok = False
    
    return all_ok

def main():
    """主函数"""
    results = []
    
    results.append(check_python_version())
    results.append(check_pygame())
    results.append(check_modules())
    results.append(check_game_files())
    
    print("\n" + "=" * 50)
    if all(results):
        print("✅ 所有检查通过！可以运行游戏了")
        print("\n运行游戏:")
        print("  python3 main.py")
        print("  或")
        print("  ./启动游戏.sh")
    else:
        print("❌ 部分检查未通过，请根据上述提示修复问题")
        print("\n详细安装说明请查看: 安装说明.md")
    print("=" * 50)

if __name__ == "__main__":
    main()

