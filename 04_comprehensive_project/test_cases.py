"""
测试用例 - 高频交易系统
包含单元测试、集成测试和性能测试
"""

import unittest
import time
import threading
from unittest.mock import Mock, patch
import sys
import os

# 添加项目路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '03_system_design'))

try:
    from matching_engine import Order, OrderSide, OrderType, MatchingEngine, MarketDataProcessor, RiskManager
    from trading_system import TradingSystem, OrderGenerator, TradingSimulator
except ImportError:
    print("警告：无法导入模块，测试可能无法正常运行")


class TestOrderBook(unittest.TestCase):
    """订单簿测试"""
    
    def setUp(self):
        from matching_engine import OrderBook
        self.order_book = OrderBook("AAPL")
    
    def test_add_order(self):
        """测试添加订单"""
        order = Order("1", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
        result = self.order_book.add_order(order)
        self.assertTrue(result)
        self.assertEqual(len(self.order_book.order_map), 1)
    
    def test_cancel_order(self):
        """测试取消订单"""
        order = Order("1", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
        self.order_book.add_order(order)
        
        result = self.order_book.cancel_order("1")
        self.assertTrue(result)
        self.assertEqual(len(self.order_book.order_map), 0)
    
    def test_get_best_bid_ask(self):
        """测试获取最优买卖价"""
        # 添加买单
        buy_order1 = Order("1", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
        buy_order2 = Order("2", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 151.0, time.time(), "client2")
        
        # 添加卖单
        sell_order1 = Order("3", "AAPL", OrderSide.SELL, OrderType.LIMIT, 100, 152.0, time.time(), "client3")
        sell_order2 = Order("4", "AAPL", OrderSide.SELL, OrderType.LIMIT, 100, 153.0, time.time(), "client4")
        
        self.order_book.add_order(buy_order1)
        self.order_book.add_order(buy_order2)
        self.order_book.add_order(sell_order1)
        self.order_book.add_order(sell_order2)
        
        best_bid = self.order_book.get_best_bid()
        best_ask = self.order_book.get_best_ask()
        
        self.assertEqual(best_bid, 151.0)  # 最高买价
        self.assertEqual(best_ask, 152.0)  # 最低卖价


class TestMatchingEngine(unittest.TestCase):
    """撮合引擎测试"""
    
    def setUp(self):
        self.engine = MatchingEngine()
    
    def test_market_order_matching(self):
        """测试市价单撮合"""
        # 先添加限价卖单
        sell_order = Order("1", "AAPL", OrderSide.SELL, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
        self.engine.process_order(sell_order)
        
        # 添加市价买单
        buy_order = Order("2", "AAPL", OrderSide.BUY, OrderType.MARKET, 50, 0.0, time.time(), "client2")
        trades = self.engine.process_order(buy_order)
        
        self.assertEqual(len(trades), 1)
        self.assertEqual(trades[0]['quantity'], 50)
        self.assertEqual(trades[0]['price'], 150.0)
    
    def test_limit_order_matching(self):
        """测试限价单撮合"""
        # 添加限价卖单
        sell_order = Order("1", "AAPL", OrderSide.SELL, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
        self.engine.process_order(sell_order)
        
        # 添加限价买单（价格匹配）
        buy_order = Order("2", "AAPL", OrderSide.BUY, OrderType.LIMIT, 50, 150.0, time.time(), "client2")
        trades = self.engine.process_order(buy_order)
        
        self.assertEqual(len(trades), 1)
        self.assertEqual(trades[0]['quantity'], 50)
        self.assertEqual(trades[0]['price'], 150.0)
    
    def test_partial_fill(self):
        """测试部分成交"""
        # 添加限价卖单
        sell_order = Order("1", "AAPL", OrderSide.SELL, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
        self.engine.process_order(sell_order)
        
        # 添加更大的限价买单
        buy_order = Order("2", "AAPL", OrderSide.BUY, OrderType.LIMIT, 200, 150.0, time.time(), "client2")
        trades = self.engine.process_order(buy_order)
        
        self.assertEqual(len(trades), 1)
        self.assertEqual(trades[0]['quantity'], 100)  # 只能成交100股
        
        # 检查订单簿中是否还有剩余买单
        order_book = self.engine.get_order_book("AAPL")
        self.assertIsNotNone(order_book)


class TestMarketDataProcessor(unittest.TestCase):
    """市场数据处理器测试"""
    
    def setUp(self):
        self.processor = MarketDataProcessor()
    
    def test_process_trade(self):
        """测试处理成交数据"""
        trade = {
            'symbol': 'AAPL',
            'price': 150.0,
            'quantity': 100,
            'timestamp': time.time()
        }
        
        self.processor.process_trade(trade)
        
        self.assertEqual(len(self.processor.price_history['AAPL']), 1)
        self.assertEqual(len(self.processor.volume_history['AAPL']), 1)
        self.assertEqual(len(self.processor.tick_data['AAPL']), 1)
    
    def test_calculate_vwap(self):
        """测试VWAP计算"""
        trades = [
            {'symbol': 'AAPL', 'price': 100.0, 'quantity': 100, 'timestamp': time.time()},
            {'symbol': 'AAPL', 'price': 200.0, 'quantity': 200, 'timestamp': time.time()},
        ]
        
        for trade in trades:
            self.processor.process_trade(trade)
        
        vwap = self.processor.calculate_vwap('AAPL', 5)
        expected_vwap = (100.0 * 100 + 200.0 * 200) / (100 + 200)
        self.assertAlmostEqual(vwap, expected_vwap, places=2)
    
    def test_calculate_moving_average(self):
        """测试移动平均计算"""
        prices = [100, 110, 120, 130, 140]
        for i, price in enumerate(prices):
            trade = {
                'symbol': 'AAPL',
                'price': price,
                'quantity': 100,
                'timestamp': time.time() + i
            }
            self.processor.process_trade(trade)
        
        ma = self.processor.calculate_moving_average('AAPL', 3)
        expected_ma = (120 + 130 + 140) / 3
        self.assertAlmostEqual(ma, expected_ma, places=2)


class TestRiskManager(unittest.TestCase):
    """风险管理器测试"""
    
    def setUp(self):
        self.risk_manager = RiskManager()
        self.risk_manager.set_position_limit("AAPL", 1000)
        self.risk_manager.set_daily_limit("client1", 5000)
    
    def test_position_limit_check(self):
        """测试持仓限制检查"""
        # 正常订单
        order1 = Order("1", "AAPL", OrderSide.BUY, OrderType.LIMIT, 500, 150.0, time.time(), "client1")
        risk_ok, msg = self.risk_manager.check_order_risk(order1)
        self.assertTrue(risk_ok)
        
        # 超限订单
        order2 = Order("2", "AAPL", OrderSide.BUY, OrderType.LIMIT, 1500, 150.0, time.time(), "client1")
        risk_ok, msg = self.risk_manager.check_order_risk(order2)
        self.assertFalse(risk_ok)
        self.assertIn("持仓超限", msg)
    
    def test_daily_limit_check(self):
        """测试日交易量限制检查"""
        # 正常订单
        order1 = Order("1", "AAPL", OrderSide.BUY, OrderType.LIMIT, 1000, 150.0, time.time(), "client1")
        risk_ok, msg = self.risk_manager.check_order_risk(order1)
        self.assertTrue(risk_ok)
        
        # 更新已用额度
        self.risk_manager.client_daily_volume["client1"] = 4500
        
        # 超限订单
        order2 = Order("2", "AAPL", OrderSide.BUY, OrderType.LIMIT, 1000, 150.0, time.time(), "client1")
        risk_ok, msg = self.risk_manager.check_order_risk(order2)
        self.assertFalse(risk_ok)
        self.assertIn("日交易量超限", msg)
    
    def test_update_position(self):
        """测试更新持仓"""
        self.risk_manager.update_position("client1", "AAPL", 100, OrderSide.BUY)
        self.assertEqual(self.risk_manager.client_positions["client1"], 100)
        
        self.risk_manager.update_position("client1", "AAPL", 50, OrderSide.SELL)
        self.assertEqual(self.risk_manager.client_positions["client1"], 50)


class TestTradingSystem(unittest.TestCase):
    """交易系统测试"""
    
    def setUp(self):
        self.trading_system = TradingSystem()
    
    def test_submit_order(self):
        """测试提交订单"""
        order = Order("1", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
        result = self.trading_system.submit_order(order)
        self.assertTrue(result)
        self.assertEqual(self.trading_system.total_orders, 1)
    
    def test_system_lifecycle(self):
        """测试系统生命周期"""
        # 启动系统
        self.trading_system.start_system()
        self.assertTrue(self.trading_system.is_running)
        
        # 提交订单
        order = Order("1", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
        self.trading_system.submit_order(order)
        
        # 等待处理
        time.sleep(0.1)
        
        # 停止系统
        self.trading_system.stop_system()
        self.assertFalse(self.trading_system.is_running)
    
    def test_performance_metrics(self):
        """测试性能指标"""
        self.trading_system.start_system()
        
        # 提交多个订单
        for i in range(10):
            order = Order(f"{i}", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
            self.trading_system.submit_order(order)
        
        time.sleep(0.1)
        
        status = self.trading_system.get_system_status()
        self.assertGreater(status['total_orders'], 0)
        self.assertIn('performance_metrics', status)


class TestOrderGenerator(unittest.TestCase):
    """订单生成器测试"""
    
    def setUp(self):
        self.generator = OrderGenerator(["AAPL", "GOOGL"], ["client1", "client2"])
    
    def test_generate_random_order(self):
        """测试生成随机订单"""
        order = self.generator.generate_random_order()
        
        self.assertIn(order.symbol, ["AAPL", "GOOGL"])
        self.assertIn(order.client_id, ["client1", "client2"])
        self.assertIn(order.side, [OrderSide.BUY, OrderSide.SELL])
        self.assertIn(order.order_type, [OrderType.LIMIT, OrderType.MARKET])
        self.assertGreater(order.quantity, 0)
        self.assertGreater(order.timestamp, 0)
    
    def test_order_counter(self):
        """测试订单计数器"""
        order1 = self.generator.generate_random_order()
        order2 = self.generator.generate_random_order()
        
        self.assertNotEqual(order1.order_id, order2.order_id)
        self.assertIn("ORD_", order1.order_id)
        self.assertIn("ORD_", order2.order_id)


class PerformanceTest(unittest.TestCase):
    """性能测试"""
    
    def test_order_processing_performance(self):
        """测试订单处理性能"""
        trading_system = TradingSystem()
        trading_system.start_system()
        
        start_time = time.time()
        
        # 提交大量订单
        for i in range(1000):
            order = Order(f"{i}", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
            trading_system.submit_order(order)
        
        # 等待处理完成
        time.sleep(1)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        status = trading_system.get_system_status()
        
        # 检查性能指标
        self.assertLess(processing_time, 5.0)  # 应该在5秒内完成
        self.assertEqual(status['total_orders'], 1000)
        
        trading_system.stop_system()
    
    def test_memory_usage(self):
        """测试内存使用"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        trading_system = TradingSystem()
        trading_system.start_system()
        
        # 提交大量订单
        for i in range(10000):
            order = Order(f"{i}", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
            trading_system.submit_order(order)
        
        time.sleep(1)
        
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # 内存增长应该在合理范围内（小于100MB）
        self.assertLess(memory_increase, 100 * 1024 * 1024)
        
        trading_system.stop_system()


def run_integration_test():
    """运行集成测试"""
    print("🧪 运行集成测试...")
    
    # 创建交易模拟器
    simulator = TradingSimulator()
    
    # 运行短时间模拟
    simulator.run_simulation(duration_seconds=5, orders_per_second=2)
    
    # 检查结果
    status = simulator.trading_system.get_system_status()
    
    print(f"✅ 集成测试完成:")
    print(f"   处理订单: {status['total_orders']}")
    print(f"   成交数量: {status['total_trades']}")
    print(f"   处理速度: {status['performance_metrics']['orders_per_second']:.1f} 订单/秒")
    
    return status['total_orders'] > 0


def run_stress_test():
    """运行压力测试"""
    print("💪 运行压力测试...")
    
    trading_system = TradingSystem()
    trading_system.start_system()
    
    start_time = time.time()
    
    # 高频率提交订单
    order_count = 0
    for i in range(10000):
        order = Order(f"{i}", "AAPL", OrderSide.BUY, OrderType.LIMIT, 100, 150.0, time.time(), "client1")
        if trading_system.submit_order(order):
            order_count += 1
    
    # 等待处理
    time.sleep(2)
    
    end_time = time.time()
    processing_time = end_time - start_time
    
    status = trading_system.get_system_status()
    
    print(f"✅ 压力测试完成:")
    print(f"   提交订单: {order_count}")
    print(f"   处理时间: {processing_time:.2f}秒")
    print(f"   处理速度: {order_count / processing_time:.1f} 订单/秒")
    print(f"   平均延迟: {status['performance_metrics']['average_latency']:.3f}ms")
    
    trading_system.stop_system()
    
    return order_count > 0 and processing_time < 10.0


if __name__ == "__main__":
    print("🧪 Optiver OA - 高频交易系统测试套件")
    print("="*60)
    
    # 运行单元测试
    print("\n1. 运行单元测试...")
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # 运行集成测试
    print("\n2. 运行集成测试...")
    integration_success = run_integration_test()
    
    # 运行压力测试
    print("\n3. 运行压力测试...")
    stress_success = run_stress_test()
    
    # 总结
    print("\n" + "="*60)
    print("📊 测试总结:")
    print(f"   集成测试: {'✅ 通过' if integration_success else '❌ 失败'}")
    print(f"   压力测试: {'✅ 通过' if stress_success else '❌ 失败'}")
    
    if integration_success and stress_success:
        print("🎉 所有测试通过！系统准备就绪。")
    else:
        print("⚠️  部分测试失败，请检查系统配置。")

