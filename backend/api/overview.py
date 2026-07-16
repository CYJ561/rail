from flask import request, jsonify
from pyhive import hive
from config import HIVE_CONFIG
import traceback

def get_overview():
    try:
        year = request.args.get('year', 2023, type=int)
        
        conn = hive.Connection(**HIVE_CONFIG)
        cursor = conn.cursor()
        
        # ===== 1. 统计卡片 =====
        cursor.execute("""
            SELECT 
                SUM(total_passenger) as total_passenger,
                SUM(daily_train_pair) as total_capacity,
                SUM(total_invest) as total_invest,
                COUNT(DISTINCT line_code) as line_count,
                COUNT(DISTINCT station_code) as station_count,
                MAX(design_max_speed) as max_speed,
                COUNT(DISTINCT macro_region) as region_count,
                AVG(daily_train_pair) as avg_capacity
            FROM railway_merged
            WHERE stat_year = %s
        """, (year,))
        stats = cursor.fetchone()
        
        # ===== 2. 区域运力分布（饼图） =====
        cursor.execute("""
            SELECT 
                macro_region as region,
                SUM(daily_train_pair) as total_capacity
            FROM railway_merged
            WHERE stat_year = %s
            GROUP BY macro_region
            ORDER BY total_capacity DESC
        """, (year,))
        regions = cursor.fetchall()
        
        # ===== 3. 年度运力趋势 =====
        cursor.execute("""
            SELECT 
                stat_year as year,
                SUM(daily_train_pair) as total_capacity
            FROM railway_merged
            GROUP BY stat_year
            ORDER BY stat_year
        """)
        yearly = cursor.fetchall()
        
        # ===== 4. 区域投资分析 =====
        cursor.execute("""
            SELECT 
                macro_region as region,
                SUM(total_invest) as total_invest,
                AVG(total_invest) as avg_invest
            FROM railway_merged
            WHERE stat_year = %s
            GROUP BY macro_region
            ORDER BY total_invest DESC
        """, (year,))
        invest = cursor.fetchall()
        
        # ===== 5. 地图线路 =====
        cursor.execute("""
            SELECT 
                line_name,
                start_city,
                end_city,
                MAX(design_max_speed) as max_speed,
                SUM(daily_train_pair) as total_capacity
            FROM railway_merged
            WHERE stat_year = %s
            GROUP BY line_name, start_city, end_city
            ORDER BY total_capacity DESC
        """, (year,))
        lines = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        # ===== 城市坐标 =====
        city_coords = {
            '北京': [116.4, 39.9], '上海': [121.5, 31.2], '广州': [113.3, 23.1],
            '深圳': [114.1, 22.5], '香港': [114.2, 22.3], '昆明': [102.7, 25.0],
            '哈尔滨': [126.6, 45.8], '大连': [121.6, 38.9], '成都': [104.1, 30.6],
            '重庆': [106.5, 29.6], '西安': [108.9, 34.3], '郑州': [113.7, 34.8],
            '合肥': [117.3, 31.8], '福州': [119.3, 26.1], '厦门': [118.1, 24.5],
            '长沙': [113.0, 28.2], '武汉': [114.3, 30.6], '南京': [118.8, 32.1],
            '杭州': [120.2, 30.3], '南昌': [115.9, 28.7], '贵阳': [106.7, 26.6],
            '南宁': [108.4, 22.8], '兰州': [103.8, 36.1], '乌鲁木齐': [87.6, 43.8],
            '拉萨': [91.1, 29.6], '台北': [121.5, 25.0], '海口': [110.3, 20.0],
            '银川': [106.3, 38.5], '西宁': [101.8, 36.6], '呼和浩特': [111.7, 40.8],
            '太原': [112.5, 37.9], '石家庄': [114.5, 38.0], '济南': [117.0, 36.7],
            '青岛': [120.4, 36.1], '苏州': [120.6, 31.3], '无锡': [120.3, 31.6],
            '常州': [119.9, 31.8], '徐州': [117.2, 34.3], '宁波': [121.6, 29.9],
            '温州': [120.7, 28.0], '金华': [119.6, 29.1], '绍兴': [120.6, 30.0],
            '嘉兴': [120.8, 30.8], '湖州': [120.1, 30.9], '台州': [121.4, 28.7],
            '长春': [125.3, 43.9], '沈阳': [123.4, 41.8], '天津': [117.2, 39.1],
        }
        
        # ===== 组装线路数据 =====
        line_list = []
        city_set = {}
        for row in lines:
            line_name, start_city, end_city, max_speed, total_capacity = row
            start_coord = city_coords.get(start_city)
            end_coord = city_coords.get(end_city)
            if not start_coord or not end_coord:
                continue
            line_list.append({
                'line_name': line_name,
                'start_city': start_city,
                'end_city': end_city,
                'start_coord': start_coord,
                'end_coord': end_coord,
                'max_speed': max_speed,
                'total_capacity': total_capacity
            })
            city_set[start_city] = start_coord
            city_set[end_city] = end_coord
        
        cities = [{'name': k, 'coord': v} for k, v in city_set.items()]
        
        return jsonify({
            'stats': {
                'total_passenger': stats[0] or 0,
                'total_capacity': stats[1] or 0,
                'total_invest': stats[2] or 0,
                'line_count': stats[3] or 0,
                'station_count': stats[4] or 0,
                'max_speed': stats[5] or 0,
                'region_count': stats[6] or 0,
                'avg_capacity': round(stats[7] or 0, 0)
            },
            'regions': [
                {'region': row[0], 'total_capacity': row[1]} 
                for row in regions
            ],
            'yearly': [
                {'year': row[0], 'total_capacity': row[1]} 
                for row in yearly
            ],
            'invest': [
                {'region': row[0], 'total_invest': row[1], 'avg_invest': row[2]} 
                for row in invest
            ],
            'lines': line_list,
            'cities': cities
        })
    
    except Exception as e:
        print("=" * 60)
        print("ERROR:", str(e))
        print("=" * 60)
        traceback.print_exc()
        print("=" * 60)
        return jsonify({'error': str(e), 'trace': traceback.format_exc()}), 500