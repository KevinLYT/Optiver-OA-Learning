"""
Optiver OA 综合项目 - 高频交易系统模拟器
这是一个完整的75分钟编程题项目，模拟高频交易系统的核心功能

主要功能：
1. 订单管理和撮合
2. 实时市场数据处理
3. 风险管理和监控
4. 性能优化和并发处理
5. 数据分析和报告

技术栈：Python + 数据结构 + 算法 + 系统设计
"""

import sys
import os
import time
import random
import threading
import queue
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, deque
import heapq
import json
from datetime import datetime, timedelta

# 添加系统设计模块路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '03_system_design'))

try:
    from matching_engine import (
        Order, OrderSide, OrderType, OrderBook, 
        MatchingEngine, MarketDataProcessor, RiskManager
    )
except ImportError:
    print("警告：无法导入系统设计模块，将使用简化版本")
    
    class OrderSide(Enum):
        BUY = "BUY"
        SELL = "SELL"
    
    class OrderType(Enum):
        MARKET = "MARKET"
        LIMIT = "LIMIT"
    
    @dataclass
    class Order:
        order_id: str
        symbol: str
        side: OrderSide
        order_type: OrderType
        quantity: int
        price: float
        timestamp: float
        client_id: str


class TradingSystem:
    """高频交易系统主类"""
    
    def __init__(self):
        self.matching_engine = MatchingEngine()
        self.market_data = MarketDataProcessor()
        self.risk_manager = RiskManager()
        
        # 系统状态
        self.is_running = False
        self.start_time = None
        self.total_orders = 0
        self.total_trades = 0
        self.total_volume = 0
        
        # 性能监控
        self.performance_metrics = {
            'orders_per_second': 0,
            'trades_per_second': 0,
            'average_latency': 0,
            'max_latency': 0,
            'min_latency': float('inf')
        }
        
        # 线程安全队列
        self.order_queue = queue.Queue()
        self.trade_queue = queue.Queue()
        
        # 工作线程
        self.order_thread = None
        self.market_data_thread = None
        self.monitoring_thread = None
    
    def start_system(self):
        """启动交易系统"""
        print("🚀 启动高频交易系统...")
        
        self.is_running = True
        self.start_time = time.time()
        
        # 启动工作线程
        self.order_thread = threading.Thread(target=self._order_processor)
        self.market_data_thread = threading.Thread(target=self._market_data_processor)
        self.monitoring_thread = threading.Thread(target=self._monitoring_processor)
        
        self.order_thread.start()
        self.market_data_thread.start()
        self.monitoring_thread.start()
        
        print("✅ 系统启动完成")
    
    def stop_system(self):
        """停止交易系统"""
        print("🛑 停止高频交易系统...")
        
        self.is_running = False
        
        # 等待线程结束
        if self.order_thread:
            self.order_thread.join()
        if self.market_data_thread:
            self.market_data_thread.join()
        if self.monitoring_thread:
            self.monitoring_thread.join()
        
        print("✅ 系统停止完成")
    
    def submit_order(self, order: Order) -> bool:
        """提交订单"""
        try:
            # 风险检查
            risk_ok, risk_msg = self.risk_manager.check_order_risk(order)
            if not risk_ok:
                print(f"❌ 订单 {order.order_id} 风险检查失败: {risk_msg}")
                return False
            
            # 添加到处理队列
            self.order_queue.put(order)
            self.total_orders += 1
            
            return True
            
        except Exception as e:
            print(f"❌ 提交订单失败: {e}")
            return False
    
    def _order_processor(self):
        """订单处理线程"""
        while self.is_running:
            try:
                # 非阻塞获取订单
                order = self.order_queue.get(timeout=0.1)
                
                start_time = time.time()
                
                # 处理订单
                trades = self.matching_engine.process_order(order)
                
                # 计算延迟
                latency = time.time() - start_time
                self._update_latency_metrics(latency)
                
                # 更新统计
                self.total_trades += len(trades)
                for trade in trades:
                    self.total_volume += trade['quantity']
                
                # 将成交数据放入队列
                for trade in trades:
                    self.trade_queue.put(trade)
                
                # 更新持仓
                self._update_positions(order, trades)
                
                print(f"📊 处理订单 {order.order_id}: {len(trades)} 笔成交")
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ 订单处理错误: {e}")
    
    def _market_data_processor(self):
        """市场数据处理线程"""
        while self.is_running:
            try:
                # 非阻塞获取成交数据
                trade = self.trade_queue.get(timeout=0.1)
                
                # 处理市场数据
                self.market_data.process_trade(trade)
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ 市场数据处理错误: {e}")
    
    def _monitoring_processor(self):
        """监控线程"""
        last_update = time.time()
        last_orders = 0
        last_trades = 0
        
        while self.is_running:
            try:
                time.sleep(1)  # 每秒更新一次
                
                current_time = time.time()
                elapsed = current_time - last_update
                
                # 计算每秒处理量
                orders_delta = self.total_orders - last_orders
                trades_delta = self.total_trades - last_trades
                
                self.performance_metrics['orders_per_second'] = orders_delta / elapsed
                self.performance_metrics['trades_per_second'] = trades_delta / elapsed
                
                last_update = current_time
                last_orders = self.total_orders
                last_trades = self.total_trades
                
                # 打印性能指标
                if self.total_orders > 0:
                    print(f"📈 性能指标: {self.performance_metrics['orders_per_second']:.1f} 订单/秒, "
                          f"{self.performance_metrics['trades_per_second']:.1f} 成交/秒, "
                          f"延迟: {self.performance_metrics['average_latency']:.3f}ms")
                
            except Exception as e:
                print(f"❌ 监控错误: {e}")
    
    def _update_latency_metrics(self, latency: float):
        """更新延迟指标"""
        latency_ms = latency * 1000  # 转换为毫秒
        
        self.performance_metrics['average_latency'] = (
            (self.performance_metrics['average_latency'] * (self.total_orders - 1) + latency_ms) / self.total_orders
        )
        
        self.performance_metrics['max_latency'] = max(
            self.performance_metrics['max_latency'], latency_ms
        )
        
        self.performance_metrics['min_latency'] = min(
            self.performance_metrics['min_latency'], latency_ms
        )
    
    def _update_positions(self, order: Order, trades: List[Dict]):
        """更新持仓"""
        for trade in trades:
            self.risk_manager.update_position(
                order.client_id, order.symbol, trade['quantity'], order.side
            )
    
    def get_system_status(self) -> Dict:
        """获取系统状态"""
        return {
            'is_running': self.is_running,
            'uptime': time.time() - self.start_time if self.start_time else 0,
            'total_orders': self.total_orders,
            'total_trades': self.total_trades,
            'total_volume': self.total_volume,
            'performance_metrics': self.performance_metrics,
            'active_symbols': list(self.matching_engine.order_books.keys())
        }
    
    def get_market_summary(self, symbol: str) -> Dict:
        """获取市场摘要"""
        order_book = self.matching_engine.get_order_book(symbol)
        if not order_book:
            return {}
        
        best_bid = order_book.get_best_bid()
        best_ask = order_book.get_best_ask()
        
        return {
            'symbol': symbol,
            'best_bid': best_bid,
            'best_ask': best_ask,
            'spread': best_ask - best_bid if best_bid and best_ask else None,
            'market_depth': order_book.get_market_depth(5),
            'price_statistics': self.market_data.get_price_statistics(symbol),
            'vwap': self.market_data.calculate_vwap(symbol, 5),
            'moving_average': self.market_data.calculate_moving_average(symbol, 20)
        }


