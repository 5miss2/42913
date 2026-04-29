from datetime import datetime, timedelta
from typing import List, Dict, Any

from pony.orm import db_session, select, count, sum

from database import Inspection, InspectionItem, Hazard, Alert, StoragePoint, InspectionIndicator


class StatisticsManager:
    @db_session
    def get_overview_statistics(self) -> Dict[str, Any]:
        total_points = select(p for p in StoragePoint).count()
        
        total_inspections = select(i for i in Inspection).count()
        
        abnormal_inspections = select(
            i for i in Inspection if i.overall_status != '正常'
        ).count()
        
        total_hazards = select(h for h in Hazard).count()
        
        pending_hazards = select(
            h for h in Hazard if h.status not in ['已完成']
        ).count()
        
        total_alerts = select(a for a in Alert).count()
        
        unhandled_alerts = select(
            a for a in Alert if a.status != '已处理'
        ).count()
        
        return {
            'total_storage_points': total_points,
            'total_inspections': total_inspections,
            'abnormal_inspections': abnormal_inspections,
            'normal_inspection_rate': self._calculate_rate(
                total_inspections - abnormal_inspections, total_inspections
            ),
            'total_hazards': total_hazards,
            'pending_hazards': pending_hazards,
            'hazard_resolution_rate': self._calculate_rate(
                total_hazards - pending_hazards, total_hazards
            ),
            'total_alerts': total_alerts,
            'unhandled_alerts': unhandled_alerts,
            'alert_resolution_rate': self._calculate_rate(
                total_alerts - unhandled_alerts, total_alerts
            )
        }
    
    @db_session
    def get_inspection_trend(self, days: int = 30) -> List[Dict[str, Any]]:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        inspections = select(
            i for i in Inspection 
            if i.inspection_time >= start_date and i.inspection_time <= end_date
        ).order_by(Inspection.inspection_time)
        
        daily_stats = {}
        
        for inspection in inspections:
            date_key = inspection.inspection_time.date().isoformat()
            
            if date_key not in daily_stats:
                daily_stats[date_key] = {
                    'date': date_key,
                    'total': 0,
                    'normal': 0,
                    'abnormal': 0
                }
            
            daily_stats[date_key]['total'] += 1
            
            if inspection.overall_status == '正常':
                daily_stats[date_key]['normal'] += 1
            else:
                daily_stats[date_key]['abnormal'] += 1
        
        result = []
        for i in range(days):
            date = (end_date - timedelta(days=days - 1 - i)).date().isoformat()
            if date in daily_stats:
                result.append(daily_stats[date])
            else:
                result.append({
                    'date': date,
                    'total': 0,
                    'normal': 0,
                    'abnormal': 0
                })
        
        return result
    
    @db_session
    def get_inspection_by_point(self, limit: int = 10) -> List[Dict[str, Any]]:
        points = select(p for p in StoragePoint).order_by(StoragePoint.id)
        
        point_stats = []
        
        for point in points:
            total = select(
                i for i in Inspection if i.storage_point == point
            ).count()
            
            abnormal = select(
                i for i in Inspection 
                if i.storage_point == point and i.overall_status != '正常'
            ).count()
            
            point_stats.append({
                'point_id': point.id,
                'point_code': point.code,
                'point_name': point.name,
                'location': point.location,
                'total_inspections': total,
                'abnormal_inspections': abnormal,
                'normal_rate': self._calculate_rate(total - abnormal, total)
            })
        
        point_stats.sort(key=lambda x: x['total_inspections'], reverse=True)
        
        return point_stats[:limit]
    
    @db_session
    def get_inspection_by_indicator(self) -> List[Dict[str, Any]]:
        indicators = select(
            i for i in InspectionIndicator if i.is_active == True
        )
        
        indicator_stats = []
        
        for indicator in indicators:
            total = select(
                item for item in InspectionItem if item.indicator == indicator
            ).count()
            
            if total == 0:
                continue
            
            abnormal = select(
                item for item in InspectionItem 
                if item.indicator == indicator and item.result != '正常'
            ).count()
            
            indicator_stats.append({
                'indicator_id': indicator.id,
                'indicator_name': indicator.name,
                'category': indicator.category,
                'total_checks': total,
                'abnormal_count': abnormal,
                'abnormal_rate': self._calculate_rate(abnormal, total)
            })
        
        indicator_stats.sort(key=lambda x: x['abnormal_rate'], reverse=True)
        
        return indicator_stats
    
    @db_session
    def get_hazard_statistics(self) -> Dict[str, Any]:
        total = select(h for h in Hazard).count()
        
        by_level = {}
        for level in ['一般', '较大', '重大']:
            by_level[level] = select(
                h for h in Hazard if h.level == level
            ).count()
        
        by_status = {}
        for status in ['待整改', '整改中', '待复查', '已完成']:
            by_status[status] = select(
                h for h in Hazard if h.status == status
            ).count()
        
        return {
            'total': total,
            'by_level': by_level,
            'by_status': by_status,
            'resolution_rate': self._calculate_rate(
                by_status.get('已完成', 0), total
            )
        }
    
    @db_session
    def get_alert_statistics(self) -> Dict[str, Any]:
        total = select(a for a in Alert).count()
        
        by_type = {}
        for alert_type in ['泄漏', '温度异常', '压力异常', '浓度超限', '其他']:
            by_type[alert_type] = select(
                a for a in Alert if a.alert_type == alert_type
            ).count()
        
        by_level = {}
        for level in ['低', '中', '高']:
            by_level[level] = select(
                a for a in Alert if a.level == level
            ).count()
        
        by_status = {}
        for status in ['未处理', '处理中', '已处理']:
            by_status[status] = select(
                a for a in Alert if a.status == status
            ).count()
        
        return {
            'total': total,
            'by_type': by_type,
            'by_level': by_level,
            'by_status': by_status,
            'resolution_rate': self._calculate_rate(
                by_status.get('已处理', 0), total
            )
        }
    
    @db_session
    def get_recent_activities(self, limit: int = 20) -> List[Dict[str, Any]]:
        activities = []
        
        inspections = select(
            i for i in Inspection
        ).order_by(Inspection.inspection_time.desc()).limit(limit // 2)
        
        for inspection in inspections:
            activities.append({
                'type': 'inspection',
                'id': inspection.id,
                'point_name': inspection.storage_point.name,
                'inspector': inspection.inspector,
                'status': inspection.overall_status,
                'time': inspection.inspection_time.isoformat(),
                'description': f"巡查 {inspection.storage_point.name}"
            })
        
        hazards = select(
            h for h in Hazard
        ).order_by(Hazard.report_time.desc()).limit(limit // 2)
        
        for hazard in hazards:
            activities.append({
                'type': 'hazard',
                'id': hazard.id,
                'point_name': hazard.storage_point.name,
                'reporter': hazard.reporter,
                'level': hazard.level,
                'status': hazard.status,
                'time': hazard.report_time.isoformat() if hazard.report_time else None,
                'description': f"隐患报告: {hazard.description[:50]}{'...' if len(hazard.description) > 50 else ''}"
            })
        
        activities.sort(key=lambda x: x['time'] if x['time'] else '', reverse=True)
        
        return activities[:limit]
    
    def _calculate_rate(self, part: int, total: int) -> float:
        if total == 0:
            return 0.0
        return round(part / total * 100, 2)
