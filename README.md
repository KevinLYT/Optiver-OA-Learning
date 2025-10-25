# Optiver OA 学习项目

## 项目概述
这是一个专门为Optiver Online Assessment准备的学习项目。根据Optiver的评估要求，项目包含：

- **第一题**：1道综合编程题（75分钟）- 高频交易系统模拟器
- **第二题**：Coding Knowledge（20分钟）- 编程和计算机系统理解
- **第三题**：Zap-N神经评估游戏

## 项目结构

```
├── README.md                    # 项目说明
├── requirements.txt             # Python依赖
├── 01_basic_algorithms/         # 基础算法知识点
│   ├── sorting_algorithms.py
│   ├── searching_algorithms.py
│   └── dynamic_programming.py
├── 02_data_structures/          # 数据结构知识点
│   ├── arrays_lists.py
│   ├── trees_graphs.py
│   └── hash_tables.py
├── 03_system_design/            # 系统设计知识点
│   ├── order_book.py
│   ├── matching_engine.py
│   └── market_data.py
├── 04_comprehensive_project/    # 综合项目
│   ├── trading_system.py        # 主项目文件
│   ├── test_cases.py           # 测试用例
│   └── run_demo.py             # 运行演示
└── 05_coding_knowledge/        # Coding Knowledge准备
    ├── concepts.py
    └── practice_questions.py
```

## 学习路径

### 阶段1：基础算法（1-2天）
- 排序算法：快速排序、归并排序、堆排序
- 搜索算法：二分搜索、深度优先搜索、广度优先搜索
- 动态规划：背包问题、最长公共子序列、股票买卖

### 阶段2：数据结构（1-2天）
- 数组和链表操作
- 树结构：二叉树、平衡树、前缀树
- 图算法：最短路径、拓扑排序
- 哈希表和堆

### 阶段3：系统设计（2-3天）
- 订单簿设计
- 撮合引擎算法
- 市场数据处理
- 实时系统设计

### 阶段4：综合项目（3-4天）
- 高频交易系统模拟器
- 包含订单管理、撮合、风险管理等功能
- 性能优化和并发处理

### 阶段5：Coding Knowledge（1天）
- 编程概念复习
- 计算机系统基础
- 实践题目

## 运行说明

### 快速开始

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 运行快速演示（推荐首次使用）：
```bash
python 04_comprehensive_project/run_demo.py
```

3. 进入交互模式：
```bash
python 04_comprehensive_project/run_demo.py --interactive
```

### 分模块学习

1. 基础算法练习：
```bash
python 01_basic_algorithms/sorting_algorithms.py
```

2. 数据结构练习：
```bash
python 02_data_structures/trees_graphs.py
```

3. 系统设计学习：
```bash
python 03_system_design/matching_engine.py
```

4. Coding Knowledge复习：
```bash
python 05_coding_knowledge/concepts.py
```

### 测试和验证

1. 运行测试套件：
```bash
python 04_comprehensive_project/test_cases.py
```

2. 运行压力测试：
```bash
python 04_comprehensive_project/run_demo.py --stress
```

### 高级功能

1. 查看详细帮助：
```bash
python 04_comprehensive_project/run_demo.py --help-extended
```

2. 运行测试套件：
```bash
python 04_comprehensive_project/run_demo.py --test
```

## 评估重点

根据Optiver的特点，重点关注：
- **算法效率**：时间复杂度优化
- **数据结构选择**：适合高频交易场景
- **系统设计**：可扩展性和性能
- **代码质量**：清晰、可维护、无bug
- **边界情况处理**：异常情况处理

## 时间分配建议

- 基础算法：2-3小时
- 数据结构：2-3小时  
- 系统设计：4-5小时
- 综合项目：6-8小时
- Coding Knowledge：1-2小时

总计：15-21小时（建议分3-4天完成）
