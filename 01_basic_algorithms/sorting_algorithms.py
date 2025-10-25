"""
基础算法知识点 - 排序算法
适用于Optiver OA准备

包含：快速排序、归并排序、堆排序等高频交易中常用的排序算法
"""

import random
import time
from typing import List, Tuple


class SortingAlgorithms:
    """排序算法集合类"""
    
    @staticmethod
    def quick_sort(arr: List[int]) -> List[int]:
        """
        快速排序 - 平均时间复杂度O(nlogn)，最坏O(n²)
        在高频交易中用于快速排序价格数据
        """
        if len(arr) <= 1:
            return arr
        
        pivot = arr[len(arr) // 2]
        left = [x for x in arr if x < pivot]
        middle = [x for x in arr if x == pivot]
        right = [x for x in arr if x > pivot]
        
        return SortingAlgorithms.quick_sort(left) + middle + SortingAlgorithms.quick_sort(right)
    
    @staticmethod
    def merge_sort(arr: List[int]) -> List[int]:
        """
        归并排序 - 时间复杂度O(nlogn)，稳定排序
        适合处理大量交易数据，保证稳定性
        """
        if len(arr) <= 1:
            return arr
        
        mid = len(arr) // 2
        left = SortingAlgorithms.merge_sort(arr[:mid])
        right = SortingAlgorithms.merge_sort(arr[mid:])
        
        return SortingAlgorithms._merge(left, right)
    
    @staticmethod
    def _merge(left: List[int], right: List[int]) -> List[int]:
        """归并排序的合并操作"""
        result = []
        i = j = 0
        
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        
        result.extend(left[i:])
        result.extend(right[j:])
        return result
    
    @staticmethod
    def heap_sort(arr: List[int]) -> List[int]:
        """
        堆排序 - 时间复杂度O(nlogn)，原地排序
        适合内存受限的高频交易环境
        """
        def heapify(arr, n, i):
            """维护堆性质"""
            largest = i
            left = 2 * i + 1
            right = 2 * i + 2
            
            if left < n and arr[left] > arr[largest]:
                largest = left
            
            if right < n and arr[right] > arr[largest]:
                largest = right
            
            if largest != i:
                arr[i], arr[largest] = arr[largest], arr[i]
                heapify(arr, n, largest)
        
        n = len(arr)
        
        # 构建最大堆
        for i in range(n // 2 - 1, -1, -1):
            heapify(arr, n, i)
        
        # 逐个提取元素
        for i in range(n - 1, 0, -1):
            arr[0], arr[i] = arr[i], arr[0]
            heapify(arr, i, 0)
        
        return arr
    
    @staticmethod
    def counting_sort(arr: List[int], max_val: int) -> List[int]:
        """
        计数排序 - 时间复杂度O(n+k)，适合小范围整数排序
        在高频交易中用于排序价格（通常有固定范围）
        """
        count = [0] * (max_val + 1)
        
        # 计数
        for num in arr:
            count[num] += 1
        
        # 重构数组
        result = []
        for i in range(max_val + 1):
            result.extend([i] * count[i])
        
        return result


class SearchingAlgorithms:
    """搜索算法集合类"""
    
    @staticmethod
    def binary_search(arr: List[int], target: int) -> int:
        """
        二分搜索 - 时间复杂度O(logn)
        在已排序的价格数组中快速查找
        """
        left, right = 0, len(arr) - 1
        
        while left <= right:
            mid = (left + right) // 2
            if arr[mid] == target:
                return mid
            elif arr[mid] < target:
                left = mid + 1
            else:
                right = mid - 1
        
        return -1
    
    @staticmethod
    def find_first_occurrence(arr: List[int], target: int) -> int:
        """
        查找第一个出现位置 - 用于处理重复价格
        """
        left, right = 0, len(arr) - 1
        result = -1
        
        while left <= right:
            mid = (left + right) // 2
            if arr[mid] == target:
                result = mid
                right = mid - 1  # 继续在左半部分查找
            elif arr[mid] < target:
                left = mid + 1
            else:
                right = mid - 1
        
        return result
    
    @staticmethod
    def find_last_occurrence(arr: List[int], target: int) -> int:
        """
        查找最后一个出现位置
        """
        left, right = 0, len(arr) - 1
        result = -1
        
        while left <= right:
            mid = (left + right) // 2
            if arr[mid] == target:
                result = mid
                left = mid + 1  # 继续在右半部分查找
            elif arr[mid] < target:
                left = mid + 1
            else:
                right = mid - 1
        
        return result


class DynamicProgramming:
    """动态规划算法集合类"""
    
    @staticmethod
    def max_profit_stock(prices: List[int]) -> int:
        """
        股票买卖最大利润 - 经典DP问题
        在高频交易中用于计算最优交易策略
        """
        if not prices:
            return 0
        
        min_price = prices[0]
        max_profit = 0
        
        for price in prices:
            min_price = min(min_price, price)
            max_profit = max(max_profit, price - min_price)
        
        return max_profit
    
    @staticmethod
    def max_profit_multiple_transactions(prices: List[int]) -> int:
        """
        多次交易最大利润 - 可以多次买卖
        """
        if not prices:
            return 0
        
        profit = 0
        for i in range(1, len(prices)):
            if prices[i] > prices[i-1]:
                profit += prices[i] - prices[i-1]
        
        return profit
    
    @staticmethod
    def longest_increasing_subsequence(nums: List[int]) -> int:
        """
        最长递增子序列 - 用于分析价格趋势
        """
        if not nums:
            return 0
        
        dp = [1] * len(nums)
        
        for i in range(1, len(nums)):
            for j in range(i):
                if nums[j] < nums[i]:
                    dp[i] = max(dp[i], dp[j] + 1)
        
        return max(dp)
    
    @staticmethod
    def knapsack(weights: List[int], values: List[int], capacity: int) -> int:
        """
        0-1背包问题 - 在交易中用于资金分配优化
        """
        n = len(weights)
        dp = [[0 for _ in range(capacity + 1)] for _ in range(n + 1)]
        
        for i in range(1, n + 1):
            for w in range(capacity + 1):
                if weights[i-1] <= w:
                    dp[i][w] = max(dp[i-1][w], dp[i-1][w-weights[i-1]] + values[i-1])
                else:
                    dp[i][w] = dp[i-1][w]
        
        return dp[n][capacity]


def performance_test():
    """性能测试函数"""
    print("=== 排序算法性能测试 ===")
    
    # 生成测试数据
    sizes = [1000, 5000, 10000]
    
    for size in sizes:
        print(f"\n数据规模: {size}")
        test_data = [random.randint(1, 1000) for _ in range(size)]
        
        # 测试各种排序算法
        algorithms = [
            ("快速排序", SortingAlgorithms.quick_sort),
            ("归并排序", SortingAlgorithms.merge_sort),
            ("堆排序", SortingAlgorithms.heap_sort),
        ]
        
        for name, func in algorithms:
            data_copy = test_data.copy()
            start_time = time.time()
            sorted_data = func(data_copy)
            end_time = time.time()
            
            print(f"{name}: {end_time - start_time:.4f}秒")


def trading_example():
    """交易场景示例"""
    print("\n=== 交易场景示例 ===")
    
    # 模拟股票价格数据
    prices = [100, 102, 98, 105, 103, 107, 110, 108, 112, 115]
    print(f"股票价格序列: {prices}")
    
    # 1. 排序价格
    sorted_prices = SortingAlgorithms.quick_sort(prices.copy())
    print(f"排序后价格: {sorted_prices}")
    
    # 2. 查找特定价格
    target_price = 105
    index = SearchingAlgorithms.binary_search(sorted_prices, target_price)
    print(f"价格 {target_price} 的位置: {index}")
    
    # 3. 计算最大利润
    max_profit = DynamicProgramming.max_profit_stock(prices)
    print(f"单次交易最大利润: {max_profit}")
    
    # 4. 多次交易最大利润
    max_profit_multiple = DynamicProgramming.max_profit_multiple_transactions(prices)
    print(f"多次交易最大利润: {max_profit_multiple}")
    
    # 5. 最长递增子序列
    lis_length = DynamicProgramming.longest_increasing_subsequence(prices)
    print(f"最长递增子序列长度: {lis_length}")


if __name__ == "__main__":
    print("Optiver OA - 基础算法知识点")
    print("=" * 50)
    
    # 运行性能测试
    performance_test()
    
    # 运行交易示例
    trading_example()
    
    print("\n=== 算法复杂度总结 ===")
    print("排序算法:")
    print("- 快速排序: 平均O(nlogn), 最坏O(n²)")
    print("- 归并排序: O(nlogn), 稳定")
    print("- 堆排序: O(nlogn), 原地排序")
    print("- 计数排序: O(n+k), 适合小范围")
    print("\n搜索算法:")
    print("- 二分搜索: O(logn)")
    print("\n动态规划:")
    print("- 股票买卖: O(n)")
    print("- 最长递增子序列: O(n²)")
    print("- 背包问题: O(n*capacity)")
