#!/usr/bin/env python
# -*- coding: utf-8 -*-

import json
from datetime import datetime

from database import init_database
from storage_point_manager import StoragePointManager
from inspection_indicator_manager import InspectionIndicatorManager
from inspection_manager import InspectionManager
from hazard_manager import HazardManager
from alert_manager import AlertManager
from statistics_manager import StatisticsManager


class ChemicalWarehouseInspectionSystem:
    def __init__(self):
        init_database()
        
        self.storage_point_manager = StoragePointManager()
        self.indicator_manager = InspectionIndicatorManager()
        self.inspection_manager = InspectionManager()
        self.hazard_manager = HazardManager()
        self.alert_manager = AlertManager()
        self.statistics_manager = StatisticsManager()
        
        self._init_default_data()
    
    def _init_default_data(self):
        try:
            count = self.indicator_manager.init_default_indicators()
            print(f"初始化了 {count} 个默认检查指标")
        except Exception as e:
            print(f"初始化默认数据时出错: {e}")
    
    def create_storage_point(self, code: str, name: str, location: str) -> dict:
        try:
            point = self.storage_point_manager.create_storage_point(code, name, location)
            return {
                'success': True,
                'data': {
                    'id': point.id,
                    'code': point.code,
                    'name': point.name,
                    'location': point.location,
                    'qr_code': point.qr_code
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_all_storage_points(self) -> dict:
        try:
            points = self.storage_point_manager.get_all_storage_points()
            return {
                'success': True,
                'data': points
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def add_chemical(self, point_id: int, name: str, cas_number: str, 
                     hazard_level: str, quantity: float, unit: str = 'kg') -> dict:
        try:
            chemical = self.storage_point_manager.add_chemical(
                point_id, name, cas_number, hazard_level, quantity, unit
            )
            return {
                'success': True,
                'data': {
                    'id': chemical.id,
                    'name': chemical.name,
                    'hazard_level': chemical.hazard_level
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def scan_qr_code(self, qr_code: str) -> dict:
        try:
            point_info = self.inspection_manager.scan_qr_code(qr_code)
            if point_info:
                return {
                    'success': True,
                    'data': point_info
                }
            else:
                return {
                    'success': False,
                    'error': '无效的二维码'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def start_inspection(self, point_id: int, inspector: str, qr_code: str) -> dict:
        try:
            inspection = self.inspection_manager.start_inspection(point_id, inspector, qr_code)
            return {
                'success': True,
                'data': {
                    'id': inspection.id,
                    'point_name': inspection.storage_point.name,
                    'inspector': inspection.inspector,
                    'status': inspection.overall_status
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def add_inspection_item(self, inspection_id: int, indicator_id: int, 
                            result: str, value: float = None, notes: str = None) -> dict:
        try:
            item = self.inspection_manager.add_inspection_item(
                inspection_id, indicator_id, result, value, notes
            )
            return {
                'success': True,
                'data': {
                    'id': item.id,
                    'indicator_name': item.indicator.name,
                    'result': item.result
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def complete_inspection(self, inspection_id: int, overall_status: str = '正常', 
                           notes: str = None) -> dict:
        try:
            inspection = self.inspection_manager.complete_inspection(
                inspection_id, overall_status, notes
            )
            if inspection:
                return {
                    'success': True,
                    'data': {
                        'id': inspection.id,
                        'overall_status': inspection.overall_status,
                        'notes': inspection.notes
                    }
                }
            else:
                return {
                    'success': False,
                    'error': '巡查记录不存在'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def register_hazard(self, point_id: int, description: str, level: str, 
                        reporter: str) -> dict:
        try:
            hazard = self.hazard_manager.register_hazard(point_id, description, level, reporter)
            return {
                'success': True,
                'data': {
                    'id': hazard.id,
                    'level': hazard.level,
                    'status': hazard.status
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def start_rectification(self, hazard_id: int, measures: str, 
                           rectification_person: str) -> dict:
        try:
            hazard = self.hazard_manager.start_rectification(hazard_id, measures, rectification_person)
            if hazard:
                return {
                    'success': True,
                    'data': {
                        'id': hazard.id,
                        'status': hazard.status,
                        'rectification_person': hazard.rectification_person
                    }
                }
            else:
                return {
                    'success': False,
                    'error': '隐患记录不存在'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def recheck_hazard(self, hazard_id: int, result: str, recheck_person: str) -> dict:
        try:
            hazard = self.hazard_manager.recheck_hazard(hazard_id, result, recheck_person)
            if hazard:
                return {
                    'success': True,
                    'data': {
                        'id': hazard.id,
                        'status': hazard.status,
                        'recheck_result': hazard.recheck_result
                    }
                }
            else:
                return {
                    'success': False,
                    'error': '隐患记录不存在'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def check_leak_threshold(self, point_id: int, current_value: float) -> dict:
        try:
            alert = self.alert_manager.check_leak_threshold(point_id, current_value)
            if alert:
                return {
                    'success': True,
                    'alert_triggered': True,
                    'data': {
                        'id': alert.id,
                        'level': alert.level,
                        'description': alert.description
                    }
                }
            else:
                return {
                    'success': True,
                    'alert_triggered': False,
                    'data': None
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_overview_statistics(self) -> dict:
        try:
            stats = self.statistics_manager.get_overview_statistics()
            return {
                'success': True,
                'data': stats
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def handle_alert(self, alert_id: int, handled_by: str, handling_notes: str = None) -> dict:
        try:
            alert = self.alert_manager.handle_alert(alert_id, handled_by, handling_notes)
            if alert:
                return {
                    'success': True,
                    'data': {
                        'id': alert.id,
                        'status': alert.status,
                        'handled_by': alert.handled_by
                    }
                }
            else:
                return {
                    'success': False,
                    'error': '预警记录不存在'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_all_hazards(self, status: str = None) -> dict:
        try:
            hazards = self.hazard_manager.get_all_hazards(status=status)
            return {
                'success': True,
                'data': hazards
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_all_alerts(self, status: str = None) -> dict:
        try:
            alerts = self.alert_manager.get_all_alerts(status=status)
            return {
                'success': True,
                'data': alerts
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_all_inspections(self, status: str = None) -> dict:
        try:
            inspections = self.inspection_manager.get_all_inspections(status=status)
            return {
                'success': True,
                'data': inspections
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_indicator(self, name: str, description: str, category: str) -> dict:
        try:
            indicator = self.indicator_manager.create_indicator(name, description, category)
            return {
                'success': True,
                'data': {
                    'id': indicator.id,
                    'name': indicator.name,
                    'description': indicator.description,
                    'category': indicator.category,
                    'is_active': indicator.is_active
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_indicator(self, indicator_id: int) -> dict:
        try:
            indicator = self.indicator_manager.get_indicator(indicator_id)
            if indicator:
                return {
                    'success': True,
                    'data': indicator
                }
            else:
                return {
                    'success': False,
                    'error': '检查指标不存在'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_all_indicators(self, category: str = None, active_only: bool = True, 
                           include_usage: bool = False) -> dict:
        try:
            indicators = self.indicator_manager.get_all_indicators(
                category=category, 
                active_only=active_only,
                include_usage=include_usage
            )
            return {
                'success': True,
                'data': indicators
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_indicators_by_category(self, include_usage: bool = False) -> dict:
        try:
            indicators = self.indicator_manager.get_indicators_by_category(include_usage=include_usage)
            return {
                'success': True,
                'data': indicators
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def search_indicators(self, keyword: str, category: str = None, 
                          active_only: bool = True) -> dict:
        try:
            indicators = self.indicator_manager.search_indicators(
                keyword=keyword,
                category=category,
                active_only=active_only
            )
            return {
                'success': True,
                'data': indicators
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_indicator(self, indicator_id: int, **kwargs) -> dict:
        try:
            indicator = self.indicator_manager.update_indicator(indicator_id, **kwargs)
            if indicator:
                return {
                    'success': True,
                    'data': {
                        'id': indicator.id,
                        'name': indicator.name,
                        'description': indicator.description,
                        'category': indicator.category,
                        'is_active': indicator.is_active,
                        'updated_at': indicator.updated_at.isoformat()
                    }
                }
            else:
                return {
                    'success': False,
                    'error': '检查指标不存在'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def deactivate_indicator(self, indicator_id: int) -> dict:
        try:
            result = self.indicator_manager.deactivate_indicator(indicator_id)
            if result:
                return {
                    'success': True,
                    'data': result
                }
            else:
                return {
                    'success': False,
                    'error': '检查指标不存在'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def activate_indicator(self, indicator_id: int) -> dict:
        try:
            result = self.indicator_manager.activate_indicator(indicator_id)
            if result:
                return {
                    'success': True,
                    'data': result
                }
            else:
                return {
                    'success': False,
                    'error': '检查指标不存在'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def batch_deactivate(self, indicator_ids: list) -> dict:
        try:
            result = self.indicator_manager.batch_deactivate(indicator_ids)
            return {
                'success': True,
                'data': result
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def batch_activate(self, indicator_ids: list) -> dict:
        try:
            result = self.indicator_manager.batch_activate(indicator_ids)
            return {
                'success': True,
                'data': result
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_indicator(self, indicator_id: int) -> dict:
        try:
            result = self.indicator_manager.delete_indicator(indicator_id)
            return result
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_indicator_statistics(self) -> dict:
        try:
            stats = self.indicator_manager.get_indicator_statistics()
            return {
                'success': True,
                'data': stats
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_indicator_usage_details(self, indicator_id: int, limit: int = 20) -> dict:
        try:
            details = self.indicator_manager.get_indicator_usage_details(indicator_id, limit)
            return {
                'success': True,
                'data': details
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_indicator_categories(self) -> dict:
        try:
            from inspection_indicator_manager import InspectionIndicatorManager
            return {
                'success': True,
                'data': InspectionIndicatorManager.CATEGORIES
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


def main():
    print("=" * 60)
    print("  危化品仓库巡查系统 v1.0.0")
    print("=" * 60)
    print()
    
    system = ChemicalWarehouseInspectionSystem()
    
    print("\n系统初始化完成！")
    print("\n核心功能模块：")
    print("  1. 存储点位管理 - create_storage_point, get_all_storage_points")
    print("  2. 检查指标管理 - 已内置默认指标")
    print("  3. 扫码巡检 - scan_qr_code, start_inspection, complete_inspection")
    print("  4. 隐患登记 - register_hazard")
    print("  5. 整改复查 - start_rectification, recheck_hazard")
    print("  6. 泄露预警 - check_leak_threshold, handle_alert")
    print("  7. 巡查统计 - get_overview_statistics")
    print()
    print("使用示例：")
    print("  # 创建存储点位")
    print("  result = system.create_storage_point('A001', '甲类仓库-1区', '东区1号库区')")
    print()
    print("  # 扫描二维码")
    print("  result = system.scan_qr_code('CHEM-A001-XXXXXXXX')")
    print()
    print("  # 开始巡检")
    print("  result = system.start_inspection(point_id, '张三', qr_code)")
    print()
    
    return system


if __name__ == '__main__':
    system = main()
