python-rongzhi-crawler
项目介绍
融智云题库爬虫是一款基于Python+Selenium开发的自动化抓取工具，专为融智云平台题库打造，解决手动整理题库效率低的痛点。项目完成完整工程化改造，实现题库内容自动化分页爬取、结构化解析与多格式导出，支持配置化管理、断点续爬、异常重试等实用特性，且已打包为 Windows 单 EXE 可执行文件，无需配置 Python 环境即可直接运行。本项目仅用于Python 自动化、爬虫工程化技术学习与研究，使用时严格遵守融智云平台使用条款及网络爬虫 Robots 协议，合理控制爬取速率，严禁商用或非授权批量抓取。
软件架构
采用模块化分层架构设计，代码解耦性强、易维护、可扩展，核心分层如下：
入口层：cli.py（命令行入口，支持自定义爬取参数）/ 主脚本入口，提供程序启动与参数接收能力
爬虫层：crawler/（核心爬取模块），封装 Selenium 自动化操作，包含登录态维护、页面遍历、元素定位、显式等待等逻辑
解析层：parsers/（数据解析模块），独立封装页面选择器与解析逻辑，从爬取页面中提取题库题干、选项、答案、解析等结构化数据
存储层：storage/（数据存储模块），支持 CSV/JSON 通用格式导出，内置数据去重策略，预留 SQLite 结构化存储扩展接口
工具层：utils/（通用工具模块），封装断点续爬、异常重试、日志记录、配置读取等公共方法，供各模块调用
配置层：config.yaml/.env（配置文件），集中管理爬取站点地址、起止页码、爬取分类、输出路径、并发限制等参数，无需修改源码即可调整配置
技术栈：Python + Selenium（自动化爬取） + Argparse（命令行参数） + Logging（日志分级） + PyInstaller（EXE 打包） + CSV/JSON（数据处理） + os/sys（路径与系统适配）
安装教程
支持源码运行和EXE 直接运行两种方式，EXE 方式免环境配置，推荐非开发人员使用；源码方式适合二次开发与学习。
方式一：EXE 运行（推荐，免 Python 环境）
从项目 Release 页面或 dist 目录下载打包好的python-rongzhi-crawler.exe文件；
下载配套config.yaml配置文件，与 EXE 放在同一级目录；
根据需求修改config.yaml中的爬取配置（站点地址、爬取范围等），无需额外安装依赖，直接双击 EXE 即可运行。
方式二：源码运行（适合开发 / 二次修改）
环境要求：Python 3.8+（兼容主流 3.x 版本），已安装 Chrome/Edge 浏览器（需与对应驱动版本匹配）；
克隆仓库到本地：git clone https://gitee.com/你的用户名/python-rongzhi-crawler.git；
进入项目根目录：cd python-rongzhi-crawler；
安装项目依赖：pip install -r requirements.txt（国内镜像：pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple）；
下载匹配浏览器版本的驱动（Chrome/Edge），放入项目根目录（参考 README 驱动匹配说明）；
修改config.yaml配置文件，执行主脚本启动：python spider.py（或对应主入口文件）。
使用说明
配置修改：打开项目根目录的config.yaml，根据需求修改参数，核心配置项均有中文注释，无需懂代码即可操作（如start_page: 1（起始页码）、end_page: 10（结束页码）、output_path: ./data（数据输出目录）、crawler_type: 单选题（爬取题库分类））；
运行方式：
EXE 方式：双击 EXE 文件，程序自动读取配置，后台执行爬取，运行日志实时输出到本地 log 文件，爬取完成后数据自动导出到配置的输出目录；
源码 / 命令行方式：支持自定义参数覆盖配置文件，示例：python spider.py --start 1 --end 20 --type 多选题（表示爬取 1-20 页多选题，具体参数见命令行帮助python spider.py -h）；
断点续爬：程序运行中断后（如网络异常、手动关闭），重新启动会自动识别上次爬取的最后页码，从下一页继续爬取，避免重复抓取；
异常处理：内置 3 次自动重试机制，针对页面加载慢、元素定位失败等常见异常自动重试，失败信息会详细记录到日志文件，方便问题排查；
数据输出：爬取完成后，在配置的output_path目录生成结构化数据文件（如rongzhi_tiku_20260202.csv），包含题干、选项 A/B/C/D、正确答案、题目解析等完整字段，可直接导入 Excel / 数据库进行后续整理；
日志查看：项目根目录生成crawler.log日志文件，按 INFO/ERROR 分级记录，包含爬取进度、成功条数、失败原因、运行耗时等信息，可通过日志查看程序运行状态。
参与贡献
Fork 本仓库到个人 Gitee 账号；
新建开发分支，命名规范：Feat_新功能名称（如Feat_SQLite存储）、Fix_问题修复（如Fix_页码遍历异常）；
基于开发分支修改代码，保持代码风格统一、注释清晰，核心功能新增需补充相关说明；
提交代码前确保本地运行无报错，无多余冗余文件（符合.gitignore 规则）；
推送到个人分支后，在 Gitee 上向本仓库主分支新建 Pull Request，注明修改内容、功能说明或修复的问题。
注意事项
浏览器驱动需与本地安装的 Chrome/Edge 版本严格匹配，驱动下载地址见项目 README 补充说明，避免因版本不匹配导致程序启动失败；
爬取时请勿频繁运行，建议设置合理的爬取间隔，避免给融智云平台服务器造成压力，引发反爬限制；
请勿修改程序绕过平台登录、验证码等安全限制，仅在已获得授权的账号范围内使用；
本项目仅提供技术学习框架，爬取的题库内容版权归融智云平台所有，请勿将爬取数据用于商业传播、售卖等行为；
若融智云平台页面结构改版，需对应调整parsers/模块中的页面选择器（XPath/CSS），无需修改核心爬取逻辑。
特技
使用 Readme_XXX.md 来支持不同的语言，例如 Readme_en.md, Readme_zh.md
Gitee 官方博客 blog.gitee.com
你可以 https://gitee.com/explore 这个地址来了解 Gitee 上的优秀开源项目
GVP 全称是 Gitee 最有价值开源项目，是综合评定出的优秀开源项目
Gitee 官方提供的使用手册 https://gitee.com/help
Gitee 封面人物是一档用来展示 Gitee 会员风采的栏目 https://gitee.com/gitee-stars/
