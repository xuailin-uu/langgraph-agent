# LangSmith Studio 本地开发环境使用指南

## 📋 前置要求

已安装的组件：
- ✅ `langgraph-cli` (0.4.11)
- ✅ `langgraph-api` (0.6.27)
- ✅ `langgraph` (1.0.5)

## 🚀 快速启动

### 方法一：在命令行中启动（推荐）

在项目根目录下运行：

```bash
langgraph dev
```

这将启动本地开发服务器，通常会在：
- **API 端点**：http://localhost:8123
- **Studio 界面**：自动打开浏览器或访问 https://smith.langchain.com/studio/?localUrl=http://localhost:8123

### 方法二：指定端口启动

如果 8123 端口被占用，可以指定其他端口：

```bash
langgraph dev --port 8124
```

## 📂 项目结构

```
my-app/
├── langgraph.json              # LangGraph 配置文件
├── src/
│   ├── calculator_graph.py     # 计算器智能体 graph
│   ├── agent/
│   │   └── graph.py            # 原有的 agent graph
│   └── 计算器智能体.py          # 独立运行的版本
└── .env                        # 环境变量配置
```

## 🔧 langgraph.json 配置说明

```json
{
  "$schema": "https://langgra.ph/schema.json",
  "dependencies": ["."],
  "graphs": {
    "agent": "./src/agent/graph.py:graph",        // 原有的 graph
    "calculator": "./src/calculator_graph.py:graph"  // 新增的计算器 graph
  },
  "env": ".env",
  "image_distro": "wolfi"
}
```

- **graphs**：定义所有可用的 graph
- **calculator**：我们的计算器智能体
- **每个 graph 格式**：`"名称": "文件路径:graph对象名"`

## 💻 在 LangSmith Studio 中使用

### 1. 访问 Studio

启动服务器后，在浏览器中访问：
```
https://smith.langchain.com/studio/?localUrl=http://localhost:8123
```

### 2. 选择 Graph

在 Studio 界面中：
1. 点击左上角的 **Graph 选择器**
2. 选择 **"calculator"** 或 **"计算器智能体"**
3. 即可看到计算器智能体的可视化图

### 3. 查看 Graph 结构

Studio 会显示：
- **节点**：agent、tools
- **边**：节点之间的连接关系
- **条件边**：agent → tools 或 END 的判断逻辑

### 4. 运行测试

在 Studio 的 Playground 中测试：

#### 测试用例 1：简单加法
```json
{
  "messages": [
    {
      "role": "user",
      "content": "123 加 456 等于多少？"
    }
  ],
  "call_count": 0
}
```

#### 测试用例 2：混合运算
```json
{
  "messages": [
    {
      "role": "user",
      "content": "100 减去 25，然后乘以 4，结果是多少？"
    }
  ],
  "call_count": 0
}
```

#### 测试用例 3：多步推理
```json
{
  "messages": [
    {
      "role": "user",
      "content": "100 除以 5，再除以 2，等于多少？"
    }
  ],
  "call_count": 0
}
```

#### 测试用例 4：除零错误处理
```json
{
  "messages": [
    {
      "role": "user",
      "content": "10 除以 0 等于多少？"
    }
  ],
  "call_count": 0
}
```

### 5. 查看执行过程

Studio 会显示：
- 🔵 **输入消息**：用户的原始问题
- 🟢 **Agent 节点**：LLM 的推理过程
- 🟡 **Tools 节点**：工具调用和执行结果
- 🔴 **最终输出**：AI 的回答

每一步都会显示：
- 输入状态
- 输出状态
- 调用耗时
- 工具调用详情

## 🎯 Studio 主要功能

### 1. **可视化 Graph**
- 清晰展示节点和边的关系
- 显示条件边的判断逻辑
- 高亮显示执行路径

### 2. **交互式测试**
- 输入自定义测试数据
- 实时查看执行过程
- 调试状态变化

### 3. **性能分析**
- 查看每个节点的执行时间
- 统计 LLM 调用次数
- 识别性能瓶颈

### 4. **状态追踪**
- 查看 call_count 的变化
- 追踪 messages 的完整历史
- 分析工具调用链

## 🔍 常见问题

### Q1: 启动失败，提示端口被占用
**解决方案**：
```bash
# 方法 1：使用其他端口
langgraph dev --port 8124

# 方法 2：查找并关闭占用端口的进程
# Windows:
netstat -ano | findstr :8123
taskkill /PID <进程ID> /F

# Linux/Mac:
lsof -ti:8123 | xargs kill -9
```

### Q2: 无法连接到 OpenAI API
**解决方案**：
确保 `.env` 文件中配置了 API Key：
```bash
OPENAI_API_KEY=your-api-key-here
```

### Q3: Studio 中看不到 calculator graph
**解决方案**：
1. 检查 `langgraph.json` 文件是否正确
2. 重启 `langgraph dev` 服务器
3. 清除浏览器缓存后刷新 Studio 页面

### Q4: 工具调用失败
**解决方案**：
1. 查看 Studio 中的错误日志
2. 确认 OpenAI API Key 有足够的额度
3. 检查工具定义是否正确

## 📊 两个版本的区别

### calculator_graph.py（用于 Studio）
- ✅ 导出 `graph` 对象
- ✅ 没有直接运行的测试代码
- ✅ 适合在 Studio 中查看和调试

### 计算器智能体.py（独立运行）
- ✅ 包含测试代码
- ✅ 可以直接 `python 计算器智能体.py` 运行
- ✅ 生成可视化图片
- ✅ 打印测试结果到控制台

两者功能完全相同，只是使用方式不同。

## 🎓 学习建议

### 第一次使用：
1. 先运行 `python src/计算器智能体.py` 了解基本功能
2. 再启动 Studio，在可视化界面中查看执行过程
3. 对比两个版本的代码，理解差异

### 调试技巧：
1. 在 Studio 中修改输入，观察不同结果
2. 查看每一步的状态变化
3. 分析 LLM 的工具调用决策

### 进阶使用：
1. 尝试添加新的工具（如幂运算、开方）
2. 修改 graph 结构，观察影响
3. 使用 Studio 的 Trace 功能深入分析

## 📝 命令速查

```bash
# 启动开发服务器
langgraph dev

# 指定端口启动
langgraph dev --port 8124

# 查看帮助
langgraph dev --help

# 查看 graph 列表
langgraph dev --help | grep graphs
```

## 🎉 开始使用

现在你可以：

1. **启动服务器**：
   ```bash
   cd D:\1resourse\project1\PycharmProjects\langgraph_1\my-app
   langgraph dev
   ```

2. **打开 Studio**：
   访问 https://smith.langchain.com/studio/?localUrl=http://localhost:8123

3. **选择 calculator graph**

4. **开始测试和调试！**

祝你使用愉快！🚀
