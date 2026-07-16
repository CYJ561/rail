from flask import Flask, jsonify, render_template, request
from pyhive import hive
from config import HIVE_CONFIG
import traceback

app = Flask(__name__)
app.jinja_env.variable_start_string = '{{{'
app.jinja_env.variable_end_string = '}}}'


def get_hive_conn():
    """获取 Hive 连接 (使用 config 配置)"""
    return hive.Connection(**HIVE_CONFIG)


def get_metrics_by_city():
    """从 Hive 读取数据，按城市聚合计算三个指标"""
    try:
        conn = get_hive_conn()
        cursor = conn.cursor()
        
        sql = """
            SELECT
                macro_region,
                city,
                COUNT(station_name) AS station_total,
                AVG(total_mileage) AS total_mileage,
                AVG(total_invest) AS total_invest,
                AVG(oneway_runtime) AS oneway_runtime,
                CASE 
                    WHEN AVG(total_mileage) IS NULL OR AVG(total_mileage) = 0 THEN 0
                    ELSE COUNT(station_name) / AVG(total_mileage) 
                END AS density,
                CASE 
                    WHEN COUNT(station_name) IS NULL OR COUNT(station_name) = 0 THEN 0
                    ELSE AVG(total_invest) / COUNT(station_name) 
                END AS invest_per,
                CASE 
                    WHEN AVG(oneway_runtime) IS NULL OR AVG(oneway_runtime) = 0 THEN 0
                    ELSE AVG(total_mileage) / AVG(oneway_runtime) / 100 
                END AS speed_index
            FROM railway_merged
            GROUP BY macro_region, city
        """
        cursor.execute(sql)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = []
        for row in rows:
            # 安全转换，处理 None 值
            try:
                station_total = int(row[2]) if row[2] is not None else 0
                total_mileage = float(row[3]) if row[3] is not None else 0.0
                total_invest = float(row[4]) if row[4] is not None else 0.0
                oneway_runtime = float(row[5]) if row[5] is not None else 0.0
                density = float(row[6]) if row[6] is not None else 0.0
                invest_per = float(row[7]) if row[7] is not None else 0.0
                speed_index = float(row[8]) if row[8] is not None else 0.0
            except (ValueError, TypeError):
                continue  # 跳过异常数据
            
            data.append({
                'macro_region': row[0] or '',
                'city': row[1] or '',
                'station_total': station_total,
                'total_mileage': total_mileage,
                'total_invest': total_invest,
                'oneway_runtime': oneway_runtime,
                '路网覆盖密度': density,
                '单站投资集约度': invest_per,
                '线路运营时效指数': speed_index
            })
        
        return data
    
    except Exception as e:
        print("=" * 60)
        print("ERROR get_metrics_by_city:", str(e))
        traceback.print_exc()
        print("=" * 60)
        return []


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/regional_development')
def regional_development():
    """
    区域高铁发展质量接口（按城市聚合）
    参数:
        - group: 'region' 按大区分组返回, 其他或不传返回全部列表
    返回:
        {
            "code": 200,
            "data": [...] 或 {"华东": [...], "华北": [...]}
        }
    """
    data = get_metrics_by_city()
    if not data:
        return jsonify({'code': 500, 'error': '数据查询失败'}), 500
    
    group = request.args.get('group', type=str)
    if group == 'region':
        # 按地域分组
        regions = {}
        for row in data:
            r = row['macro_region']
            if r not in regions:
                regions[r] = []
            regions[r].append(row)
        return jsonify({'code': 200, 'data': regions})
    else:
        # 返回全部列表
        return jsonify({'code': 200, 'data': data})


if __name__ == '__main__':
    app.run(debug=True, port=5000)