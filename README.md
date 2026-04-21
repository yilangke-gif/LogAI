# 🛡️ LogAI：AI + 规则双引擎日志安全分析工具

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io/)
[![DeepSeek](https://img.shields.io/badge/LLM-DeepSeek-green.svg)](https://deepseek.com/)
[![Docker](https://img.shields.io/badge/Docker-✓-blue.svg)](https://www.docker.com/)

## 📖 项目简介

LogAI 是一个智能 Web 日志分析工具，结合**传统规则引擎**和**大语言模型（DeepSeek API）**，能够自动识别 SQL 注入、XSS、路径遍历等常见 Web 攻击。

**为什么做这个项目？**
- 传统 WAF 规则准确率高但无法应对变种攻击
- 纯 AI 分析成本高、响应慢
- LogAI 采用 **规则预筛 + AI 深度分析** 的双层架构，兼顾效率与准确性

## ✨ 核心功能

| 功能 | 说明 |
|------|------|
| 🔍 单条日志分析 | 支持手动输入单条日志，实时返回分析结果 |
| 📁 批量分析 | 读取日志文件，逐行分析并生成统计报告 |
| 📊 攻击统计 | 自动统计攻击类型分布，生成 CSV/TXT 报告 |
| 💾 缓存机制 | 已分析日志自动缓存，避免重复调用 API |
| 🐳 Docker 支持 | 一键部署，无需配置环境 |

## 🖼️ 运行截图

> 以下为截图

![单条分析界面](screenshots/single_analysis.png)
*图1：单条日志分析界面*

![批量分析报告](screenshots/batch_report.png)
*图2：批量分析生成的统计报告*

![Docker运行](screenshots/docker_run.png)
*图3：Docker 容器运行*

## 🚀 快速开始

### 环境要求

- Python 3.10 或更高版本
- DeepSeek API Key（[免费注册](https://platform.deepseek.com/)，新用户送 500 万 tokens）

### 1. 克隆项目

```
git clone https://github.com/你的用户名/LogAI.git
cd LogAI

### 2. 安装依赖

```
pip install -r requirements.txt
```

### 3. 配置 API Key

在 `log_analyzer.py` 和 `batch_analyzer.py` 中替换你的 API Key：

```
DEEPSEEK_API_KEY = "sk-你的密钥"
```

### 4. 运行项目

**网页版（推荐）**：
```
streamlit run app.py
```

**命令行版**：
```
python log_analyzer.py
```

**批量分析**：
```
python batch_analyzer.py sample.log
```

## 🐳 Docker 部署

```
# 构建镜像
docker build -t logai:latest .

# 运行容器（替换为你的 API Key）
docker run -p 8501:8501 -e DEEPSEEK_API_KEY="sk-你的密钥" logai:latest
```

访问 `http://localhost:8501` 即可使用。

## 📁 项目结构

```
LogAI/
├── app.py                 # Streamlit 网页界面
├── log_analyzer.py        # 核心分析模块（规则+AI）
├── batch_analyzer.py      # 批量分析 + 统计报告
├── sample.log             # 测试日志样本
├── requirements.txt       # 依赖列表
├── Dockerfile             # Docker 镜像构建文件
└── README.md              # 项目说明
```

## 🧪 测试示例

### 输入（攻击日志）
```
192.168.1.100 - - [10/May/2025:13:30:00] "GET /login.php?id=1' OR '1'='1 HTTP/1.1" 200 1234
```

### 输出
```
【结论】攻击
【攻击类型】SQL注入
【攻击载荷】' OR '1'='1
【处置建议】封禁源IP 192.168.1.100
```

## 📊 批量分析报告示例

```
============================================================
                    批量分析报告
============================================================

【基本信息】
总日志条数: 100
攻击日志数: 23 (23.0%)
正常日志数: 77 (77.0%)

【攻击类型分布】
  - SQL注入: 12 次 (52.2%)
  - XSS跨站脚本: 6 次 (26.1%)
  - 路径遍历攻击: 3 次 (13.0%)
  - 敏感文件探测: 2 次 (8.7%)
============================================================
```

## 🛠️ 技术栈

| 技术 | 用途 |
|------|------|
| Python 3.10 | 核心开发语言 |
| Streamlit | 快速构建 Web 界面 |
| DeepSeek API | 大模型智能分析 |
| Pandas | 数据统计与报告生成 |
| Docker | 容器化部署 |

## 📈 性能优化

- **规则预筛**：80% 的明显攻击由规则直接识别，无需调用 API
- **缓存机制**：已分析日志存入内存字典，重复分析命中率 100%
- **批量处理**：支持千级日志批量分析，自动生成统计报告

## 🔮 后续计划

- [ ] 支持更多日志格式（IIS、Apache 等）
- [ ] 增加实时监控模式（tail -f）
- [ ] 接入更多大模型（通义千问、智谱等）
- [ ] 增加告警推送（钉钉、企业微信）

## 👤 关于作者

**网络空间安全专业 应届毕业生**

本项目为个人学习作品，展示了将 AI 能力应用于安全场景的工程实践。

- GitHub：[你的 GitHub 主页]
- 邮箱：can19323950443@qq.com
## 📄 License

MIT License © 2026 李雨聪

See [LICENSE](LICENSE) file for details.

