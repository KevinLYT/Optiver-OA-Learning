"""
系统设计知识点 - 订单簿、撮合引擎、市场数据
适用于Optiver OA准备

包含：订单簿设计、撮合引擎算法、市场数据处理等高频交易系统核心组件
"""

from typing import List, Dict, Optional, Tuple, NamedTuple
from collections import defaultdict, deque
import heapq
from dataclasses import dataclass
from enum import Enum
import time


class OrderSide(Enum):
    """订单方向枚举"""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(Enum):
    """订单类型枚举"""
    MARKET = "MARKET"      # 市价单
    LIMIT = "LIMIT"        # 限价单
    STOP = "STOP"          # 止损单
    STOP_LIMIT = "STOP_LIMIT"  # 止损限价单


@dataclass
class Order:
    """订单数据结构"""
    order_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: int
    price: float
    timestamp: float
    client_id: str
    
    def __lt__(self, other):
        """用于堆排序 - 价格优先，时间优先"""
        if self.price != other.price:
            return self.price < other.price
        return self.timestamp < other.timestamp


class OrderBook:
    """订单簿类 - 维护买卖订单"""
    
    def __init__(self, symbol: str):
        self.symbol = symbol
        # 买单：价格从高到低排序（最大堆）
        self.buy_orders = []  # 存储Order对象
        # 卖单：价格从低到高排序（最小堆）
        self.sell_orders = []  # 存储Order对象
        # 订单ID到订单的映射
        self.order_map = {}
    
    def add_order(self, order: Order) -> bool:
        """添加订单到订单簿"""
        if order.order_id in self.order_map:
            return False  # 订单ID已存在
        
        self.order_map[order.order_id] = order
        
        if order.side == OrderSide.BUY:
            heapq.heappush(self.buy_orders, order)
        else:
            heapq.heappush(self.sell_orders, order)
        
        return True
    
    def cancel_order(self, order_id: str) -> bool:
        """取消订单"""
        if order_id not in self.order_map:
            return False
        
        order = self.order_map[order_id]
        del self.order_map[order_id]
        
        # 从堆中移除（标记为已取消）
        order.quantity = 0
        
        return True
    
    def get_best_bid(self) -> Optional[float]:
        """获取最优买价"""
        while self.buy_orders and self.buy_orders[0].quantity == 0:
            heapq.heappop(self.buy_orders)
        
        if not self.buy_orders:
            return None
        
        return self.buy_orders[0].price
    
    def get_best_ask(self) -> Optional[float]:
        """获取最优卖价"""
        while self.sell_orders and self.sell_orders[0].quantity == 0:
            heapq.heappop(self.sell_orders)
        
        if not self.sell_orders:
            return None
        
        return self.sell_orders[0].price
    
    def get_market_depth(self, levels: int = 5) -> Dict:
        """获取市场深度"""
        # 清理已取消的订单
        self._cleanup_cancelled_orders()
        
        # 获取买单深度
        buy_depth = []
        temp_buy = []
        count = 0
        
        while self.buy_orders and count < levels:
            order = heapq.heappop(self.buy_orders)
            if order.quantity > 0:
                buy_depth.append((order.price, order.quantity))
                count += 1
            temp_buy.append(order)
        
        # 恢复买单堆
        for order in temp_buy:
            heapq.heappush(self.buy_orders, order)
        
        # 获取卖单深度
        sell_depth = []
        temp_sell = []
        count = 0
        
        while self.sell_orders and count < levels:
            order = heapq.heappop(self.sell_orders)
            if order.quantity > 0:
                sell_depth.append((order.price, order.quantity))
                count += 1
            temp_sell.append(order)
        
        # 恢复卖单堆
        for order in temp_sell:
            heapq.heappush(self.sell_orders, order)
        
        return {
            'buy': buy_depth,
            'sell': sell_depth
        }
    
    def _cleanup_cancelled_orders(self):
        """清理已取消的订单"""
        # 清理买单
        temp_buy = []
        while self.buy_orders:
            order = heapq.heappop(self.buy_orders)
            if order.quantity > 0:
                temp_buy.append(order)
        
        for order in temp_buy:
            heapq.heappush(self.buy_orders, order)
        
        # 清理卖单
        temp_sell = []
        while self.sell_orders:
            order = heapq.heappop(self.sell_orders)
            if order.quantity > 0:
                temp_sell.append(order)
        
        for order in temp_sell:
            heapq.heappush(self.sell_orders, order)


