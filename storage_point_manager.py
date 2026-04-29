import uuid
from datetime import datetime
from typing import List, Dict, Optional

from pony.orm import db_session, select

from database import StoragePoint, Chemical


class StoragePointManager:
    @db_session
    def create_storage_point(self, code: str, name: str, location: str) -> StoragePoint:
        if StoragePoint.get(code=code):
            raise ValueError(f"存储点位编码 '{code}' 已存在")
        
        qr_code = self._generate_qr_code(code)
        
        storage_point = StoragePoint(
            code=code,
            name=name,
            location=location,
            qr_code=qr_code,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        return storage_point
    
    @db_session
    def get_storage_point(self, point_id: int) -> Optional[StoragePoint]:
        return StoragePoint.get(id=point_id)
    
    @db_session
    def get_storage_point_by_code(self, code: str) -> Optional[StoragePoint]:
        return StoragePoint.get(code=code)
    
    @db_session
    def get_storage_point_by_qr_code(self, qr_code: str) -> Optional[StoragePoint]:
        return StoragePoint.get(qr_code=qr_code)
    
    @db_session
    def get_all_storage_points(self) -> List[Dict]:
        points = select(p for p in StoragePoint).order_by(StoragePoint.id)
        
        return [
            {
                'id': p.id,
                'code': p.code,
                'name': p.name,
                'location': p.location,
                'qr_code': p.qr_code,
                'chemicals_count': len(p.chemicals),
                'inspections_count': len(p.inspections),
                'hazards_count': len(p.hazards),
                'created_at': p.created_at.isoformat(),
                'updated_at': p.updated_at.isoformat()
            }
            for p in points
        ]
    
    @db_session
    def update_storage_point(self, point_id: int, **kwargs) -> Optional[StoragePoint]:
        point = StoragePoint.get(id=point_id)
        if not point:
            return None
        
        if 'code' in kwargs and kwargs['code'] != point.code:
            if StoragePoint.get(code=kwargs['code']):
                raise ValueError(f"存储点位编码 '{kwargs['code']}' 已存在")
        
        for key, value in kwargs.items():
            if hasattr(point, key) and key not in ['id', 'created_at']:
                setattr(point, key, value)
        
        point.updated_at = datetime.now()
        
        return point
    
    @db_session
    def delete_storage_point(self, point_id: int) -> bool:
        point = StoragePoint.get(id=point_id)
        if not point:
            return False
        
        if len(point.chemicals) > 0:
            raise ValueError("无法删除包含化学品的存储点位")
        
        if len(point.inspections) > 0:
            raise ValueError("无法删除有巡查记录的存储点位")
        
        point.delete()
        return True
    
    @db_session
    def add_chemical(self, point_id: int, name: str, cas_number: str, 
                     hazard_level: str, quantity: float, unit: str = 'kg') -> Chemical:
        point = StoragePoint.get(id=point_id)
        if not point:
            raise ValueError(f"存储点位 ID={point_id} 不存在")
        
        chemical = Chemical(
            name=name,
            cas_number=cas_number,
            hazard_level=hazard_level,
            storage_point=point,
            quantity=quantity,
            unit=unit,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        return chemical
    
    @db_session
    def get_chemicals_by_point(self, point_id: int) -> List[Dict]:
        point = StoragePoint.get(id=point_id)
        if not point:
            return []
        
        return [
            {
                'id': c.id,
                'name': c.name,
                'cas_number': c.cas_number,
                'hazard_level': c.hazard_level,
                'quantity': c.quantity,
                'unit': c.unit,
                'created_at': c.created_at.isoformat()
            }
            for c in point.chemicals
        ]
    
    def _generate_qr_code(self, code: str) -> str:
        return f"CHEM-{code}-{uuid.uuid4().hex[:8].upper()}"
