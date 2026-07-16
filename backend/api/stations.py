import os
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from pyhive import hive
from config import HIVE_CONFIG
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from functools import lru_cache
import time

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static'), instance_path=os.path.dirname(os.path.abspath(__file__)))
CORS(app)

# 线程池
executor = ThreadPoolExecutor(max_workers=8)

# 缓存有效期（秒）
CACHE_TTL = 300  # 5分钟
cache_store = {}


def get_cache_key(year, region):
    """生成缓存key"""
    return f"{year}_{region}"


def get_cached_data(key):
    """获取缓存数据"""
    if key in cache_store:
        data, timestamp = cache_store[key]
        if time.time() - timestamp < CACHE_TTL:
            return data
        else:
            del cache_store[key]
    return None


def set_cached_data(key, data):
    """设置缓存数据"""
    cache_store[key] = (data, time.time())


def execute_query(sql, params=None):
    """执行单个查询（独立连接）"""
    conn = None
    cursor = None
    try:
        conn = hive.Connection(**HIVE_CONFIG)
        cursor = conn.cursor()
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        result = cursor.fetchall()
        return result
    except Exception as e:
        print(f"Query error: {e}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@app.route('/api/stations/analysis', methods=['GET'])
def get_stations_analysis():
    try:
        year = request.args.get('year', 2023, type=int)
        region = request.args.get('region', '全国')
        
        # ===== 检查缓存 =====
        cache_key = get_cache_key(year, region)
        cached_data = get_cached_data(cache_key)
        if cached_data:
            print("✅ 使用缓存数据")
            return jsonify({'code': 200, 'data': cached_data})
        
        print("⏳ 重新查询数据...")
        start_time = time.time()
        
        # ===== 定义所有 SQL =====
        sql_stats = """
            SELECT 
                COUNT(DISTINCT station_code) as total_stations,
                COUNT(DISTINCT line_code) as total_lines,
                COUNT(DISTINCT city) as total_cities,
                COUNT(DISTINCT macro_region) as total_regions,
                SUM(DISTINCT total_mileage) as total_mileage,
                SUM(total_passenger) as total_passenger,
                SUM(total_invest) as total_invest,
                AVG(platform_num / (daily_station_flow / 10000)) as avg_platform_ratio,
                AVG(transfer_line_num / platform_num) as avg_transfer_ratio,
                AVG(build_area / daily_station_flow) as avg_space_ratio
            FROM railway_merged
            WHERE daily_station_flow > 0 AND platform_num > 0
        """
        
        sql_region_stats = """
            SELECT 
                macro_region,
                COUNT(DISTINCT station_code) as station_count,
                COUNT(DISTINCT line_code) as line_count,
                SUM(DISTINCT total_mileage) as total_mileage,
                SUM(total_passenger) as total_passenger,
                AVG(platform_num / (daily_station_flow / 10000)) as avg_platform_ratio,
                AVG(transfer_line_num / platform_num) as avg_transfer_ratio,
                AVG(build_area / daily_station_flow) as avg_space_ratio
            FROM railway_merged 
            WHERE daily_station_flow > 0 AND platform_num > 0
            GROUP BY macro_region
            ORDER BY total_passenger DESC
        """
        
        sql_city_stats = """
            SELECT 
                city,
                COUNT(DISTINCT station_code) as station_count,
                SUM(DISTINCT total_mileage) as total_mileage,
                SUM(total_passenger) as total_passenger,
                AVG(platform_num / (daily_station_flow / 10000)) as avg_platform_ratio,
                AVG(transfer_line_num / platform_num) as avg_transfer_ratio,
                AVG(build_area / daily_station_flow) as avg_space_ratio,
                SUM(daily_station_flow) as total_daily_flow
            FROM railway_merged 
            WHERE daily_station_flow > 0 AND platform_num > 0
            GROUP BY city 
            ORDER BY total_passenger DESC 
            LIMIT 20
        """
        
        sql_line_stats = """
            SELECT 
                line_code, line_name, start_city, end_city,
                MAX(total_mileage) as total_mileage,
                MAX(design_max_speed) as design_max_speed,
                MAX(station_total) as station_total,
                AVG(daily_train_pair) as daily_train_pair,
                MAX(total_invest) as total_invest,
                SUM(total_passenger) as total_passenger
            FROM railway_merged 
            GROUP BY line_code, line_name, start_city, end_city
            ORDER BY total_passenger DESC 
            LIMIT 15
        """
        
        sql_year_trend = """
            SELECT 
                stat_year,
                COUNT(DISTINCT station_code) as station_count,
                COUNT(DISTINCT line_code) as line_count,
                SUM(DISTINCT total_mileage) as total_mileage,
                SUM(total_passenger) as total_passenger,
                SUM(total_invest) as total_invest,
                AVG(platform_num / (daily_station_flow / 10000)) as avg_platform_ratio,
                AVG(transfer_line_num / platform_num) as avg_transfer_ratio,
                AVG(build_area / daily_station_flow) as avg_space_ratio
            FROM railway_merged 
            WHERE stat_year >= 2000 AND daily_station_flow > 0 AND platform_num > 0
            GROUP BY stat_year 
            ORDER BY stat_year
        """
        
        sql_rank_stats = """
            SELECT 
                station_rank,
                COUNT(DISTINCT station_code) as station_count,
                AVG(platform_num / (daily_station_flow / 10000)) as avg_platform_ratio,
                AVG(transfer_line_num / platform_num) as avg_transfer_ratio,
                AVG(build_area / daily_station_flow) as avg_space_ratio,
                AVG(daily_station_flow) as avg_flow,
                AVG(platform_num) as avg_platform,
                AVG(transfer_line_num) as avg_transfer_lines
            FROM railway_merged 
            WHERE daily_station_flow > 0 AND platform_num > 0
            GROUP BY station_rank
        """
        
        sql_hub_comparison = """
            SELECT 
                is_transport_hub,
                COUNT(DISTINCT station_code) as station_count,
                AVG(platform_num / (daily_station_flow / 10000)) as avg_platform_ratio,
                AVG(transfer_line_num / platform_num) as avg_transfer_ratio,
                AVG(build_area / daily_station_flow) as avg_space_ratio,
                AVG(daily_station_flow) as avg_flow,
                AVG(platform_num) as avg_platform,
                AVG(transfer_line_num) as avg_transfer_lines
            FROM railway_merged 
            WHERE daily_station_flow > 0 AND platform_num > 0
            GROUP BY is_transport_hub
        """
        
        sql_speed_distribution = """
            SELECT 
                design_max_speed,
                COUNT(DISTINCT line_code) as line_count,
                SUM(DISTINCT total_mileage) as total_mileage,
                SUM(total_passenger) as total_passenger
            FROM railway_merged 
            GROUP BY design_max_speed
            ORDER BY design_max_speed
        """
        
        sql_top_stations = """
            SELECT 
                station_name, city, station_rank, 
                daily_station_flow, platform_num, transfer_line_num, build_area,
                platform_num / (daily_station_flow / 10000) as platform_resource_ratio,
                transfer_line_num / platform_num as transfer_matching_ratio,
                build_area / daily_station_flow as space_per_capita
            FROM railway_merged 
            WHERE daily_station_flow > 0 AND platform_num > 0
            ORDER BY daily_station_flow DESC 
            LIMIT 20
        """
        
        sql_region_data = """
            SELECT 
                macro_region as region,
                AVG(platform_num / (daily_station_flow / 10000)) as avg_val
            FROM railway_merged
            WHERE stat_year = %s AND daily_station_flow > 0 AND platform_num > 0
            GROUP BY macro_region
            ORDER BY avg_val DESC
        """
        
        if region != '全国':
            sql_detail_data = """
                SELECT 
                    line_name,
                    stat_year as year,
                    AVG(platform_num / (daily_station_flow / 10000)) as avg_val
                FROM railway_merged
                WHERE macro_region = '%s' AND stat_year >= 2015 
                  AND daily_station_flow > 0 AND platform_num > 0
                GROUP BY line_name, stat_year
                ORDER BY line_name, stat_year
            """ % region
        else:
            sql_detail_data = """
                SELECT 
                    line_name,
                    stat_year as year,
                    AVG(platform_num / (daily_station_flow / 10000)) as avg_val
                FROM railway_merged
                WHERE stat_year >= 2015 AND daily_station_flow > 0 AND platform_num > 0
                GROUP BY line_name, stat_year
                ORDER BY line_name, stat_year
                LIMIT 30
            """
        
        # ===== 并行执行所有查询 =====
        with ThreadPoolExecutor(max_workers=8) as pool:
            futures = {
                'stats': pool.submit(execute_query, sql_stats),
                'region_stats': pool.submit(execute_query, sql_region_stats),
                'city_stats': pool.submit(execute_query, sql_city_stats),
                'line_stats': pool.submit(execute_query, sql_line_stats),
                'year_trend': pool.submit(execute_query, sql_year_trend),
                'rank_stats': pool.submit(execute_query, sql_rank_stats),
                'hub_comparison': pool.submit(execute_query, sql_hub_comparison),
                'speed_distribution': pool.submit(execute_query, sql_speed_distribution),
                'top_stations': pool.submit(execute_query, sql_top_stations),
                'region_data': pool.submit(execute_query, sql_region_data, (year,)),
                'detail_data': pool.submit(execute_query, sql_detail_data),
            }
            
            results = {}
            for key, future in futures.items():
                try:
                    results[key] = future.result(timeout=60)
                except Exception as e:
                    print(f"Query {key} failed: {e}")
                    results[key] = []
        
        stats = results.get('stats') or []
        region_stats = results.get('region_stats') or []
        city_stats = results.get('city_stats') or []
        line_stats = results.get('line_stats') or []
        year_trend = results.get('year_trend') or []
        rank_stats = results.get('rank_stats') or []
        hub_comparison = results.get('hub_comparison') or []
        speed_distribution = results.get('speed_distribution') or []
        top_stations = results.get('top_stations') or []
        region_data = results.get('region_data') or []
        detail_data = results.get('detail_data') or []
        
        elapsed = time.time() - start_time
        print(f"⏱️ 查询完成，耗时: {elapsed:.2f}秒")
        
        # ===== 组装返回数据 =====
        data = {
            'overview': {
                'total_stations': stats[0] if stats and len(stats) > 0 else 0,
                'total_lines': stats[1] if stats and len(stats) > 1 else 0,
                'total_cities': stats[2] if stats and len(stats) > 2 else 0,
                'total_regions': stats[3] if stats and len(stats) > 3 else 0,
                'total_mileage': round((stats[4] or 0) / 10000, 2) if stats and len(stats) > 4 else 0,
                'total_passenger': round((stats[5] or 0) / 10000, 2) if stats and len(stats) > 5 else 0,
                'total_invest': round((stats[6] or 0) / 100000000, 2) if stats and len(stats) > 6 else 0,
                'avg_platform_ratio': round(stats[7] or 0, 4) if stats and len(stats) > 7 else 0,
                'avg_transfer_ratio': round(stats[8] or 0, 4) if stats and len(stats) > 8 else 0,
                'avg_space_ratio': round(stats[9] or 0, 4) if stats and len(stats) > 9 else 0
            },
            'region_stats': [
                {
                    'macro_region': row[0],
                    'station_count': row[1],
                    'line_count': row[2],
                    'total_mileage': row[3],
                    'total_passenger': row[4],
                    'avg_platform_ratio': round(row[5] or 0, 4),
                    'avg_transfer_ratio': round(row[6] or 0, 4),
                    'avg_space_ratio': round(row[7] or 0, 4)
                }
                for row in region_stats if row
            ],
            'city_stats': [
                {
                    'city': row[0],
                    'station_count': row[1],
                    'total_mileage': row[2],
                    'total_passenger': row[3],
                    'avg_platform_ratio': round(row[4] or 0, 4),
                    'avg_transfer_ratio': round(row[5] or 0, 4),
                    'avg_space_ratio': round(row[6] or 0, 4),
                    'total_daily_flow': round(row[7] or 0, 2)
                }
                for row in city_stats if row
            ],
            'line_stats': [
                {
                    'line_code': row[0],
                    'line_name': row[1],
                    'start_city': row[2],
                    'end_city': row[3],
                    'total_mileage': row[4],
                    'design_max_speed': row[5],
                    'station_total': row[6],
                    'daily_train_pair': round(row[7] or 0, 2),
                    'total_invest': row[8],
                    'total_passenger': row[9]
                }
                for row in line_stats if row and len(row) > 9
            ],
            'year_trend': [
                {
                    'stat_year': row[0],
                    'station_count': row[1],
                    'line_count': row[2],
                    'total_mileage': row[3],
                    'total_passenger': row[4],
                    'total_invest': row[5],
                    'avg_platform_ratio': round(row[6] or 0, 4),
                    'avg_transfer_ratio': round(row[7] or 0, 4),
                    'avg_space_ratio': round(row[8] or 0, 4)
                }
                for row in year_trend if row
            ],
            'rank_stats': [
                {
                    'station_rank': row[0],
                    'station_count': row[1],
                    'avg_platform_ratio': round(row[2] or 0, 4),
                    'avg_transfer_ratio': round(row[3] or 0, 4),
                    'avg_space_ratio': round(row[4] or 0, 4),
                    'avg_flow': round(row[5] or 0, 2),
                    'avg_platform': round(row[6] or 0, 2),
                    'avg_transfer_lines': round(row[7] or 0, 2)
                }
                for row in rank_stats if row
            ],
            'hub_comparison': [
                {
                    'is_transport_hub': row[0],
                    'station_count': row[1],
                    'avg_platform_ratio': round(row[2] or 0, 4),
                    'avg_transfer_ratio': round(row[3] or 0, 4),
                    'avg_space_ratio': round(row[4] or 0, 4),
                    'avg_flow': round(row[5] or 0, 2),
                    'avg_platform': round(row[6] or 0, 2),
                    'avg_transfer_lines': round(row[7] or 0, 2)
                }
                for row in hub_comparison if row
            ],
            'speed_distribution': [
                {
                    'design_max_speed': row[0],
                    'line_count': row[1],
                    'total_mileage': row[2],
                    'total_passenger': row[3]
                }
                for row in speed_distribution if row
            ],
            'top_stations': [
                {
                    'station_name': row[0],
                    'city': row[1],
                    'station_rank': row[2],
                    'daily_station_flow': round(row[3] or 0, 2),
                    'platform_num': row[4],
                    'transfer_line_num': row[5],
                    'build_area': row[6],
                    'platform_resource_ratio': round(row[7] or 0, 4),
                    'transfer_matching_ratio': round(row[8] or 0, 4),
                    'space_per_capita': round(row[9] or 0, 4)
                }
                for row in top_stations if row and len(row) > 9
            ],
            'region_data': [
                {
                    'region': row[0],
                    'avg_val': round(row[1] or 0, 6)
                }
                for row in region_data if row
            ],
            'detail_data': [
                {
                    'line_name': row[0],
                    'year': row[1],
                    'avg_val': round(row[2] or 0, 6)
                }
                for row in detail_data if row
            ]
        }
        
        # ===== 存入缓存 =====
        set_cached_data(cache_key, data)
        
        return jsonify({'code': 200, 'data': data})
    
    except Exception as e:
        print("=" * 60)
        print("ERROR:", str(e))
        print("=" * 60)
        traceback.print_exc()
        print("=" * 60)
        return jsonify({'code': 500, 'error': str(e), 'trace': traceback.format_exc()}), 500


@app.route('/')
def index():
    return app.send_static_file('index.html')


@app.route('/test')
def test():
    return app.send_static_file('test.html')


@app.route('/api/cache/clear', methods=['POST'])
def clear_cache():
    """手动清除缓存"""
    global cache_store
    cache_store = {}
    return jsonify({'code': 200, 'message': 'Cache cleared'})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)