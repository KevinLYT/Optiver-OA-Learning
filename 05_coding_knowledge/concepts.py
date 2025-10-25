"""
Coding Knowledge 准备 - Optiver OA
包含编程概念、计算机系统基础和实践题目

这部分对应Optiver OA的第二题：Coding Knowledge（20分钟）
主要考察编程和计算机系统理解
"""

import time
import threading
import queue
from typing import List, Dict, Optional, Tuple
from collections import defaultdict, deque
import heapq


class ProgrammingConcepts:
    """编程概念复习"""
    
    @staticmethod
    def explain_time_complexity():
        """时间复杂度解释"""
        print("⏰ 时间复杂度 (Time Complexity)")
        print("="*50)
        
        complexities = [
            ("O(1)", "常数时间", "哈希表查找、数组索引访问"),
            ("O(log n)", "对数时间", "二分搜索、平衡树操作"),
            ("O(n)", "线性时间", "线性搜索、遍历数组"),
            ("O(n log n)", "线性对数时间", "快速排序、归并排序"),
            ("O(n²)", "平方时间", "冒泡排序、嵌套循环"),
            ("O(2ⁿ)", "指数时间", "递归斐波那契、子集生成"),
            ("O(n!)", "阶乘时间", "全排列生成")
        ]
        
        for complexity, description, examples in complexities:
            print(f"{complexity:8} - {description:12} | 例子: {examples}")
    
    @staticmethod
    def explain_space_complexity():
        """空间复杂度解释"""
        print("\n💾 空间复杂度 (Space Complexity)")
        print("="*50)
        
        print("O(1)   - 常数空间    | 原地排序算法")
        print("O(log n) - 对数空间  | 递归深度")
        print("O(n)   - 线性空间    | 数组、链表存储")
        print("O(n²)  - 平方空间    | 二维数组")
        print("O(2ⁿ)  - 指数空间    | 递归调用栈")
    
    @staticmethod
    def explain_data_structures():
        """数据结构特点"""
        print("\n📊 数据结构特点")
        print("="*50)
        
        structures = [
            ("数组", "O(1)访问", "O(n)插入/删除", "连续内存，缓存友好"),
            ("链表", "O(n)访问", "O(1)插入/删除", "动态内存，指针开销"),
            ("栈", "O(1)操作", "LIFO", "函数调用、表达式求值"),
            ("队列", "O(1)操作", "FIFO", "BFS、任务调度"),
            ("哈希表", "O(1)平均", "O(n)最坏", "快速查找，哈希冲突"),
            ("堆", "O(log n)", "O(log n)", "优先队列、堆排序"),
            ("树", "O(log n)", "O(log n)", "层次结构，递归性质"),
            ("图", "O(V+E)", "O(V+E)", "关系建模，路径查找")
        ]
        
        print(f"{'结构':8} {'访问':8} {'操作':12} {'特点'}")
        print("-" * 50)
        for name, access, operation, features in structures:
            print(f"{name:8} {access:8} {operation:12} {features}")
    
    @staticmethod
    def explain_algorithms():
        """算法分类"""
        print("\n🔍 算法分类")
        print("="*50)
        
        categories = [
            ("排序算法", ["快速排序", "归并排序", "堆排序", "计数排序"]),
            ("搜索算法", ["二分搜索", "深度优先搜索", "广度优先搜索", "A*搜索"]),
            ("动态规划", ["背包问题", "最长公共子序列", "最短路径", "股票买卖"]),
            ("贪心算法", ["活动选择", "霍夫曼编码", "最小生成树", "任务调度"]),
            ("分治算法", ["归并排序", "快速排序", "二分搜索", "大整数乘法"]),
            ("回溯算法", ["N皇后问题", "全排列", "子集生成", "数独求解"])
        ]
        
        for category, algorithms in categories:
            print(f"{category}: {', '.join(algorithms)}")


