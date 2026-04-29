from datetime import datetime
from typing import List, Dict, Optional

from pony.orm import db_session, select

from config import ALERT_CONFIG
from database import Alert, StoragePoint


class AlertManager:
    ALERT_TYPES = ['泄漏', '温度异常', '压力异常', '浓度超限', '其他']
    ALERT_LEVELS = ['低', '中', '高']
    STATUS_OPTIONS = ['未处理', '处理中', '已处理']
    
    def __init__(self):
        self.config = ALERT_CONFIG
    
    @db_session
    def create_alert(self, point_id: int, alert_type: str, level: str, 
                    description: str, value: Optional[float] = None,
                    threshold: Optional[float] = None) -> Alert:
        if alert_type not in self.ALERT_TYPES:
            raise ValueError(f"无效的预警类型 '{alert_type}'. 有效类型: {self.ALERT_TYPES}")
        
        if level not in self.ALERT_LEVELS:
            raise ValueError(f"无效的预警等级 '{level}'. 有效等级: {self.ALERT_LEVELS}")
        
        point = StoragePoint.get(id=point_id)
        if not point:
            raise ValueError(f"存储点位 ID={point_id} 不存在")
        
        alert = Alert(
            storage_point=point,
            alert_type=alert_type,
            level=level,
            description=description,
            value=value,
            threshold=threshold,
            alert_time=datetime.now(),
            status='未处理',
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        return alert
    
    @db_session
    def check_leak_threshold(self, point_id: int, current_value: float) -> Optional[Alert]:
        threshold = self.config['leak_threshold']
        
        if current_value > threshold:
            point = StoragePoint.get(id=point_id)
            if not point:
                return None
            
            level = self._determine_alert_level(current_value, threshold)
            description = f"检测到泄漏浓度异常，当前值: {current_value} ppm，阈值: {threshold} ppm"
            
            return self.create_alert(
                point_id=point_id,
                alert_type='泄漏',
                level=level,
                description=description,
                value=current_value,
                threshold=threshold
            )
        
        return None
    
    @db_session
    def get_alert(self, alert_id: int) -> Optional[Dict]:
        alert = Alert.get(id=alert_id)
        if not alert:
            return None
        
        return {
            'id': alert.id,
            'point_id': alert.storage_point.id,
            'point_name': alert.storage_point.name,
            'point_location': alert.storage_point.location,
            'alert_type': alert.alert_type,
            'level': alert.level,
            'description': alert.description,
            'value': alert.value,
            'threshold': alert.threshold,
            'alert_time': alert.alert_time.isoformat() if alert.alert_time else None,
            'status': alert.status,
            'handled_by': alert.handled_by,
            'handled_time': alert.handled_time.isoformat() if alert.handled_time else None,
            'handling_notes': alert.handling_notes,
            'created_at': alert.created_at.isoformat(),
            'updated_at': alert.updated_at.isoformat()
        }
    
    @db_session
    def get_alerts_by_point(self, point_id: int, status: Optional[str] = None,
                            limit: int = 50) -> List[Dict]:
        point = StoragePoint.get(id=point_id)
        if not point:
            return []
        
        query = select(a for a in Alert if a.storage_point == point)
        
        if status:
            if status not in self.STATUS_OPTIONS:
                raise ValueError(f"无效的状态 '{status}'. 有效状态: {self.STATUS_OPTIONS}")
            query = query.where(lambda a: a.status == status)
        
        alerts = query.order_by(Alert.alert_time.desc()).limit(limit)
        
        return [
            {
                'id': a.id,
                'alert_type': a.alert_type,
                'level': a.level,
                'description': a.description,
                'value': a.value,
                'threshold': a.threshold,
                'alert_time': a.alert_time.isoformat() if a.alert_time else None,
                'status': a.status,
                'created_at': a.created_at.isoformat()
            }
            for a in alerts
        ]
    
    @db_session
    def get_all_alerts(self, alert_type: Optional[str] = None,
                      level: Optional[str] = None,
                      status: Optional[str] = None,
                      limit: int = 100) -> List[Dict]:
        query = select(a for a in Alert)
        
        if alert_type:
            if alert_type not in self.ALERT_TYPES:
                raise ValueError(f"无效的预警类型 '{alert_type}'. 有效类型: {self.ALERT_TYPES}")
            query = query.where(lambda a: a.alert_type == alert_type)
        
        if level:
            if level not in self.ALERT_LEVELS:
                raise ValueError(f"无效的预警等级 '{level}'. 有效等级: {self.ALERT_LEVELS}")
            query = query.where(lambda a: a.level == level)
        
        if status:
            if status not in self.STATUS_OPTIONS:
                raise ValueError(f"无效的状态 '{status}'. 有效状态: {self.STATUS_OPTIONS}")
            query = query.where(lambda a: a.status == status)
        
        alerts = query.order_by(Alert.alert_time.desc()).limit(limit)
        
        return [
            {
                'id': a.id,
                'point_id': a.storage_point.id,
                'point_name': a.storage_point.name,
                'point_location': a.storage_point.location,
                'alert_type': a.alert_type,
                'level': a.level,
                'description': a.description,
                'value': a.value,
                'threshold': a.threshold,
                'alert_time': a.alert_time.isoformat() if a.alert_time else None,
                'status': a.status,
                'created_at': a.created_at.isoformat()
            }
            for a in alerts
        ]
    
    @db_session
    def handle_alert(self, alert_id: int, handled_by: str, 
                    handling_notes: Optional[str] = None) -> Optional[Alert]:
        alert = Alert.get(id=alert_id)
        if not alert:
            return None
        
        if alert.status == '已处理':
            raise ValueError("该预警已处理")
        
        if alert.status == '未处理':
            alert.status = '处理中'
        elif alert.status == '处理中':
            alert.status = '已处理'
            alert.handled_time = datetime.now()
        
        alert.handled_by = handled_by
        alert.handling_notes = handling_notes
        alert.updated_at = datetime.now()
        
        return alert
    
    @db_session
    def get_alert_statistics(self) -> Dict:
        total = select(a for a in Alert).count()
        
        by_type = {}
        for alert_type in self.ALERT_TYPES:
            by_type[alert_type] = select(
                a for a in Alert if a.alert_type == alert_type
            ).count()
        
        by_level = {}
        for level in self.ALERT_LEVELS:
            by_level[level] = select(
                a for a in Alert if a.level == level
            ).count()
        
        by_status = {}
        for status in self.STATUS_OPTIONS:
            by_status[status] = select(
                a for a in Alert if a.status == status
            ).count()
        
        return {
            'total': total,
            'by_type': by_type,
            'by_level': by_level,
            'by_status': by_status
        }
    
    def _determine_alert_level(self, current_value: float, threshold: float) -> str:
        levels_config = self.config['alert_levels']
        
        if current_value >= levels_config['high']['threshold']:
            return '高'
        elif current_value >= levels_config['medium']['threshold']:
            return '中'
        else:
            return '低'
