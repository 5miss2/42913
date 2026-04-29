# 数据库配置
DATABASE_CONFIG = {
    'provider': 'sqlite',
    'filename': 'chemical_warehouse.db',
    'create_db': True
}

# 系统配置
SYSTEM_CONFIG = {
    'app_name': '危化品仓库巡查系统',
    'version': '1.0.0',
    'qr_code_size': 10,
    'qr_code_border': 4
}

# 预警配置
ALERT_CONFIG = {
    'leak_threshold': 0.1,  # 泄漏阈值（假设单位为ppm）
    'check_frequency': 3600,  # 检查频率（秒）
    'alert_levels': {
        'low': {'threshold': 0.05, 'action': '记录'},
        'medium': {'threshold': 0.1, 'action': '通知管理员'},
        'high': {'threshold': 0.2, 'action': '紧急处理'}
    }
}
