# -*- coding: utf-8 -*-
# ---
# jupyter:
#   jupytext:
#     cell_metadata_filter: -all
#     custom_cell_magics: kql
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.11.2
#   kernelspec:
#     display_name: comp0233
#     language: python
#     name: python3
# ---

# %%
from datetime import date
import requests
import matplotlib.pyplot as plt


def get_data():
    """Retrieve the data we will be working with."""
    response = requests.get(
        "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_month.geojson"
    )
    data = response.json()
    return data


def get_year(earthquake):
    """Extract the year in which an earthquake happened."""
    timestamp = earthquake['properties']['time']
    # The time is given in a strange-looking but commonly-used format.
    # To understand it, we can look at the documentation of the source data:
    # https://earthquake.usgs.gov/data/comcat/index.php#time
    # Fortunately, Python provides a way of interpreting this timestamp:
    # (Question for discussion: Why do we divide by 1000?)
    year = date.fromtimestamp(timestamp/1000).year
    return year


def get_magnitude(earthquake):
    """Retrive the magnitude of an earthquake item."""
    magnitude = earthquake['properties']['mag']
    return magnitude


# This is function you may want to create to break down the computations,
# although it is not necessary. You may also change it to something different.
def get_magnitudes_per_year(earthquakes):
    """Retrieve the magnitudes of all the earthquakes in a given year.
    
    Returns a dictionary with years as keys, and lists of magnitudes as values.
    """
    magnitudes_by_year = {}
    
    for earthquake in earthquakes:
        year = get_year(earthquake)
        magnitude = get_magnitude(earthquake)
        
        # 如果这一年还没有记录，创建一个新列表
        if year not in magnitudes_by_year:
            magnitudes_by_year[year] = []
        
        # 将震级添加到对应年份的列表中
        magnitudes_by_year[year].append(magnitude)
    
    return magnitudes_by_year


def plot_average_magnitude_per_year(earthquakes):
    magnitudes_by_year = get_magnitudes_per_year(earthquakes)
    
    # 计算每年的平均震级
    years = sorted(magnitudes_by_year.keys())
    average_magnitudes = []
    
    for year in years:
        magnitudes = magnitudes_by_year[year]
        # 过滤掉 None 值
        valid_magnitudes = [m for m in magnitudes if m is not None]
        if valid_magnitudes:  # 确保列表不为空
            avg_mag = sum(valid_magnitudes) / len(valid_magnitudes)
            average_magnitudes.append(avg_mag)
        else:
            average_magnitudes.append(0)
    plt.figure(figsize=(12, 6))
    plt.plot(years, average_magnitudes, marker='o', linewidth=2, markersize=8, color='orangered')
    plt.xlabel('Year', fontsize=12)
    plt.ylabel('Average Magnitude', fontsize=12)
    plt.title('Average Magnitude of Earthquakes per Year', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    
    # 将年份转换为整数刻度
    plt.xticks(years)
    plt.tight_layout()
    
    # 保存图表
    plt.savefig('earthquake_avg_magnitude.png', dpi=300, bbox_inches='tight')
    print("✓ 平均震级图已保存: earthquake_avg_magnitude.png")
    plt.close()  # 使用 close 而不是 show


def plot_number_per_year(earthquakes):
    earthquake_counts = {}
    
    for earthquake in earthquakes:
        year = get_year(earthquake)
        
        if year not in earthquake_counts:
            earthquake_counts[year] = 0
        
        earthquake_counts[year] += 1
        # 准备绘图数据
    years = sorted(earthquake_counts.keys())
    counts = [earthquake_counts[year] for year in years]
    
    # 绘制图表
    plt.figure(figsize=(12, 6))
    plt.plot(years, counts, marker='s', linewidth=2, markersize=8, color='steelblue')
    plt.xlabel('Year', fontsize=12)
    plt.ylabel('Number of Earthquakes', fontsize=12)
    plt.title('Frequency of Earthquakes per Year', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    
    # 将年份转换为整数刻度
    plt.xticks(years)
    plt.tight_layout()
    
    # 保存图表
    plt.savefig('earthquake_frequency.png', dpi=300, bbox_inches='tight')
    print("✓ 地震频率图已保存: earthquake_frequency.png")
    plt.close()  # 使用 close 而不是 show



# Get the data we will work with


# Plot the results - this is not perfect since the x axis is shown as real
# numbers rather than integers, which is what we would prefer!
plot_number_per_year(quakes)
plt.clf()  # This clears the figure, so that we don't overlay the two plots
plot_average_magnitude_per_year(quakes)


# %%
def main():
    """主函数：执行完整的分析流程"""
    print("="*60)
    print("地震数据分析")
    print("Answers UCL-COMP0233-25-26/RSE-Classwork#12")
    print("="*60)
    
    # 1. 获取数据
    print("\n1. 正在获取地震数据...")
    data = get_data()
    earthquakes = data['features']
    print(f"   ✓ 成功获取 {len(earthquakes)} 条地震记录")
    
    # 2. 数据概览
    print("\n2. 数据概览:")
    if earthquakes:
        first_quake = earthquakes[0]
        print(f"   - 第一条记录: {first_quake['properties']['place']}")
        print(f"   - 震级: {get_magnitude(first_quake)}")
        print(f"   - 年份: {get_year(first_quake)}")
    
    # 3. 统计信息
    print("\n3. 基本统计:")
    all_magnitudes = [get_magnitude(eq) for eq in earthquakes if get_magnitude(eq) is not None]
    all_years = [get_year(eq) for eq in earthquakes]
    
    if all_magnitudes:
        print(f"   - 震级范围: {min(all_magnitudes):.2f} - {max(all_magnitudes):.2f}")
        print(f"   - 平均震级: {sum(all_magnitudes)/len(all_magnitudes):.2f}")
    print(f"   - 年份范围: {min(all_years)} - {max(all_years)}")
    print(f"   - 有效震级记录: {len(all_magnitudes)}/{len(earthquakes)}")
    
    # 4. 绘制图表
    print("\n4. 生成图表...")
    print("\n   图表 1: 地震频率")
    plot_number_per_year(earthquakes)
    
    print("\n   图表 2: 平均震级")
    plot_average_magnitude_per_year(earthquakes)
    
    # 5. 完成
    print("\n" + "="*60)
    print("✓ 分析完成！")
    print("\n生成的文件:")
    print("  - earthquake_frequency.png")
    print("  - earthquake_avg_magnitude.png")
    print("\n下一步:")
    print("  1. 查看生成的图表")
    print("  2. 提交到 Git:")
    print("     git add *.py *.png")
    print("     git commit -m 'Add earthquake analysis plots'")
    print("     git push origin plots-@mengjie-@Ashley")
    print("="*60)


if __name__ == "__main__":
    main()
