# 双人横版格斗游戏 - Windows打包说明

## 概述

本指南说明如何将格斗游戏打包成Windows可执行文件（.exe），以便在没有安装Python的Windows电脑上运行。

## 打包方法

### 方法1：在Windows系统上打包（推荐）

这是最简单可靠的方法，需要在Windows电脑上操作。

#### 步骤1：安装Python

1. 下载Python 3.8或更高版本
   - 访问：https://www.python.org/downloads/
   - 下载Windows安装程序
   - 安装时勾选"Add Python to PATH"

#### 步骤2：安装依赖

打开命令提示符（CMD）或PowerShell，运行：

```bash
pip install pygame pyinstaller
```

#### 步骤3：运行打包脚本

将游戏文件复制到Windows电脑，在游戏根目录运行：

```bash
python build_fighting_game.py
```

#### 步骤4：获取可执行文件

打包完成后：
- 可执行文件：`dist/双人横版格斗游戏.exe`
- 分发包：`双人横版格斗游戏_Windows分发包/`
- 压缩包：`双人横版格斗游戏_Windows.zip`

### 方法2：在macOS/Linux上打包（需要Windows测试）

在macOS或Linux上也可以运行打包脚本，但生成的程序需要在Windows上测试。

```bash
python3 build_fighting_game.py
```

**注意**：虽然可以打包，但建议在Windows系统上测试，确保兼容性。

## 打包结果

打包完成后会生成：

1. **可执行文件**：`dist/双人横版格斗游戏.exe`
   - 这是可以直接运行的游戏程序
   - 大小约20-30 MB
   - 包含所有依赖，无需安装Python

2. **分发包目录**：`双人横版格斗游戏_Windows分发包/`
   - 包含可执行文件和说明文件
   - 可以直接发送给用户

3. **压缩包**：`双人横版格斗游戏_Windows.zip`
   - 压缩后的分发包
   - 方便传输和分发

## 分发步骤

### 1. 测试可执行文件

在Windows系统上测试：

```bash
# 双击运行
dist\双人横版格斗游戏.exe

# 或命令行运行
cd dist
双人横版格斗游戏.exe
```

测试内容：
- ✅ 单人游戏模式
- ✅ 创建主机功能
- ✅ 加入游戏功能（需要两台电脑）
- ✅ 所有按键操作
- ✅ 游戏结束和重启

### 2. 创建分发包

打包脚本会自动创建分发包，包含：
- 可执行文件
- 游戏说明.txt

### 3. 发送给用户

发送以下文件之一：
- `双人横版格斗游戏_Windows.zip`（推荐）
- 或直接发送 `双人横版格斗游戏_Windows分发包/` 文件夹

## Windows用户使用说明

### 首次运行

1. **解压文件**
   - 解压 `双人横版格斗游戏_Windows.zip`
   - 或直接打开分发包文件夹

2. **运行游戏**
   - 双击 `双人横版格斗游戏.exe`

3. **处理安全警告**
   - 如果Windows提示"Windows已保护你的电脑"
   - 点击"更多信息"
   - 点击"仍要运行"
   - 这是正常的，因为程序未签名

### 杀毒软件处理

如果被杀毒软件拦截：

1. **添加到白名单**（推荐）
   - 打开杀毒软件设置
   - 找到"白名单"或"排除项"
   - 添加游戏文件夹或exe文件

2. **临时关闭实时保护**（不推荐）
   - 仅用于测试
   - 测试后记得重新开启

### 防火墙设置

如果无法联机：

1. 打开Windows防火墙设置
2. 允许程序通过防火墙
3. 添加 `双人横版格斗游戏.exe` 到允许列表

## 常见问题

### Q1: 打包失败，提示找不到模块？

**解决方案**：
```bash
# 确保安装了所有依赖
pip install -r requirements.txt
pip install pyinstaller

# 检查Python版本
python --version  # 应该是3.8+
```

### Q2: 打包成功但无法运行？

**可能原因**：
- 缺少系统库（如Visual C++ Redistributable）
- 被杀毒软件拦截
- 文件损坏

**解决方案**：
- 检查控制台错误信息（console=True时会显示）
- 添加到杀毒软件白名单
- 重新打包

### Q3: 文件太大？

**优化方法**：
- 在spec文件中启用UPX压缩（已启用）
- 排除不需要的模块
- 使用虚拟环境只安装必要依赖

### Q4: 需要隐藏控制台窗口？

**修改方法**：
编辑 `build_fighting_game.spec`：
```python
console=False,  # 改为False
```

### Q5: 如何添加图标？

**步骤**：
1. 准备图标文件：`icon.ico`（Windows）
2. 编辑 `build_fighting_game.spec`：
```python
icon='icon.ico',  # 添加图标路径
```

## 系统要求

### 开发环境
- Windows 7/8/10/11
- Python 3.8+
- PyInstaller 5.0+

### 运行环境（用户电脑）
- Windows 7 或更高版本
- 无需安装Python
- 无需安装其他依赖
- 约50-100 MB磁盘空间

## 文件大小参考

- 源代码：约500 KB
- 打包后exe：约20-30 MB
- 压缩包：约15-25 MB

## 高级配置

### 自定义程序名称

编辑 `build_fighting_game.spec`：
```python
name='你的游戏名称',  # 修改这里
```

### 添加版本信息

创建 `version_info.txt`，然后在spec文件中引用。

### 代码签名（可选）

如果需要消除Windows安全警告，需要：
1. 购买代码签名证书
2. 使用signtool签名exe文件

## 测试清单

打包后建议测试：

- [ ] 单人游戏模式正常
- [ ] 创建主机功能正常
- [ ] 加入游戏功能正常（需要两台电脑）
- [ ] 所有按键操作正常
- [ ] 游戏结束和重启正常
- [ ] 网络联机功能正常
- [ ] 在不同Windows版本上测试（7/10/11）

## 技术支持

如果遇到问题：
1. 查看控制台错误信息
2. 检查PyInstaller版本：`pip show pyinstaller`
3. 尝试重新安装依赖：`pip install --upgrade pygame pyinstaller`
4. 查看PyInstaller文档：https://pyinstaller.org/

## 总结

使用 `build_fighting_game.py` 脚本可以快速打包游戏：

```bash
python build_fighting_game.py
```

打包完成后，发送 `双人横版格斗游戏_Windows.zip` 给Windows用户即可。

用户只需：
1. 解压文件
2. 双击运行exe
3. 允许安全警告（首次运行）

无需安装Python或其他依赖！