class ComputerSystems:
    """计算机系统基础"""
    
    @staticmethod
    def explain_memory_hierarchy():
        """内存层次结构"""
        print("\n💾 内存层次结构")
        print("="*50)
        
        memory_levels = [
            ("寄存器", "1-2 cycles", "KB", "CPU内部，最快"),
            ("L1缓存", "2-4 cycles", "32-64KB", "CPU内部，很快"),
            ("L2缓存", "10-20 cycles", "256KB-1MB", "CPU内部，快"),
            ("L3缓存", "20-40 cycles", "8-32MB", "CPU内部，较快"),
            ("主内存", "100-300 cycles", "GB", "系统内存，中等"),
            ("SSD", "10K-100K cycles", "GB-TB", "持久存储，慢"),
            ("HDD", "1M-10M cycles", "TB", "机械存储，最慢")
        ]
        
        print(f"{'类型':8} {'延迟':12} {'容量':12} {'特点'}")
        print("-" * 50)
        for mem_type, latency, capacity, features in memory_levels:
            print(f"{mem_type:8} {latency:12} {capacity:12} {features}")
    
    @staticmethod
    def explain_cpu_features():
        """CPU特性"""
        print("\n🖥️  CPU特性")
        print("="*50)
        
        print("1. 流水线 (Pipeline):")
        print("   - 指令并行执行")
        print("   - 提高吞吐量")
        print("   - 分支预测优化")
        
        print("\n2. 缓存 (Cache):")
        print("   - 局部性原理")
        print("   - 时间局部性：最近访问的数据")
        print("   - 空间局部性：相邻位置的数据")
        
        print("\n3. 多核处理:")
        print("   - 并行计算")
        print("   - 线程同步")
        print("   - 内存一致性")
        
        print("\n4. 向量化 (SIMD):")
        print("   - 单指令多数据")
        print("   - 批量处理")
        print("   - 性能优化")
    
    @staticmethod
    def explain_concurrency():
        """并发编程"""
        print("\n🔄 并发编程")
        print("="*50)
        
        print("1. 线程 vs 进程:")
        print("   - 线程：共享内存，轻量级")
        print("   - 进程：独立内存，重量级")
        
        print("\n2. 同步机制:")
        print("   - 互斥锁 (Mutex): 保护临界区")
        print("   - 信号量 (Semaphore): 控制资源数量")
        print("   - 条件变量 (Condition): 线程间通信")
        print("   - 原子操作 (Atomic): 无锁编程")
        
        print("\n3. 并发问题:")
        print("   - 竞态条件 (Race Condition)")
        print("   - 死锁 (Deadlock)")
        print("   - 活锁 (Livelock)")
        print("   - 饥饿 (Starvation)")
        
        print("\n4. 高频交易中的并发:")
        print("   - 订单处理并行化")
        print("   - 市场数据并行处理")
        print("   - 风险检查并行化")
        print("   - 锁粒度优化")


class TradingSystemConcepts:
    """交易系统概念"""
    
    @staticmethod
    def explain_order_types():
        """订单类型"""
        print("\n📋 订单类型")
        print("="*50)
        
        order_types = [
            ("市价单 (Market Order)", "立即以最优价格成交", "快速执行，价格不确定"),
            ("限价单 (Limit Order)", "指定价格或更好价格", "价格确定，可能不成交"),
            ("止损单 (Stop Order)", "价格触发后转为市价单", "风险控制"),
            ("止损限价单 (Stop-Limit)", "价格触发后转为限价单", "风险控制+价格保护"),
            ("冰山单 (Iceberg)", "隐藏大单的真实数量", "减少市场冲击"),
            ("TWAP单 (Time-Weighted)", "按时间均匀分布执行", "减少市场冲击"),
            ("VWAP单 (Volume-Weighted)", "按成交量比例执行", "跟踪市场平均价格")
        ]
        
        for order_type, description, features in order_types:
            print(f"{order_type:20} | {description:20} | {features}")
    
    @staticmethod
    def explain_matching_engine():
        """撮合引擎"""
        print("\n⚙️  撮合引擎")
        print("="*50)
        
        print("1. 撮合原则:")
        print("   - 价格优先：更好价格优先成交")
        print("   - 时间优先：相同价格按时间顺序")
        print("   - 数量优先：部分成交规则")
        
        print("\n2. 撮合算法:")
        print("   - 连续撮合：实时处理订单")
        print("   - 集合竞价：定时批量撮合")
        print("   - 混合模式：结合两种方式")
        
        print("\n3. 性能要求:")
        print("   - 延迟：微秒级响应")
        print("   - 吞吐量：每秒百万订单")
        print("   - 可靠性：99.999%可用性")
        print("   - 一致性：强一致性保证")
    
    @staticmethod
    def explain_risk_management():
        """风险管理"""
        print("\n🛡️  风险管理")
        print("="*50)
        
        print("1. 风险类型:")
        print("   - 市场风险：价格波动")
        print("   - 信用风险：对手方违约")
        print("   - 操作风险：系统故障")
        print("   - 流动性风险：无法平仓")
        
        print("\n2. 风险控制:")
        print("   - 持仓限制：单品种/总持仓")
        print("   - 交易量限制：日/月交易量")
        print("   - 价格限制：涨跌停板")
        print("   - 时间限制：交易时间窗口")
        
        print("\n3. 实时监控:")
        print("   - 风险指标计算")
        print("   - 异常检测")
        print("   - 自动止损")
        print("   - 人工干预")