class OrderGenerator:
    """订单生成器 - 用于测试"""
    
    def __init__(self, symbols: List[str], clients: List[str]):
        self.symbols = symbols
        self.clients = clients
        self.order_counter = 0
    
    def generate_random_order(self, base_price: float = 100.0) -> Order:
        """生成随机订单"""
        self.order_counter += 1
        
        symbol = random.choice(self.symbols)
        client = random.choice(self.clients)
        side = random.choice([OrderSide.BUY, OrderSide.SELL])
        order_type = random.choice([OrderType.LIMIT, OrderType.MARKET])
        
        # 生成价格（基于基础价格 ±10%）
        price_variation = random.uniform(-0.1, 0.1)
        price = base_price * (1 + price_variation)
        
        # 生成数量
        quantity = random.randint(10, 1000)
        
        return Order(
            order_id=f"ORD_{self.order_counter:06d}",
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price if order_type == OrderType.LIMIT else 0.0,
            timestamp=time.time(),
            client_id=client
        )


class TradingSimulator:
    """交易模拟器"""
    
    def __init__(self):
        self.trading_system = TradingSystem()
        self.order_generator = OrderGenerator(
            symbols=["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN"],
            clients=["client1", "client2", "client3", "client4", "client5"]
        )
        
        # 设置风险限制
        self._setup_risk_limits()
    
    def _setup_risk_limits(self):
        """设置风险限制"""
        symbols = ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN"]
        clients = ["client1", "client2", "client3", "client4", "client5"]
        
        # 设置持仓限制
        for symbol in symbols:
            self.trading_system.risk_manager.set_position_limit(symbol, 10000)
        
        # 设置日交易量限制
        for client in clients:
            self.trading_system.risk_manager.set_daily_limit(client, 50000)
    
    def run_simulation(self, duration_seconds: int = 60, orders_per_second: int = 10):
        """运行模拟"""
        print(f"🎯 开始交易模拟: {duration_seconds}秒, {orders_per_second}订单/秒")
        
        # 启动系统
        self.trading_system.start_system()
        
        start_time = time.time()
        last_order_time = start_time
        
        try:
            while time.time() - start_time < duration_seconds:
                current_time = time.time()
                
                # 控制订单频率
                if current_time - last_order_time >= 1.0 / orders_per_second:
                    order = self.order_generator.generate_random_order()
                    self.trading_system.submit_order(order)
                    last_order_time = current_time
                
                time.sleep(0.001)  # 避免CPU占用过高
        
        except KeyboardInterrupt:
            print("\n⏹️ 用户中断模拟")
        
        finally:
            # 停止系统
            self.trading_system.stop_system()
            
            # 显示结果
            self._display_results()
    
    def _display_results(self):
        """显示模拟结果"""
        print("\n" + "="*60)
        print("📊 交易模拟结果")
        print("="*60)
        
        # 系统状态
        status = self.trading_system.get_system_status()
        print(f"⏱️  运行时间: {status['uptime']:.2f}秒")
        print(f"📋 总订单数: {status['total_orders']}")
        print(f"💰 总成交数: {status['total_trades']}")
        print(f"📦 总成交量: {status['total_volume']}")
        
        # 性能指标
        metrics = status['performance_metrics']
        print(f"\n🚀 性能指标:")
        print(f"   订单处理速度: {metrics['orders_per_second']:.1f} 订单/秒")
        print(f"   成交处理速度: {metrics['trades_per_second']:.1f} 成交/秒")
        print(f"   平均延迟: {metrics['average_latency']:.3f}ms")
        print(f"   最大延迟: {metrics['max_latency']:.3f}ms")
        print(f"   最小延迟: {metrics['min_latency']:.3f}ms")
        
        # 市场摘要
        print(f"\n📈 市场摘要:")
        for symbol in status['active_symbols']:
            summary = self.trading_system.get_market_summary(symbol)
            if summary:
                print(f"   {symbol}:")
                print(f"     最优买价: {summary['best_bid']:.2f}")
                print(f"     最优卖价: {summary['best_ask']:.2f}")
                print(f"     价差: {summary['spread']:.2f}" if summary['spread'] else "     价差: N/A")
                if summary['vwap']:
                    print(f"     VWAP: {summary['vwap']:.2f}")
                if summary['moving_average']:
                    print(f"     移动平均: {summary['moving_average']:.2f}")
        
        # 风险状态
        print(f"\n🛡️  风险状态:")
        print(f"   客户持仓: {dict(self.trading_system.risk_manager.client_positions)}")
        print(f"   日交易量: {dict(self.trading_system.risk_manager.client_daily_volume)}")


