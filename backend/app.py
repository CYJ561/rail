from flask import Flask, jsonify
from flask_cors import CORS
from api.overview import get_overview
from api.line_map import get_line_map
from api.home import get_home
from api.investment import get_investment_efficiency, get_investment_detail, get_ratio_heatmap, get_city_load_heatmap
from api.SupplyDemandMatchingAnalysis import sdma_bp
from api.RegionalDevelopment import regional_development
from api.stations import get_stations_analysis  # 车站综合分析接口（已合并）

app = Flask(__name__)
CORS(app)

# ============================================================
# 原有接口
# ============================================================
app.add_url_rule('/api/overview', 'overview', get_overview)
app.add_url_rule('/api/line/map', 'line_map', get_line_map)
app.add_url_rule('/api/home', 'home', get_home)

# ============================================================
# 投资效率分析接口
# ============================================================
app.add_url_rule('/api/investment/efficiency', 'investment_efficiency', get_investment_efficiency)
app.add_url_rule('/api/investment/detail', 'investment_detail', get_investment_detail)
app.add_url_rule('/api/investment/ratio_heatmap', 'ratio_heatmap', get_ratio_heatmap)
app.add_url_rule('/api/investment/city_load', 'city_load', get_city_load_heatmap)

# ============================================================
# 运力与客流匹配分析接口 (SDMA)
# ============================================================
app.register_blueprint(sdma_bp, url_prefix='/api/sdma')

# ============================================================
# 区域高铁发展质量接口 (RHRDQ)
# ============================================================
app.add_url_rule('/api/regional_development', 'regional_development', regional_development)

# ============================================================
# 车站综合分析接口（已合并所有车站相关接口）
# ============================================================
app.add_url_rule('/api/stations/analysis', 'stations_analysis', get_stations_analysis)

# ============================================================
# 健康检查
# ============================================================
@app.route('/api/health')
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)