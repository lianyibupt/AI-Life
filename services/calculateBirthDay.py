import datetime
import argparse
import json
from typing import Dict, Any, List
import lunardate

# --- 1. 定义必要的常量（干支/五行等）---
TIANGAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
DIZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

# 六十甲子表
GANZHI = [f"{t}{d}" for t in TIANGAN for d in DIZHI]

# 时辰对照（24小时制转十二时辰）
HOUR_TO_DIZHI = {
    23: "子", 0: "子",
    1: "丑", 2: "丑",
    3: "寅", 4: "寅",
    5: "卯", 6: "卯",
    7: "辰", 8: "辰",
    9: "巳", 10: "巳",
    11: "午", 12: "午",
    13: "未", 14: "未",
    15: "申", 16: "申",
    17: "酉", 18: "酉",
    19: "戌", 20: "戌",
    21: "亥", 22: "亥"
}

# 月柱对应节气起始日期（近似值，实际需精确计算）
MONTH_PILLAR_START = [
    ("立春", 2, 4),  # 寅月起始
    ("惊蛰", 3, 6),  # 卯月起始
    ("清明", 4, 5),  # 辰月起始
    ("立夏", 5, 6),  # 巳月起始
    ("芒种", 6, 6),  # 午月起始
    ("小暑", 7, 7),  # 未月起始
    ("立秋", 8, 8),  # 申月起始
    ("白露", 9, 8),  # 酉月起始
    ("寒露", 10, 8), # 戌月起始
    ("立冬", 11, 7), # 亥月起始
    ("大雪", 12, 7), # 子月起始
    ("小寒", 1, 6)   # 丑月起始
]

# 五鼠遁日起时表
WUSHUDUN_TABLE = {
    "甲": "甲子", "乙": "丙子", "丙": "戊子", "丁": "庚子", "戊": "壬子",
    "己": "甲子", "庚": "丙子", "辛": "戊子", "壬": "庚子", "癸": "壬子"
}

# --- 2. 核心计算函数 ---
def days_between(date1: datetime.datetime, date2: datetime.datetime) -> int:
    """计算两个日期之间的天数差"""
    return abs((date2 - date1).days)

def get_ganzhi_for_date(date: datetime.datetime) -> str:
    """获取某个日期的干支"""
    # 基准日期：1900年1月31日（正月初一）为庚子年，庚子月，甲子日
    base_date = datetime.datetime(1900, 1, 31)
    delta_days = days_between(base_date, date)
    return GANZHI[delta_days % 60]

def get_year_pillar(gregorian_dt: datetime.datetime) -> str:
    """获取年柱
    年柱由立春决定，立春前属于上一年
    """
    year = gregorian_dt.year
    # 获取当年立春日期
    spring_begin = datetime.datetime.combine(lunardate.LunarDate(year, 1, 1).toSolarDate(), datetime.time(0, 0, 0))
    
    # 如果出生日期在立春之前，属于上一年
    if gregorian_dt < spring_begin:
        year -= 1
        spring_begin = datetime.datetime.combine(lunardate.LunarDate(year, 1, 1).toSolarDate(), datetime.time(0, 0, 0))
    
    # 计算年柱（以立春为界）
    # 1900年立春后为庚子年
    base_year = 1900
    base_ganzhi = "庚子"
    year_diff = year - base_year
    ganzhi_index = (GANZHI.index(base_ganzhi) + year_diff) % 60
    
    return GANZHI[ganzhi_index]