def interactive_demo():
    """交互式演示"""
    print("🎮 Optiver OA - 高频交易系统交互式演示")
    print("="*60)
    
    simulator = TradingSimulator()
    
    while True:
        print("\n请选择操作:")
        print("1. 运行交易模拟")
        print("2. 查看系统状态")
        print("3. 查看市场摘要")
        print("4. 手动提交订单")
        print("5. 退出")
        
        choice = input("\n请输入选择 (1-5): ").strip()
        
        if choice == "1":
            try:
                duration = int(input("请输入模拟时长(秒): "))
                rate = int(input("请输入订单频率(订单/秒): "))
                simulator.run_simulation(duration, rate)
            except ValueError:
                print("❌ 输入无效")
        
        elif choice == "2":
            status = simulator.trading_system.get_system_status()
            print(f"\n📊 系统状态:")
            print(f"   运行状态: {'运行中' if status['is_running'] else '已停止'}")
            print(f"   运行时间: {status['uptime']:.2f}秒")
            print(f"   总订单数: {status['total_orders']}")
            print(f"   总成交数: {status['total_trades']}")
            print(f"   活跃标的: {status['active_symbols']}")
        
        elif choice == "3":
            symbol = input("请输入标的代码 (如 AAPL): ").strip().upper()
            summary = simulator.trading_system.get_market_summary(symbol)
            if summary:
                print(f"\n📈 {symbol} 市场摘要:")
                print(f"   最优买价: {summary['best_bid']:.2f}")
                print(f"   最优卖价: {summary['best_ask']:.2f}")
                print(f"   价差: {summary['spread']:.2f}" if summary['spread'] else "   价差: N/A")
                if summary['vwap']:
                    print(f"   VWAP: {summary['vwap']:.2f}")
                if summary['moving_average']:
                    print(f"   移动平均: {summary['moving_average']:.2f}")
            else:
                print(f"❌ 未找到 {symbol} 的市场数据")
        
        elif choice == "4":
            try:
                symbol = input("标的代码: ").strip().upper()
                side = input("方向 (BUY/SELL): ").strip().upper()
                order_type = input("类型 (LIMIT/MARKET): ").strip().upper()
                quantity = int(input("数量: "))
                price = float(input("价格: ")) if order_type == "LIMIT" else 0.0
                client = input("客户ID: ").strip()
                
                order = Order(
                    order_id=f"MANUAL_{int(time.time())}",
                    symbol=symbol,
                    side=OrderSide(side),
                    order_type=OrderType(order_type),
                    quantity=quantity,
                    price=price,
                    timestamp=time.time(),
                    client_id=client
                )
                
                success = simulator.trading_system.submit_order(order)
                if success:
                    print("✅ 订单提交成功")
                else:
                    print("❌ 订单提交失败")
                    
            except Exception as e:
                print(f"❌ 输入错误: {e}")
        
        elif choice == "5":
            print("👋 再见!")
            break
        
        else:
            print("❌ 无效选择")


if __name__ == "__main__":
    print("🚀 Optiver OA - 高频交易系统模拟器")
    print("="*60)
    print("这是一个完整的75分钟编程题项目")
    print("模拟高频交易系统的核心功能")
    print("="*60)
    
    # 检查是否在交互模式
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_demo()
    else:
        # 运行快速演示
        print("\n🎯 运行快速演示...")
        simulator = TradingSimulator()
        simulator.run_simulation(duration_seconds=30, orders_per_second=5)
        
        print("\n💡 提示: 使用 --interactive 参数进入交互模式")
        print("   python trading_system.py --interactive")