class MatchingEngine:
    """撮合引擎类 - 处理订单匹配"""
    
    def __init__(self):
        self.order_books = {}  # symbol -> OrderBook
        self.trade_history = []  # 成交记录
    
    def add_order_book(self, symbol: str):
        """添加订单簿"""
        self.order_books[symbol] = OrderBook(symbol)
    
    def process_order(self, order: Order) -> List[Dict]:
        """处理订单，返回成交记录"""
        if order.symbol not in self.order_books:
            self.add_order_book(order.symbol)
        
        order_book = self.order_books[order.symbol]
        trades = []
        
        if order.order_type == OrderType.MARKET:
            trades = self._match_market_order(order_book, order)
        elif order.order_type == OrderType.LIMIT:
            trades = self._match_limit_order(order_book, order)
        
        # 记录成交
        self.trade_history.extend(trades)
        
        return trades
    
    def _match_market_order(self, order_book: OrderBook, order: Order) -> List[Dict]:
        """处理市价单"""
        trades = []
        remaining_quantity = order.quantity
        
        if order.side == OrderSide.BUY:
            # 市价买单，与卖单匹配
            while remaining_quantity > 0 and order_book.sell_orders:
                sell_order = heapq.heappop(order_book.sell_orders)
                
                if sell_order.quantity == 0:
                    continue  # 已取消的订单
                
                trade_quantity = min(remaining_quantity, sell_order.quantity)
                trade_price = sell_order.price
                
                # 创建成交记录
                trade = {
                    'buy_order_id': order.order_id,
                    'sell_order_id': sell_order.order_id,
                    'symbol': order.symbol,
                    'quantity': trade_quantity,
                    'price': trade_price,
                    'timestamp': time.time()
                }
                trades.append(trade)
                
                # 更新订单数量
                remaining_quantity -= trade_quantity
                sell_order.quantity -= trade_quantity
                
                # 如果卖单还有剩余，放回堆中
                if sell_order.quantity > 0:
                    heapq.heappush(order_book.sell_orders, sell_order)
        
        else:  # SELL
            # 市价卖单，与买单匹配
            while remaining_quantity > 0 and order_book.buy_orders:
                buy_order = heapq.heappop(order_book.buy_orders)
                
                if buy_order.quantity == 0:
                    continue  # 已取消的订单
                
                trade_quantity = min(remaining_quantity, buy_order.quantity)
                trade_price = buy_order.price
                
                # 创建成交记录
                trade = {
                    'buy_order_id': buy_order.order_id,
                    'sell_order_id': order.order_id,
                    'symbol': order.symbol,
                    'quantity': trade_quantity,
                    'price': trade_price,
                    'timestamp': time.time()
                }
                trades.append(trade)
                
                # 更新订单数量
                remaining_quantity -= trade_quantity
                buy_order.quantity -= trade_quantity
                
                # 如果买单还有剩余，放回堆中
                if buy_order.quantity > 0:
                    heapq.heappush(order_book.buy_orders, buy_order)
        
        return trades
    
    def _match_limit_order(self, order_book: OrderBook, order: Order) -> List[Dict]:
        """处理限价单"""
        trades = []
        remaining_quantity = order.quantity
        
        if order.side == OrderSide.BUY:
            # 限价买单，与价格<=限价的卖单匹配
            while remaining_quantity > 0 and order_book.sell_orders:
                sell_order = heapq.heappop(order_book.sell_orders)
                
                if sell_order.quantity == 0:
                    continue  # 已取消的订单
                
                if sell_order.price > order.price:
                    # 价格不匹配，放回堆中
                    heapq.heappush(order_book.sell_orders, sell_order)
                    break
                
                trade_quantity = min(remaining_quantity, sell_order.quantity)
                trade_price = sell_order.price
                
                # 创建成交记录
                trade = {
                    'buy_order_id': order.order_id,
                    'sell_order_id': sell_order.order_id,
                    'symbol': order.symbol,
                    'quantity': trade_quantity,
                    'price': trade_price,
                    'timestamp': time.time()
                }
                trades.append(trade)
                
                # 更新订单数量
                remaining_quantity -= trade_quantity
                sell_order.quantity -= trade_quantity
                
                # 如果卖单还有剩余，放回堆中
                if sell_order.quantity > 0:
                    heapq.heappush(order_book.sell_orders, sell_order)
        
        else:  # SELL
            # 限价卖单，与价格>=限价的买单匹配
            while remaining_quantity > 0 and order_book.buy_orders:
                buy_order = heapq.heappop(order_book.buy_orders)
                
                if buy_order.quantity == 0:
                    continue  # 已取消的订单
                
                if buy_order.price < order.price:
                    # 价格不匹配，放回堆中
                    heapq.heappush(order_book.buy_orders, buy_order)
                    break
                
                trade_quantity = min(remaining_quantity, buy_order.quantity)
                trade_price = buy_order.price
                
                # 创建成交记录
                trade = {
                    'buy_order_id': buy_order.order_id,
                    'sell_order_id': order.order_id,
                    'symbol': order.symbol,
                    'quantity': trade_quantity,
                    'price': trade_price,
                    'timestamp': time.time()
                }
                trades.append(trade)
                
                # 更新订单数量
                remaining_quantity -= trade_quantity
                buy_order.quantity -= trade_quantity
                
                # 如果买单还有剩余，放回堆中
                if buy_order.quantity > 0:
                    heapq.heappush(order_book.buy_orders, buy_order)
        
        # 如果还有剩余数量，添加到订单簿
        if remaining_quantity > 0:
            order.quantity = remaining_quantity
            order_book.add_order(order)
        
        return trades
    
    def get_order_book(self, symbol: str) -> Optional[OrderBook]:
        """获取订单簿"""
        return self.order_books.get(symbol)
    
    def get_trade_history(self, symbol: Optional[str] = None) -> List[Dict]:
        """获取成交历史"""
        if symbol:
            return [trade for trade in self.trade_history if trade['symbol'] == symbol]
        return self.trade_history


