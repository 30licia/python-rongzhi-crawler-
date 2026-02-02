

# python-rongzhi-crawler

融智云题库爬虫 - 基于Python+Selenium的自动化抓取工具

## 项目简介

融智云题库爬虫是一款专为融智云平台设计的自动化题库抓取工具，采用Python+Selenium技术栈开发。软件已进行完整工程化改造，支持题库内容自动化分页爬取、结构化解析与多格式导出，具备配置化管理、断点续爬、异常重试等实用特性。

**⚠️ 重要声明**：本项目仅用于Python自动化、爬虫工程化技术学习与研究，使用时严格遵守融智云平台使用条款及网络爬虫Robots协议，合理控制爬取速率，严禁商用或非授权批量抓取。

## 软件架构

采用模块化分层架构设计，代码解耦性强、易维护、可扩展：

- **入口层**：`cli.py` - 命令行入口，支持自定义爬取参数
- **爬虫层**：`crawler/` - 核心爬取模块，封装Selenium自动化操作
- **解析层**：`parsers/` - 数据解析模块，独立封装页面选择器与解析逻辑
- **存储层**：`storage/` - 数据存储模块，支持CSV/JSON格式导出
- **工具层**：`utils/` - 通用工具模块，封装断点续爬、异常重试等功能
- **配置层**：`config.yaml/.env` - 配置文件，集中管理爬取参数

**技术栈**：Python 3.8+ + Selenium + Argparse + Logging + PyInstaller + CSV/JSON + os/sys

## 安装教程

### 方式一：EXE运行（推荐）

1. 下载打包好的`python-rongzhi-crawler.exe`文件
2. 下载配套`config.yaml`配置文件，与EXE放在同一级目录
3. 修改`config.yaml`中的爬取配置
4. 直接双击EXE运行

### 方式二：源码运行

1. 环境要求：Python 3.8+，Chrome/Edge浏览器
2. 克隆仓库：
   ```bash
   git clone https://gitee.com/licaition/python-rongzhi-crawler.git
   cd python-rongzhi-crawler
   ```
3. 安装依赖：
   ```bash
   pip install -r requirements.txt
   # 国内镜像：
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```
4. 下载匹配的浏览器驱动放入项目根目录
5. 修改`config.yaml`配置文件
6. 执行主脚本：
   ```bash
   python spider.py
   ```

## 使用说明

### 配置修改

打开`config.yaml`文件，核心配置项包括：

- `start_page`: 起始页码
- `end_page`: 结束页码  
- `output_path`: 数据输出目录
- `crawler_type`: 爬取题库分类（如：单选题、多选题）

### 运行方式

**EXE方式**：双击EXE文件，程序自动读取配置并执行爬取

**命令行方式**（支持自定义参数覆盖配置文件）：
```bash
python spider.py --start 1 --end 20 --type 多选题
```

查看完整参数帮助：
```bash
python spider.py -h
```

### 主要特性

- **断点续爬**：程序中断后重新启动会自动识别上次爬取的最后页码，从下一页继续
- **异常处理**：内置3次自动重试机制，失败信息详细记录到日志文件
- **数据输出**：爬取完成后生成结构化数据文件（如`rongzhi_tiku_20260202.csv`）
- **日志查看**：项目根目录生成`crawler.log`日志文件

## 参与贡献

1. Fork本仓库到个人Gitee账号
2. 新建开发分支，命名规范：
   - `Feat_新功能名称`（如`Feat_SQLite存储`）
   - `Fix_问题修复`（如`Fix_页码遍历异常`）
3. 基于开发分支修改代码，保持代码风格统一、注释清晰
4. 提交前确保本地运行无报错
5. 推送到个人分支后，在Gitee上新建Pull Request

## 注意事项

1. 浏览器驱动需与本地安装的Chrome/Edge版本严格匹配
2. 爬取时请勿频繁运行，建议设置合理的爬取间隔
3. 请勿修改程序绕过平台登录、验证码等安全限制
4. 爬取的题库内容版权归融智云平台所有
5. 若融智云平台页面结构改版，需对应调整`parsers/`模块中的页面选择器

## License

本项目遵循项目根目录下的 LICENSE 协议。