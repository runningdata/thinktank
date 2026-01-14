# StockTank - 智能股票分析系统

## 项目概述
![](https://i-blog.csdnimg.cn/direct/27daa7668f094dca96209d7a29745fa5.png)


StockTank 是一个基于 OpenAgents 网络的智能股票分析平台，旨在通过多智能体协作来提供全面的股票市场分析和投资建议。该系统整合了多种数据源和分析方法，包括巴菲特投资理念、晨星评级、金融新闻和实时数据等。

[视频录屏](https://www.bilibili.com/video/BV1jorEBHE1t/)
[设计文档](https://blog.csdn.net/xiangaichou/article/details/156933565?spm=1011.2415.3001.5331)

## 核心功能

**高效协同**：通过结构化流程与 Agent 自动化协作，降低多人跨视角讨论的沟通成本，提升共识达成效率；

**专业赋能**：整合价值投资、基本面分析等多元专业框架，为股票分析提供全面视角支撑；

**过程可溯**：完整记录讨论全流程（初始观点、反馈记录、共识形成过程），保障分析结论的可验证性；


## 系统架构

### 智能体组件

| 智能体 | 类型 | 功能描述 |
|--------|------|----------|
| `coordinator` | 协调器 | 负责任务分配和结果汇总 |
| `buffet` | 智囊 | 基于巴菲特理念的股票分析 |
| `morningstar` | 智囊 | 获取晨星的股票分析观点 |
| `fisher` | 智囊 | 获取费雪的股票分析观点 |
| `data_agent` | 数据获取器 | 处理实时股票数据 |
| `writer_agent` | 书记员 | 记录大家讨论的详细内容 |

### 数据存储

- **network.db**: 存储网络状态和历史数据
- **network.yaml**: 网络配置文件

## 快速开始

### 1. 启动网络

```bash
openagents network start .
```

### 2. 访问工作室界面

打开浏览器访问：
- **http://localhost:8700/studio/** - 工作室Web界面
- **http://localhost:8700/mcp** - MCP协议端点

### 3. 启动智能体

选择以下任一方式启动智能体：

**协调器智能体：**
```bash
python agents/coordinator.py
```

**巴菲特分析智能体：**
```bash
python agents/buffet.py
```

**晨星数据智能体：**
```bash
python agents/morningstar.py
```

**数据处理智能体：**
```bash
python agents/data_agent.py
```

### 4. 开始分析

在 `general` 频道中发布消息以启动股票分析流程！

## 配置信息

- **网络端口**: 8700 (HTTP), 8600 (gRPC)
- **工作室**: http://localhost:8700/studio/
- **MCP**: http://localhost:8700/mcp
- **默认频道**: `general`

## 智能体组与认证

该网络配置了多个智能体组：

| 组名 | 密码 | 描述 |
|------|------|------|
| `guest` | (无) | 默认组，无需密码 |
| `admin` | `admin` | 全功能管理权限 |
| `coordinators` | `coordinators` | 路由器/协调器智能体 |
| `researchers` | `researchers` | 研究分析智能体 |

### 管理员登录

要在工作室中访问管理员功能：

1. 打开 http://localhost:8700/studio/
2. 点击组选择器（或登录）
3. 选择组: **admin**
4. 输入密码: **admin**

## 使用示例

### 股票查询
在聊天界面中输入 "分析 AAPL 股票" 或类似指令来启动分析流程。

## 未来发展方向

- 集成更多金融数据源
- 增强智囊团对论讨论并收敛模型
- 提供可视化图表

## 贡献

欢迎提交问题和拉取请求。对于重大更改，请先开issue讨论您想要更改的内容。


