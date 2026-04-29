from datetime import datetime
from typing import List, Dict, Optional

from pony.orm import db_session, select

from database import InspectionIndicator


class InspectionIndicatorManager:
    CATEGORIES = ['环境', '安全', '设备', '消防', '通风', '标识']
    
    @db_session
    def create_indicator(self, name: str, description: str, category: str) -> InspectionIndicator:
        if category not in self.CATEGORIES:
            raise ValueError(f"无效的分类 '{category}'. 有效分类: {self.CATEGORIES}")
        
        indicator = InspectionIndicator(
            name=name,
            description=description,
            category=category,
            is_active=True,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        return indicator
    
    @db_session
    def get_indicator(self, indicator_id: int) -> Optional[InspectionIndicator]:
        return InspectionIndicator.get(id=indicator_id)
    
    @db_session
    def get_all_indicators(self, category: Optional[str] = None, active_only: bool = True) -> List[Dict]:
        query = select(i for i in InspectionIndicator)
        
        if category:
            if category not in self.CATEGORIES:
                raise ValueError(f"无效的分类 '{category}'. 有效分类: {self.CATEGORIES}")
            query = query.where(lambda i: i.category == category)
        
        if active_only:
            query = query.where(lambda i: i.is_active == True)
        
        indicators = query.order_by(InspectionIndicator.category, InspectionIndicator.id)
        
        return [
            {
                'id': i.id,
                'name': i.name,
                'description': i.description,
                'category': i.category,
                'is_active': i.is_active,
                'created_at': i.created_at.isoformat(),
                'updated_at': i.updated_at.isoformat()
            }
            for i in indicators
        ]
    
    @db_session
    def get_indicators_by_category(self) -> Dict[str, List[Dict]]:
        result = {}
        
        for category in self.CATEGORIES:
            indicators = select(
                i for i in InspectionIndicator 
                if i.category == category and i.is_active == True
            ).order_by(InspectionIndicator.id)
            
            result[category] = [
                {
                    'id': i.id,
                    'name': i.name,
                    'description': i.description
                }
                for i in indicators
            ]
        
        return result
    
    @db_session
    def update_indicator(self, indicator_id: int, **kwargs) -> Optional[InspectionIndicator]:
        indicator = InspectionIndicator.get(id=indicator_id)
        if not indicator:
            return None
        
        if 'category' in kwargs and kwargs['category'] not in self.CATEGORIES:
            raise ValueError(f"无效的分类 '{kwargs['category']}'. 有效分类: {self.CATEGORIES}")
        
        for key, value in kwargs.items():
            if hasattr(indicator, key) and key not in ['id', 'created_at']:
                setattr(indicator, key, value)
        
        indicator.updated_at = datetime.now()
        
        return indicator
    
    @db_session
    def deactivate_indicator(self, indicator_id: int) -> Optional[InspectionIndicator]:
        return self.update_indicator(indicator_id, is_active=False)
    
    @db_session
    def activate_indicator(self, indicator_id: int) -> Optional[InspectionIndicator]:
        return self.update_indicator(indicator_id, is_active=True)
    
    @db_session
    def delete_indicator(self, indicator_id: int) -> bool:
        indicator = InspectionIndicator.get(id=indicator_id)
        if not indicator:
            return False
        
        if len(indicator.inspection_items) > 0:
            raise ValueError("无法删除已使用的检查指标")
        
        indicator.delete()
        return True
    
    @db_session
    def init_default_indicators(self):
        default_indicators = [
            {'name': '温度', 'description': '检查环境温度是否在正常范围内', 'category': '环境'},
            {'name': '湿度', 'description': '检查环境湿度是否在正常范围内', 'category': '环境'},
            {'name': '通风情况', 'description': '检查通风设备运行状态', 'category': '环境'},
            {'name': '个人防护', 'description': '检查是否佩戴必要的个人防护装备', 'category': '安全'},
            {'name': '操作规程', 'description': '检查是否按规程操作', 'category': '安全'},
            {'name': '容器完好', 'description': '检查化学品容器是否完好无损', 'category': '设备'},
            {'name': '阀门状态', 'description': '检查阀门开关状态是否正常', 'category': '设备'},
            {'name': '泄漏情况', 'description': '检查是否有化学品泄漏现象', 'category': '设备'},
            {'name': '灭火器', 'description': '检查灭火器是否在有效期内且压力正常', 'category': '消防'},
            {'name': '消防通道', 'description': '检查消防通道是否畅通', 'category': '消防'},
            {'name': '应急器材', 'description': '检查应急救援器材是否齐全有效', 'category': '消防'},
            {'name': '通风设备', 'description': '检查通风设备运行情况', 'category': '通风'},
            {'name': '标识清晰', 'description': '检查安全标识是否清晰可见', 'category': '标识'},
            {'name': '警示牌', 'description': '检查警示标识是否齐全', 'category': '标识'},
        ]
        
        for indicator_data in default_indicators:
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
        
        return len(default_indicators)
