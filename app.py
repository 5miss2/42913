#!/usr/bin/env python
# -*- coding: utf-8 -*-

from flask import Flask, render_template, request, jsonify, redirect, url_for
from main import ChemicalWarehouseInspectionSystem

app = Flask(__name__)

system = None

def init_system():
    global system
    system = ChemicalWarehouseInspectionSystem()

@app.route('/')
def index():
    if not system:
        init_system()

    stats_result = system.get_overview_statistics()
    stats = stats_result['data'] if stats_result['success'] else {}

    categories_result = system.get_indicator_categories()
    categories = categories_result['data'] if categories_result['success'] else []

    points_result = system.get_all_storage_points()
    points = points_result['data'] if points_result['success'] else []

    indicators_result = system.get_indicator_statistics()
    indicator_stats = indicators_result['data'] if indicators_result['success'] else {}

    return render_template('index.html',
                         stats=stats,
                         categories=categories,
                         points=points,
                         indicator_stats=indicator_stats)

@app.route('/points')
def points():
    points_result = system.get_all_storage_points()
    points = points_result['data'] if points_result['success'] else []
    return render_template('points.html', points=points)

@app.route('/points/create', methods=['GET', 'POST'])
def create_point():
    if request.method == 'POST':
        code = request.form['code']
        name = request.form['name']
        location = request.form['location']
        result = system.create_storage_point(code, name, location)
        if result['success']:
            return redirect(url_for('points'))
        else:
            return render_template('create_point.html', error=result['error'])
    return render_template('create_point.html')

@app.route('/indicators')
def indicators():
    category = request.args.get('category')
    indicators_result = system.get_all_indicators(category=category, include_usage=True)
    indicators = indicators_result['data'] if indicators_result['success'] else []

    categories_result = system.get_indicator_categories()
    categories = categories_result['data'] if categories_result['success'] else []

    return render_template('indicators.html',
                         indicators=indicators,
                         categories=categories,
                         current_category=category)

@app.route('/indicators/create', methods=['GET', 'POST'])
def create_indicator():
    categories_result = system.get_indicator_categories()
    categories = categories_result['data'] if categories_result['success'] else []

    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        category = request.form['category']
        result = system.create_indicator(name, description, category)
        if result['success']:
            return redirect(url_for('indicators'))
        else:
            return render_template('create_indicator.html',
                                 error=result['error'],
                                 categories=categories)
    return render_template('create_indicator.html', categories=categories)

@app.route('/inspections')
def inspections():
    status = request.args.get('status')
    inspections_result = system.get_all_inspections(status=status)
    inspections = inspections_result['data'] if inspections_result['success'] else []
    return render_template('inspections.html', inspections=inspections)

@app.route('/inspections/scan', methods=['GET', 'POST'])
def scan_inspection():
    if request.method == 'POST':
        qr_code = request.form['qr_code']
        inspector = request.form.get('inspector', '当前用户')

        scan_result = system.scan_qr_code(qr_code)
        if scan_result['success']:
            point_info = scan_result['data']
            inspection_result = system.start_inspection(point_info['point_id'], inspector, qr_code)
            if inspection_result['success']:
                inspection_id = inspection_result['data']['id']
                return redirect(url_for('inspection_items', inspection_id=inspection_id))
            else:
                return render_template('scan_inspection.html', error=inspection_result['error'])
        else:
            return render_template('scan_inspection.html', error=scan_result['error'])
    return render_template('scan_inspection.html')

@app.route('/inspections/<int:inspection_id>/items', methods=['GET', 'POST'])
def inspection_items(inspection_id):
    if request.method == 'POST':
        indicator_id = int(request.form['indicator_id'])
        result_val = request.form['result']
        value = float(request.form.get('value', 0)) if request.form.get('value') else None
        notes = request.form.get('notes', '')

        result = system.add_inspection_item(inspection_id, indicator_id, result_val, value, notes)
        if result['success']:
            return redirect(url_for('inspection_items', inspection_id=inspection_id))
        else:
            return render_template('inspection_items.html', error=result['error'], inspection_id=inspection_id)

    indicators_result = system.get_all_indicators(active_only=True)
    indicators = indicators_result['data'] if indicators_result['success'] else []

    return render_template('inspection_items.html', inspection_id=inspection_id, indicators=indicators)

@app.route('/inspections/<int:inspection_id>/complete', methods=['POST'])
def complete_inspection(inspection_id):
    overall_status = request.form.get('overall_status', '正常')
    notes = request.form.get('notes', '')

    result = system.complete_inspection(inspection_id, overall_status, notes)
    if result['success']:
        return redirect(url_for('inspections'))
    return redirect(url_for('inspection_items', inspection_id=inspection_id))

@app.route('/hazards')
def hazards():
    status = request.args.get('status')
    hazards_result = system.get_all_hazards(status=status)
    hazards = hazards_result['data'] if hazards_result['success'] else []
    return render_template('hazards.html', hazards=hazards)

@app.route('/alerts')
def alerts():
    status = request.args.get('status')
    alerts_result = system.get_all_alerts(status=status)
    alerts = alerts_result['data'] if alerts_result['success'] else []
    return render_template('alerts.html', alerts=alerts)

@app.route('/api/statistics')
def api_statistics():
    stats_result = system.get_overview_statistics()
    if stats_result['success']:
        return jsonify(stats_result['data'])
    return jsonify({'error': '获取统计数据失败'}), 400

@app.route('/api/alert_check', methods=['POST'])
def api_alert_check():
    data = request.json
    point_id = data.get('point_id')
    value = data.get('value')

    if not point_id or value is None:
        return jsonify({'error': '参数不完整'}), 400

    result = system.check_leak_threshold(point_id, value)
    return jsonify(result)

@app.route('/api/handle_alert', methods=['POST'])
def api_handle_alert():
    data = request.json
    alert_id = data.get('alert_id')
    handled_by = data.get('handled_by')
    handling_notes = data.get('notes', '')

    if not alert_id or not handled_by:
        return jsonify({'error': '参数不完整'}), 400

    result = system.handle_alert(alert_id, handled_by, handling_notes)
    return jsonify(result)

if __name__ == '__main__':
    print("=" * 60)
    print("  危化品仓库巡查系统 Web界面")
    print("  访问地址: http://localhost:5001")
    print("=" * 60)
    init_system()
    app.run(debug=True, host='0.0.0.0', port=5001)
