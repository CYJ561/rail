# api/investment.py
from flask import request, jsonify
from pyhive import hive
from config import HIVE_CONFIG
import traceback

def get_hive_conn():
    """获取 Hive 连接 (使用 config 配置)"""
    return hive.Connection(**HIVE_CONFIG)


# ================================================================
# 接口 1：大区聚合（对应主入口的 /api/investment/efficiency）
# ================================================================
def get_investment_efficiency():
    """获取投资效率数据（大区聚合）"""
    try:
        year = request.args.get('year', type=int)
        conn = get_hive_conn()
        cursor = conn.cursor()
        
        if year:
            sql = """
                SELECT
                    macro_region as region,
                    AVG(total_passenger / total_invest * 10000) as avg_val
                FROM railway_merged
                WHERE total_invest > 0
                  AND stat_year = %s
                GROUP BY macro_region
                ORDER BY avg_val DESC
            """
            cursor.execute(sql, (year,))
        else:
            sql = """
                SELECT
                    macro_region as region,
                    AVG(total_passenger / total_invest * 10000) as avg_val
                FROM railway_merged
                WHERE total_invest > 0
                GROUP BY macro_region
                ORDER BY avg_val DESC
            """
            cursor.execute(sql)
        
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify([
            {'region': row[0], 'avg_val': float(row[1])}
            for row in data
        ])
    
    except Exception as e:
        print("=" * 60)
        print("ERROR /api/investment/efficiency:", str(e))
        traceback.print_exc()
        print("=" * 60)
        return jsonify({'error': str(e), 'trace': traceback.format_exc()}), 500


# ================================================================
# 接口 2：线路年度明细（对应主入口的 /api/investment/detail）
# ================================================================
def get_investment_detail():
    """获取投资效率详情（线路年度趋势）"""
    try:
        year = request.args.get('year', type=int)
        region = request.args.get('region', type=str)
        
        conn = get_hive_conn()
        cursor = conn.cursor()
        
        if region and year:
            sql = """
                SELECT
                    line_name,
                    stat_year as year,
                    AVG(total_passenger / total_invest * 10000) as avg_val
                FROM railway_merged
                WHERE total_invest > 0
                  AND macro_region = %s
                  AND stat_year = %s
                GROUP BY line_name, stat_year
                ORDER BY line_name, stat_year
            """
            cursor.execute(sql, (region, year))
        elif region:
            sql = """
                SELECT
                    line_name,
                    stat_year as year,
                    AVG(total_passenger / total_invest * 10000) as avg_val
                FROM railway_merged
                WHERE total_invest > 0
                  AND macro_region = %s
                GROUP BY line_name, stat_year
                ORDER BY line_name, stat_year
            """
            cursor.execute(sql, (region,))
        elif year:
            sql = """
                SELECT
                    line_name,
                    stat_year as year,
                    AVG(total_passenger / total_invest * 10000) as avg_val
                FROM railway_merged
                WHERE total_invest > 0
                  AND stat_year = %s
                GROUP BY line_name, stat_year
                ORDER BY line_name, stat_year
            """
            cursor.execute(sql, (year,))
        else:
            sql = """
                SELECT
                    line_name,
                    stat_year as year,
                    AVG(total_passenger / total_invest * 10000) as avg_val
                FROM railway_merged
                WHERE total_invest > 0
                GROUP BY line_name, stat_year
                ORDER BY line_name, stat_year
            """
            cursor.execute(sql)
        
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify([
            {'line_name': row[0], 'year': int(row[1]), 'avg_val': float(row[2])}
            for row in data
        ])
    
    except Exception as e:
        print("=" * 60)
        print("ERROR /api/investment/detail:", str(e))
        traceback.print_exc()
        print("=" * 60)
        return jsonify({'error': str(e), 'trace': traceback.format_exc()}), 500