class MarketDataProcessor:
    """市场数据处理器"""
    
    def __init__(self):
        self.price_history = defaultdict(list)  # symbol -> [(timestamp, price)]
        self.volume_history = defaultdict(list)  # symbol -> [(timestamp, volume)]
        self.tick_data = defaultdict(list)  # symbol -> [tick_data]
    
    def process_trade(self, trade: Dict):
        """处理成交数据"""
        symbol = trade['symbol']
        timestamp = trade['timestamp']
        price = trade['price']
        volume = trade['quantity']
        
        # 记录价格历史
        self.price_history[symbol].append((timestamp, price))
        
        # 记录成交量历史
        self.volume_history[symbol].append((timestamp, volume))
        
        # 记录tick数据
        tick = {
            'timestamp': timestamp,
            'price': price,
            'volume': volume,
            'side': 'BUY' if trade.get('buy_order_id') else 'SELL'
        }
        self.tick_data[symbol].append(tick)
    
    def calculate_vwap(self, symbol: str, window_minutes: int = 5) -> Optional[float]:
        """计算VWAP（成交量加权平均价格）"""
        if symbol not in self.tick_data:
            return None
        
        current_time = time.time()
        window_start = current_time - (window_minutes * 60)
        
        # 过滤时间窗口内的数据
        recent_ticks = [
            tick for tick in self.tick_data[symbol]
            if tick['timestamp'] >= window_start
        ]
        
        if not recent_ticks:
            return None
        
        total_value = sum(tick['price'] * tick['volume'] for tick in recent_ticks)
        total_volume = sum(tick['volume'] for tick in recent_ticks)
        
        if total_volume == 0:
            return None
        
        return total_value / total_volume
    
    def calculate_moving_average(self, symbol: str, window_size: int = 20) -> Optional[float]:
        """计算移动平均价格"""
        if symbol not in self.price_history:
            return None
        
        prices = self.price_history[symbol]
        if len(prices) < window_size:
            return None
        
        recent_prices = [price for _, price in prices[-window_size:]]
        return sum(recent_prices) / len(recent_prices)
    
    def detect_price_spike(self, symbol: str, threshold: float = 0.05) -> bool:
        """检测价格异常波动"""
        if symbol not in self.price_history:
            return False
        
        prices = self.price_history[symbol]
        if len(prices) < 2:
            return False
        
        current_price = prices[-1][1]
        previous_price = prices[-2][1]
        
        price_change = abs(current_price - previous_price) / previous_price
        
        return price_change > threshold
    
    def get_price_statistics(self, symbol: str) -> Dict:
        """获取价格统计信息"""
        if symbol not in self.price_history:
            return {}
        
        prices = [price for _, price in self.price_history[symbol]]
        
        if not prices:
            return {}
        
        return {
            'current_price': prices[-1],
            'min_price': min(prices),
            'max_price': max(prices),
            'avg_price': sum(prices) / len(prices),
            'price_count': len(prices)
        }


class RiskManager:
    """风险管理器"""
    
    def __init__(self):
        self.position_limits = {}  # symbol -> max_position
        self.daily_limits = {}  # client_id -> max_daily_volume
        self.client_positions = defaultdict(int)  # client_id -> current_position
        self.client_daily_volume = defaultdict(int)  # client_id -> daily_volume
    
    def set_position_limit(self, symbol: str, max_position: int):
        """设置持仓限制"""
        self.position_limits[symbol] = max_position
    
    def set_daily_limit(self, client_id: str, max_volume: int):
        """设置日交易量限制"""
        self.daily_limits[client_id] = max_volume
    
    def check_order_risk(self, order: Order) -> Tuple[bool, str]:
        """检查订单风险"""
        # 检查持仓限制
        if order.symbol in self.position_limits:
            current_position = self.client_positions[order.client_id]
            if order.side == OrderSide.BUY:
                new_position = current_position + order.quantity
            else:
                new_position = current_position - order.quantity
            
            if abs(new_position) > self.position_limits[order.symbol]:
                return False, f"持仓超限: {new_position} > {self.position_limits[order.symbol]}"
        
        # 检查日交易量限制
        if order.client_id in self.daily_limits:
            current_volume = self.client_daily_volume[order.client_id]
            if current_volume + order.quantity > self.daily_limits[order.client_id]:
                return False, f"日交易量超限: {current_volume + order.quantity} > {self.daily_limits[order.client_id]}"
        
        return True, "风险检查通过"
    
    def update_position(self, client_id: str, symbol: str, quantity: int, side: OrderSide):
        """更新持仓"""
        if side == OrderSide.BUY:
            self.client_positions[client_id] += quantity
        else:
            self.client_positions[client_id] -= quantity
        
        self.client_daily_volume[client_id] += quantity


