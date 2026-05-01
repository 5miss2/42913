from datetime import datetime
from pony.orm import Database, Required, Optional, Set, PrimaryKey

from config import DATABASE_CONFIG

db = Database()


class StoragePoint(db.Entity):
    id = PrimaryKey(int, auto=True)
    code = Required(str, unique=True)  # 点位编码
    name = Required(str)  # 点位名称
    location = Required(str)  # 位置描述
    qr_code = Optional(str)  # 二维码内容
    created_at = Required(datetime, default=datetime.now)
    updated_at = Required(datetime, default=datetime.now)
    chemicals = Set('Chemical')  # 存储的化学品
    inspections = Set('Inspection')  # 巡查记录
    hazards = Set('Hazard')  # 隐患记录
    alerts = Set('Alert')  # 预警记录


class Chemical(db.Entity):
    id = PrimaryKey(int, auto=True)
    name = Required(str)  # 化学品名称
    cas_number = Optional(str)  # CAS号
    hazard_level = Required(str)  # 危险等级
    storage_point = Required(StoragePoint)  # 所属存储点位
    quantity = Required(float)  # 存储数量
    unit = Required(str, default='kg')  # 单位
    created_at = Required(datetime, default=datetime.now)
    updated_at = Required(datetime, default=datetime.now)


class InspectionIndicator(db.Entity):
    id = PrimaryKey(int, auto=True)
    name = Required(str)  # 指标名称
    description = Optional(str)  # 指标描述
    category = Required(str)  # 指标分类（如：环境、安全、设备）
    is_active = Required(bool, default=True)  # 是否启用
    created_at = Required(datetime, default=datetime.now)
    updated_at = Required(datetime, default=datetime.now)
    inspection_items = Set('InspectionItem')  # 巡查项


class Inspection(db.Entity):
    id = PrimaryKey(int, auto=True)
    storage_point = Required(StoragePoint)  # 巡查点位
    inspector = Required(str)  # 巡查人
    inspection_time = Required(datetime, default=datetime.now)
    qr_code_scanned = Required(str)  # 扫描的二维码
    items = Set('InspectionItem')  # 巡查项
    overall_status = Required(str, default='正常')  # 整体状态
    notes = Optional(str)  # 备注
    created_at = Required(datetime, default=datetime.now)


class InspectionItem(db.Entity):
    id = PrimaryKey(int, auto=True)
    inspection = Required(Inspection)  # 所属巡查记录
    indicator = Required(InspectionIndicator)  # 对应检查指标
    result = Required(str)  # 检查结果（如：正常、异常）
    value = Optional(float)  # 测量值（如适用）
    notes = Optional(str)  # 备注
    created_at = Required(datetime, default=datetime.now)


class Hazard(db.Entity):
    id = PrimaryKey(int, auto=True)
    storage_point = Required(StoragePoint)  # 隐患点位
    description = Required(str)  # 隐患描述
    level = Required(str)  # 隐患等级
    reporter = Required(str)  # 报告人
    report_time = Required(datetime, default=datetime.now)
    status = Required(str, default='待整改')  # 状态（待整改、整改中、待复查、已完成）
    rectification_measures = Optional(str)  # 整改措施
    rectification_person = Optional(str)  # 整改人
    rectification_time = Optional(datetime)  # 整改时间
    recheck_result = Optional(str)  # 复查结果
    recheck_person = Optional(str)  # 复查人
    recheck_time = Optional(datetime)  # 复查时间
    created_at = Required(datetime, default=datetime.now)
    updated_at = Required(datetime, default=datetime.now)


class Alert(db.Entity):
    id = PrimaryKey(int, auto=True)
    storage_point = Required(StoragePoint)  # 预警点位
    alert_type = Required(str)  # 预警类型（如：泄漏、温度、压力）
    level = Required(str)  # 预警等级（低、中、高）
    description = Required(str)  # 预警描述
    value = Optional(float)  # 触发值
    threshold = Optional(float)  # 阈值
    alert_time = Required(datetime, default=datetime.now)
    status = Required(str, default='未处理')  # 状态（未处理、处理中、已处理）
    handled_by = Optional(str)  # 处理人
    handled_time = Optional(datetime)  # 处理时间
    handling_notes = Optional(str)  # 处理备注
    created_at = Required(datetime, default=datetime.now)
    updated_at = Required(datetime, default=datetime.now)


def init_database():
    db.bind(**DATABASE_CONFIG)
    db.generate_mapping(create_tables=True)
    print("数据库初始化完成")