# ================================================================
# 接口 3：客货比趋势（折线图数据）
# ================================================================
def get_ratio_heatmap():
    """获取各大区年度客货比（用于折线图）"""
    try:
        year = request.args.get('year', type=int)
        region = request.args.get('region', type=str)

        conn = get_hive_conn()
        cursor = conn.cursor()

        if region and year:
            sql = """
                SELECT
                    stat_year,
                    macro_region,
                    AVG(freight_volume / total_passenger) as ratio_val
                FROM railway_merged
                WHERE total_passenger > 0
                  AND macro_region = %s
                  AND stat_year = %s
                GROUP BY stat_year, macro_region
                ORDER BY stat_year
            """
            cursor.execute(sql, (region, year))
        elif region:
            sql = """
                SELECT
                    stat_year,
                    macro_region,
                    AVG(freight_volume / total_passenger) as ratio_val
                FROM railway_merged
                WHERE total_passenger > 0
                  AND macro_region = %s
                GROUP BY stat_year, macro_region
                ORDER BY stat_year
            """
            cursor.execute(sql, (region,))
        elif year:
            sql = """
                SELECT
                    stat_year,
                    macro_region,
                    AVG(freight_volume / total_passenger) as ratio_val
                FROM railway_merged
                WHERE total_passenger > 0
                  AND stat_year = %s
                GROUP BY stat_year, macro_region
                ORDER BY stat_year
            """
            cursor.execute(sql, (year,))
        else:
            sql = """
                SELECT
                    stat_year,
                    macro_region,
                    AVG(freight_volume / total_passenger) as ratio_val
                FROM railway_merged
                WHERE total_passenger > 0
                GROUP BY stat_year, macro_region
                ORDER BY stat_year
            """
            cursor.execute(sql)
        
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = [
            {
                'stat_year': int(row[0]),
                'macro_region': row[1],
                'ratio_val': float(row[2] or 0)
            }
            for row in rows
        ]
        
        return jsonify(data)

    except Exception as e:
        print("=" * 60)
        print("ERROR /api/investment/ratio_heatmap:", str(e))
        traceback.print_exc()
        print("=" * 60)
        return jsonify({'error': str(e), 'trace': traceback.format_exc()}), 500


# ================================================================
# 接口 4：车站客流负荷（矩形树图数据）
# ================================================================
# ================================================================
# 接口 4：城市客流负荷（地图热力图数据）
# ================================================================
def get_city_load_heatmap():
    """获取各大区内各城市的车站客流负荷数据（用于地图热力图）"""
    try:
        # 获取前端传递的年份和区域参数
        year = request.args.get('year', type=int)
        region = request.args.get('region', type=str)

        conn = get_hive_conn()
        cursor = conn.cursor()

        # 核心 SQL：按大区和城市聚合计算客流负荷
        # 使用 SUM(daily_station_flow) 得出该城市总流量负荷，防止数据颗粒度太细导致稀疏
        if region and year:
            sql = """
                SELECT
                    macro_region,
                    city,
                    SUM(daily_station_flow) as load_val
                FROM railway_merged
                WHERE daily_station_flow > 0
                  AND macro_region = %s
                  AND stat_year = %s
                GROUP BY macro_region, city
                ORDER BY load_val DESC
            """
            cursor.execute(sql, (region, year))
        elif region:
            sql = """
                SELECT
                    macro_region,
                    city,
                    SUM(daily_station_flow) as load_val
                FROM railway_merged
                WHERE daily_station_flow > 0
                  AND macro_region = %s
                GROUP BY macro_region, city
                ORDER BY load_val DESC
            """
            cursor.execute(sql, (region,))
        elif year:
            sql = """
                SELECT
                    macro_region,
                    city,
                    SUM(daily_station_flow) as load_val
                FROM railway_merged
                WHERE daily_station_flow > 0
                  AND stat_year = %s
                GROUP BY macro_region, city
                ORDER BY load_val DESC
            """
            cursor.execute(sql, (year,))
        else:
            sql = """
                SELECT
                    macro_region,
                    city,
                    SUM(daily_station_flow) as load_val
                FROM railway_merged
                WHERE daily_station_flow > 0
                GROUP BY macro_region, city
                ORDER BY load_val DESC
            """
            cursor.execute(sql)
        
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        # 格式化为前端 ECharts 地图热力图所需的 JSON 结构
        data = [
            {
                'macro_region': row[0],
                'city': row[1],
                'load_val': float(row[2] or 0)
            }
            for row in rows
        ]
        
        return jsonify(data)

    except Exception as e:
        print("=" * 60)
        print("ERROR /api/investment/city_load:", str(e))
        traceback.print_exc()
        print("=" * 60)
        return jsonify({'error': str(e), 'trace': traceback.format_exc()}), 500