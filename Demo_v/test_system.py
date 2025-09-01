#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统测试脚本
验证排课系统是否正常工作
"""

import os
import sys
from datetime import datetime

def test_environment():
    """测试环境配置"""
    print("正在测试环境配置...")
    
    # 测试Python版本
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 6):
        print("❌ Python版本过低，需要Python 3.6或更高版本")
        return False
    else:
        print(f"✅ Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # 测试必需的包
    required_packages = ['pandas', 'numpy', 'matplotlib', 'openpyxl']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} 已安装")
        except ImportError:
            print(f"❌ {package} 未安装")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n请安装缺少的包:")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    return True

def test_data_file():
    """测试数据文件"""
    print("\n正在测试数据文件...")
    
    if not os.path.exists('Cleaned_data.csv'):
        print("❌ 找不到 Cleaned_data.csv 文件")
        print("请确保数据文件在当前目录下")
        return False
    
    try:
        import pandas as pd
        df = pd.read_csv('Cleaned_data.csv')
        
        required_columns = ['课程序号', '课程名称', '课程教研室', '讲授学时', '教师姓名', '班级', '招生专业']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"❌ 数据文件缺少列: {missing_columns}")
            return False
        
        print(f"✅ 数据文件格式正确，包含 {len(df)} 条记录")
        print(f"✅ 课程序号数量: {df['课程序号'].nunique()}")
        print(f"✅ 教师数量: {df['教师姓名'].nunique()}")
        
        return True
        
    except Exception as e:
        print(f"❌ 读取数据文件出错: {e}")
        return False

def test_algorithm():
    """测试算法核心功能"""
    print("\n正在测试算法核心功能...")
    
    try:
        from course_scheduler import GeneticScheduler, Course, TimeSlot, Schedule
        print("✅ 算法模块导入成功")
        
        # 创建测试排课器
        scheduler = GeneticScheduler(
            csv_file='Cleaned_data.csv',
            max_classrooms=30,
            population_size=10,  # 使用小参数进行测试
            generations=10
        )
        print(f"✅ 排课器创建成功，载入 {len(scheduler.courses)} 门课程")
        
        # 测试生成随机方案
        test_schedule = scheduler._generate_random_schedule()
        fitness = test_schedule.get_fitness()
        print(f"✅ 随机方案生成成功，适应度: {fitness:.4f}")
        
        return True
        
    except Exception as e:
        print(f"❌ 算法测试失败: {e}")
        return False

def test_quick_run():
    """测试快速运行"""
    print("\n正在进行快速排课测试...")
    
    try:
        from course_scheduler import GeneticScheduler
        
        # 创建最小配置的排课器
        scheduler = GeneticScheduler(
            csv_file='Cleaned_data.csv',
            max_classrooms=30,
            population_size=5,
            generations=5
        )
        
        print("正在运行微型测试...")
        start_time = datetime.now()
        best_schedule = scheduler.evolve()
        end_time = datetime.now()
        
        runtime = end_time - start_time
        print(f"✅ 快速测试完成，用时: {runtime}")
        print(f"✅ 最终适应度: {best_schedule.fitness:.4f}")
        
        # 测试导出功能
        test_filename = "test_schedule.xlsx"
        scheduler.export_to_excel(test_filename)
        
        if os.path.exists(test_filename):
            print(f"✅ Excel导出测试成功: {test_filename}")
            # 清理测试文件
            os.remove(test_filename)
        else:
            print("❌ Excel导出测试失败")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 快速运行测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("桂林信息科技学院智能排课系统 - 系统测试")
    print("=" * 60)
    
    tests = [
        ("环境配置", test_environment),
        ("数据文件", test_data_file),
        ("算法功能", test_algorithm),
        ("快速运行", test_quick_run)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name}测试 {'='*20}")
        
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name}测试通过")
            else:
                print(f"❌ {test_name}测试失败")
        except Exception as e:
            print(f"❌ {test_name}测试出错: {e}")
    
    print(f"\n{'='*60}")
    print(f"测试结果: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统可以正常使用。")
        print("\n建议的下一步操作:")
        print("1. 运行 python quick_schedule.py 进行快速排课")
        print("2. 或者打开 排课算法演示.ipynb 进行详细分析")
    else:
        print("⚠️  部分测试失败，请根据错误信息修复问题后重试。")
        
        if passed >= 2:  # 如果基本功能正常
            print("\n基本功能正常，可以尝试运行系统，但可能存在一些问题。")

if __name__ == "__main__":
    main()
    input("\n按Enter键退出...")
