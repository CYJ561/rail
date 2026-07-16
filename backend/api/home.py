from flask import request, jsonify
from pyhive import hive
from config import HIVE_CONFIG
import traceback

def get_home():
    try:
        year = request.args.get('year', 2023, type=int)
        
        conn = hive.Connection(**HIVE_CONFIG)
        cursor = conn.cursor()
        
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
        
        data = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return jsonify({
            'total_passenger': data[0] or 0,
            'total_capacity': data[1] or 0,
            'total_invest': data[2] or 0,
            'line_count': data[3] or 0,
            'station_count': data[4] or 0,
            'max_speed': data[5] or 0,
            'region_count': data[6] or 0,
            'avg_capacity': round(data[7] or 0, 0)
        })
    
    except Exception as e:
        print("=" * 60)
        print("ERROR:", str(e))
        print("=" * 60)
        traceback.print_exc()
        print("=" * 60)
        return jsonify({'error': str(e), 'trace': traceback.format_exc()}), 500