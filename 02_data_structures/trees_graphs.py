"""
数据结构知识点 - 数组、链表、树、图
适用于Optiver OA准备

包含：数组操作、链表实现、树结构、图算法等高频交易中常用的数据结构
"""

from typing import List, Optional, Dict, Set, Tuple
import heapq
from collections import defaultdict, deque


class ListNode:
    """链表节点类"""
    def __init__(self, val: int = 0, next: Optional['ListNode'] = None):
        self.val = val
        self.next = next


class LinkedList:
    """链表操作类"""
    
    @staticmethod
    def create_from_list(values: List[int]) -> Optional[ListNode]:
        """从列表创建链表"""
        if not values:
            return None
        
        head = ListNode(values[0])
        current = head
        
        for val in values[1:]:
            current.next = ListNode(val)
            current = current.next
        
        return head
    
    @staticmethod
    def to_list(head: Optional[ListNode]) -> List[int]:
        """链表转列表"""
        result = []
        current = head
        
        while current:
            result.append(current.val)
            current = current.next
        
        return result
    
    @staticmethod
    def reverse(head: Optional[ListNode]) -> Optional[ListNode]:
        """反转链表"""
        prev = None
        current = head
        
        while current:
            next_temp = current.next
            current.next = prev
            prev = current
            current = next_temp
        
        return prev
    
    @staticmethod
    def find_middle(head: Optional[ListNode]) -> Optional[ListNode]:
        """找到链表中点 - 快慢指针"""
        if not head:
            return None
        
        slow = fast = head
        
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        
        return slow
    
    @staticmethod
    def has_cycle(head: Optional[ListNode]) -> bool:
        """检测链表是否有环"""
        if not head or not head.next:
            return False
        
        slow = fast = head
        
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
            
            if slow == fast:
                return True
        
        return False


class TreeNode:
    """二叉树节点类"""
    def __init__(self, val: int = 0, left: Optional['TreeNode'] = None, right: Optional['TreeNode'] = None):
        self.val = val
        self.left = left
        self.right = right


class BinaryTree:
    """二叉树操作类"""
    
    @staticmethod
    def inorder_traversal(root: Optional[TreeNode]) -> List[int]:
        """中序遍历 - 递归"""
        result = []
        
        def inorder(node):
            if node:
                inorder(node.left)
                result.append(node.val)
                inorder(node.right)
        
        inorder(root)
        return result
    
    @staticmethod
    def inorder_traversal_iterative(root: Optional[TreeNode]) -> List[int]:
        """中序遍历 - 迭代"""
        result = []
        stack = []
        current = root
        
        while stack or current:
            while current:
                stack.append(current)
                current = current.left
            
            current = stack.pop()
            result.append(current.val)
            current = current.right
        
        return result
    
    @staticmethod
    def level_order_traversal(root: Optional[TreeNode]) -> List[List[int]]:
        """层序遍历"""
        if not root:
            return []
        
        result = []
        queue = deque([root])
        
        while queue:
            level_size = len(queue)
            level = []
            
            for _ in range(level_size):
                node = queue.popleft()
                level.append(node.val)
                
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            
            result.append(level)
        
        return result
    
    @staticmethod
    def max_depth(root: Optional[TreeNode]) -> int:
        """计算二叉树最大深度"""
        if not root:
            return 0
        
        return 1 + max(BinaryTree.max_depth(root.left), BinaryTree.max_depth(root.right))
    
    @staticmethod
    def is_valid_bst(root: Optional[TreeNode]) -> bool:
        """验证二叉搜索树"""
        def validate(node, min_val, max_val):
            if not node:
                return True
            
            if node.val <= min_val or node.val >= max_val:
                return False
            
            return (validate(node.left, min_val, node.val) and 
                    validate(node.right, node.val, max_val))
        
        return validate(root, float('-inf'), float('inf'))


