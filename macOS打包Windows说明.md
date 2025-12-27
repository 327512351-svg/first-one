# macOS打包Windows程序说明

## 重要提示

**PyInstaller不支持跨平台打包**。在macOS上无法直接生成Windows的.exe文件。

## 解决方案

### 方案1：创建源代码分发包（推荐）

在macOS上运行脚本，生成包含所有源代码和打包说明的压缩包，Windows用户收到后可以在Windows上打包。

#### 步骤：

1. **在macOS上运行打包脚本**：
   ```bash
   python3 create_windows_source_package.py
   ```

2. **生成的文件**：
   - `双人横版格斗游戏_Windows源代码包.zip`
   - 包含所有源代码、打包脚本和说明文件

3. **发送给Windows用户**：
   - 发送压缩包给Windows用户
   - Windows用户解压后按照说明打包

4. **Windows用户操作**：
   - 解压文件
   - 安装Python和依赖
   - 运行 `python build_fighting_game.py`
   - 获得exe文件

### 方案2：使用虚拟机或远程Windows机器

如果有Windows虚拟机或远程Windows服务器：

1. 在Windows系统上安装Python和依赖
2. 复制源代码到Windows系统
3. 运行 `python build_fighting_game.py`
4. 获得Windows exe文件

### 方案3：使用GitHub Actions（高级）

如果项目在GitHub上，可以使用GitHub Actions自动打包：

创建 `.github/workflows/build-windows.yml`：

```yaml
name: Build Windows Executable

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install pygame pyinstaller
      - name: Build executable
        run: |
          python build_fighting_game.py
      - name: Upload artifact
        uses: actions/upload-artifact@v3
        with:
          name: windows-executable
          path: dist/双人横版格斗游戏.exe
```

### 方案4：使用Wine（不推荐）

理论上可以使用Wine在macOS上运行Windows版本的PyInstaller，但：
- 配置复杂
- 可能不稳定
- 需要安装Wine和Windows Python
- 不保证兼容性

## 推荐流程

### 在macOS上：

1. **创建源代码分发包**：
   ```bash
   python3 create_windows_source_package.py
   ```

2. **测试源代码包**（可选）：
   - 解压到临时目录
   - 检查所有文件是否完整

3. **发送给Windows用户**：
   - 发送 `双人横版格斗游戏_Windows源代码包.zip`

### Windows用户收到后：

1. **解压文件**

2. **安装Python**：
   - 下载：https://www.python.org/downloads/
   - 安装时勾选"Add Python to PATH"

3. **安装依赖**：
   ```bash
   pip install pygame pyinstaller
   ```

4. **打包游戏**：
   ```bash
   python build_fighting_game.py
   ```

5. **运行游戏**：
   - 双击 `dist/双人横版格斗游戏.exe`

## 文件说明

### macOS上生成的文件：

- `create_windows_source_package.py` - 创建源代码分发包的脚本
- `build_fighting_game.py` - Windows打包脚本（Windows用户使用）
- `build_fighting_game.spec` - PyInstaller配置文件
- `Windows打包说明.md` - 详细的Windows打包文档

### 源代码包包含：

- 所有源代码文件（engine, network, ui, ai等）
- `fighting_game.py` - 游戏主程序
- `requirements.txt` - 依赖列表
- `build_fighting_game.py` - 打包脚本
- `build_fighting_game.spec` - 打包配置
- `Windows用户使用说明.txt` - 使用说明

## 注意事项

1. **文件大小**：
   - 源代码包：约1-2 MB
   - 打包后exe：约20-30 MB

2. **Windows用户需要**：
   - Python 3.8+
   - 网络连接（下载依赖）
   - 约5-10分钟打包时间

3. **如果Windows用户不想打包**：
   - 可以让他们直接运行Python源代码
   - 需要先安装Python和pygame

## 快速命令

```bash
# 在macOS上创建源代码分发包
python3 create_windows_source_package.py

# 生成的文件
ls -lh 双人横版格斗游戏_Windows源代码包.zip
```

## 总结

最简单的方法：
1. 在macOS上运行 `create_windows_source_package.py`
2. 发送生成的zip文件给Windows用户
3. Windows用户按照说明打包成exe

这样既不需要Windows虚拟机，也不需要复杂的配置！

