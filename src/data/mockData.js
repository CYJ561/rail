// ==================== 年度数据 ====================
export const yearlyData = [
  { year: 2008, value: 31.1, type: '历史' },
  { year: 2009, value: 73.0, type: '历史' },
  { year: 2010, value: 152.9, type: '历史' },
  { year: 2011, value: 244.2, type: '历史' },
  { year: 2012, value: 344.0, type: '历史' },
  { year: 2013, value: 454.4, type: '历史' },
  { year: 2014, value: 575.8, type: '历史' },
  { year: 2015, value: 710.3, type: '历史' },
  { year: 2016, value: 848.7, type: '历史' },
  { year: 2017, value: 1007.8, type: '历史' },
  { year: 2018, value: 1165.0, type: '历史' },
  { year: 2019, value: 1338.5, type: '历史' },
  { year: 2020, value: 803.1, type: '历史' },
  { year: 2021, value: 883.4, type: '历史' },
  { year: 2022, value: 1016.6, type: '历史' },
  { year: 2023, value: 1272.8, type: '历史' },
  { year: 2024, value: 1425.5, type: '预测' },
  { year: 2025, value: 1525.3, type: '预测' },
]

// ==================== 增长率数据 ====================
export const growthData = yearlyData.slice(1).map((d, i) => ({
  year: d.year,
  growth: ((d.value - yearlyData[i].value) / yearlyData[i].value * 100)
}))

// ==================== 月度数据 ====================
export const monthlyData = [
  { month: '1月', value: 98.5 },
  { month: '2月', value: 112.3 },
  { month: '3月', value: 105.6 },
  { month: '4月', value: 118.2 },
  { month: '5月', value: 125.8 },
  { month: '6月', value: 132.4 },
  { month: '7月', value: 145.6 },
  { month: '8月', value: 152.3 },
  { month: '9月', value: 138.7 },
  { month: '10月', value: 142.5 },
  { month: '11月', value: 128.9 },
  { month: '12月', value: 135.6 },
]

// ==================== 线路数据 ====================
export const linesData = [
  { name: '京沪高铁', passenger: 2156, daily_trains: 86, mileage: 1318, year: 2023 },
  { name: '京广高铁', passenger: 1883, daily_trains: 72, mileage: 2298, year: 2023 },
  { name: '沪深高铁', passenger: 1568, daily_trains: 58, mileage: 1892, year: 2023 },
  { name: '京九高铁', passenger: 1425, daily_trains: 52, mileage: 2042, year: 2023 },
  { name: '沪昆高铁', passenger: 1289, daily_trains: 46, mileage: 2252, year: 2023 },
  { name: '哈大高铁', passenger: 1154, daily_trains: 42, mileage: 921, year: 2023 },
  { name: '京哈高铁', passenger: 1087, daily_trains: 38, mileage: 1245, year: 2023 },
  { name: '沿海高铁', passenger: 982, daily_trains: 35, mileage: 1567, year: 2023 },
  { name: '沪汉蓉高铁', passenger: 926, daily_trains: 32, mileage: 2078, year: 2023 },
  { name: '京昆高铁', passenger: 853, daily_trains: 28, mileage: 1856, year: 2023 },
]

// ==================== 区域数据 ====================
export const regionData = [
  { region: '华东', value: 382, year: 2023 },
  { region: '华南', value: 248, year: 2023 },
  { region: '华北', value: 186, year: 2023 },
  { region: '华中', value: 154, year: 2023 },
  { region: '西南', value: 123, year: 2023 },
  { region: '东北', value: 87, year: 2023 },
  { region: '西北', value: 58, year: 2023 },
]

// ==================== 预测数据 ====================
export const forecastData = yearlyData

// ==================== 线路预测 ====================
export const lineForecast = linesData.map(d => ({
  name: d.name,
  value: d.passenger * 1.08
}))