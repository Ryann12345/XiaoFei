import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, date
import io
import locale

# 尝试设置中文 locale
try:
    locale.setlocale(locale.LC_ALL, 'zh_CN.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_ALL, 'Chinese')
    except:
        pass

# 页面配置 - 添加 sidebar_width 配置
st.set_page_config(
    page_title="个人消费分析",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS 样式 - 全面优化
st.markdown("""
<style>
    /* ============================================
       全局样式和变量
       ============================================ */
    
    /* 全局背景 */
    .main, .stApp {
        background-color: #1e1e2e;
        color: #cdd6f4;
    }
    
    /* 侧边栏背景 - 收窄侧边栏 */
    [data-testid="stSidebar"] {
        background-color: #11111b;
        width: 280px !important;
    }
    
    [data-testid="stSidebar"] > div:first-child {
        background-color: #11111b;
        width: 280px !important;
    }
    
    /* 主内容区 - 扩大空间 */
    .main .block-container {
        max-width: 95% !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
    }
    
    /* 标题样式 */
    h1, h2, h3, h4, h5, h6 {
        color: #89dceb;
        font-weight: 600;
        margin: 0;
        padding: 0;
    }
    
    /* 页面标题 */
    .page-header {
        text-align: center;
        padding: 0.75rem 0 1.5rem 0;
        border-bottom: 1px solid #313244;
        margin-bottom: 1.5rem;
    }
    
    .page-header h1 {
        font-size: 1.75rem;
        margin-bottom: 0.25rem;
    }
    
    /* 区域标题 */
    .section-title {
        color: #89dceb;
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
        padding-left: 0.25rem;
    }
    
    /* 卡片标题 */
    .card-title {
        color: #89dceb;
        font-size: 0.95rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* ============================================
       卡片样式 - 统一设计
       ============================================ */
    
    /* 选中包含 .card-marker 的容器 - 图表卡片 */
    [data-testid="stVerticalBlock"]:has(> div > [data-testid="stMarkdownContainer"] .card-marker-chart) {
        background-color: #181825;
        border-radius: 12px;
        padding: 1.25rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        border: 1px solid #313244;
        margin-bottom: 1rem;
        transition: all 0.2s ease;
    }
    
    [data-testid="stVerticalBlock"]:has(> div > [data-testid="stMarkdownContainer"] .card-marker-chart):hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        border-color: #45475a;
    }
    
    /* 选中包含 .card-marker-table 的容器 - 表格卡片 */
    [data-testid="stVerticalBlock"]:has(> div > [data-testid="stMarkdownContainer"] .card-marker-table) {
        background-color: #181825;
        border-radius: 12px;
        padding: 1.25rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        border: 1px solid #313244;
    }
    
    /* 统计卡片样式 */
    .stat-card {
        background-color: #181825;
        border-radius: 12px;
        padding: 1.25rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        border: 1px solid #313244;
        transition: all 0.2s ease;
    }
    
    .stat-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        border-color: #45475a;
    }
    
    .stat-icon {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 36px;
        height: 36px;
        border-radius: 8px;
        margin-bottom: 0.5rem;
    }
    
    .stat-icon-red { background-color: rgba(243, 139, 168, 0.15); }
    .stat-icon-green { background-color: rgba(166, 227, 161, 0.15); }
    .stat-icon-blue { background-color: rgba(137, 220, 235, 0.15); }
    .stat-icon-yellow { background-color: rgba(249, 226, 175, 0.15); }
    
    .stat-label {
        color: #a6adc8;
        font-size: 0.8rem;
        font-weight: 500;
        margin-bottom: 0.25rem;
    }
    
    .stat-value {
        color: #89dceb;
        font-size: 1.5rem;
        font-weight: 700;
    }
    
    .stat-value-positive { color: #a6e3a1; }
    .stat-value-negative { color: #f38ba8; }
    
    /* ============================================
       侧边栏样式优化
       ============================================ */
    
    /* 侧边栏标题 */
    .sidebar-title {
        color: #89dceb;
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
        padding-bottom: 0.375rem;
        border-bottom: 1px solid #313244;
    }
    
    .sidebar-subtitle {
        color: #a6adc8;
        font-size: 0.8rem;
        font-weight: 500;
        margin-bottom: 0.5rem;
        margin-top: 0.75rem;
    }
    
    /* 分割线 */
    .sidebar-divider {
        height: 1px;
        background-color: #313244;
        margin: 1rem 0;
    }
    
    /* ============================================
       输入控件样式 - 精致化
       ============================================ */
    
    /* 输入框、日期框、下拉框统一高度和样式 */
    .stTextInput > div > div > input,
    .stDateInput > div > div > input,
    .stSelectbox > div > div > select,
    .stMultiSelect > div > div > div,
    .stNumberInput > div > div > input {
        background-color: #181825;
        color: #cdd6f4;
        border: 1px solid #313244;
        border-radius: 8px;
        height: 36px;
        min-height: 36px;
        font-size: 0.85rem;
        padding: 0.5rem 0.75rem;
    }
    
    .stTextInput > div > div > input:focus,
    .stDateInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus,
    .stMultiSelect > div > div > div:focus,
    .stNumberInput > div > div > input:focus {
        border-color: #89dceb;
        box-shadow: 0 0 0 2px rgba(137, 220, 235, 0.2);
    }
    
    /* 下拉菜单样式 */
    [data-baseweb="popover"],
    [data-baseweb="menu"] {
        background-color: #181825 !important;
        border: 1px solid #313244 !important;
        border-radius: 8px !important;
    }
    
    [data-baseweb="option"] {
        background-color: #181825 !important;
        color: #cdd6f4 !important;
        font-size: 0.85rem;
        padding: 0.5rem 0.75rem;
    }
    
    [data-baseweb="option"]:hover {
        background-color: #313244 !important;
    }
    
    /* 多选择器已选项 */
    [data-baseweb="tag"] {
        background-color: rgba(137, 220, 235, 0.15) !important;
        color: #89dceb !important;
        border-radius: 6px;
        font-size: 0.8rem;
    }
    
    [data-baseweb="tag"] button {
        color: #89dceb !important;
    }
    
    /* 日期选择器样式 */
    .stDateInput > div {
        width: 100%;
    }
    
    /* 多选择器占位符 */
    .stMultiSelect [data-baseweb="select"] > div {
        color: #a6adc8;
        font-size: 0.85rem;
    }
    
    /* ============================================
       按钮样式
       ============================================ */
    
    .stButton > button {
        background-color: #89dceb;
        color: #11111b;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        font-size: 0.85rem;
        transition: all 0.3s ease;
        width: 100%;
        height: 36px;
    }
    
    .stButton > button:hover {
        background-color: #74c7ec;
        color: #11111b;
        box-shadow: 0 4px 12px rgba(137, 220, 235, 0.3);
    }
    
    /* 下载按钮样式 */
    .stDownloadButton > button {
        background-color: #89dceb;
        color: #11111b;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        font-size: 0.85rem;
        transition: all 0.3s ease;
        width: 100%;
        height: 36px;
    }
    
    .stDownloadButton > button:hover {
        background-color: #74c7ec;
        color: #11111b;
        box-shadow: 0 4px 12px rgba(137, 220, 235, 0.3);
    }
    
    /* ============================================
       快捷按钮样式 - 日期快捷选项
       ============================================ */
    
    .quick-btn-row {
        display: flex;
        gap: 0.375rem;
        flex-wrap: wrap;
        margin-bottom: 0.5rem;
    }
    
    /* ============================================
       提示信息样式
       ============================================ */
    
    .info-box {
        border-radius: 8px;
        padding: 0.75rem;
        margin-bottom: 0.75rem;
        font-size: 0.8rem;
    }
    
    .info-success {
        background-color: rgba(166, 227, 161, 0.1);
        border-left: 3px solid #a6e3a1;
        color: #a6e3a1;
    }
    
    .info-error {
        background-color: rgba(243, 139, 168, 0.1);
        border-left: 3px solid #f38ba8;
        color: #f38ba8;
    }
    
    .info-warning {
        background-color: rgba(249, 226, 175, 0.1);
        border-left: 3px solid #f9e2af;
        color: #f9e2af;
    }
    
    /* ============================================
       预算提醒样式
       ============================================ */
    
    .budget-alert {
        background-color: rgba(243, 139, 168, 0.1);
        border: 1px solid rgba(243, 139, 168, 0.3);
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.75rem;
    }
    
    .budget-alert-title {
        color: #f38ba8;
        font-weight: 600;
        font-size: 0.85rem;
        margin-bottom: 0.375rem;
        display: flex;
        align-items: center;
        gap: 0.375rem;
    }
    
    .budget-alert-content {
        color: #cdd6f4;
        font-size: 0.8rem;
        line-height: 1.5;
    }
    
    /* ============================================
       空数据提示
       ============================================ */
    
    .empty-state {
        text-align: center;
        padding: 2rem 1rem;
        color: #a6adc8;
    }
    
    .empty-state-icon {
        font-size: 2.5rem;
        margin-bottom: 0.75rem;
        opacity: 0.5;
    }
    
    /* ============================================
       自定义上传区域
       ============================================ */
    
    /* 隐藏 Streamlit 默认的 file_uploader 样式 */
    [data-testid="stFileUploader"] {
        display: none;
    }
    
    .custom-upload-area {
        border: 2px dashed #45475a;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        transition: all 0.3s ease;
        cursor: pointer;
        background-color: rgba(24, 24, 37, 0.3);
    }
    
    .custom-upload-area:hover {
        border-color: #89dceb;
        background-color: rgba(137, 220, 235, 0.05);
    }
    
    .custom-upload-icon {
        font-size: 1.5rem;
        margin-bottom: 0.25rem;
        color: #89dceb;
    }
    
    .custom-upload-text {
        color: #a6adc8;
        font-size: 0.8rem;
    }
    
    .custom-upload-hint {
        color: #6c7086;
        font-size: 0.7rem;
        margin-top: 0.125rem;
    }
    
    /* ============================================
       欢迎页面
       ============================================ */
    
    .welcome-container {
        text-align: center;
        padding: 3rem 2rem;
        max-width: 700px;
        margin: 0 auto;
    }
    
    .welcome-title {
        color: #89dceb;
        font-size: 1.5rem;
        margin-bottom: 0.75rem;
    }
    
    .welcome-desc {
        color: #a6adc8;
        font-size: 0.95rem;
        line-height: 1.6;
        margin-bottom: 1.5rem;
    }
    
    .format-guide {
        background-color: #181825;
        border-radius: 10px;
        padding: 1.25rem;
        text-align: left;
        border: 1px solid #313244;
    }
    
    .format-guide h3 {
        color: #89dceb;
        margin-bottom: 0.75rem;
        font-size: 1rem;
    }
    
    .format-guide ul {
        list-style: none;
        padding: 0;
        margin: 0;
    }
    
    .format-guide li {
        color: #cdd6f4;
        padding: 0.375rem 0;
        line-height: 1.5;
        font-size: 0.85rem;
    }
    
    .format-guide li strong {
        color: #89dceb;
    }
    
    /* ============================================
       数据表格样式优化
       ============================================ */
    
    [data-testid="stDataFrame"] {
        background-color: transparent;
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* 确保表格占满容器 */
    [data-testid="stDataFrame"] {
        width: 100% !important;
    }
    
    /* ============================================
       图表样式优化
       ============================================ */
    
    .js-plotly-plot .plotly .main-svg {
        border-radius: 8px;
    }
    
    /* 确保图表占满容器 */
    [data-testid="stPlotlyChart"] {
        width: 100% !important;
    }
    
    /* ============================================
       其他优化
       ============================================ */
    
    /* 调整容器间距 */
    .block-container {
        padding-top: 0.75rem;
        padding-bottom: 1.5rem;
    }
    
    /* 列间距 */
    [data-testid="column"] {
        padding: 0 0.375rem;
    }
    
    /* 进度条和加载器 */
    [data-testid="stSpinner"] {
        color: #89dceb;
    }
    
    /* 移除 Streamlit 默认的右上角菜单 */
    #MainMenu {
        visibility: hidden;
    }
    
    /* 移除 Streamlit 底部的 "Made with Streamlit" */
    footer {
        visibility: hidden;
    }
    
    /* 隐藏默认的标签和小提示 */
    .stTextInput label,
    .stNumberInput label,
    .stDateInput label,
    .stSelectbox label,
    .stMultiSelect label,
    .stFileUploader label {
        display: none !important;
    }
    
    .stTextInput small,
    .stNumberInput small,
    .stDateInput small,
    .stSelectbox small,
    .stMultiSelect small {
        display: none !important;
    }
    
    /* ============================================
       搜索和排序控件样式
       ============================================ */
    
    .search-box {
        margin-bottom: 0.75rem;
    }
    
    .sort-controls {
        display: flex;
        gap: 0.5rem;
        margin-bottom: 0.75rem;
        align-items: center;
    }
</style>
""", unsafe_allow_html=True)

# 加载默认数据
@st.cache_data
def load_default_data():
    try:
        df = pd.read_csv('data/sample_data.csv', encoding='utf-8')
        df['日期'] = pd.to_datetime(df['日期'])
        return df
    except Exception as e:
        return None

# 验证数据格式
def validate_data(df):
    required_columns = ['日期', '类型', '类别', '金额']
    
    # 检查必填字段
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        return False, f"缺少必要字段: {', '.join(missing_cols)}"
    
    # 检查数据是否为空
    if df.empty:
        return False, "数据文件为空"
    
    # 检查日期格式
    try:
        df['日期'] = pd.to_datetime(df['日期'])
    except:
        return False, "日期格式不正确，请确保日期列格式为 YYYY-MM-DD"
    
    # 检查金额是否为数字
    try:
        df['金额'] = pd.to_numeric(df['金额'], errors='coerce')
        if df['金额'].isnull().any():
            return False, "金额列包含非数字值"
    except:
        return False, "金额格式不正确"
    
    # 检查类型是否为收入或支出
    valid_types = ['收入', '支出']
    if not all(df['类型'].isin(valid_types)):
        return False, "类型列只能包含 '收入' 或 '支出'"
    
    return True, "数据验证通过"

# 过滤数据 - 增强版
def filter_data(df, start_date, end_date, selected_categories, trans_type, search_keyword):
    filtered = df.copy()
    
    # 日期过滤
    if start_date and end_date:
        filtered = filtered[(filtered['日期'] >= pd.to_datetime(start_date)) & 
                           (filtered['日期'] <= pd.to_datetime(end_date))]
    
    # 类别过滤
    if selected_categories:
        filtered = filtered[filtered['类别'].isin(selected_categories)]
    
    # 收支类型过滤
    if trans_type == "只看收入":
        filtered = filtered[filtered['类型'] == '收入']
    elif trans_type == "只看支出":
        filtered = filtered[filtered['类型'] == '支出']
    
    # 关键词搜索
    if search_keyword and search_keyword.strip():
        search_keyword = search_keyword.strip()
        # 在备注列搜索，如果没有备注列则不搜索
        if '备注' in filtered.columns:
            # 模糊搜索
            filtered = filtered[filtered['备注'].fillna('').str.contains(search_keyword, case=False, na=False)]
    
    return filtered

# 计算统计数据
def calculate_stats(df):
    if df.empty:
        return {
            'total_income': 0,
            'total_expense': 0,
            'balance': 0,
            'avg_daily_expense': 0
        }
    
    income = df[df['类型'] == '收入']['金额'].sum()
    expense = df[df['类型'] == '支出']['金额'].sum()
    balance = income - expense
    
    # 计算日均支出
    date_range = (df['日期'].max() - df['日期'].min()).days + 1
    avg_daily_expense = expense / max(date_range, 1)
    
    return {
        'total_income': income,
        'total_expense': expense,
        'balance': balance,
        'avg_daily_expense': avg_daily_expense
    }

# 计算各类别支出（用于预算提醒）
def calculate_category_expense(df, start_date, end_date):
    """计算各消费类别在指定日期范围内的支出"""
    if df.empty:
        return {}
    
    # 筛选日期范围
    filtered = df[(df['日期'] >= pd.to_datetime(start_date)) & 
                  (df['日期'] <= pd.to_datetime(end_date)) &
                  (df['类型'] == '支出')]
    
    if filtered.empty:
        return {}
    
    # 按类别汇总支出
    category_expense = filtered.groupby('类别')['金额'].sum().to_dict()
    return category_expense

# 月份映射 - 用于中文显示
MONTH_NAMES = {
    1: '1月', 2: '2月', 3: '3月', 4: '4月',
    5: '5月', 6: '6月', 7: '7月', 8: '8月',
    9: '9月', 10: '10月', 11: '11月', 12: '12月'
}

# 创建消费类别分布饼图
def create_category_pie_chart(expense_df):
    if expense_df.empty:
        return None
    
    category_expense = expense_df.groupby('类别')['金额'].sum().sort_values(ascending=False)
    
    fig = px.pie(
        values=category_expense.values,
        names=category_expense.index,
        color_discrete_sequence=['#89dceb', '#a6e3a1', '#f9e2af', '#fab387', '#f38ba8', '#cba6f7', '#b4befe'],
        hole=0.4
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#cdd6f4', size=11),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.2,
            xanchor="center",
            x=0.5,
            font=dict(size=10)
        ),
        margin=dict(l=10, r=10, t=10, b=50)
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        textfont=dict(size=10, color='#11111b'),
        marker=dict(line=dict(color='#181825', width=2)),
        hovertemplate='<b>%{label}</b><br>金额: ¥%{value:,.2f}<br>占比: %{percent}<extra></extra>'
    )
    
    return fig

# 创建近30天消费趋势折线图
def create_trend_line_chart(filtered_df):
    # 获取最近30天数据
    end_date_trend = filtered_df['日期'].max()
    start_date_trend = end_date_trend - timedelta(days=29)
    
    # 按日期聚合
    daily_expense = filtered_df[
        (filtered_df['日期'] >= start_date_trend) & 
        (filtered_df['类型'] == '支出')
    ].groupby('日期')['金额'].sum().resample('D').sum().fillna(0)
    
    if len(daily_expense) == 0:
        return None
    
    # 准备数据
    daily_expense_df = pd.DataFrame({
        '日期': daily_expense.index,
        '金额': daily_expense.values
    })
    
    # 创建图表
    fig = px.line(
        daily_expense_df,
        x='日期',
        y='金额',
        labels={'金额': '支出金额 (元)', '日期': ''},
        color_discrete_sequence=['#89dceb']
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#cdd6f4', size=11),
        xaxis=dict(
            gridcolor='#313244',
            tickfont=dict(color='#a6adc8', size=9),
            showgrid=True,
            zeroline=False,
            showticklabels=True,
            tickformat='%m-%d',
            dtick='D7'
        ),
        yaxis=dict(
            gridcolor='#313244',
            tickfont=dict(color='#a6adc8', size=9),
            showgrid=True,
            zeroline=False,
            title=dict(text='金额 (元)', font=dict(size=10))
        ),
        margin=dict(l=10, r=10, t=10, b=10)
    )
    
    fig.update_traces(
        mode='lines+markers',
        line=dict(width=2.5, shape='spline'),
        marker=dict(size=5, color='#89dceb', line=dict(width=1, color='#74c7ec')),
        hovertemplate='<b>%{x|%m月%d日}</b><br>支出: ¥%{y:,.2f}<extra></extra>'
    )
    
    return fig

# 创建收入与支出对比柱状图
def create_comparison_bar_chart(filtered_df):
    # 按月聚合数据
    filtered_df_copy = filtered_df.copy()
    filtered_df_copy['月份'] = filtered_df_copy['日期'].dt.to_period('M')
    
    monthly_data = filtered_df_copy.groupby(['月份', '类型'])['金额'].sum().unstack().fillna(0)
    monthly_data.index = monthly_data.index.astype(str)
    
    if monthly_data.empty:
        return None
    
    # 确保有收入和支出列
    if '收入' not in monthly_data.columns:
        monthly_data['收入'] = 0
    if '支出' not in monthly_data.columns:
        monthly_data['支出'] = 0
    
    # 重新排序列
    monthly_data = monthly_data[['收入', '支出']]
    
    # 转换月份为中文格式
    def format_month_label(month_str):
        # 格式如 '2026-01' 转为 '2026年1月'
        parts = month_str.split('-')
        if len(parts) == 2:
            year = parts[0]
            month = int(parts[1])
            return f"{year}年{MONTH_NAMES[month]}"
        return month_str
    
    monthly_data.index = [format_month_label(idx) for idx in monthly_data.index]
    
    # 创建图表
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=monthly_data.index,
        y=monthly_data['收入'],
        name='收入',
        marker_color='#a6e3a1',
        opacity=0.9,
        hovertemplate='<b>%{x}</b><br>收入: ¥%{y:,.2f}<extra></extra>'
    ))
    
    fig.add_trace(go.Bar(
        x=monthly_data.index,
        y=monthly_data['支出'],
        name='支出',
        marker_color='#f38ba8',
        opacity=0.9,
        hovertemplate='<b>%{x}</b><br>支出: ¥%{y:,.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        barmode='group',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#cdd6f4', size=11),
        xaxis=dict(
            gridcolor='#313244',
            tickfont=dict(color='#a6adc8', size=10),
            showgrid=False,
            zeroline=False,
            title=dict(text='')
        ),
        yaxis=dict(
            gridcolor='#313244',
            tickfont=dict(color='#a6adc8', size=9),
            showgrid=True,
            zeroline=False,
            title=dict(text='金额 (元)', font=dict(size=10))
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=10)
        ),
        margin=dict(l=10, r=10, t=30, b=10)
    )
    
    return fig

