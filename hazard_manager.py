from datetime import datetime
from typing import List, Dict, Optional

from pony.orm import db_session, select

from database import Hazard, StoragePoint


class HazardManager:
    HAZARD_LEVELS = ['一般', '较大', '重大']
    STATUS_FLOW = ['待整改', '整改中', '待复查', '已完成']
    
    @db_session
    def register_hazard(self, point_id: int, description: str, level: str, 
                        reporter: str) -> Hazard:
        if level not in self.HAZARD_LEVELS:
            raise ValueError(f"无效的隐患等级 '{level}'. 有效等级: {self.HAZARD_LEVELS}")
        
        point = StoragePoint.get(id=point_id)
        if not point:
            raise ValueError(f"存储点位 ID={point_id} 不存在")
        
        hazard = Hazard(
            storage_point=point,
            description=description,
            level=level,
            reporter=reporter,
            report_time=datetime.now(),
            status='待整改',
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        return hazard
    
    @db_session
    def get_hazard(self, hazard_id: int) -> Optional[Dict]:
        hazard = Hazard.get(id=hazard_id)
        if not hazard:
            return None
        
        return {
            'id': hazard.id,
            'point_id': hazard.storage_point.id,
            'point_name': hazard.storage_point.name,
            'point_location': hazard.storage_point.location,
            'description': hazard.description,
            'level': hazard.level,
            'reporter': hazard.reporter,
            'report_time': hazard.report_time.isoformat() if hazard.report_time else None,
            'status': hazard.status,
            'rectification_measures': hazard.rectification_measures,
            'rectification_person': hazard.rectification_person,
            'rectification_time': hazard.rectification_time.isoformat() if hazard.rectification_time else None,
            'recheck_result': hazard.recheck_result,
            'recheck_person': hazard.recheck_person,
            'recheck_time': hazard.recheck_time.isoformat() if hazard.recheck_time else None,
            'created_at': hazard.created_at.isoformat(),
            'updated_at': hazard.updated_at.isoformat()
        }
    
    @db_session
    def get_hazards_by_point(self, point_id: int, status: Optional[str] = None) -> List[Dict]:
        point = StoragePoint.get(id=point_id)
        if not point:
            return []
        
        query = select(h for h in Hazard if h.storage_point == point)
        
        if status:
            if status not in self.STATUS_FLOW:
                raise ValueError(f"无效的状态 '{status}'. 有效状态: {self.STATUS_FLOW}")
            query = query.where(lambda h: h.status == status)
        
        hazards = query.order_by(Hazard.report_time.desc())
        
        return [
            {
                'id': h.id,
                'description': h.description,
                'level': h.level,
                'reporter': h.reporter,
                'report_time': h.report_time.isoformat() if h.report_time else None,
                'status': h.status,
                'created_at': h.created_at.isoformat()
            }
            for h in hazards
        ]
    
    @db_session
    def get_all_hazards(self, level: Optional[str] = None, 
                       status: Optional[str] = None,
                       limit: int = 100) -> List[Dict]:
        query = select(h for h in Hazard)
        
        if level:
            if level not in self.HAZARD_LEVELS:
                raise ValueError(f"无效的隐患等级 '{level}'. 有效等级: {self.HAZARD_LEVELS}")
            query = query.where(lambda h: h.level == level)
        
        if status:
            if status not in self.STATUS_FLOW:
                raise ValueError(f"无效的状态 '{status}'. 有效状态: {self.STATUS_FLOW}")
            query = query.where(lambda h: h.status == status)
        
        hazards = query.order_by(Hazard.report_time.desc()).limit(limit)
        
        return [
            {
                'id': h.id,
                'point_id': h.storage_point.id,
                'point_name': h.storage_point.name,
                'point_location': h.storage_point.location,
                'description': h.description,
                'level': h.level,
                'reporter': h.reporter,
                'report_time': h.report_time.isoformat() if h.report_time else None,
                'status': h.status,
                'created_at': h.created_at.isoformat()
            }
            for h in hazards
        ]
    
    @db_session
    def start_rectification(self, hazard_id: int, measures: str, 
                           rectification_person: str) -> Optional[Hazard]:
        hazard = Hazard.get(id=hazard_id)
        if not hazard:
            return None
        
        if hazard.status != '待整改':
            raise ValueError(f"当前状态为 '{hazard.status}'，无法开始整改")
        
        hazard.rectification_measures = measures
        hazard.rectification_person = rectification_person
        hazard.rectification_time = datetime.now()
        hazard.status = '整改中'
        hazard.updated_at = datetime.now()
        
        return hazard
    
    @db_session
    def submit_for_recheck(self, hazard_id: int) -> Optional[Hazard]:
        hazard = Hazard.get(id=hazard_id)
        if not hazard:
            return None
        
        if hazard.status != '整改中':
            raise ValueError(f"当前状态为 '{hazard.status}'，无法提交复查")
        
        hazard.status = '待复查'
        hazard.updated_at = datetime.now()
        
        return hazard
    
    @db_session
    def recheck_hazard(self, hazard_id: int, result: str, 
                       recheck_person: str) -> Optional[Hazard]:
        hazard = Hazard.get(id=hazard_id)
        if not hazard:
            return None
        
        if hazard.status != '待复查':
            raise ValueError(f"当前状态为 '{hazard.status}'，无法进行复查")
        
        hazard.recheck_result = result
        hazard.recheck_person = recheck_person
        hazard.recheck_time = datetime.now()
        
        if result == '合格':
            hazard.status = '已完成'
        else:
            hazard.status = '整改中'
        
        hazard.updated_at = datetime.now()
        
        return hazard
    
    @db_session
    def get_hazard_statistics(self) -> Dict:
        total = select(h for h in Hazard).count()
        
        by_level = {}
        for level in self.HAZARD_LEVELS:
            by_level[level] = select(
                h for h in Hazard if h.level == level
            ).count()
        
        by_status = {}
        for status in self.STATUS_FLOW:
            by_status[status] = select(
                h for h in Hazard if h.status == status
            ).count()
        
        return {
            'total': total,
            'by_level': by_level,
            'by_status': by_status
        }
