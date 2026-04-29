#!/usr/bin/env python
# -*- coding: utf-8 -*-

import json
from main import ChemicalWarehouseInspectionSystem


def print_result(result, title="操作结果"):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    if result.get('success'):
        data = result.get('data', {})
        if data:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("操作成功")
    else:
        print(f"错误: {result.get('error', '未知错误')}")


def demo():
    print("=" * 60)
    print("  危化品仓库巡查系统 - 功能演示")
    print("=" * 60)
    
    system = ChemicalWarehouseInspectionSystem()
    
    print("\n[1] 创建存储点位...")
    result = system.create_storage_point('A001', '甲类仓库-1区', '东区1号库区')
    print_result(result, "创建存储点位")
    
    point_id = None
    qr_code = None
    if result.get('success'):
        point_id = result['data']['id']
        qr_code = result['data']['qr_code']
        print(f"\n新创建的点位 ID: {point_id}")
        print(f"新创建的点位 二维码: {qr_code}")
    
    print("\n[2] 添加化学品到存储点位...")
    if point_id:
        result = system.add_chemical(
            point_id=point_id,
            name='浓硫酸',
            cas_number='7664-93-9',
            hazard_level='重大',
            quantity=500.0,
            unit='L'
        )
        print_result(result, "添加化学品")
    
    print("\n[3] 查询所有存储点位...")
    result = system.get_all_storage_points()
    print_result(result, "所有存储点位列表")
    
    print("\n[4] 扫描二维码...")
    if qr_code:
        result = system.scan_qr_code(qr_code)
        print_result(result, "二维码扫描结果")
    
    print("\n[5] 开始巡查...")
    inspection_id = None
    if point_id and qr_code:
        result = system.start_inspection(point_id, '张三', qr_code)
        print_result(result, "开始巡查")
        if result.get('success'):
            inspection_id = result['data']['id']
            print(f"巡查记录 ID: {inspection_id}")
    
    print("\n[6] 添加巡查项...")
    if inspection_id:
        result = system.add_inspection_item(
            inspection_id=inspection_id,
            indicator_id=1,
            result='正常',
            value=25.0,
            notes='温度正常'
        )
        print_result(result, "添加巡查项1 - 温度检查")
        
        result = system.add_inspection_item(
            inspection_id=inspection_id,
            indicator_id=7,
            result='异常',
            value=0.15,
            notes='发现轻微泄漏痕迹'
        )
        print_result(result, "添加巡查项2 - 泄漏检查")
    
    print("\n[7] 完成巡查...")
    if inspection_id:
        result = system.complete_inspection(
            inspection_id=inspection_id,
            overall_status='异常',
            notes='发现轻微泄漏，需要进一步检查'
        )
        print_result(result, "完成巡查")
    
    print("\n[8] 登记隐患...")
    hazard_id = None
    if point_id:
        result = system.register_hazard(
            point_id=point_id,
            description='甲类仓库1区浓硫酸储罐发现轻微泄漏痕迹',
            level='较大',
            reporter='张三'
        )
        print_result(result, "登记隐患")
        if result.get('success'):
            hazard_id = result['data']['id']
            print(f"隐患记录 ID: {hazard_id}")
    
    print("\n[9] 开始整改...")
    if hazard_id:
        result = system.start_rectification(
            hazard_id=hazard_id,
            measures='1. 立即清理泄漏区域 2. 检查储罐阀门 3. 更换密封垫片',
            rectification_person='李四'
        )
        print_result(result, "开始整改")
    
    print("\n[10] 提交复查...")
    if hazard_id:
        result = system.hazard_manager.submit_for_recheck(hazard_id)
        if result:
            print(f"提交复查成功，当前状态: {result.status}")
        else:
            print("提交复查失败")
    
    print("\n[11] 复查隐患...")
    if hazard_id:
        result = system.recheck_hazard(
            hazard_id=hazard_id,
            result='合格',
            recheck_person='王五'
        )
        print_result(result, "复查隐患")
    
    print("\n[12] 泄漏阈值检测...")
    if point_id:
        result = system.check_leak_threshold(point_id, 0.25)
        print_result(result, "泄漏阈值检测 (0.25 ppm)")
        
        if result.get('alert_triggered'):
            alert_id = result['data']['id']
            print(f"预警记录 ID: {alert_id}")
            
            print("\n[13] 处理预警...")
            result = system.handle_alert(
                alert_id=alert_id,
                handled_by='赵六',
                handling_notes='已确认泄漏，正在处理中'
            )
            print_result(result, "处理预警")
    
    print("\n[14] 获取系统概览统计...")
    result = system.get_overview_statistics()
    print_result(result, "系统概览统计")
    
    print("\n[15] 查询所有隐患...")
    result = system.get_all_hazards()
    print_result(result, "所有隐患列表")
    
    print("\n[16] 查询所有预警...")
    result = system.get_all_alerts()
    print_result(result, "所有预警列表")
    
    print("\n[17] 查询所有巡查记录...")
    result = system.get_all_inspections()
    print_result(result, "所有巡查记录")
    
    print("\n" + "=" * 60)
    print("  演示完成！")
    print("=" * 60)
    print("\n系统已完整实现以下核心功能：")
    print("  ✓ 存储点位管理")
    print("  ✓ 检查指标管理（内置默认指标）")
    print("  ✓ 扫码巡检")
    print("  ✓ 隐患登记")
    print("  ✓ 整改复查（完整流程）")
    print("  ✓ 泄露预警（阈值检测）")
    print("  ✓ 巡查统计")


if __name__ == '__main__':
    demo()