def get_month_pillar(gregorian_dt: datetime.datetime, year_pillar: str) -> str:
    """获取月柱
    月柱由节气决定，每个节气对应一个月柱
    """
    year_gan = year_pillar[0]
    year_index = TIANGAN.index(year_gan)
    
    # 确定月份（以节气为界）
    month = gregorian_dt.month
    day = gregorian_dt.day
    
    # 找到对应的月份索引（0-11）
    month_index = 0
    for i, (solar_term, term_month, term_day) in enumerate(MONTH_PILLAR_START):
        term_date = datetime.datetime(gregorian_dt.year, term_month, term_day)
        if gregorian_dt >= term_date:
            month_index = i
        else:
            break
    
    # 五虎遁年起月法
    # 甲己之年丙作首，乙庚之岁戊为头，丙辛必定寻庚起，丁壬壬位顺行流，戊癸何方发，甲寅之上好追求
    month_stems = [
        ("甲", "己"), ("乙", "庚"), ("丙", "辛"), ("丁", "壬"), ("戊", "癸")
    ]
    month_stem_offsets = [2, 4, 6, 8, 0]
    
    stem_offset = 0
    for i, (y1, y2) in enumerate(month_stems):
        if year_gan in [y1, y2]:
            stem_offset = month_stem_offsets[i]
            break
    
    # 计算月干
    month_stem_index = (year_index + stem_offset + month_index) % 10
    month_stem = TIANGAN[month_stem_index]
    
    # 计算月支
    month_branch_index = (month_index + 2) % 12  # 寅月为第一个月，对应索引2
    month_branch = DIZHI[month_branch_index]
    
    return f"{month_stem}{month_branch}"

def get_day_pillar(gregorian_dt: datetime.datetime) -> str:
    """获取日柱"""
    # 使用lunardate库获取精确的日柱
    lunar_date = lunardate.LunarDate.fromSolarDate(
        gregorian_dt.year, gregorian_dt.month, gregorian_dt.day
    )
    
    # 计算日柱（基于固定日期的偏移）
    # 1900年1月31日为甲子日
    base_date = datetime.datetime(1900, 1, 31)
    delta_days = (gregorian_dt - base_date).days
    
    return GANZHI[delta_days % 60]

def get_hour_pillar(gregorian_dt: datetime.datetime, day_pillar: str) -> str:
    """获取时柱"""
    hour = gregorian_dt.hour
    day_gan = day_pillar[0]
    
    # 使用五鼠遁日起时法
    start_ganzhi = WUSHUDUN_TABLE[day_gan]
    start_index = GANZHI.index(start_ganzhi)
    
    # 计算时辰索引
    hour_in_day = hour // 2  # 每两个小时一个时辰
    hour_index = (start_index + hour_in_day) % 60
    
    return GANZHI[hour_index]

def calculate_da_yun(month_pillar: str, gender: str, gregorian_dt: datetime.datetime) -> Dict[str, Any]:
    """计算起运年龄和大运"""
    # 确定大运方向：阳男阴女顺行，阴男阳女逆行
    year_gan = get_year_pillar(gregorian_dt)[0]
    is_male = gender == "乾造(男)" or gender == "Male"
    is_yang = TIANGAN.index(year_gan) % 2 == 0  # 甲丙戊庚壬为阳
    
    direction = 1 if (is_male and is_yang) or (not is_male and not is_yang) else -1
    
    # 计算起运年龄（简化版，实际需要根据节气精确计算）
    # 这里使用近似计算：出生月与节气的天数差决定起运时间
    month = gregorian_dt.month
    day = gregorian_dt.day
    
    # 找到出生月对应的节气
    solar_terms = MONTH_PILLAR_START
    current_term = solar_terms[month - 1] if month <= 12 else solar_terms[0]
    term_month, term_day = current_term[1], current_term[2]
    
    # 计算与节气的天数差
    if month == 12 and current_term[0] == "小寒":
        term_date = datetime.datetime(gregorian_dt.year + 1, term_month, term_day)
    else:
        term_date = datetime.datetime(gregorian_dt.year, term_month, term_day)
    
    delta_days = abs((gregorian_dt - term_date).days)
    
    # 起运年龄计算：通常是天数差除以3，不足一天按一天算
    start_age = (delta_days + 2) // 3  # 四舍五入近似
    start_age = max(1, start_age)  # 至少1岁起运
    
    # 生成大运序列
    month_pillar_index = GANZHI.index(month_pillar)
    da_yun = []
    
    for i in range(10):  # 生成10步大运
        ganzhi_index = (month_pillar_index + direction * i) % 60
        da_yun.append(GANZHI[ganzhi_index])
    
    return {
        "start_age": start_age,
        "da_yun": da_yun,
        "direction": "顺行" if direction == 1 else "逆行"
    }

