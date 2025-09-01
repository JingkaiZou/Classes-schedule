#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
课程排课算法 - 基于遗传算法
作者：桂林信息科技学院排课系统
日期：2025-07-30
"""

import pandas as pd
import numpy as np
import random
import copy
from typing import List, Dict, Tuple, Optional
import matplotlib.pyplot as plt
from datetime import datetime

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class Course:
    """课程类"""
    def __init__(self, course_id: str, course_name: str, department: str, 
                 teaching_hours: int, teacher: str, class_code: str, major: str):
        self.course_id = course_id  # 课程序号
        self.course_name = course_name  # 课程名称
        self.department = department  # 教研室
        self.teaching_hours = teaching_hours  # 讲授学时
        self.teacher = teacher  # 教师姓名
        self.class_code = class_code  # 班级
        self.major = major  # 招生专业
        
        # 计算每周需要的课时数（假设每次课2小时）
        self.weekly_sessions = min(2, max(1, teaching_hours // 8))  # 每周1-2次课
        
        # 计算上课周数和每周课时
        self.hours_per_session = 2  # 每次课2小时
        self.hours_per_week = self.weekly_sessions * self.hours_per_session  # 每周总课时
        self.total_weeks = max(1, teaching_hours // self.hours_per_week)  # 总上课周数
        
        # 确保不超过学期总周数
        if self.total_weeks > 18:  # 留出考试周等时间
            self.total_weeks = 18
            self.hours_per_week = teaching_hours // self.total_weeks
            if self.hours_per_week > 4:  # 每周最多4小时
                self.hours_per_week = 4
                self.total_weeks = teaching_hours // self.hours_per_week
        
        # 计算开始和结束周（初始值，后续会被调整）
        self.start_week = 1
        self.end_week = min(self.start_week + self.total_weeks - 1, 18)
        
    def __repr__(self):
        return f"Course({self.course_id}, {self.course_name}, {self.teacher})"

class TimeSlot:
    """时间槽类"""
    def __init__(self, day: int, period: int):
        self.day = day  # 1-7 (周一到周日)
        self.period = period  # 1-4 (第1-4节课)
        
    def __repr__(self):
        days = ['', '周一', '周二', '周三', '周四', '周五', '周六', '周日']
        periods = ['', '第1-2节', '第3-4节', '第5-6节', '第7-8节']
        return f"{days[self.day]} {periods[self.period]}"
    
    def __eq__(self, other):
        return self.day == other.day and self.period == other.period
    
    def __hash__(self):
        return hash((self.day, self.period))

class Schedule:
    """排课方案类"""
    def __init__(self, courses: List[Course]):
        self.courses = courses
        self.assignments = {}  # {course_id: [(classroom, timeslot), ...]}
        self.classroom_schedule = {}  # {(classroom, timeslot): course_id}
        self.teacher_schedule = {}  # {(teacher, timeslot): course_id}
        self.week_assignments = {}  # {course_id: (start_week, end_week)}
        self.fitness = 0
        
    def add_assignment(self, course_id: str, classroom: int, timeslot: TimeSlot):
        """添加课程安排"""
        if course_id not in self.assignments:
            self.assignments[course_id] = []
        self.assignments[course_id].append((classroom, timeslot))
        self.classroom_schedule[(classroom, timeslot)] = course_id
        
        # 找到对应的教师
        teacher = next(c.teacher for c in self.courses if c.course_id == course_id)
        self.teacher_schedule[(teacher, timeslot)] = course_id
    
    def assign_weeks(self):
        """为所有课程分配上课周数，尽量让每周都有课"""
        # 按照总周数排序，长课程优先分配
        courses_by_weeks = sorted(self.courses, key=lambda c: c.total_weeks, reverse=True)
        
        # 统计每周的课程数量
        week_load = [0] * 21  # 0-20周，index 0 不使用
        
        for course in courses_by_weeks:
            if course.course_id in self.assignments:
                # 寻找最佳的开始周，尽量填补空缺周
                best_start = self._find_best_start_week(course, week_load)
                end_week = min(best_start + course.total_weeks - 1, 18)
                
                # 更新课程的周数安排
                course.start_week = best_start
                course.end_week = end_week
                self.week_assignments[course.course_id] = (best_start, end_week)
                
                # 更新周负载
                for week in range(best_start, end_week + 1):
                    week_load[week] += 1
    
    def _find_best_start_week(self, course: Course, week_load: List[int]) -> int:
        """找到最佳的开始周，优先选择负载较低的周"""
        max_end_week = 18
        min_start_week = 1
        
        # 确保课程能在学期内完成
        latest_start = max_end_week - course.total_weeks + 1
        
        best_start = min_start_week
        min_load_sum = float('inf')
        
        # 遍历所有可能的开始周
        for start in range(min_start_week, latest_start + 1):
            end = start + course.total_weeks - 1
            if end > max_end_week:
                break
            
            # 计算这个时间段的总负载
            load_sum = sum(week_load[week] for week in range(start, end + 1))
            
            # 优先选择负载最小的时间段
            if load_sum < min_load_sum:
                min_load_sum = load_sum
                best_start = start
        
        return best_start
    
    def get_fitness(self) -> float:
        """计算适应度"""
        conflicts = 0
        
        # 首先分配上课周数
        self.assign_weeks()
        
        # 检查教室冲突
        classroom_conflicts = len(self.classroom_schedule) - len(set(self.classroom_schedule.keys()))
        conflicts += classroom_conflicts * 10
        
        # 检查教师冲突
        teacher_conflicts = len(self.teacher_schedule) - len(set(self.teacher_schedule.keys()))
        conflicts += teacher_conflicts * 10
        
        # 检查课程频率约束
        for course_id, assignments in self.assignments.items():
            course = next(c for c in self.courses if c.course_id == course_id)
            
            # 检查每周课程次数
            if len(assignments) != course.weekly_sessions:
                conflicts += abs(len(assignments) - course.weekly_sessions) * 5
            
            # 检查同一天不能有两次课
            if len(assignments) == 2:
                day1, day2 = assignments[0][1].day, assignments[1][1].day
                if day1 == day2:
                    conflicts += 8
        
        # 评估周数分配的均匀性
        week_balance_score = self._evaluate_week_balance()
        conflicts += (1 - week_balance_score) * 20  # 周数不均匀的惩罚
        
        # 适应度 = 1 / (1 + 冲突数)
        self.fitness = 1 / (1 + conflicts)
        return self.fitness
    
    def _evaluate_week_balance(self) -> float:
        """评估周数分配的均匀性，返回0-1之间的分数"""
        # 统计每周的课程数量
        week_count = [0] * 19  # 1-18周
        
        for course_id, (start_week, end_week) in self.week_assignments.items():
            for week in range(start_week, end_week + 1):
                if 1 <= week <= 18:
                    week_count[week] += 1
        
        # 计算方差，方差越小表示分布越均匀
        valid_weeks = week_count[1:19]  # 去掉index 0
        if not valid_weeks:
            return 0
        
        mean_courses = sum(valid_weeks) / len(valid_weeks)
        variance = sum((count - mean_courses) ** 2 for count in valid_weeks) / len(valid_weeks)
        
        # 计算有课程的周数比例
        weeks_with_courses = sum(1 for count in valid_weeks if count > 0)
        coverage_ratio = weeks_with_courses / 18
        
        # 综合评分：均匀性(0.6) + 覆盖率(0.4)
        balance_score = max(0, 1 - variance / (mean_courses + 1)) if mean_courses > 0 else 0
        total_score = 0.6 * balance_score + 0.4 * coverage_ratio
        
        return min(1.0, total_score)

class GeneticScheduler:
    """遗传算法排课器"""
    
    def __init__(self, csv_file: str, max_classrooms: int = 39, 
                 population_size: int = 100, generations: int = 1000):
        self.max_classrooms = max_classrooms
        self.population_size = population_size
        self.generations = generations
        self.courses = self._load_courses(csv_file)
        self.population = []
        self.best_schedule = None
        self.fitness_history = []
        
        # 遗传算法参数
        self.crossover_rate = 0.8
        self.mutation_rate = 0.1
        self.elite_size = 10
        
    def _load_courses(self, csv_file: str) -> List[Course]:
        """从CSV文件加载课程数据"""
        df = pd.read_csv(csv_file)
        courses = []
        
        for _, row in df.iterrows():
            course = Course(
                course_id=row['课程序号'],
                course_name=row['课程名称'],
                department=row['课程教研室'],
                teaching_hours=int(row['讲授学时']) if pd.notna(row['讲授学时']) else 32,
                teacher=row['教师姓名'],
                class_code=str(row['班级']) if pd.notna(row['班级']) else '',
                major=row['招生专业']
            )
            courses.append(course)
            
        print(f"成功加载 {len(courses)} 门课程")
        return courses
    
    def _generate_random_schedule(self) -> Schedule:
        """生成随机排课方案"""
        schedule = Schedule(self.courses)
        
        for course in self.courses:
            # 为每门课程安排指定次数的课
            for _ in range(course.weekly_sessions):
                # 随机选择教室和时间
                classroom = random.randint(1, self.max_classrooms)
                day = random.randint(1, 5)  # 周一到周五
                period = random.randint(1, 4)  # 第1-4节
                
                timeslot = TimeSlot(day, period)
                schedule.add_assignment(course.course_id, classroom, timeslot)
        
        return schedule
    
    def _initialize_population(self):
        """初始化种群"""
        print("正在初始化种群...")
        self.population = []
        
        for i in range(self.population_size):
            schedule = self._generate_random_schedule()
            schedule.get_fitness()
            self.population.append(schedule)
            
            if (i + 1) % 20 == 0:
                print(f"已生成 {i + 1}/{self.population_size} 个个体")
        
        # 按适应度排序
        self.population.sort(key=lambda x: x.fitness, reverse=True)
        print(f"初始种群最佳适应度: {self.population[0].fitness:.4f}")
    
    def _tournament_selection(self, tournament_size: int = 5) -> Schedule:
        """锦标赛选择"""
        tournament = random.sample(self.population, tournament_size)
        return max(tournament, key=lambda x: x.fitness)
    
    def _crossover(self, parent1: Schedule, parent2: Schedule) -> Tuple[Schedule, Schedule]:
        """交叉操作"""
        child1 = Schedule(self.courses)
        child2 = Schedule(self.courses)
        
        # 随机选择交叉点
        crossover_point = random.randint(0, len(self.courses) - 1)
        
        for i, course in enumerate(self.courses):
            if i < crossover_point:
                # 从parent1复制
                if course.course_id in parent1.assignments:
                    for classroom, timeslot in parent1.assignments[course.course_id]:
                        child1.add_assignment(course.course_id, classroom, timeslot)
                if course.course_id in parent2.assignments:
                    for classroom, timeslot in parent2.assignments[course.course_id]:
                        child2.add_assignment(course.course_id, classroom, timeslot)
            else:
                # 从parent2复制
                if course.course_id in parent2.assignments:
                    for classroom, timeslot in parent2.assignments[course.course_id]:
                        child1.add_assignment(course.course_id, classroom, timeslot)
                if course.course_id in parent1.assignments:
                    for classroom, timeslot in parent1.assignments[course.course_id]:
                        child2.add_assignment(course.course_id, classroom, timeslot)
        
        return child1, child2
    
    def _mutate(self, schedule: Schedule):
        """变异操作"""
        if random.random() < self.mutation_rate:
            # 随机选择一门课程进行变异
            course = random.choice(self.courses)
            
            if course.course_id in schedule.assignments:
                assignments = schedule.assignments[course.course_id]
                if assignments:
                    # 随机选择一个安排进行变异
                    old_classroom, old_timeslot = random.choice(assignments)
                    
                    # 生成新的安排
                    new_classroom = random.randint(1, self.max_classrooms)
                    new_day = random.randint(1, 5)
                    new_period = random.randint(1, 4)
                    new_timeslot = TimeSlot(new_day, new_period)
                    
                    # 更新安排
                    assignments.remove((old_classroom, old_timeslot))
                    assignments.append((new_classroom, new_timeslot))
                    
                    # 更新调度表
                    if (old_classroom, old_timeslot) in schedule.classroom_schedule:
                        del schedule.classroom_schedule[(old_classroom, old_timeslot)]
                    
                    teacher = course.teacher
                    if (teacher, old_timeslot) in schedule.teacher_schedule:
                        del schedule.teacher_schedule[(teacher, old_timeslot)]
                    
                    schedule.classroom_schedule[(new_classroom, new_timeslot)] = course.course_id
                    schedule.teacher_schedule[(teacher, new_timeslot)] = course.course_id
    
    def evolve(self) -> Schedule:
        """执行遗传算法"""
        print("开始遗传算法优化...")
        
        # 初始化种群
        self._initialize_population()
        
        for generation in range(self.generations):
            new_population = []
            
            # 保留精英
            elite = self.population[:self.elite_size]
            new_population.extend(copy.deepcopy(elite))
            
            # 生成新个体
            while len(new_population) < self.population_size:
                # 选择
                parent1 = self._tournament_selection()
                parent2 = self._tournament_selection()
                
                # 交叉
                if random.random() < self.crossover_rate:
                    child1, child2 = self._crossover(parent1, parent2)
                else:
                    child1, child2 = copy.deepcopy(parent1), copy.deepcopy(parent2)
                
                # 变异
                self._mutate(child1)
                self._mutate(child2)
                
                # 计算适应度
                child1.get_fitness()
                child2.get_fitness()
                
                new_population.extend([child1, child2])
            
            # 更新种群
            self.population = new_population[:self.population_size]
            self.population.sort(key=lambda x: x.fitness, reverse=True)
            
            # 记录最佳适应度
            best_fitness = self.population[0].fitness
            self.fitness_history.append(best_fitness)
            
            # 打印进度
            if (generation + 1) % 100 == 0:
                print(f"第 {generation + 1} 代，最佳适应度: {best_fitness:.4f}")
            
            # 早停条件
            if best_fitness > 0.95:
                print(f"在第 {generation + 1} 代达到较优解，提前停止")
                break
        
        self.best_schedule = self.population[0]
        print(f"算法完成，最终适应度: {self.best_schedule.fitness:.4f}")
        return self.best_schedule
    
    def print_schedule(self, schedule: Optional[Schedule] = None):
        """打印课程表"""
        if schedule is None:
            schedule = self.best_schedule
        
        if schedule is None:
            print("请先运行算法生成排课方案")
            return
        
        print("\n" + "="*80)
        print("课程安排表")
        print("="*80)
        
        # 创建时间表矩阵
        days = ['周一', '周二', '周三', '周四', '周五']
        periods = ['第1-2节', '第3-4节', '第5-6节', '第7-8节']
        
        # 按课程序号分组显示
        for course in self.courses:
            if course.course_id in schedule.assignments:
                assignments = schedule.assignments[course.course_id]
                print(f"\n课程序号: {course.course_id}")
                print(f"课程名称: {course.course_name}")
                print(f"授课教师: {course.teacher}")
                print(f"班级: {course.class_code}")
                print(f"总学时: {course.teaching_hours}")
                print(f"上课周数: 第{course.start_week}-{course.end_week}周 (共{course.total_weeks}周)")
                print(f"每周{course.hours_per_week}学时")
                print(f"时间安排:")
                
                for classroom, timeslot in assignments:
                    print(f"  - 教室 {classroom}, {TimeSlot(timeslot.day, timeslot.period)}")
        
        # 生成教室使用表
        print(f"\n{'='*80}")
        print("教室使用统计")
        print(f"{'='*80}")
        
        classroom_usage = {}
        for (classroom, timeslot), course_id in schedule.classroom_schedule.items():
            if classroom not in classroom_usage:
                classroom_usage[classroom] = 0
            classroom_usage[classroom] += 1
        
        for classroom in sorted(classroom_usage.keys()):
            usage = classroom_usage[classroom]
            print(f"教室 {classroom}: {usage} 次课")
        
        print(f"\n总计使用教室数: {len(classroom_usage)}")
        print(f"教室利用率: {len(classroom_usage)}/{self.max_classrooms} = {len(classroom_usage)/self.max_classrooms*100:.1f}%")
        
        # 显示周数分配统计
        self._print_week_statistics(schedule)
    
    def export_to_excel(self, filename: str = "课程表.xlsx", schedule: Optional[Schedule] = None):
        """导出课程表到Excel文件"""
        if schedule is None:
            schedule = self.best_schedule
        
        if schedule is None:
            print("请先运行算法生成排课方案")
            return
        
        # 创建课程表数据
        schedule_data = []
        
        for course in self.courses:
            if course.course_id in schedule.assignments:
                assignments = schedule.assignments[course.course_id]
                for classroom, timeslot in assignments:
                    # 格式化上课周数
                    week_range = f"第{course.start_week}-{course.end_week}周"
                    if course.start_week == course.end_week:
                        week_range = f"第{course.start_week}周"
                    
                    schedule_data.append({
                        '课程序号': course.course_id,
                        '课程名称': course.course_name,
                        '教师姓名': course.teacher,
                        '班级': course.class_code,
                        '专业': course.major,
                        '教室': f"教室{classroom}",
                        '星期': timeslot.day,
                        '节次': timeslot.period,
                        '时间': str(TimeSlot(timeslot.day, timeslot.period)),
                        '总学时': course.teaching_hours,
                        '上课周数': week_range,
                        '开始周': course.start_week,
                        '结束周': course.end_week,
                        '总周数': course.total_weeks,
                        '每周学时': course.hours_per_week
                    })
        
        df = pd.DataFrame(schedule_data)
        df = df.sort_values(['星期', '节次', '教室'])
        
        # 保存到Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='课程安排表', index=False)
            
            # 创建按时间的课程表（包含周数信息）
            pivot_data = []
            for _, row in df.iterrows():
                # 格式化显示文本：课程序号 + 课程名称 + 教师 + 周数
                display_text = f"{row['课程序号']}\n{row['课程名称']}\n{row['教师姓名']}\n({row['上课周数']})"
                pivot_data.append({
                    '星期': row['星期'],
                    '节次': row['节次'],
                    '教室': row['教室'],
                    '课程信息': display_text
                })
            
            pivot_df = pd.DataFrame(pivot_data)
            if not pivot_df.empty:
                pivot_table = pivot_df.pivot_table(
                    index=['星期', '节次'], 
                    columns='教室', 
                    values='课程信息', 
                    aggfunc='first', 
                    fill_value=''
                )
                pivot_table.to_excel(writer, sheet_name='按时间排列(含周数)')
            
            # 创建教师课程表
            teacher_table = df.pivot_table(
                index=['星期', '节次'], 
                columns='教师姓名', 
                values='课程序号', 
                aggfunc='first', 
                fill_value=''
            )
            teacher_table.to_excel(writer, sheet_name='教师课程表')
            
            # 创建周数分配汇总表
            week_summary = []
            for course in self.courses:
                if course.course_id in schedule.assignments:
                    week_summary.append({
                        '课程序号': course.course_id,
                        '课程名称': course.course_name,
                        '教师姓名': course.teacher,
                        '总学时': course.teaching_hours,
                        '开始周': course.start_week,
                        '结束周': course.end_week,
                        '总周数': course.total_weeks,
                        '每周学时': course.hours_per_week,
                        '上课周数': f"第{course.start_week}-{course.end_week}周"
                    })
            
            week_df = pd.DataFrame(week_summary)
            week_df = week_df.sort_values(['开始周', '课程序号'])
            week_df.to_excel(writer, sheet_name='周数分配汇总', index=False)
        
        print(f"课程表已导出到: {filename}")
        print("包含工作表:")
        print("- 课程安排表: 完整的课程安排信息(含周数)")
        print("- 按时间排列(含周数): 按时间维度展示的课程表")
        print("- 教师课程表: 按教师维度展示的课程安排")
        print("- 周数分配汇总: 所有课程的周数安排汇总")
    
    def plot_fitness(self):
        """绘制适应度变化图"""
        if not self.fitness_history:
            print("请先运行算法")
            return
        
        plt.figure(figsize=(10, 6))
        plt.plot(self.fitness_history)
        plt.title('遗传算法适应度变化')
        plt.xlabel('代数')
        plt.ylabel('适应度')
        plt.grid(True)
        plt.show()
    
    def _print_week_statistics(self, schedule: Schedule):
        """打印周数分配统计"""
        print(f"\n{'='*80}")
        print("上课周数分配统计")
        print(f"{'='*80}")
        
        # 统计每周的课程数量
        week_count = [0] * 19  # 1-18周
        
        for course_id, (start_week, end_week) in schedule.week_assignments.items():
            for week in range(start_week, end_week + 1):
                if 1 <= week <= 18:
                    week_count[week] += 1
        
        # 显示每周课程数
        print("每周课程数量:")
        for week in range(1, 19):
            count = week_count[week]
            bar = "█" * min(count, 50)  # 最多显示50个字符
            print(f"第{week:2d}周: {count:3d}门课程 {bar}")
        
        # 统计信息
        total_courses = len([c for c in self.courses if c.course_id in schedule.assignments])
        weeks_with_courses = sum(1 for count in week_count[1:19] if count > 0)
        avg_courses_per_week = sum(week_count[1:19]) / 18
        
        print(f"\n统计信息:")
        print(f"总课程数: {total_courses}")
        print(f"有课程的周数: {weeks_with_courses}/18")
        print(f"周覆盖率: {weeks_with_courses/18*100:.1f}%")
        print(f"平均每周课程数: {avg_courses_per_week:.1f}")
        
        # 显示课程学时分布
        print(f"\n课程学时分布:")
        hours_distribution = {}
        for course in self.courses:
            if course.course_id in schedule.assignments:
                hours = course.teaching_hours
                if hours not in hours_distribution:
                    hours_distribution[hours] = 0
                hours_distribution[hours] += 1
        
        for hours in sorted(hours_distribution.keys()):
            count = hours_distribution[hours]
            weeks = hours // 4 if hours >= 4 else 1  # 假设每周4学时
            print(f"{hours:2d}学时: {count:2d}门课程 (约{weeks:2d}周)")

def main():
    """主函数"""
    print("桂林信息科技学院智能排课系统")
    print("="*50)
    
    # 创建排课器
    scheduler = GeneticScheduler(
        csv_file='Cleaned_data.csv',  # 修改为正确的文件名
        max_classrooms=39,  # 修改为39个教室
        population_size=50,  # 减小种群大小以提高速度
        generations=500      # 减少代数以提高速度
    )
    
    # 运行算法
    start_time = datetime.now()
    best_schedule = scheduler.evolve()
    end_time = datetime.now()
    
    print(f"\n算法运行时间: {end_time - start_time}")
    
    # 显示结果
    scheduler.print_schedule()
    
    # 导出Excel
    scheduler.export_to_excel("桂林信息科技学院课程表_v1.xlsx")
    
    # 绘制适应度图
    scheduler.plot_fitness()
    
    return scheduler

if __name__ == "__main__":
    scheduler = main()
