"""
运行演示 - 高频交易系统
提供多种运行模式和演示场景
"""

import sys
import os
import time
import argparse
from typing import List, Dict

# 添加项目路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '03_system_design'))

try:
    from trading_system import TradingSystem, OrderGenerator, TradingSimulator
    from matching_engine import Order, OrderSide, OrderType
except ImportError:
    print("❌ 无法导入必要模块，请检查文件路径")
    sys.exit(1)


def quick_demo():
    """快速演示 - 30秒模拟"""
    print("🚀 快速演示 - 30秒交易模拟")
    print("="*50)
    
    simulator = TradingSimulator()
    simulator.run_simulation(duration_seconds=30, orders_per_second=5)
    
    print("\n💡 提示:")
    print("   - 使用 'python run_demo.py --interactive' 进入交互模式")
    print("   - 使用 'python run_demo.py --stress' 运行压力测试")
    print("   - 使用 'python run_demo.py --test' 运行测试套件")


def interactive_demo():
    """交互式演示"""
    print("🎮 交互式演示模式")
    print("="*50)
    
    simulator = TradingSimulator()
    
    while True:
        print("\n📋 请选择操作:")
        print("1. 🏃 运行交易模拟")
        print("2. 📊 查看系统状态")
        print("3. 📈 查看市场摘要")
        print("4. 📝 手动提交订单")
        print("5. 🧪 运行测试")
        print("6. 📚 查看帮助")
        print("7. 🚪 退出")
        
        try:
            choice = input("\n请输入选择 (1-7): ").strip()
            
            if choice == "1":
                run_simulation_menu(simulator)
            elif choice == "2":
                show_system_status(simulator)
            elif choice == "3":
                show_market_summary(simulator)
            elif choice == "4":
                manual_order_submission(simulator)
            elif choice == "5":
                run_tests()
            elif choice == "6":
                show_help()
            elif choice == "7":
                print("👋 感谢使用！再见！")
                break
            else:
                print("❌ 无效选择，请输入 1-7")
                
        except KeyboardInterrupt:
            print("\n\n👋 用户中断，再见！")
            break
        except Exception as e:
            print(f"❌ 发生错误: {e}")


def run_simulation_menu(simulator: TradingSimulator):
    """运行模拟菜单"""
    print("\n🏃 交易模拟设置")
    print("-" * 30)
    
    try:
        duration = int(input("模拟时长(秒) [默认: 60]: ") or "60")
        rate = int(input("订单频率(订单/秒) [默认: 10]: ") or "10")
        
        if duration <= 0 or rate <= 0:
            print("❌ 时长和频率必须大于0")
            return
        
        if duration > 300:
            confirm = input(f"⚠️  模拟时长 {duration} 秒较长，确认继续？(y/N): ")
            if confirm.lower() != 'y':
                return
        
        print(f"\n🎯 开始模拟: {duration}秒, {rate}订单/秒")
        simulator.run_simulation(duration, rate)
        
    except ValueError:
        print("❌ 输入无效，请输入数字")
    except Exception as e:
        print(f"❌ 模拟失败: {e}")


def show_system_status(simulator: TradingSimulator):
    """显示系统状态"""
    print("\n📊 系统状态")
    print("-" * 30)
    
    status = simulator.trading_system.get_system_status()
    
    print(f"运行状态: {'🟢 运行中' if status['is_running'] else '🔴 已停止'}")
    print(f"运行时间: {status['uptime']:.2f}秒")
    print(f"总订单数: {status['total_orders']:,}")
    print(f"总成交数: {status['total_trades']:,}")
    print(f"总成交量: {status['total_volume']:,}")
    print(f"活跃标的: {', '.join(status['active_symbols']) if status['active_symbols'] else '无'}")
    
    metrics = status['performance_metrics']
    print(f"\n🚀 性能指标:")
    print(f"   订单处理速度: {metrics['orders_per_second']:.1f} 订单/秒")
    print(f"   成交处理速度: {metrics['trades_per_second']:.1f} 成交/秒")
    print(f"   平均延迟: {metrics['average_latency']:.3f}ms")
    print(f"   最大延迟: {metrics['max_latency']:.3f}ms")
    print(f"   最小延迟: {metrics['min_latency']:.3f}ms")


