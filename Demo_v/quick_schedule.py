#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速排课脚本 - 桂林信息科技学院
直接运行此脚本即可生成课程表
"""

import sys
import os
from datetime import datetime

def quick_schedule():
    """快速排课函数"""
    try:
        # 导入排课算法
        from course_scheduler import GeneticScheduler
        
        print("桂林信息科技学院快速排课系统")
        print("="*50)
        print("正在初始化排课系统...")
        
        # 检查数据文件是否存在
        if not os.path.exists('Cleaned_data.csv'):
            print("错误: 找不到 Cleaned_data.csv 文件")
            print("请确保数据文件在当前目录下")
            return False
        
        # 创建排课器（使用较小的参数以提高速度）
        scheduler = GeneticScheduler(
            csv_file='Cleaned_data.csv',  # 修改为正确的文件名
            max_classrooms=39,    # 修改为39个教室
            population_size=30,    # 减小种群以提高速度
            generations=200        # 减少代数以提高速度
        )
        
        print(f"成功加载 {len(scheduler.courses)} 门课程")
        print("开始智能排课优化...")
        
        # 运行算法
        start_time = datetime.now()
        best_schedule = scheduler.evolve()
        end_time = datetime.now()
        
        runtime = end_time - start_time
        print(f"排课完成！用时: {runtime}")
        print(f"排课质量: {best_schedule.fitness:.4f}")
        
        # 生成时间戳
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 导出Excel文件
        excel_filename = f"桂林信息科技学院课程表_{timestamp}.xlsx"
        scheduler.export_to_excel(excel_filename)
        
        # 生成简单的文本课程表
        txt_filename = f"课程表总览_{timestamp}.txt"
        generate_text_schedule(scheduler, txt_filename)
        
        print(f"\n排课结果已保存:")
        print(f"📊 详细课程表: {excel_filename}")
        print(f"📄 简要总览: {txt_filename}")
        
        # 显示基本统计
        print_basic_stats(scheduler.best_schedule, scheduler)
        
        return True
        
    except ImportError as e:
        print(f"导入错误: {e}")
        print("请确保 course_scheduler.py 文件在当前目录下")
        return False
    except Exception as e:
        print(f"运行出错: {e}")
        return False

def generate_text_schedule(scheduler, filename):
    """生成文本格式的课程表总览"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("桂林信息科技学院课程表总览\n")
        f.write("="*60 + "\n")
        f.write(f"生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}\n")
        f.write(f"课程总数: {len(scheduler.courses)}\n")
        f.write(f"排课质量: {scheduler.best_schedule.fitness:.4f}\n\n")
        
        schedule = scheduler.best_schedule
        
        # 按课程序号排序显示
        f.write("课程安排详情:\n")
        f.write("-" * 60 + "\n")
        
        for course in sorted(scheduler.courses, key=lambda x: x.course_id):
            if course.course_id in schedule.assignments:
                assignments = schedule.assignments[course.course_id]
                f.write(f"\n课程序号: {course.course_id}\n")
                f.write(f"课程名称: {course.course_name}\n")
                f.write(f"授课教师: {course.teacher}\n")
                f.write(f"班级: {course.class_code if course.class_code else '未指定'}\n")
                f.write(f"总学时: {course.teaching_hours}\n")
                f.write(f"上课周数: 第{course.start_week}-{course.end_week}周 (共{course.total_weeks}周)\n")
                f.write(f"每周学时: {course.hours_per_week}学时\n")
                f.write("安排时间:\n")
                
                for classroom, timeslot in assignments:
                    days = ['', '周一', '周二', '周三', '周四', '周五', '周六', '周日']
                    periods = ['', '第1-2节', '第3-4节', '第5-6节', '第7-8节']
                    f.write(f"  - 教室{classroom}, {days[timeslot.day]} {periods[timeslot.period]}\n")
                
                f.write("-" * 40 + "\n")
        
        # 添加周数分配统计
        f.write(f"\n{'='*60}\n")
        f.write("周数分配统计\n")
        f.write(f"{'='*60}\n")
        
        # 统计每周的课程数量
        week_count = [0] * 19  # 1-18周
        
        for course_id, (start_week, end_week) in schedule.week_assignments.items():
            for week in range(start_week, end_week + 1):
                if 1 <= week <= 18:
                    week_count[week] += 1
        
        f.write("每周课程数量:\n")
        for week in range(1, 19):
            count = week_count[week]
            f.write(f"第{week:2d}周: {count:3d}门课程\n")
        
        # 统计信息
        weeks_with_courses = sum(1 for count in week_count[1:19] if count > 0)
        avg_courses_per_week = sum(week_count[1:19]) / 18
        
        f.write(f"\n统计信息:\n")
        f.write(f"有课程的周数: {weeks_with_courses}/18\n")
        f.write(f"周覆盖率: {weeks_with_courses/18*100:.1f}%\n")
        f.write(f"平均每周课程数: {avg_courses_per_week:.1f}\n")

def print_basic_stats(schedule, scheduler):
    """打印基本统计信息"""
    print("\n📈 排课统计:")
    print("-" * 30)
    
    # 教室使用统计
    classroom_usage = {}
    for (classroom, timeslot), course_id in schedule.classroom_schedule.items():
        if classroom not in classroom_usage:
            classroom_usage[classroom] = 0
        classroom_usage[classroom] += 1
    
    print(f"使用教室数: {len(classroom_usage)}/39")
    print(f"教室利用率: {len(classroom_usage)/39*100:.1f}%")
    
    # 时间分布统计
    time_usage = {}
    for (classroom, timeslot), course_id in schedule.classroom_schedule.items():
        day_period = (timeslot.day, timeslot.period)
        if day_period not in time_usage:
            time_usage[day_period] = 0
        time_usage[day_period] += 1
    
    print(f"时间槽使用: {len(time_usage)}/20 (周一至周五)")
    
    # 课程安排统计
    arranged_courses = len([c for c in scheduler.courses if c.course_id in schedule.assignments])
    print(f"成功安排课程: {arranged_courses}/{len(scheduler.courses)}")
    print(f"安排成功率: {arranged_courses/len(scheduler.courses)*100:.1f}%")

def main():
    """主函数"""
    print("正在启动快速排课系统...")
    
    if quick_schedule():
        print("\n✅ 排课成功完成！")
        print("\n💡 使用提示:")
        print("- 打开Excel文件查看详细的课程安排")
        print("- 查看文本文件了解课程总览")
        print("- 如需重新排课，请再次运行此脚本")
    else:
        print("\n❌ 排课失败，请检查错误信息并重试")
    
    input("\n按Enter键退出...")

if __name__ == "__main__":
    main()