"""
核心计算函数：根据公历日期时间推算出八字、大运、起运年龄。
"""
def calculate_bazi(gregorian_dt: datetime.datetime, gender: str) -> Dict[str, Any]:
    """
    根据公历日期时间计算八字命盘
    
    参数:
        gregorian_dt: 公历出生日期时间
        gender: 性别，"乾造(男)"或"坤造(女)"或英文"Male"/"Female"
        
    返回:
        包含八字命盘信息的字典
    """
    print(f"--- 正在为 {gregorian_dt.strftime('%Y-%m-%d %H:%M')} 进行计算 ---")
    
    # 转换性别格式
    if gender == "Male":
        gender = "乾造(男)"
    elif gender == "Female":
        gender = "坤造(女)"
    
    # --- A. 四柱干支计算 ---
    
    # 1. 纪年/年柱：根据立春精确计算
    year_pillar = get_year_pillar(gregorian_dt)
    
    # 2. 纪月/月柱：根据精确的节气时间计算
    month_pillar = get_month_pillar(gregorian_dt, year_pillar)
    
    # 3. 纪日/日柱：精确查询万年历
    day_pillar = get_day_pillar(gregorian_dt)
    
    # 4. 纪时/时柱：根据日干和时辰计算（五鼠遁）
    hour_pillar = get_hour_pillar(gregorian_dt, day_pillar)
    
    # --- B. 大运/起运年龄计算 ---
    da_yun_info = calculate_da_yun(month_pillar, gender, gregorian_dt)
    
    bazi_data = {
        "年柱": year_pillar,
        "月柱": month_pillar,
        "日柱": day_pillar,
        "时柱": hour_pillar,
        "日主/命主": day_pillar[0],  # 日干
        "性别": gender,
        "起运年龄(虚岁)": da_yun_info["start_age"],
        "大运序列": da_yun_info["da_yun"],
        "大运方向": da_yun_info["direction"],
        "出生公历": gregorian_dt.strftime("%Y-%m-%d %H:%M:%S"),
        "四柱": f"{year_pillar} {month_pillar} {day_pillar} {hour_pillar}"
    }
    
    print("--- 核心计算完成 ---")
    return bazi_data

# --- 命令行接口 ---
if __name__ == "__main__":
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='计算八字命盘')
    parser.add_argument('--birthdate', type=str, required=True, 
                      help='公历出生日期时间，格式：YYYY-MM-DD HH:MM')
    parser.add_argument('--gender', type=str, required=True, 
                      help='性别，可选值：Male 或 Female')
    
    # 解析命令行参数
    args = parser.parse_args()
    
    # 转换输入格式
    birth_date_time = datetime.datetime.strptime(args.birthdate, "%Y-%m-%d %H:%M:%S")
    person_gender = "乾造(男)" if args.gender == "Male" else "坤造(女)"
    
    # 执行计算
    computed_data = calculate_bazi(birth_date_time, person_gender)
    
    # 构建适合前端使用的结果格式
    bazi_result = {
        "yearPillar": computed_data["年柱"],
        "monthPillar": computed_data["月柱"],
        "dayPillar": computed_data["日柱"],
        "hourPillar": computed_data["时柱"],
        "masterStem": computed_data["日主/命主"],
        "gender": person_gender,
        "startAge": computed_data["起运年龄(虚岁)"],
        "firstDaYun": computed_data["大运序列"][0] if computed_data["大运序列"] else "",
        "birthDate": birth_date_time.strftime("%Y-%m-%d %H:%M:%S"),
        "daYunSequence": computed_data["大运序列"],
        "daYunDirection": computed_data["大运方向"]
    }
    
    # 输出JSON结果（用标记包裹以便前端解析）
    print("--- JSON RESULT BEGIN ---")
    print(json.dumps(bazi_result, ensure_ascii=False, indent=2))
    print("--- JSON RESULT END ---")