def show_market_summary(simulator: TradingSimulator):
    """显示市场摘要"""
    print("\n📈 市场摘要")
    print("-" * 30)
    
    symbol = input("请输入标的代码 (如 AAPL, GOOGL, MSFT): ").strip().upper()
    
    if not symbol:
        print("❌ 请输入有效的标的代码")
        return
    
    summary = simulator.trading_system.get_market_summary(symbol)
    
    if not summary:
        print(f"❌ 未找到 {symbol} 的市场数据")
        return
    
    print(f"\n📊 {symbol} 市场数据:")
    print(f"   最优买价: {summary['best_bid']:.2f}" if summary['best_bid'] else "   最优买价: N/A")
    print(f"   最优卖价: {summary['best_ask']:.2f}" if summary['best_ask'] else "   最优卖价: N/A")
    print(f"   价差: {summary['spread']:.2f}" if summary['spread'] else "   价差: N/A")
    
    if summary['vwap']:
        print(f"   VWAP (5分钟): {summary['vwap']:.2f}")
    if summary['moving_average']:
        print(f"   移动平均 (20期): {summary['moving_average']:.2f}")
    
    stats = summary['price_statistics']
    if stats:
        print(f"\n📈 价格统计:")
        print(f"   当前价格: {stats['current_price']:.2f}")
        print(f"   最低价格: {stats['min_price']:.2f}")
        print(f"   最高价格: {stats['max_price']:.2f}")
        print(f"   平均价格: {stats['avg_price']:.2f}")
        print(f"   价格数量: {stats['price_count']}")
    
    depth = summary['market_depth']
    if depth['buy'] or depth['sell']:
        print(f"\n📋 市场深度:")
        print("   买单:")
        for price, qty in depth['buy'][:3]:
            print(f"     {price:.2f}: {qty}")
        print("   卖单:")
        for price, qty in depth['sell'][:3]:
            print(f"     {price:.2f}: {qty}")


def manual_order_submission(simulator: TradingSimulator):
    """手动提交订单"""
    print("\n📝 手动提交订单")
    print("-" * 30)
    
    try:
        symbol = input("标的代码: ").strip().upper()
        if not symbol:
            print("❌ 请输入标的代码")
            return
        
        side = input("方向 (BUY/SELL): ").strip().upper()
        if side not in ['BUY', 'SELL']:
            print("❌ 方向必须是 BUY 或 SELL")
            return
        
        order_type = input("类型 (LIMIT/MARKET): ").strip().upper()
        if order_type not in ['LIMIT', 'MARKET']:
            print("❌ 类型必须是 LIMIT 或 MARKET")
            return
        
        quantity = int(input("数量: "))
        if quantity <= 0:
            print("❌ 数量必须大于0")
            return
        
        price = 0.0
        if order_type == "LIMIT":
            price = float(input("价格: "))
            if price <= 0:
                print("❌ 价格必须大于0")
                return
        
        client = input("客户ID [默认: client1]: ").strip() or "client1"
        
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
        
        print(f"\n📋 订单详情:")
        print(f"   订单ID: {order.order_id}")
        print(f"   标的: {order.symbol}")
        print(f"   方向: {order.side.value}")
        print(f"   类型: {order.order_type.value}")
        print(f"   数量: {order.quantity}")
        print(f"   价格: {order.price if order.price > 0 else '市价'}")
        print(f"   客户: {order.client_id}")
        
        confirm = input("\n确认提交订单？(y/N): ")
        if confirm.lower() != 'y':
            print("❌ 订单已取消")
            return
        
        success = simulator.trading_system.submit_order(order)
        if success:
            print("✅ 订单提交成功")
        else:
            print("❌ 订单提交失败")
            
    except ValueError:
        print("❌ 输入格式错误")
    except Exception as e:
        print(f"❌ 提交失败: {e}")


def run_tests():
    """运行测试"""
    print("\n🧪 运行测试套件")
    print("-" * 30)
    
    try:
        import subprocess
        result = subprocess.run([sys.executable, "test_cases.py"], 
                              capture_output=True, text=True, timeout=60)
        
        print("测试输出:")
        print(result.stdout)
        
        if result.stderr:
            print("错误输出:")
            print(result.stderr)
        
        if result.returncode == 0:
            print("✅ 测试完成")
        else:
            print("❌ 测试失败")
            
    except subprocess.TimeoutExpired:
        print("⏰ 测试超时")
    except Exception as e:
        print(f"❌ 运行测试失败: {e}")


