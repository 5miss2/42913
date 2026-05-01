from datetime import datetime
from typing import List, Dict, Optional, Any, Union

from pony.orm import db_session, select, count

from database import InspectionIndicator, InspectionItem


class InspectionIndicatorManager:
    CATEGORIES = ['环境', '安全', '设备', '消防', '通风', '标识']
    
    def _validate_category(self, category: str) -> None:
        if category not in self.CATEGORIES:
            raise ValueError(f"无效的分类 '{category}'. 有效分类: {self.CATEGORIES}")
    
    def _validate_name(self, name: str) -> None:
        if not name or not name.strip():
            raise ValueError("指标名称不能为空")
        if len(name) > 100:
            raise ValueError("指标名称长度不能超过100个字符")
    
    def _validate_description(self, description: Optional[str]) -> None:
        if description and len(description) > 500:
            raise ValueError("指标描述长度不能超过500个字符")
    
    @db_session
    def create_indicator(self, name: str, description: str, category: str) -> InspectionIndicator:
        self._validate_category(category)
        self._validate_name(name)
        self._validate_description(description)
        
        existing = InspectionIndicator.get(name=name.strip(), category=category)
        if existing:
            raise ValueError(f"分类 '{category}' 下已存在名称为 '{name}' 的检查指标")
        
        indicator = InspectionIndicator(
            name=name.strip(),
            description=description.strip() if description else '',
            category=category,
            is_active=True,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        return indicator
    
    @db_session
    def get_indicator(self, indicator_id: int) -> Optional[Dict[str, Any]]:
        indicator = InspectionIndicator.get(id=indicator_id)
        if not indicator:
            return None
        
        return {
            'id': indicator.id,
            'name': indicator.name,
            'description': indicator.description,
            'category': indicator.category,
            'is_active': indicator.is_active,
            'usage_count': len(indicator.inspection_items),
            'created_at': indicator.created_at.isoformat(),
            'updated_at': indicator.updated_at.isoformat()
        }
    
    @db_session
    def get_all_indicators(self, category: Optional[str] = None, 
                           active_only: bool = True,
                           include_usage: bool = False) -> List[Dict[str, Any]]:
        query = select(i for i in InspectionIndicator)
        
        if category:
            self._validate_category(category)
            query = query.where(lambda i: i.category == category)
        
        if active_only:
            query = query.where(lambda i: i.is_active == True)
        
        indicators = query.order_by(InspectionIndicator.category, InspectionIndicator.id)
        
        result = []
        for i in indicators:
            indicator_dict = {
                'id': i.id,
                'name': i.name,
                'description': i.description,
                'category': i.category,
                'is_active': i.is_active,
                'created_at': i.created_at.isoformat(),
                'updated_at': i.updated_at.isoformat()
            }
            
            if include_usage:
                indicator_dict['usage_count'] = len(i.inspection_items)
            
            result.append(indicator_dict)
        
        return result
    
    @db_session
    def get_indicators_by_category(self, include_usage: bool = False) -> Dict[str, List[Dict[str, Any]]]:
        result = {}
        
        for category in self.CATEGORIES:
            indicators = select(
                i for i in InspectionIndicator 
                if i.category == category and i.is_active == True
            ).order_by(InspectionIndicator.id)
            
            category_list = []
            for i in indicators:
                indicator_dict = {
                    'id': i.id,
                    'name': i.name,
                    'description': i.description
                }
                
                if include_usage:
                    indicator_dict['usage_count'] = len(i.inspection_items)
                
                category_list.append(indicator_dict)
            
            result[category] = category_list
        
        return result
    
    @db_session
    def search_indicators(self, keyword: str, 
                          category: Optional[str] = None,
                          active_only: bool = True) -> List[Dict[str, Any]]:
        if not keyword or not keyword.strip():
            return []
        
        keyword = keyword.strip()
        query = select(i for i in InspectionIndicator)
        
        if category:
            self._validate_category(category)
            query = query.where(lambda i: i.category == category)
        
        if active_only:
            query = query.where(lambda i: i.is_active == True)
        
        query = query.where(
            lambda i: keyword.lower() in i.name.lower() or 
                     keyword.lower() in i.description.lower()
        )
        
        indicators = query.order_by(InspectionIndicator.category, InspectionIndicator.id)
        
        return [
            {
                'id': i.id,
                'name': i.name,
                'description': i.description,
                'category': i.category,
                'is_active': i.is_active,
                'usage_count': len(i.inspection_items),
                'created_at': i.created_at.isoformat(),
                'updated_at': i.updated_at.isoformat()
            }
            for i in indicators
        ]
    
    @db_session
    def update_indicator(self, indicator_id: int, **kwargs) -> Optional[InspectionIndicator]:
        indicator = InspectionIndicator.get(id=indicator_id)
        if not indicator:
            return None
        
        allowed_fields = ['name', 'description', 'category', 'is_active']
        update_fields = {}
        
        for key, value in kwargs.items():
            if key not in allowed_fields:
                continue
            
            if key == 'category':
                self._validate_category(value)
            elif key == 'name':
                self._validate_name(value)
                value = value.strip()
                
                existing = InspectionIndicator.get(name=value, category=indicator.category)
                if existing and existing.id != indicator_id:
                    raise ValueError(f"分类 '{indicator.category}' 下已存在名称为 '{value}' 的检查指标")
                
                if 'category' in kwargs:
                    existing_in_new_category = InspectionIndicator.get(
                        name=value, 
                        category=kwargs['category']
                    )
                    if existing_in_new_category and existing_in_new_category.id != indicator_id:
                        raise ValueError(f"分类 '{kwargs['category']}' 下已存在名称为 '{value}' 的检查指标")
            elif key == 'description':
                self._validate_description(value)
                if value:
                    value = value.strip()
            
            update_fields[key] = value
        
        if 'category' in update_fields and 'name' not in update_fields:
            existing_in_new_category = InspectionIndicator.get(
                name=indicator.name, 
                category=update_fields['category']
            )
            if existing_in_new_category and existing_in_new_category.id != indicator_id:
                raise ValueError(f"分类 '{update_fields['category']}' 下已存在名称为 '{indicator.name}' 的检查指标")
        
        for key, value in update_fields.items():
            setattr(indicator, key, value)
        
        indicator.updated_at = datetime.now()
        
        return indicator
    
    @db_session
    def deactivate_indicator(self, indicator_id: int) -> Optional[Dict[str, Any]]:
        indicator = self.update_indicator(indicator_id, is_active=False)
        if indicator:
            return {
                'id': indicator.id,
                'name': indicator.name,
                'is_active': indicator.is_active,
                'updated_at': indicator.updated_at.isoformat()
            }
        return None
    
    @db_session
    def activate_indicator(self, indicator_id: int) -> Optional[Dict[str, Any]]:
        indicator = self.update_indicator(indicator_id, is_active=True)
        if indicator:
            return {
                'id': indicator.id,
                'name': indicator.name,
                'is_active': indicator.is_active,
                'updated_at': indicator.updated_at.isoformat()
            }
        return None
    
    @db_session
    def batch_deactivate(self, indicator_ids: List[int]) -> Dict[str, Any]:
        results = {
            'success': [],
            'failed': []
        }
        
        for indicator_id in indicator_ids:
            try:
                result = self.deactivate_indicator(indicator_id)
                if result:
                    results['success'].append(indicator_id)
                else:
                    results['failed'].append({'id': indicator_id, 'reason': '指标不存在'})
            except Exception as e:
                results['failed'].append({'id': indicator_id, 'reason': str(e)})
        
        return results
    
    @db_session
    def batch_activate(self, indicator_ids: List[int]) -> Dict[str, Any]:
        results = {
            'success': [],
            'failed': []
        }
        
        for indicator_id in indicator_ids:
            try:
                result = self.activate_indicator(indicator_id)
                if result:
                    results['success'].append(indicator_id)
                else:
                    results['failed'].append({'id': indicator_id, 'reason': '指标不存在'})
            except Exception as e:
                results['failed'].append({'id': indicator_id, 'reason': str(e)})
        
        return results
    
    @db_session
    def delete_indicator(self, indicator_id: int) -> Dict[str, Any]:
        indicator = InspectionIndicator.get(id=indicator_id)
        if not indicator:
            return {
                'success': False,
                'error': '检查指标不存在'
            }
        
        usage_count = len(indicator.inspection_items)
        if usage_count > 0:
            return {
                'success': False,
                'error': f'无法删除已使用的检查指标，该指标已被使用 {usage_count} 次',
                'usage_count': usage_count
            }
        
        indicator_name = indicator.name
        indicator.delete()
        
        return {
            'success': True,
            'message': f"检查指标 '{indicator_name}' 已删除"
        }
    
    @db_session
    def get_indicator_statistics(self) -> Dict[str, Any]:
        total = select(i for i in InspectionIndicator).count()
        
        by_category = {}
        for category in self.CATEGORIES:
            count_val = select(
                i for i in InspectionIndicator if i.category == category
            ).count()
            if count_val > 0:
                by_category[category] = count_val
        
        by_status = {
            'active': select(i for i in InspectionIndicator if i.is_active == True).count(),
            'inactive': select(i for i in InspectionIndicator if i.is_active == False).count()
        }
        
        most_used = select(
            (i, count(item)) for i in InspectionIndicator
            for item in i.inspection_items
        ).order_by(lambda i, cnt: -cnt).limit(5)
        
        most_used_list = [
            {
                'id': i.id,
                'name': i.name,
                'category': i.category,
                'usage_count': cnt
            }
            for i, cnt in most_used
        ]
        
        return {
            'total': total,
            'by_category': by_category,
            'by_status': by_status,
            'most_used': most_used_list
        }
    
    @db_session
    def get_indicator_usage_details(self, indicator_id: int, 
                                     limit: int = 20) -> List[Dict[str, Any]]:
        indicator = InspectionIndicator.get(id=indicator_id)
        if not indicator:
            return []
        
        items = select(
            item for item in indicator.inspection_items
        ).order_by(InspectionItem.created_at.desc()).limit(limit)
        
        return [
            {
                'inspection_id': item.inspection.id,
                'point_name': item.inspection.storage_point.name,
                'inspector': item.inspection.inspector,
                'inspection_time': item.inspection.inspection_time.isoformat() if item.inspection.inspection_time else None,
                'result': item.result,
                'value': item.value,
                'notes': item.notes,
                'created_at': item.created_at.isoformat()
            }
            for item in items
        ]
    
    @db_session
    def init_default_indicators(self) -> Dict[str, Any]:
        default_indicators = [
            {'name': '温度', 'description': '检查环境温度是否在正常范围内（建议15-25℃）', 'category': '环境'},
            {'name': '湿度', 'description': '检查环境湿度是否在正常范围内（建议40%-60%）', 'category': '环境'},
            {'name': '通风情况', 'description': '检查通风设备运行状态，确保空气流通良好', 'category': '环境'},
            {'name': '个人防护', 'description': '检查是否佩戴必要的个人防护装备（手套、护目镜等）', 'category': '安全'},
            {'name': '操作规程', 'description': '检查是否按规程操作，有无违规操作行为', 'category': '安全'},
            {'name': '容器完好', 'description': '检查化学品容器是否完好无损，有无破损、变形', 'category': '设备'},
            {'name': '阀门状态', 'description': '检查阀门开关状态是否正常，有无泄漏迹象', 'category': '设备'},
            {'name': '泄漏情况', 'description': '检查是否有化学品泄漏现象，地面是否有异味或污渍', 'category': '设备'},
            {'name': '灭火器', 'description': '检查灭火器是否在有效期内且压力正常，摆放位置正确', 'category': '消防'},
            {'name': '消防通道', 'description': '检查消防通道是否畅通，无杂物堆积', 'category': '消防'},
            {'name': '应急器材', 'description': '检查应急救援器材是否齐全有效（洗眼器、急救箱等）', 'category': '消防'},
            {'name': '通风设备', 'description': '检查通风设备运行情况，排风系统是否正常工作', 'category': '通风'},
            {'name': '标识清晰', 'description': '检查安全标识是否清晰可见，无脱落、褪色', 'category': '标识'},
            {'name': '警示牌', 'description': '检查警示标识是否齐全，危险区域标识明显', 'category': '标识'},
        ]
        
        created_count = 0
        skipped_count = 0
        errors = []
        
        for indicator_data in default_indicators:
            try:
                existing = InspectionIndicator.get(
                    name=indicator_data['name'], 
                    category=indicator_data['category']
                )
                if not existing:
                    self.create_indicator(
                        name=indicator_data['name'],
                        description=indicator_data['description'],
                        category=indicator_data['category']
                    )
                    created_count += 1
                else:
                    skipped_count += 1
            except Exception as e:
                errors.append({
                    'name': indicator_data['name'],
                    'category': indicator_data['category'],
                    'error': str(e)
                })
        
        return {
            'success': True,
            'total_default': len(default_indicators),
            'created_count': created_count,
            'skipped_count': skipped_count,
            'errors': errors
        }