def system_design_demo():
    """系统设计演示"""
    print("=== 高频交易系统设计演示 ===")
    
    # 1. 创建撮合引擎
    engine = MatchingEngine()
    
    # 2. 创建市场数据处理器
    market_data = MarketDataProcessor()
    
    # 3. 创建风险管理器
    risk_manager = RiskManager()
    risk_manager.set_position_limit("AAPL", 1000)
    risk_manager.set_daily_limit("client1", 5000)
    
    # 4. 创建订单
    orders = [
        Order("1", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 150.0, time.time(), "client1"),
        Order("2", "AAPL", OrderSide.SELL, OrderType.LIMIT, 50, 151.0, time.time(), "client2"),
        Order("3", "AAPL", OrderSide.BUY, OrderType.MARKET, 200, 0.0, time.time(), "client1"),
        Order("4", "AAPL", OrderSide.SELL, OrderType.LIMIT, 150, 149.0, time.time(), "client3"),
    ]
    
    print("\n1. 处理订单:")
    for order in orders:
        # 风险检查
        risk_ok, risk_msg = risk_manager.check_order_risk(order)
        print(f"订单 {order.order_id}: {risk_msg}")
        
        if risk_ok:
            # 处理订单
            trades = engine.process_order(order)
            
            # 处理成交数据
            for trade in trades:
                market_data.process_trade(trade)
                print(f"成交: {trade['symbol']} {trade['quantity']}股 @ {trade['price']}")
            
            # 更新持仓
            if trades:
                for trade in trades:
                    if order.side == OrderSide.BUY:
                        risk_manager.update_position(order.client_id, order.symbol, trade['quantity'], OrderSide.BUY)
                    else:
                        risk_manager.update_position(order.client_id, order.symbol, trade['quantity'], OrderSide.SELL)
    
    # 5. 显示订单簿
    print("\n2. 订单簿状态:")
    order_book = engine.get_order_book("AAPL")
    if order_book:
        depth = order_book.get_market_depth(3)
        print("买单深度:")
        for price, qty in depth['buy']:
            print(f"  {price}: {qty}")
        print("卖单深度:")
        for price, qty in depth['sell']:
            print(f"  {price}: {qty}")
    
    # 6. 市场数据分析
    print("\n3. 市场数据分析:")
    vwap = market_data.calculate_vwap("AAPL", 5)
    ma = market_data.calculate_moving_average("AAPL", 5)
    stats = market_data.get_price_statistics("AAPL")
    
    print(f"VWAP (5分钟): {vwap:.2f}" if vwap else "VWAP: 无数据")
    print(f"移动平均 (5期): {ma:.2f}" if ma else "移动平均: 无数据")
    print(f"价格统计: {stats}")
    
    # 7. 风险监控
    print("\n4. 风险监控:")
    spike_detected = market_data.detect_price_spike("AAPL", 0.1)
    print(f"价格异常波动检测: {'是' if spike_detected else '否'}")
    
    print(f"客户持仓: {dict(risk_manager.client_positions)}")
    print(f"日交易量: {dict(risk_manager.client_daily_volume)}")


if __name__ == "__main__":
    print("Optiver OA - 系统设计知识点")
    print("=" * 50)
    
    # 运行系统设计演示
    system_design_demo()
    
    print("\n=== 系统设计要点总结 ===")
    print("1. 订单簿设计:")
    print("   - 使用堆维护价格优先、时间优先")
    print("   - 买单用最大堆，卖单用最小堆")
    print("   - 支持订单取消和修改")
    print("\n2. 撮合引擎:")
    print("   - 价格优先、时间优先原则")
    print("   - 支持市价单和限价单")
    print("   - 实时成交记录")
    print("\n3. 市场数据处理:")
    print("   - VWAP计算")
    print("   - 移动平均线")
    print("   - 异常波动检测")
    print("\n4. 风险管理:")
    print("   - 持仓限制")
    print("   - 日交易量限制")
    print("   - 实时风险监控")
