from flask import Blueprint, jsonify
from pyhive import hive
from config import HIVE_CONFIG
import traceback

sdma_bp = Blueprint('sdma', __name__)

def get_hive_conn():
    """获取 Hive 连接"""
    return hive.Connection(**HIVE_CONFIG)


@sdma_bp.route('/region_index', methods=['GET'])
def get_region_index():
    """获取各大区运力与客流匹配分析数据"""
    try:
        conn = get_hive_conn()
        cur = conn.cursor()
        
        sql = """
            SELECT macro_region,
                   SUM(daily_train_pair) AS sum_train,
                   SUM(total_mileage) AS sum_mile,
                   SUM(total_passenger) AS sum_pass
            FROM railway_merged
            WHERE stat_year = 2023
            GROUP BY macro_region
        """
        cur.execute(sql)
        rows = cur.fetchall()
        cur.close()
        conn.close()

        res_list = []
        for row in rows:
            region = row[0]
            # 安全转换，处理 None 值
            sum_train = float(row[1]) if row[1] is not None else 0.0
            sum_mile = float(row[2]) if row[2] is not None else 0.0
            sum_pass = float(row[3]) if row[3] is not None else 0.0

            if sum_mile == 0 or sum_train == 0:
                continue

            capacityDensity = (sum_train * 365) / sum_mile
            passengerDensity = sum_pass / sum_mile
            avgPassPerTrain = sum_pass / (sum_train * 365)

            res_list.append({
                "macroRegion": region,
                "capacityDensity": round(capacityDensity, 4),
                "passengerDensity": round(passengerDensity, 4),
                "avgPassPerTrain": round(avgPassPerTrain, 4)
            })
        
        return jsonify({"code": 200, "data": res_list})
    
    except Exception as e:
        print("=" * 60)
        print("ERROR /api/sdma/region_index:", str(e))
        traceback.print_exc()
        print("=" * 60)
        return jsonify({"code": 500, "error": str(e)}), 500