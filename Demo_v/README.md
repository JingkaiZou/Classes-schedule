# 桂林信息科技学院智能排课系统

基于遗传算法的智能排课系统，能够自动为财务管理专业的106门课程安排教室和时间。

## 📋 系统特点

- ✅ **智能优化**: 基于遗传算法，自动优化排课方案
- ✅ **冲突避免**: 自动检测并避免教师和教室时间冲突
- ✅ **约束满足**: 确保每门课程每周最多2次且不在同一天
- ✅ **资源优化**: 合理分配39间教室资源
- ✅ **周数智能分配**: 根据课时自动计算上课周数，实现100%周覆盖率
- ✅ **均匀分布**: 优化课程在学期中的时间分布，避免某些周课程过于集中
- ✅ **多格式输出**: 支持Excel和文本格式的课程表导出（含详细周数信息）
- ✅ **可视化分析**: 提供排课结果的图表分析和周数分配统计

## 📁 文件说明

```
Demo_v/
├── Cleaned_data.csv           # 课程数据文件（必需）
├── course_scheduler.py        # 核心排课算法
├── quick_schedule.py          # 快速排课脚本
├── week_analysis.py           # 周数分配分析脚本（新增）
├── 排课算法演示.ipynb         # 详细演示和分析
├── Clean_data.ipynb          # 数据处理脚本
└── README.md                 # 使用说明（本文件）
```

## 🚀 快速开始

### 方法一：快速排课（推荐新手）

1. **确保数据文件存在**
   ```bash
   ls Cleaned_data.csv  # 检查文件是否存在
   ```

2. **运行快速排课脚本**
   ```bash
   python quick_schedule.py
   ```

3. **查看结果**
   - Excel文件：`桂林信息科技学院课程表_YYYYMMDD_HHMMSS.xlsx`
   - 文本总览：`课程表总览_YYYYMMDD_HHMMSS.txt`

### 方法二：详细分析（推荐高级用户）

1. **启动Jupyter Notebook**
   ```bash
   jupyter notebook 排课算法演示.ipynb
   ```

2. **按顺序执行所有代码块**，获得：
   - 数据分析报告
   - 算法优化过程可视化
   - 详细的排课质量评估
   - 多维度的结果展示

### 方法三：程序化调用

```python
from course_scheduler import GeneticScheduler

# 创建排课器
scheduler = GeneticScheduler(
    csv_file='Cleaned_data.csv',
    max_classrooms=30,
    population_size=50,
    generations=300
)

# 运行算法
best_schedule = scheduler.evolve()

# 导出结果
scheduler.export_to_excel("我的课程表.xlsx")
scheduler.print_schedule()
```

### 方法四：周数分配分析（新增）

1. **运行周数分析脚本**
   ```bash
   python week_analysis.py
   ```

2. **查看分析结果**
   - 详细的周数分配统计
   - 可视化图表（保存为PNG文件）
   - 不同学时课程的分布分析

### 方法五：自定义周数需求

```python
from course_scheduler import GeneticScheduler

# 创建排课器并设置20周学期
scheduler = GeneticScheduler('Cleaned_data.csv')

# 自定义某些课程的周数安排
for course in scheduler.courses:
    if course.teaching_hours == 40:
        course.total_weeks = 10  # 40学时分10周
        course.hours_per_week = 4  # 每周4学时
    elif course.teaching_hours == 32:
        course.total_weeks = 8   # 32学时分8周
        course.hours_per_week = 4  # 每周4学时

best_schedule = scheduler.evolve()
```

## 📅 周数分配功能详解

### 核心算法

系统根据课程学时自动计算上课周数：

```
上课周数 = 总学时 ÷ 每周学时
```

### 学时与周数对应关系

| 总学时 | 每周学时 | 上课周数 | 举例 |
|--------|----------|----------|------|
| 8学时  | 2学时    | 4周      | 实践课程 |
| 32学时 | 4学时    | 8周      | 一般理论课 |
| 40学时 | 4学时    | 10周     | 重要专业课 |
| 48学时 | 4学时    | 12周     | 核心课程 |

### 智能分配策略

1. **优先填补空缺周**: 系统优先在课程较少的周安排新课程
2. **均匀分布**: 确保每周课程数量相对均衡
3. **100%覆盖**: 目标是让18个教学周都有课程安排
4. **避免冲突**: 确保同一教师不在同一时间段授课

### 实际效果

根据测试结果：
- ✅ **周覆盖率**: 100% (18/18周都有课程)
- ✅ **分布均匀**: 每周44-52门课程，变异系数仅6.5%
- ✅ **类型搭配**: 短期、中期、长期课程合理分布
- ✅ **资源利用**: 充分利用整个学期的教学时间

### 自定义设置

如需调整周数分配规则，可修改 `Course` 类中的计算逻辑：

```python
# 在 course_scheduler.py 中修改
class Course:
    def __init__(self, ...):
        # 自定义周数计算
        if self.teaching_hours == 40:
            self.total_weeks = 10    # 强制设为10周
            self.hours_per_week = 4  # 每周4学时
        # 其他自定义规则...
```

## ⚙️ 算法参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `max_classrooms` | 30 | 最大可用教室数量 |
| `population_size` | 50 | 遗传算法种群大小 |
| `generations` | 300 | 进化代数 |
| `crossover_rate` | 0.8 | 交叉概率 |
| `mutation_rate` | 0.1 | 变异概率 |

### 性能调优建议

- **快速排课**：`population_size=30, generations=200`
- **平衡模式**：`population_size=50, generations=300`（默认）
- **高质量模式**：`population_size=100, generations=500`

## 📊 约束条件