class PracticeQuestions:
    """实践题目"""
    
    @staticmethod
    def question_1():
        """题目1：时间复杂度分析"""
        print("\n📝 题目1：时间复杂度分析")
        print("="*50)
        
        code = '''
def mystery_function(arr):
    n = len(arr)
    result = 0
    
    for i in range(n):           # O(n)
        for j in range(i, n):    # O(n-i) = O(n)
            result += arr[i] * arr[j]
    
    return result
        '''
        
        print("代码:")
        print(code)
        print("问题：这段代码的时间复杂度是多少？")
        print("答案：O(n²)")
        print("分析：外层循环O(n)，内层循环O(n)，总复杂度O(n²)")
    
    @staticmethod
    def question_2():
        """题目2：数据结构选择"""
        print("\n📝 题目2：数据结构选择")
        print("="*50)
        
        print("场景：需要实现一个高频交易系统的订单簿")
        print("要求：")
        print("  - 快速插入/删除订单")
        print("  - 快速获取最优买卖价")
        print("  - 支持价格优先、时间优先")
        
        print("\n问题：应该选择什么数据结构？")
        print("答案：堆 (Heap)")
        print("分析：")
        print("  - 买单用最大堆，卖单用最小堆")
        print("  - 插入/删除：O(log n)")
        print("  - 获取最优价：O(1)")
        print("  - 支持价格优先排序")
    
    @staticmethod
    def question_3():
        """题目3：并发问题"""
        print("\n📝 题目3：并发问题")
        print("="*50)
        
        print("场景：多线程处理订单")
        print("问题：可能出现什么并发问题？")
        
        print("\n答案：")
        print("1. 竞态条件：多个线程同时修改订单簿")
        print("2. 死锁：线程相互等待资源")
        print("3. 数据不一致：部分更新导致状态不一致")
        print("4. 性能问题：锁竞争导致性能下降")
        
        print("\n解决方案：")
        print("1. 使用互斥锁保护临界区")
        print("2. 避免嵌套锁")
        print("3. 使用原子操作")
        print("4. 锁粒度优化")
    
    @staticmethod
    def question_4():
        """题目4：算法优化"""
        print("\n📝 题目4：算法优化")
        print("="*50)
        
        print("场景：计算移动平均价格")
        print("原始代码：")
        
        code = '''
def moving_average(prices, window):
    result = []
    for i in range(len(prices) - window + 1):
        avg = sum(prices[i:i+window]) / window
        result.append(avg)
    return result
        '''
        
        print(code)
        print("问题：如何优化这段代码？")
        
        print("\n答案：滑动窗口优化")
        optimized_code = '''
def moving_average_optimized(prices, window):
    result = []
    window_sum = sum(prices[:window])
    result.append(window_sum / window)
    
    for i in range(window, len(prices)):
        window_sum = window_sum - prices[i-window] + prices[i]
        result.append(window_sum / window)
    
    return result
        '''
        
        print(optimized_code)
        print("优化效果：O(n×k) → O(n)")
    
    @staticmethod
    def question_5():
        """题目5：系统设计"""
        print("\n📝 题目5：系统设计")
        print("="*50)
        
        print("场景：设计高频交易系统")
        print("要求：")
        print("  - 每秒处理100万订单")
        print("  - 延迟小于1毫秒")
        print("  - 99.999%可用性")
        
        print("\n问题：系统架构应该如何设计？")
        
        print("\n答案：")
        print("1. 架构设计：")
        print("   - 微服务架构")
        print("   - 消息队列解耦")
        print("   - 数据库分片")
        
        print("2. 性能优化：")
        print("   - 内存数据库")
        print("   - 无锁数据结构")
        print("   - CPU亲和性")
        
        print("3. 可靠性：")
        print("   - 主备切换")
        print("   - 数据复制")
        print("   - 故障检测")


def run_coding_knowledge_review():
    """运行Coding Knowledge复习"""
    print("📚 Optiver OA - Coding Knowledge 复习")
    print("="*60)
    print("这部分对应OA第二题：Coding Knowledge（20分钟）")
    print("主要考察编程和计算机系统理解")
    print("="*60)
    
    # 编程概念
    ProgrammingConcepts.explain_time_complexity()
    ProgrammingConcepts.explain_space_complexity()
    ProgrammingConcepts.explain_data_structures()
    ProgrammingConcepts.explain_algorithms()
    
    # 计算机系统
    ComputerSystems.explain_memory_hierarchy()
    ComputerSystems.explain_cpu_features()
    ComputerSystems.explain_concurrency()
    
    # 交易系统概念
    TradingSystemConcepts.explain_order_types()
    TradingSystemConcepts.explain_matching_engine()
    TradingSystemConcepts.explain_risk_management()
    
    # 实践题目
    PracticeQuestions.question_1()
    PracticeQuestions.question_2()
    PracticeQuestions.question_3()
    PracticeQuestions.question_4()
    PracticeQuestions.question_5()
    
    print("\n" + "="*60)
    print("🎯 Coding Knowledge 复习完成")
    print("="*60)
    print("重点掌握：")
    print("  • 时间/空间复杂度分析")
    print("  • 数据结构选择")
    print("  • 并发编程概念")
    print("  • 系统设计原则")
    print("  • 交易系统知识")
    print("="*60)


if __name__ == "__main__":
    run_coding_knowledge_review()
