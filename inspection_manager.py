from datetime import datetime
from typing import List, Dict, Optional

from pony.orm import db_session, select

from database import Inspection, InspectionItem, StoragePoint, InspectionIndicator


class InspectionManager:
    @db_session
    def scan_qr_code(self, qr_code: str) -> Optional[Dict]:
        point = StoragePoint.get(qr_code=qr_code)
        if not point:
            return None
        
        chemicals = [
            {
                'id': c.id,
                'name': c.name,
                'hazard_level': c.hazard_level,
                'quantity': c.quantity,
                'unit': c.unit
            }
            for c in point.chemicals
        ]
        
        return {
            'point_id': point.id,
            'point_code': point.code,
            'point_name': point.name,
            'location': point.location,
            'chemicals': chemicals
        }
    
    @db_session
    def start_inspection(self, point_id: int, inspector: str, qr_code: str) -> Inspection:
        point = StoragePoint.get(id=point_id)
        if not point:
            raise ValueError(f"存储点位 ID={point_id} 不存在")
        
        if point.qr_code != qr_code:
            raise ValueError("二维码与存储点位不匹配")
        
        inspection = Inspection(
            storage_point=point,
            inspector=inspector,
            qr_code_scanned=qr_code,
            inspection_time=datetime.now(),
            overall_status='进行中',
            created_at=datetime.now()
        )
        
        return inspection
    
    @db_session
    def add_inspection_item(self, inspection_id: int, indicator_id: int, 
                            result: str, value: Optional[float] = None, 
                            notes: Optional[str] = None) -> InspectionItem:
        inspection = Inspection.get(id=inspection_id)
        if not inspection:
            raise ValueError(f"巡查记录 ID={inspection_id} 不存在")
        
        indicator = InspectionIndicator.get(id=indicator_id)
        if not indicator:
            raise ValueError(f"检查指标 ID={indicator_id} 不存在")
        
        item = InspectionItem(
            inspection=inspection,
            indicator=indicator,
            result=result,
            value=value,
            notes=notes,
            created_at=datetime.now()
        )
        
        return item
    
    @db_session
    def complete_inspection(self, inspection_id: int, overall_status: str = '正常', 
                           notes: Optional[str] = None) -> Optional[Inspection]:
        inspection = Inspection.get(id=inspection_id)
        if not inspection:
            return None
        
        inspection.overall_status = overall_status
        inspection.notes = notes
        inspection.inspection_time = datetime.now()
        
        return inspection
    
    @db_session
    def get_inspection(self, inspection_id: int) -> Optional[Dict]:
        inspection = Inspection.get(id=inspection_id)
        if not inspection:
            return None
        
        items = [
            {
                'id': item.id,
                'indicator_id': item.indicator.id,
                'indicator_name': item.indicator.name,
                'indicator_category': item.indicator.category,
                'result': item.result,
                'value': item.value,
                'notes': item.notes,
                'created_at': item.created_at.isoformat()
            }
            for item in inspection.items
        ]
        
        return {
            'id': inspection.id,
            'point_id': inspection.storage_point.id,
            'point_name': inspection.storage_point.name,
            'point_location': inspection.storage_point.location,
            'inspector': inspection.inspector,
            'inspection_time': inspection.inspection_time.isoformat(),
            'overall_status': inspection.overall_status,
            'notes': inspection.notes,
            'items': items,
            'created_at': inspection.created_at.isoformat()
        }
    
    @db_session
    def get_inspections_by_point(self, point_id: int, limit: int = 20) -> List[Dict]:
        point = StoragePoint.get(id=point_id)
        if not point:
            return []
        
        inspections = select(
            i for i in Inspection 
            if i.storage_point == point
        ).order_by(Inspection.inspection_time.desc()).limit(limit)
        
        return [
            {
                'id': i.id,
                'inspector': i.inspector,
                'inspection_time': i.inspection_time.isoformat(),
                'overall_status': i.overall_status,
                'items_count': len(i.items),
                'created_at': i.created_at.isoformat()
            }
            for i in inspections
        ]
    
    @db_session
    def get_all_inspections(self, start_date: Optional[datetime] = None, 
                           end_date: Optional[datetime] = None,
                           status: Optional[str] = None,
                           limit: int = 100) -> List[Dict]:
        query = select(i for i in Inspection)
        
        if start_date:
            query = query.where(lambda i: i.inspection_time >= start_date)
        
        if end_date:
            query = query.where(lambda i: i.inspection_time <= end_date)
        
        if status:
            query = query.where(lambda i: i.overall_status == status)
        
        inspections = query.order_by(Inspection.inspection_time.desc()).limit(limit)
        
        return [
            {
                'id': i.id,
                'point_id': i.storage_point.id,
                'point_name': i.storage_point.name,
                'point_location': i.storage_point.location,
                'inspector': i.inspector,
                'inspection_time': i.inspection_time.isoformat(),
                'overall_status': i.overall_status,
                'items_count': len(i.items),
                'created_at': i.created_at.isoformat()
            }
            for i in inspections
        ]
