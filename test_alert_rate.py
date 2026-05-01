#!/usr/bin/env python
# -*- coding: utf-8 -*-

import json
import os

script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

# 删除旧数据库确保测试环境干净
db_path = os.path.join(script_dir, 'chemical_warehouse.db')
if os.path.exists(db_path):
    os.remove(db_path)
    print(f"已删除旧数据库: {db_path}")

from main import ChemicalWarehouseInspectionSystem


def print_result(result, title="操作结果"):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}")
    if result.get('success'):
        data = result.get('data', {})
        if data:
            print(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True))
        else:
            print("操作成功")
    else:
        print(f"❌ 失败: {result.get('error', '未知错误')}")


def test_alert_rate():
    print("=" * 70)
    print("  泄漏预警功能演示 - 泄漏预警率统计")
    print("=" * 70)
    print("\n本演示将展示：")
    print("  1. 创建存储点位")
    print("  2. 模拟多次泄漏检测")
    print("  3. 触发不同等级的预警")
    print("  4. 统计预警率和处理情况")
    print("=" * 70)
    
    system = ChemicalWarehouseInspectionSystem()
    
    # Step 1: 创建存储点位
    print("\n【Step 1】创建存储点位")
    result = system.create_storage_point('LEAK-001', '泄漏检测区-A', '西区储罐区')
    if result.get('success'):
        point_id = result['data']['id']
        print(f"✓ 创建存储点位成功，ID: {point_id}")
    else:
        print(f"✗ 创建存储点位失败: {result.get('error')}")
        return
    
    # Step 2: 模拟泄漏检测数据
    print("\n【Step 2】模拟泄漏检测数据")
    print("正在模拟多次泄漏检测...")
    
    leak_values = [0.03, 0.05, 0.08, 0.12, 0.18, 0.25, 0.30, 0.04, 0.09, 0.15]
    alert_count = 0
    non_alert_count = 0
    
    for i, value in enumerate(leak_values, 1):
        print(f"  检测 #{i}: 浓度 = {value} ppm")
        result = system.check_leak_threshold(point_id, value)
        if result.get('alert_triggered'):
            alert_count += 1
            level = result['data']['level']
            print(f"     → 🔴 触发预警！等级: {level}")
        else:
            non_alert_count += 1
            print(f"     → ✅ 正常")
    
    print(f"\n检测完成！")
    print(f"  总检测次数: {len(leak_values)}")
    print(f"  触发预警次数: {alert_count}")
    print(f"  正常次数: {non_alert_count}")
    print(f"  泄漏预警率: {alert_count / len(leak_values) * 100:.1f}%")
    
    # Step 3: 查看所有预警记录
    print("\n【Step 3】查看所有预警记录")
    result = system.get_all_alerts()
    print_result(result, "预警记录列表")
    
    # Step 4: 获取预警统计信息
    print("\n【Step 4】预警统计分析")
    result = system.get_overview_statistics()
    print_result(result, "系统概览统计")
    
    if result.get('success'):
        stats = result['data']
        print("\n📊 关键指标统计:")
        print(f"  ├─ 总预警数: {stats.get('total_alerts', 0)}")
        print(f"  ├─ 未处理预警: {stats.get('unhandled_alerts', 0)}")
        print(f"  ├─ 预警处理率: {stats.get('alert_resolution_rate', 0):.1f}%")
        print(f"  └─ 总巡查数: {stats.get('total_inspections', 0)}")
    
    # Step 5: 处理部分预警
    print("\n【Step 5】处理预警")
    result = system.get_all_alerts(status='未处理')
    if result.get('success'):
        alerts = result.get('data', [])
        if alerts:
            print(f"找到 {len(alerts)} 条未处理预警，处理前2条...")
            
            for alert in alerts[:2]:
                alert_id = alert['id']
                result = system.handle_alert(alert_id, '安全员张三', '已确认，正在处理中')
                if result.get('success'):
                    print(f"✓ 处理预警 ID={alert_id}，状态: {result['data']['status']}")
    
    # Step 6: 再次查看预警统计
    print("\n【Step 6】处理后的预警统计")
    result = system.get_overview_statistics()
    if result.get('success'):
        stats = result['data']
        print("\n📊 处理后的关键指标:")
        print(f"  ├─ 总预警数: {stats.get('total_alerts', 0)}")
        print(f"  ├─ 未处理预警: {stats.get('unhandled_alerts', 0)}")
        print(f"  └─ 预警处理率: {stats.get('alert_resolution_rate', 0):.1f}%")
    
    # Step 7: 获取详细的预警统计
    print("\n【Step 7】详细预警统计")
    from alert_manager import AlertManager
    alert_manager = AlertManager()
    detailed_stats = alert_manager.get_alert_statistics()
    print("详细预警统计信息:")
    print(json.dumps(detailed_stats, ensure_ascii=False, indent=2))
    
    print("\n" + "=" * 70)
    print("  泄漏预警功能演示完成！")
    print("=" * 70)
    print("\n📋 泄漏预警率统计报告:")
    total_alerts = detailed_stats.get('total', 0)
    processed_alerts = detailed_stats['by_status'].get('已处理', 0)
    resolution_rate = (processed_alerts / total_alerts * 100) if total_alerts > 0 else 0
    
    print(f"  • 检测次数: {len(leak_values)}")
    print(f"  • 预警触发: {alert_count} 次")
    print(f"  • 泄漏预警率: {alert_count / len(leak_values) * 100:.1f}%")
    print(f"  • 预警等级分布:")
    print(f"    - 低等级: {detailed_stats['by_level'].get('低', 0)}")
    print(f"    - 中等级: {detailed_stats['by_level'].get('中', 0)}")
    print(f"    - 高等级: {detailed_stats['by_level'].get('高', 0)}")
    print(f"  • 预警处理率: {resolution_rate:.1f}%")


if __name__ == '__main__':
    test_alert_rate()
