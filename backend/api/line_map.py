from flask import request, jsonify
from pyhive import hive
from config import HIVE_CONFIG

def get_line_map():
    try:
        year = request.args.get('year', 2023, type=int)
        
        conn = hive.Connection(**HIVE_CONFIG)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                line_name,
                start_city,
                end_city,
                MAX(design_max_speed) as max_speed,
                SUM(total_passenger) as total_passenger
            FROM railway_merged
            WHERE stat_year = %s
            GROUP BY line_name, start_city, end_city
            ORDER BY total_passenger DESC
        """, (year,))
        
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        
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
    # ===== 添加缺失城市 =====
    '长春': [125.3, 43.9],
    '沈阳': [123.4, 41.8],
    '天津': [117.2, 39.1],
    '石家庄': [114.5, 38.0],
    '太原': [112.5, 37.9],
    '呼和浩特': [111.7, 40.8],
    '银川': [106.3, 38.5],
    '西宁': [101.8, 36.6],
    '兰州': [103.8, 36.1],
    '乌鲁木齐': [87.6, 43.8],
    '拉萨': [91.1, 29.6],
    '南宁': [108.4, 22.8],
    '海口': [110.3, 20.0],
}
        
        lines = []
        cities = {}
        
        for row in data:
            line_name = row[0]
            start_city = row[1]
            end_city = row[2]
            max_speed = row[3]
            total_passenger = row[4]
            
            start_coord = city_coords.get(start_city)
            end_coord = city_coords.get(end_city)
            
            if not start_coord or not end_coord:
                continue
            
            lines.append({
                'line_name': line_name,
                'start_city': start_city,
                'end_city': end_city,
                'start_coord': start_coord,
                'end_coord': end_coord,
                'max_speed': max_speed,
                'total_passenger': total_passenger
            })
            
            cities[start_city] = start_coord
            cities[end_city] = end_coord
        
        return jsonify({
            'lines': lines,
            'cities': [{'name': name, 'coord': coord} for name, coord in cities.items()]
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500