class Graph:
    """图操作类"""
    
    def __init__(self):
        self.graph = defaultdict(list)
    
    def add_edge(self, u: int, v: int):
        """添加边"""
        self.graph[u].append(v)
    
    def dfs(self, start: int) -> List[int]:
        """深度优先搜索"""
        visited = set()
        result = []
        
        def dfs_helper(node):
            visited.add(node)
            result.append(node)
            
            for neighbor in self.graph[node]:
                if neighbor not in visited:
                    dfs_helper(neighbor)
        
        dfs_helper(start)
        return result
    
    def bfs(self, start: int) -> List[int]:
        """广度优先搜索"""
        visited = set()
        result = []
        queue = deque([start])
        visited.add(start)
        
        while queue:
            node = queue.popleft()
            result.append(node)
            
            for neighbor in self.graph[node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        
        return result
    
    def shortest_path(self, start: int, end: int) -> List[int]:
        """最短路径 - BFS"""
        if start == end:
            return [start]
        
        visited = set()
        queue = deque([(start, [start])])
        visited.add(start)
        
        while queue:
            node, path = queue.popleft()
            
            for neighbor in self.graph[node]:
                if neighbor == end:
                    return path + [neighbor]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return []  # 没有路径


class Heap:
    """堆操作类"""
    
    @staticmethod
    def heap_sort(arr: List[int]) -> List[int]:
        """使用堆排序"""
        heapq.heapify(arr)
        return [heapq.heappop(arr) for _ in range(len(arr))]
    
    @staticmethod
    def find_kth_largest(nums: List[int], k: int) -> int:
        """找到第k大元素"""
        return heapq.nlargest(k, nums)[-1]
    
    @staticmethod
    def merge_k_sorted_lists(lists: List[List[int]]) -> List[int]:
        """合并k个有序列表"""
        heap = []
        result = []
        
        # 初始化堆
        for i, lst in enumerate(lists):
            if lst:
                heapq.heappush(heap, (lst[0], i, 0))
        
        # 合并
        while heap:
            val, list_idx, elem_idx = heapq.heappop(heap)
            result.append(val)
            
            if elem_idx + 1 < len(lists[list_idx]):
                heapq.heappush(heap, (lists[list_idx][elem_idx + 1], list_idx, elem_idx + 1))
        
        return result


class HashTable:
    """哈希表操作类"""
    
    @staticmethod
    def two_sum(nums: List[int], target: int) -> List[int]:
        """两数之和 - 使用哈希表"""
        num_map = {}
        
        for i, num in enumerate(nums):
            complement = target - num
            if complement in num_map:
                return [num_map[complement], i]
            num_map[num] = i
        
        return []
    
    @staticmethod
    def group_anagrams(strs: List[str]) -> List[List[str]]:
        """字母异位词分组"""
        anagram_map = defaultdict(list)
        
        for s in strs:
            # 使用排序后的字符串作为key
            key = ''.join(sorted(s))
            anagram_map[key].append(s)
        
        return list(anagram_map.values())
    
    @staticmethod
    def longest_consecutive(nums: List[int]) -> int:
        """最长连续序列"""
        num_set = set(nums)
        max_length = 0
        
        for num in num_set:
            # 只从序列的起始数字开始计算
            if num - 1 not in num_set:
                current_num = num
                current_length = 1
                
                while current_num + 1 in num_set:
                    current_num += 1
                    current_length += 1
                
                max_length = max(max_length, current_length)
        
        return max_length


class TradingDataStructures:
    """交易相关数据结构"""
    
    @staticmethod
    def sliding_window_maximum(nums: List[int], k: int) -> List[int]:
        """滑动窗口最大值 - 用于分析价格窗口"""
        if not nums or k == 0:
            return []
        
        result = []
        dq = deque()  # 存储索引
        
        for i in range(len(nums)):
            # 移除超出窗口的元素
            while dq and dq[0] <= i - k:
                dq.popleft()
            
            # 移除所有小于当前元素的元素
            while dq and nums[dq[-1]] < nums[i]:
                dq.pop()
            
            dq.append(i)
            
            # 当窗口大小达到k时，记录最大值
            if i >= k - 1:
                result.append(nums[dq[0]])
        
        return result
    
    @staticmethod
    def find_peak_elements(nums: List[int]) -> List[int]:
        """找到峰值元素 - 用于识别价格峰值"""
        if not nums:
            return []
        
        peaks = []
        
        for i in range(len(nums)):
            is_peak = True
            
            if i > 0 and nums[i] <= nums[i-1]:
                is_peak = False
            
            if i < len(nums) - 1 and nums[i] <= nums[i+1]:
                is_peak = False
            
            if is_peak:
                peaks.append(i)
        
        return peaks
    
    @staticmethod
    def calculate_moving_average(prices: List[float], window: int) -> List[float]:
        """计算移动平均线"""
        if not prices or window <= 0:
            return []
        
        result = []
        current_sum = sum(prices[:window])
        result.append(current_sum / window)
        
        for i in range(window, len(prices)):
            current_sum = current_sum - prices[i-window] + prices[i]
            result.append(current_sum / window)
        
        return result


def trading_examples():
    """交易场景示例"""
    print("=== 交易数据结构示例 ===")
    
    # 1. 链表操作 - 处理交易序列
    print("\n1. 链表操作:")
    trade_prices = [100, 102, 98, 105, 103]
    linked_list = LinkedList.create_from_list(trade_prices)
    print(f"原始价格序列: {trade_prices}")
    print(f"反转后: {LinkedList.to_list(LinkedList.reverse(linked_list))}")
    
    # 2. 二叉树 - 构建价格决策树
    print("\n2. 二叉树操作:")
    root = TreeNode(100)
    root.left = TreeNode(95)
    root.right = TreeNode(105)
    root.left.left = TreeNode(90)
    root.left.right = TreeNode(98)
    
    print(f"中序遍历: {BinaryTree.inorder_traversal(root)}")
    print(f"层序遍历: {BinaryTree.level_order_traversal(root)}")
    print(f"最大深度: {BinaryTree.max_depth(root)}")
    
    # 3. 图算法 - 分析股票关联
    print("\n3. 图算法:")
    graph = Graph()
    graph.add_edge(0, 1)  # 股票0影响股票1
    graph.add_edge(1, 2)
    graph.add_edge(0, 2)
    
    print(f"从股票0开始的DFS: {graph.dfs(0)}")
    print(f"从股票0开始的BFS: {graph.bfs(0)}")
    print(f"股票0到股票2的最短路径: {graph.shortest_path(0, 2)}")
    
    # 4. 堆操作 - 找最大/最小价格
    print("\n4. 堆操作:")
    prices = [100, 102, 98, 105, 103, 107, 110, 108]
    print(f"价格序列: {prices}")
    print(f"第3大价格: {Heap.find_kth_largest(prices, 3)}")
    
    # 5. 哈希表 - 快速查找
    print("\n5. 哈希表操作:")
    target_prices = [100, 102, 98, 105, 103]
    target = 203
    indices = HashTable.two_sum(target_prices, target)
    print(f"价格序列: {target_prices}")
    print(f"和为{target}的两个价格索引: {indices}")
    
    # 6. 交易专用数据结构
    print("\n6. 交易专用数据结构:")
    price_sequence = [100, 102, 98, 105, 103, 107, 110, 108, 112, 115]
    print(f"价格序列: {price_sequence}")
    
    # 滑动窗口最大值
    window_max = TradingDataStructures.sliding_window_maximum(price_sequence, 3)
    print(f"3天滑动窗口最大值: {window_max}")
    
    # 峰值检测
    peaks = TradingDataStructures.find_peak_elements(price_sequence)
    print(f"峰值位置: {peaks}")
    
    # 移动平均线
    moving_avg = TradingDataStructures.calculate_moving_average(price_sequence, 3)
    print(f"3天移动平均线: {[round(x, 2) for x in moving_avg]}")


if __name__ == "__main__":
    print("Optiver OA - 数据结构知识点")
    print("=" * 50)
    
    # 运行交易示例
    trading_examples()
    
    print("\n=== 数据结构复杂度总结 ===")
    print("链表操作:")
    print("- 插入/删除: O(1) (已知位置)")
    print("- 查找: O(n)")
    print("- 反转: O(n)")
    print("\n二叉树操作:")
    print("- 遍历: O(n)")
    print("- 查找: O(logn) (平衡树)")
    print("- 插入/删除: O(logn) (平衡树)")
    print("\n图算法:")
    print("- DFS/BFS: O(V + E)")
    print("- 最短路径: O(V + E)")
    print("\n堆操作:")
    print("- 插入: O(logn)")
    print("- 删除最小值: O(logn)")
    print("- 堆排序: O(nlogn)")
    print("\n哈希表:")
    print("- 插入/查找/删除: O(1) 平均")