def show_help():
    """显示帮助信息"""
    print("\n📚 帮助信息")
    print("="*50)
    
    print("🎯 系统功能:")
    print("   • 高频交易系统模拟")
    print("   • 订单簿管理和撮合")
    print("   • 实时市场数据处理")
    print("   • 风险管理和监控")
    print("   • 性能分析和报告")
    
    print("\n📋 操作说明:")
    print("   1. 运行交易模拟 - 自动生成订单进行模拟")
    print("   2. 查看系统状态 - 显示系统运行状态和性能指标")
    print("   3. 查看市场摘要 - 查看特定标的的市场数据")
    print("   4. 手动提交订单 - 手动创建和提交订单")
    print("   5. 运行测试 - 执行测试套件")
    
    print("\n💡 使用技巧:")
    print("   • 建议先运行短时间模拟熟悉系统")
    print("   • 可以同时查看多个标的的市场数据")
    print("   • 系统支持市价单和限价单")
    print("   • 所有操作都有风险检查")
    
    print("\n🔧 技术特性:")
    print("   • 多线程并发处理")
    print("   • 实时性能监控")
    print("   • 内存优化设计")
    print("   • 异常处理机制")


def stress_test():
    """压力测试"""
    print("💪 压力测试模式")
    print("="*50)
    
    print("⚠️  警告: 压力测试会消耗大量系统资源")
    confirm = input("确认运行压力测试？(y/N): ")
    if confirm.lower() != 'y':
        print("❌ 压力测试已取消")
        return
    
    simulator = TradingSimulator()
    
    print("\n🚀 开始压力测试...")
    start_time = time.time()
    
    # 启动系统
    simulator.trading_system.start_system()
    
    # 高频率提交订单
    order_count = 0
    for i in range(50000):  # 5万订单
        order = simulator.order_generator.generate_random_order()
        if simulator.trading_system.submit_order(order):
            order_count += 1
        
        if i % 10000 == 0:
            print(f"   已提交 {i} 订单...")
    
    # 等待处理
    print("   等待处理完成...")
    time.sleep(5)
    
    end_time = time.time()
    processing_time = end_time - start_time
    
    # 停止系统
    simulator.trading_system.stop_system()
    
    # 显示结果
    status = simulator.trading_system.get_system_status()
    
    print(f"\n📊 压力测试结果:")
    print(f"   提交订单: {order_count:,}")
    print(f"   处理时间: {processing_time:.2f}秒")
    print(f"   处理速度: {order_count / processing_time:.1f} 订单/秒")
    print(f"   总成交数: {status['total_trades']:,}")
    print(f"   平均延迟: {status['performance_metrics']['average_latency']:.3f}ms")
    print(f"   最大延迟: {status['performance_metrics']['max_latency']:.3f}ms")
    
    if order_count / processing_time > 1000:
        print("🎉 压力测试通过！系统性能优秀")
    elif order_count / processing_time > 500:
        print("✅ 压力测试通过！系统性能良好")
    else:
        print("⚠️  压力测试完成，但性能有待优化")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Optiver OA - 高频交易系统演示')
    parser.add_argument('--interactive', '-i', action='store_true', 
                       help='进入交互模式')
    parser.add_argument('--stress', '-s', action='store_true', 
                       help='运行压力测试')
    parser.add_argument('--test', '-t', action='store_true', 
                       help='运行测试套件')
    parser.add_argument('--help-extended', action='store_true', 
                       help='显示详细帮助')
    
    args = parser.parse_args()
    
    print("Optiver OA - 高频交易系统演示")
    print("="*60)
    print("这是一个完整的75分钟编程题项目")
    print("模拟高频交易系统的核心功能")
    print("="*60)
    
    if args.help_extended:
        show_help()
    elif args.test:
        run_tests()
    elif args.stress:
        stress_test()
    elif args.interactive:
        interactive_demo()
    else:
        quick_demo()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n用户中断，程序退出")
    except Exception as e:
        print(f"\n程序异常: {e}")
        sys.exit(1)
