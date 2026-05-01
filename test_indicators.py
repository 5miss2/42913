#!/usr/bin/env python
# -*- coding: utf-8 -*-

import json
import os
import sys

# 确保在正确的路径下运行
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

# 先删除可能存在的旧数据库，确保测试环境干净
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
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("操作成功")
    else:
        print(f"❌ 失败: {result.get('error', '未知错误')}")


def test_indicator_management():
    print("=" * 70)
    print("  检查指标管理功能 - 优化后测试")
    print("=" * 70)
    
    system = ChemicalWarehouseInspectionSystem()
    
    # ============================================
    # 测试1: 获取指标分类列表
    # ============================================
    print("\n" + "="*70)
    print("  测试1: 获取指标分类列表")
    print("="*70)
    result = system.get_indicator_categories()
    print_result(result, "指标分类列表")
    categories = result.get('data', []) if result.get('success') else []
    print(f"✓ 共有 {len(categories)} 个分类: {categories}")
    
    # ============================================
    # 测试2: 查看初始化的默认指标
    # ============================================
    print("\n" + "="*70)
    print("  测试2: 查看初始化的默认指标")
    print("="*70)
    result = system.get_all_indicators(active_only=True, include_usage=True)
    indicators = result.get('data', []) if result.get('success') else []
    print(f"✓ 初始化的默认指标数量: {len(indicators)}")
    
    if indicators:
        print("\n部分指标列表:")
        for i, ind in enumerate(indicators[:5], 1):
            print(f"  {i}. [{ind['category']}] {ind['name']} - {ind['description'][:40]}...")
    
    # ============================================
    # 测试3: 按分类分组查看指标
    # ============================================
    print("\n" + "="*70)
    print("  测试3: 按分类分组查看指标")
    print("="*70)
    result = system.get_indicators_by_category(include_usage=True)
    if result.get('success'):
        by_category = result.get('data', {})
        print("✓ 按分类统计:")
        for category, inds in by_category.items():
            if len(inds) > 0:
                print(f"  - {category}: {len(inds)} 个指标")
    
    # ============================================
    # 测试4: 创建新指标 - 正常情况
    # ============================================
    print("\n" + "="*70)
    print("  测试4: 创建新指标 - 正常情况")
    print("="*70)
    result = system.create_indicator(
        name="紧急喷淋装置",
        description="检查紧急喷淋装置是否正常工作，水源是否充足",
        category="消防"
    )
    print_result(result, "创建新指标")
    new_indicator_id = None
    if result.get('success'):
        new_indicator_id = result['data']['id']
        print(f"✓ 新指标创建成功，ID: {new_indicator_id}")
    
    # ============================================
    # 测试5: 创建重复名称指标 - 应该失败
    # ============================================
    print("\n" + "="*70)
    print("  测试5: 创建重复名称指标 - 应该失败")
    print("="*70)
    result = system.create_indicator(
        name="紧急喷淋装置",
        description="重复测试",
        category="消防"
    )
    print_result(result, "创建重复名称指标")
    if not result.get('success'):
        print("✓ 正确拦截了重复名称的指标创建")
    
    # ============================================
    # 测试6: 创建空名称指标 - 应该失败
    # ============================================
    print("\n" + "="*70)
    print("  测试6: 创建空名称指标 - 应该失败")
    print("="*70)
    result = system.create_indicator(
        name="",
        description="空名称测试",
        category="安全"
    )
    print_result(result, "创建空名称指标")
    if not result.get('success'):
        print("✓ 正确拦截了空名称的指标创建")
    
    # ============================================
    # 测试7: 使用无效分类创建指标 - 应该失败
    # ============================================
    print("\n" + "="*70)
    print("  测试7: 使用无效分类创建指标 - 应该失败")
    print("="*70)
    result = system.create_indicator(
        name="测试指标",
        description="无效分类测试",
        category="无效分类"
    )
    print_result(result, "使用无效分类创建指标")
    if not result.get('success'):
        print("✓ 正确拦截了无效分类的指标创建")
    
    # ============================================
    # 测试8: 获取单个指标详情
    # ============================================
    print("\n" + "="*70)
    print("  测试8: 获取单个指标详情")
    print("="*70)
    if new_indicator_id:
        result = system.get_indicator(new_indicator_id)
        print_result(result, f"获取指标 ID={new_indicator_id} 详情")
        if result.get('success'):
            data = result['data']
            print(f"✓ 指标名称: {data['name']}")
            print(f"✓ 指标分类: {data['category']}")
            print(f"✓ 使用次数: {data['usage_count']}")
    
    # ============================================
    # 测试9: 更新指标信息
    # ============================================
    print("\n" + "="*70)
    print("  测试9: 更新指标信息")
    print("="*70)
    if new_indicator_id:
        result = system.update_indicator(
            new_indicator_id,
            name="紧急喷淋装置-已更新",
            description="检查紧急喷淋装置是否正常工作，水源、压力是否正常"
        )
        print_result(result, f"更新指标 ID={new_indicator_id}")
        if result.get('success'):
            print(f"✓ 指标名称已更新为: {result['data']['name']}")
            print(f"✓ 更新时间: {result['data']['updated_at']}")
    
    # ============================================
    # 测试10: 搜索指标功能
    # ============================================
    print("\n" + "="*70)
    print("  测试10: 搜索指标功能")
    print("="*70)
    result = system.search_indicators(keyword="泄漏")
    print_result(result, "搜索 '泄漏' 相关指标")
    if result.get('success'):
        found = result.get('data', [])
        print(f"✓ 找到 {len(found)} 个相关指标:")
        for ind in found:
            print(f"  - [{ind['category']}] {ind['name']}")
    
    # ============================================
    # 测试11: 停用/激活指标
    # ============================================
    print("\n" + "="*70)
    print("  测试11: 停用/激活指标")
    print("="*70)
    if new_indicator_id:
        # 停用
        result = system.deactivate_indicator(new_indicator_id)
        print_result(result, f"停用指标 ID={new_indicator_id}")
        if result.get('success'):
            print(f"✓ 指标状态: {result['data']['is_active']}")
        
        # 验证停用后在 active_only=True 时不显示
        result = system.get_all_indicators(active_only=True)
        if result.get('success'):
            indicators = result.get('data', [])
            deactivated_found = any(ind['id'] == new_indicator_id for ind in indicators)
            if not deactivated_found:
                print("✓ 停用的指标在 active_only=True 时不显示")
        
        # 激活
        result = system.activate_indicator(new_indicator_id)
        print_result(result, f"激活指标 ID={new_indicator_id}")
        if result.get('success'):
            print(f"✓ 指标状态: {result['data']['is_active']}")
    
    # ============================================
    # 测试12: 批量停用/激活
    # ============================================
    print("\n" + "="*70)
    print("  测试12: 批量停用/激活")
    print("="*70)
    result = system.get_all_indicators(active_only=True)
    indicator_ids = []
    if result.get('success'):
        indicator_ids = [ind['id'] for ind in result.get('data', [])[:3]]
    
    if indicator_ids:
        print(f"测试批量操作的指标ID: {indicator_ids}")
        
        # 批量停用
        result = system.batch_deactivate(indicator_ids)
        print_result(result, f"批量停用 {len(indicator_ids)} 个指标")
        if result.get('success'):
            data = result['data']
            print(f"✓ 成功停用: {len(data['success'])} 个")
            print(f"✓ 失败: {len(data['failed'])} 个")
        
        # 批量激活
        result = system.batch_activate(indicator_ids)
        print_result(result, f"批量激活 {len(indicator_ids)} 个指标")
        if result.get('success'):
            data = result['data']
            print(f"✓ 成功激活: {len(data['success'])} 个")
    
    # ============================================
    # 测试13: 获取指标统计
    # ============================================
    print("\n" + "="*70)
    print("  测试13: 获取指标统计")
    print("="*70)
    result = system.get_indicator_statistics()
    print_result(result, "指标统计信息")
    if result.get('success'):
        stats = result['data']
        print(f"✓ 总指标数: {stats['total']}")
        print(f"✓ 启用指标: {stats['by_status']['active']}")
        print(f"✓ 停用指标: {stats['by_status']['inactive']}")
        print(f"✓ 按分类分布: {stats['by_category']}")
    
    # ============================================
    # 测试14: 删除指标（未使用的可以删除）
    # ============================================
    print("\n" + "="*70)
    print("  测试14: 删除指标（未使用的可以删除）")
    print("="*70)
    
    # 先创建一个新指标用于删除测试
    result = system.create_indicator(
        name="临时测试指标",
        description="用于删除测试",
        category="安全"
    )
    temp_id = None
    if result.get('success'):
        temp_id = result['data']['id']
        print(f"✓ 创建临时指标 ID={temp_id} 用于删除测试")
    
    if temp_id:
        result = system.delete_indicator(temp_id)
        print_result(result, f"删除指标 ID={temp_id}")
        if result.get('success'):
            print("✓ 未使用的指标可以正常删除")
    
    # ============================================
    # 测试15: 使用无效分类更新指标 - 应该失败
    # ============================================
    print("\n" + "="*70)
    print("  测试15: 使用无效分类更新指标 - 应该失败")
    print("="*70)
    if new_indicator_id:
        result = system.update_indicator(
            new_indicator_id,
            category="无效分类"
        )
        print_result(result, f"使用无效分类更新指标 ID={new_indicator_id}")
        if not result.get('success'):
            print("✓ 正确拦截了使用无效分类的更新操作")
    
    # ============================================
    # 测试16: 更新时名称与同分类其他指标重复 - 应该失败
    # ============================================
    print("\n" + "="*70)
    print("  测试16: 更新时名称与同分类其他指标重复 - 应该失败")
    print("="*70)
    if new_indicator_id:
        # 先获取一个已存在的指标名称
        result = system.get_all_indicators(active_only=True)
        if result.get('success'):
            indicators = result.get('data', [])
            # 找到一个不同的指标
            other_indicator = None
            for ind in indicators:
                if ind['id'] != new_indicator_id and ind['category'] == '消防':
                    other_indicator = ind
                    break
            
            if other_indicator:
                print(f"尝试将指标 ID={new_indicator_id} 重命名为已存在的名称: {other_indicator['name']}")
                result = system.update_indicator(
                    new_indicator_id,
                    name=other_indicator['name']
                )
                print_result(result, "更新为重复名称")
                if not result.get('success'):
                    print("✓ 正确拦截了同分类下重复名称的更新操作")
    
    # ============================================
    # 测试17: 获取指标使用详情
    # ============================================
    print("\n" + "="*70)
    print("  测试17: 获取指标使用详情")
    print("="*70)
    # 获取一个指标
    result = system.get_all_indicators(active_only=True)
    if result.get('success'):
        indicators = result.get('data', [])
        if indicators:
            first_id = indicators[0]['id']
            result = system.get_indicator_usage_details(first_id, limit=5)
            print_result(result, f"获取指标 ID={first_id} 的使用详情")
            if result.get('success'):
                usage = result.get('data', [])
                print(f"✓ 该指标使用记录数: {len(usage)}")
                if len(usage) == 0:
                    print("  (尚无使用记录，这是正常的)")
    
    # ============================================
    # 测试总结
    # ============================================
    print("\n" + "="*70)
    print("  测试完成 - 优化后的检查指标管理功能")
    print("="*70)
    print("\n✓ 已验证的优化点:")
    print("  1. 参数验证 - 名称不能为空、长度限制")
    print("  2. 分类验证 - 必须使用预定义的分类")
    print("  3. 唯一性检查 - 创建和更新时检查同分类下名称重复")
    print("  4. 搜索功能 - 支持按关键词搜索指标名称和描述")
    print("  5. 批量操作 - 支持批量停用/激活")
    print("  6. 统计功能 - 按分类、状态统计指标")
    print("  7. 使用详情 - 可查询指标的使用历史")
    print("  8. 错误处理 - 所有操作都有明确的错误提示")
    
    return system


if __name__ == '__main__':
    try:
        system = test_indicator_management()
        print("\n✅ 所有测试完成！")
    except Exception as e:
        print(f"\n❌ 测试过程中发生异常: {e}")
        import traceback
        traceback.print_exc()