# 渲染统计卡片
def render_stat_cards(stats):
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon stat-icon-red">💸</div>
            <div class="stat-label">总支出</div>
            <div class="stat-value">¥{stats['total_expense']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon stat-icon-green">💰</div>
            <div class="stat-label">总收入</div>
            <div class="stat-value">¥{stats['total_income']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        balance_value_class = "stat-value-positive" if stats['balance'] >= 0 else "stat-value-negative"
        balance_sign = "+" if stats['balance'] >= 0 else ""
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon stat-icon-blue">📊</div>
            <div class="stat-label">结余</div>
            <div class="stat-value {balance_value_class}">¥{balance_sign}{stats['balance']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon stat-icon-yellow">📅</div>
            <div class="stat-label">日均支出</div>
            <div class="stat-value">¥{stats['avg_daily_expense']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

# 主应用
def main():
    # 页面标题
    st.markdown("""
    <div class="page-header">
        <h1>💰 个人消费分析仪表盘</h1>
    </div>
    """, unsafe_allow_html=True)
    
    # 初始化会话状态
    if 'data' not in st.session_state:
        st.session_state.data = load_default_data()
        st.session_state.using_default = True
    
    # 初始化预算设置（默认值）
    if 'budget_settings' not in st.session_state:
        st.session_state.budget_settings = {
            '餐饮': 2000,
            '交通': 500,
            '购物': 3000,
            '娱乐': 1000,
            '其他': 500
        }
    
    # 侧边栏
    with st.sidebar:
        st.markdown('<div class="sidebar-title">📊 数据管理</div>', unsafe_allow_html=True)
        
        # 数据上传区域 - 完全自定义
        st.markdown('<div class="sidebar-subtitle">上传数据文件</div>', unsafe_allow_html=True)
        
        # 隐藏的 file_uploader 用于实际功能
        uploaded_file = st.file_uploader(
            "hidden_uploader",
            type=['csv'],
            key="hidden_file_uploader",
            label_visibility="collapsed"
        )
        
        # 自定义上传区域显示
        if uploaded_file is not None:
            try:
                # 读取上传的文件
                df = pd.read_csv(uploaded_file, encoding='utf-8')
                
                # 验证数据
                is_valid, message = validate_data(df)
                
                if is_valid:
                    st.session_state.data = df
                    st.session_state.using_default = False
                    st.markdown(f'<div class="info-box info-success">✅ {message}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="info-box info-error">❌ {message}</div>', unsafe_allow_html=True)
            except Exception as e:
                st.markdown(f'<div class="info-box info-error">❌ 文件读取失败: {str(e)}</div>', unsafe_allow_html=True)
        
        # 显示当前上传状态
        if st.session_state.using_default:
            st.markdown("""
            <div class="custom-upload-area" onclick="document.querySelector('[data-testid=stFileUploader] input').click()">
                <div class="custom-upload-icon">📁</div>
                <div class="custom-upload-text">点击上传 CSV 数据文件</div>
                <div class="custom-upload-hint">当前使用示例数据</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="custom-upload-area" onclick="document.querySelector('[data-testid=stFileUploader] input').click()">
                <div class="custom-upload-icon">📁</div>
                <div class="custom-upload-text">点击上传新的 CSV 数据文件</div>
                <div class="custom-upload-hint">已加载自定义数据</div>
            </div>
            """, unsafe_allow_html=True)
        
        # 重置为默认数据按钮
        if not st.session_state.using_default:
            st.markdown('<div style="margin-top: 0.75rem;"></div>', unsafe_allow_html=True)
            if st.button("使用默认示例数据"):
                st.session_state.data = load_default_data()
                st.session_state.using_default = True
                st.rerun()
        
        # 分割线
        st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)
        
        # 筛选区域
        st.markdown('<div class="sidebar-title">🔍 数据筛选</div>', unsafe_allow_html=True)
        
        filtered_df = None
        
        if st.session_state.data is not None and not st.session_state.data.empty:
            df = st.session_state.data
            df['日期'] = pd.to_datetime(df['日期'])
            
            # 获取日期范围
            min_date = df['日期'].min().date()
            max_date = df['日期'].max().date()
            
            # ============================================
            # 日期快捷选项
            # ============================================
            st.markdown('<div class="sidebar-subtitle">📅 快捷筛选</div>', unsafe_allow_html=True)
            
            # 创建快捷按钮行
            quick_col1, quick_col2, quick_col3, quick_col4 = st.columns(4)
            
            today = date.today()
            
            with quick_col1:
                if st.button("近7天", key="quick_7d", use_container_width=True):
                    # 近7天：从今天往前推7天
                    end = max_date
                    start = end - timedelta(days=6)
                    st.session_state.start_date = start
                    st.session_state.end_date = end
                    st.rerun()
            
            with quick_col2:
                if st.button("近30天", key="quick_30d", use_container_width=True):
                    end = max_date
                    start = end - timedelta(days=29)
                    st.session_state.start_date = start
                    st.session_state.end_date = end
                    st.rerun()
            
            with quick_col3:
                if st.button("本月", key="quick_month", use_container_width=True):
                    # 本月：从本月1号到今天
                    start = today.replace(day=1)
                    end = today
                    # 检查是否在数据范围内
                    if start < min_date:
                        start = min_date
                    if end > max_date:
                        end = max_date
                    st.session_state.start_date = start
                    st.session_state.end_date = end
                    st.rerun()
            
            with quick_col4:
                if st.button("上月", key="quick_prev_month", use_container_width=True):
                    # 上月
                    today = date.today()
                    first_day_this_month = today.replace(day=1)
                    last_day_prev_month = first_day_this_month - timedelta(days=1)
                    first_day_prev_month = last_day_prev_month.replace(day=1)
                    
                    start = first_day_prev_month
                    end = last_day_prev_month
                    
                    # 检查是否在数据范围内
                    if start < min_date:
                        start = min_date
                    if end > max_date:
                        end = max_date
                    st.session_state.start_date = start
                    st.session_state.end_date = end
                    st.rerun()
            
            # ============================================
            # 日期范围筛选
            # ============================================
            st.markdown('<div class="sidebar-subtitle">日期范围</div>', unsafe_allow_html=True)
            
            # 从会话状态读取或初始化日期
            if 'start_date' not in st.session_state:
                st.session_state.start_date = min_date
            if 'end_date' not in st.session_state:
                st.session_state.end_date = max_date
            
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input(
                    "start_date",
                    value=st.session_state.start_date,
                    min_value=min_date,
                    max_value=max_date,
                    label_visibility="collapsed"
                )
                st.markdown('<p style="text-align: center; color: #a6adc8; font-size: 10px; margin-top: 4px;">开始日期</p>', unsafe_allow_html=True)
                # 更新会话状态
                st.session_state.start_date = start_date
            
            with col2:
                end_date = st.date_input(
                    "end_date",
                    value=st.session_state.end_date,
                    min_value=min_date,
                    max_value=max_date,
                    label_visibility="collapsed"
                )
                st.markdown('<p style="text-align: center; color: #a6adc8; font-size: 10px; margin-top: 4px;">结束日期</p>', unsafe_allow_html=True)
                # 更新会话状态
                st.session_state.end_date = end_date
            
            # ============================================
            # 收支类型筛选
            # ============================================
            st.markdown('<div class="sidebar-subtitle">收支类型</div>', unsafe_allow_html=True)
            
            trans_type = st.selectbox(
                "trans_type",
                options=["全部", "只看收入", "只看支出"],
                index=0,
                label_visibility="collapsed"
            )
            
            # ============================================
            # 类别筛选
            # ============================================
            st.markdown('<div class="sidebar-subtitle">消费类别</div>', unsafe_allow_html=True)
            
            categories = sorted(df['类别'].unique().tolist())
            selected_categories = st.multiselect(
                "category_filter",
                categories,
                default=[],
                placeholder="选择类别（不选则显示全部）",
                label_visibility="collapsed"
            )
            
            # ============================================
            # 备注关键词搜索
            # ============================================
            st.markdown('<div class="sidebar-subtitle">🔍 关键词搜索</div>', unsafe_allow_html=True)
            
            search_keyword = st.text_input(
                "search_keyword",
                placeholder="输入备注关键词搜索...",
                label_visibility="collapsed"
            )
            
            # ============================================
            # 应用筛选
            # ============================================
            filtered_df = filter_data(df, start_date, end_date, selected_categories, trans_type, search_keyword)
            
            # 分割线
            st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)
            
            # ============================================
            # 预算设置
            # ============================================
            st.markdown('<div class="sidebar-title">💰 预算设置</div>', unsafe_allow_html=True)
            
            # 获取支出类别
            expense_categories = sorted(df[df['类型'] == '支出']['类别'].unique().tolist())
            
            for category in expense_categories:
                # 如果类别不在预算设置中，添加默认值
                if category not in st.session_state.budget_settings:
                    st.session_state.budget_settings[category] = 1000
                
                col_label, col_input = st.columns([1, 1])
                with col_label:
                    st.markdown(f'<p style="color: #a6adc8; font-size: 11px; margin-top: 8px;">{category}</p>', unsafe_allow_html=True)
                with col_input:
                    budget = st.number_input(
                        f"budget_{category}",
                        min_value=0,
                        max_value=100000,
                        value=st.session_state.budget_settings[category],
                        step=100,
                        label_visibility="collapsed",
                        key=f"budget_input_{category}"
                    )
                    st.session_state.budget_settings[category] = budget
            
            # 分割线
            st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)
            
            # 数据导出
            st.markdown('<div class="sidebar-title">📥 数据导出</div>', unsafe_allow_html=True)
            
            if not filtered_df.empty:
                # 转换为 CSV
                csv = filtered_df.to_csv(index=False, encoding='utf-8-sig')
                
                st.download_button(
                    label="导出筛选后的数据",
                    data=csv,
                    file_name=f"消费数据_{start_date}_to_{end_date}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            else:
                st.markdown('<div class="info-box info-warning">⚠️ 当前筛选条件下无数据可导出</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="info-box info-warning">⚠️ 暂无数据，请上传 CSV 文件</div>', unsafe_allow_html=True)
            filtered_df = None
    
    # 主内容区域
    if st.session_state.data is None or st.session_state.data.empty:
        # 欢迎页面
        st.markdown("""
        <div class="welcome-container">
            <div class="welcome-title">📁 欢迎使用个人消费分析</div>
            <div class="welcome-desc">
                请在左侧侧边栏上传您的消费数据 CSV 文件<br>
                或使用默认的示例数据进行体验
            </div>
            <div class="format-guide">
                <h3>📋 CSV 文件格式要求</h3>
                <ul>
                    <li><strong>日期</strong> - 格式：YYYY-MM-DD（如：2026-01-01）</li>
                    <li><strong>类型</strong> - 只能是 "收入" 或 "支出"</li>
                    <li><strong>类别</strong> - 消费/收入的类别（如：餐饮、交通、工资等）</li>
                    <li><strong>金额</strong> - 数字格式（如：100.50）</li>
                    <li><strong>备注</strong> - 可选字段，用于添加备注信息</li>
                </ul>
            </div>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # 计算统计数据
    stats = calculate_stats(filtered_df)
    
    # ============================================
    # 预算提醒检查
    # ============================================
    budget_alerts = []
    if filtered_df is not None and not filtered_df.empty:
        # 计算当前筛选日期范围内各类别的支出
        category_expense = calculate_category_expense(
            st.session_state.data, 
            start_date, 
            end_date
        )
        
        # 检查是否超支
        for category, expense in category_expense.items():
            if category in st.session_state.budget_settings:
                budget = st.session_state.budget_settings[category]
                if budget > 0 and expense > budget:
                    over_amount = expense - budget
                    over_percent = (over_amount / budget) * 100
                    budget_alerts.append({
                        'category': category,
                        'expense': expense,
                        'budget': budget,
                        'over_amount': over_amount,
                        'over_percent': over_percent
                    })
    
    # 显示预算提醒
    if budget_alerts:
        st.markdown('<div class="section-title">⚠️ 预算提醒</div>', unsafe_allow_html=True)
        for alert in budget_alerts:
            st.markdown(f"""
            <div class="budget-alert">
                <div class="budget-alert-title">
                    ⚠️ {alert['category']} 类别已超支
                </div>
                <div class="budget-alert-content">
                    预算 ¥{alert['budget']:,.0f}，实际支出 ¥{alert['expense']:,.2f}，超支 ¥{alert['over_amount']:,.2f}（{alert['over_percent']:.1f}%）
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('<div style="margin-bottom: 1rem;"></div>', unsafe_allow_html=True)
    
    # 数据概览区域
    st.markdown('<div class="section-title">📈 数据概览</div>', unsafe_allow_html=True)
    render_stat_cards(stats)
    
    # 图表区域 - 只在有数据时显示
    if filtered_df is not None and not filtered_df.empty:
        # 间距
        st.markdown('<div style="margin-top: 1.5rem;"></div>', unsafe_allow_html=True)
        
        # 数据可视化标题
        st.markdown('<div class="section-title">📊 数据可视化</div>', unsafe_allow_html=True)
        
        # 第一行图表
        row1_col1, row1_col2 = st.columns(2)
        
        # 第一个图表卡片：消费类别分布
        with row1_col1:
            with st.container():
                # 标记元素
                st.markdown('<div class="card-marker-chart"></div>', unsafe_allow_html=True)
                
                # 卡片标题
                st.markdown('<h3 class="card-title">🥧 消费类别分布</h3>', unsafe_allow_html=True)
                
                # 图表内容
                expense_df = filtered_df[filtered_df['类型'] == '支出']
                if not expense_df.empty:
                    fig_pie = create_category_pie_chart(expense_df)
                    if fig_pie:
                        st.plotly_chart(fig_pie, use_container_width=True, config={'displayModeBar': False})
                else:
                    st.markdown("""
                    <div class="empty-state">
                        <div class="empty-state-icon">📊</div>
                        <div>暂无支出数据</div>
                    </div>
                    """, unsafe_allow_html=True)
        
        # 第二个图表卡片：近30天消费趋势
        with row1_col2:
            with st.container():
                # 标记元素
                st.markdown('<div class="card-marker-chart"></div>', unsafe_allow_html=True)
                
                # 卡片标题
                st.markdown('<h3 class="card-title">📈 近30天消费趋势</h3>', unsafe_allow_html=True)
                
                # 图表内容
                fig_trend = create_trend_line_chart(filtered_df)
                if fig_trend:
                    st.plotly_chart(fig_trend, use_container_width=True, config={'displayModeBar': False})
                else:
                    st.markdown("""
                    <div class="empty-state">
                        <div class="empty-state-icon">📈</div>
                        <div>暂无趋势数据</div>
                    </div>
                    """, unsafe_allow_html=True)
        
        # 第三个图表卡片：收入与支出对比
        with st.container():
            # 标记元素
            st.markdown('<div class="card-marker-chart"></div>', unsafe_allow_html=True)
            
            # 卡片标题
            st.markdown('<h3 class="card-title">📊 收入与支出对比</h3>', unsafe_allow_html=True)
            
            # 图表内容
            fig_compare = create_comparison_bar_chart(filtered_df)
            if fig_compare:
                st.plotly_chart(fig_compare, use_container_width=True, config={'displayModeBar': False})
            else:
                st.markdown("""
                <div class="empty-state">
                    <div class="empty-state-icon">📊</div>
                    <div>暂无对比数据</div>
                </div>
                """, unsafe_allow_html=True)
        
        # ============================================
        # 详细数据表格
        # ============================================
        
        # 区域标题
        st.markdown('<div class="section-title">📋 详细数据</div>', unsafe_allow_html=True)
        
        # 排序控件
        st.markdown('<div class="sort-controls">', unsafe_allow_html=True)
        sort_col1, sort_col2, sort_col3 = st.columns([1, 1, 2])
        
        with sort_col1:
            sort_by = st.selectbox(
                "sort_by",
                options=["日期", "金额"],
                index=0,
                label_visibility="collapsed"
            )
        
        with sort_col2:
            sort_order = st.selectbox(
                "sort_order",
                options=["降序", "升序"],
                index=0,
                label_visibility="collapsed"
            )
        
        with sort_col3:
            st.markdown('<p style="color: #a6adc8; font-size: 11px; margin-top: 8px;">排序方式</p>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 准备显示数据
        display_df = filtered_df.copy()
        display_df['日期'] = display_df['日期'].dt.strftime('%Y-%m-%d')
        
        # 排序
        if sort_by == "日期":
            # 先转回日期类型排序
            display_df['日期排序'] = pd.to_datetime(display_df['日期'])
            ascending = True if sort_order == "升序" else False
            display_df = display_df.sort_values(by='日期排序', ascending=ascending)
            display_df = display_df.drop(columns=['日期排序'])
        elif sort_by == "金额":
            ascending = True if sort_order == "升序" else False
            display_df = display_df.sort_values(by='金额', ascending=ascending)
        
        # 选择要显示的列
        if '备注' in display_df.columns:
            display_df = display_df[['日期', '类型', '类别', '金额', '备注']]
        else:
            display_df = display_df[['日期', '类型', '类别', '金额']]
        
        # 表格卡片
        with st.container():
            # 标记元素
            st.markdown('<div class="card-marker-table"></div>', unsafe_allow_html=True)
            
            # 使用 st.dataframe 显示表格，金额列高亮显示
            # 格式化金额
            display_df['金额'] = display_df['金额'].apply(lambda x: f"¥{x:,.2f}")
            
            # 配置列
            column_config = {
                "日期": st.column_config.TextColumn(
                    "日期",
                    width="medium"
                ),
                "类型": st.column_config.TextColumn(
                    "类型",
                    width="small"
                ),
                "类别": st.column_config.TextColumn(
                    "类别",
                    width="small"
                ),
                "金额": st.column_config.TextColumn(
                    "金额",
                    width="small"
                )
            }
            
            if '备注' in display_df.columns:
                column_config["备注"] = st.column_config.TextColumn(
                    "备注",
                    width="large"
                )
            
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                column_config=column_config
            )
    else:
        st.markdown("""
        <div style="margin-top: 1.5rem;">
            <div class="info-box info-warning">
                ⚠️ 当前筛选条件下无数据
            </div>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