系统严格遵循以下排课约束：

1. **硬约束（必须满足）**：
   - 同一教室同一时间只能安排一门课程
   - 同一教师同一时间只能授课一门课程
   - 每门课程每周最多安排2次课
   - 同一门课程的两次课不能安排在同一天

2. **软约束（尽量满足）**：
   - 优先安排多班级的课程
   - 均匀分布各时间段的课程负荷
   - 合理利用教室资源

3. **时间设置**：
   - 上课日期：周一至周五
   - 每日时间槽：4个（第1-2节、第3-4节、第5-6节、第7-8节）
   - 总时间槽：20个

## 📈 输出文件说明

### Excel文件包含4个工作表：

1. **课程安排表**：完整的课程安排信息
   - 课程序号、课程名称、教师姓名
   - 班级、专业、教室、时间
   - **总学时、上课周数、开始周、结束周**（新增）
   - **总周数、每周学时**（新增）

2. **按时间排列(含周数)**：以时间为维度的课程表
   - 行：星期+节次
   - 列：教室
   - 值：课程序号 + 上课周数信息

3. **教师课程表**：以教师为维度的安排
   - 行：星期+节次
   - 列：教师姓名
   - 值：课程序号

4. **周数分配汇总**：专门的周数分配表（新增）
   - 所有课程的周数安排
   - 按开始周排序
   - 包含详细的学时和周数信息

### 文本文件内容：

- 系统概览信息
- 按课程序号排序的详细安排（含周数）
- **周数分配统计**（新增）
  - 每周课程数量
  - 周覆盖率统计
  - 分布均匀性分析

## 🔧 依赖要求

```bash
pip install pandas numpy matplotlib openpyxl
```

或者安装完整的科学计算环境：

```bash
# 使用conda
conda install pandas numpy matplotlib openpyxl

# 或使用pip
pip install pandas numpy matplotlib openpyxl jupyter
```

## 📋 数据格式要求

`Cleaned_data.csv` 文件应包含以下列：

| 列名 | 数据类型 | 说明 | 示例 |
|------|----------|------|------|
| 课程序号 | 字符串 | 唯一标识课程 | I07BJ289_01 |
| 课程名称 | 字符串 | 课程名称 | 财务经营分析与评价 |
| 课程教研室 | 字符串 | 所属教研室 | 财务管理教研室 |
| 讲授学时 | 数字 | 总学时数 | 32.0 |
| 教师姓名 | 字符串 | 授课教师 | 罗景丹 |
| 班级 | 字符串 | 班级代码 | 23544001.0 |
| 招生专业 | 字符串 | 专业名称 | 财务管理 |

## 🎯 使用示例

### 基本使用
```python
# 1. 导入模块
from course_scheduler import GeneticScheduler

# 2. 创建排课器
scheduler = GeneticScheduler('Cleaned_data.csv')

# 3. 运行算法
schedule = scheduler.evolve()

# 4. 查看结果
scheduler.print_schedule()
```

### 自定义参数
```python
# 高质量排课（运行时间较长）
scheduler = GeneticScheduler(
    csv_file='Cleaned_data.csv',
    max_classrooms=30,
    population_size=100,  # 增大种群
    generations=1000      # 增加代数
)

# 设置算法参数
scheduler.crossover_rate = 0.9  # 提高交叉率
scheduler.mutation_rate = 0.05  # 降低变异率

schedule = scheduler.evolve()
```

## 📊 结果评估

系统提供多维度的排课质量评估：

1. **适应度得分**：0-1之间，越接近1表示质量越高
2. **冲突统计**：教室冲突、教师冲突、约束违反次数
3. **资源利用率**：教室使用率、时间分布均匀性
4. **成功率**：成功安排的课程比例

### 质量等级标准

| 适应度 | 等级 | 说明 |
|--------|------|------|
| 0.95-1.0 | 优秀 | 几乎无冲突，可直接使用 |
| 0.80-0.94 | 良好 | 少量冲突，稍作调整即可 |
| 0.60-0.79 | 一般 | 中等冲突，需要人工优化 |
| <0.60 | 较差 | 大量冲突，建议重新运行 |

## 🐛 常见问题

### Q1: 运行报错"找不到模块"
```
ImportError: No module named 'pandas'
```
**解决方案**：安装依赖包
```bash
pip install pandas numpy matplotlib openpyxl
```

### Q2: 排课质量较低
**可能原因**：
- 课程数量过多，教室或时间不足
- 算法参数设置不当
- 数据中存在冲突

**解决方案**：
- 增加进化代数：`generations=1000`
- 增大种群大小：`population_size=100`
- 多次运行，选择最佳结果

### Q3: 程序运行时间过长
**解决方案**：
- 减少种群大小：`population_size=30`
- 减少进化代数：`generations=200`
- 使用快速排课脚本

### Q4: Excel文件乱码
**解决方案**：
- 确保系统支持中文字符
- 使用支持UTF-8的Excel版本
- 尝试使用WPS Office打开

## 🔄 更新日志

### v1.0 (2025-07-23)
- 初始版本发布
- 支持基于遗传算法的智能排课
- 提供Excel和文本格式输出
- 包含完整的可视化分析

## 📞 技术支持

如遇技术问题，请检查：

1. **环境配置**：确保Python版本 ≥ 3.6
2. **依赖安装**：确保所有必需包已安装
3. **数据格式**：确保CSV文件格式正确
4. **文件路径**：确保所有文件在正确位置

## 📄 许可证

本项目仅供桂林信息科技学院内部使用，用于教学管理和课程安排。

---

*桂林信息科技学院智能排课系统 v1.0*  
*最后更新：2025年7月23日*
