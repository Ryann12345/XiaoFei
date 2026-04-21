import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import io

# 页面配置
st.set_page_config(
    page_title="个人消费分析",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS 样式
st.markdown("""
<style>
    /* 全局样式 */
    .main {
        background-color: #1e1e2e;
        color: #cdd6f4;
    }
    
    /* 侧边栏样式 */
    [data-testid="stSidebar"] {
        background-color: #11111b;
    }
    
    [data-testid="stSidebar"] > div:first-child {
        background-color: #11111b;
    }
    
    /* 标题样式 */
    h1, h2, h3 {
        color: #89dceb;
        font-weight: 600;
    }
    
    /* 统计卡片样式 */
    .stat-card {
        background-color: #181825;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        border: 1px solid #313244;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .stat-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.4);
    }
    
    .stat-title {
        color: #a6adc8;
        font-size: 14px;
        font-weight: 500;
        margin-bottom: 8px;
    }
    
    .stat-value {
        color: #89dceb;
        font-size: 28px;
        font-weight: 700;
        margin-bottom: 4px;
    }
    
    .stat-change {
        font-size: 12px;
        font-weight: 500;
    }
    
    .stat-positive {
        color: #a6e3a1;
    }
    
    .stat-negative {
        color: #f38ba8;
    }
    
    /* 图表卡片样式 */
    .chart-card {
        background-color: #181825;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        border: 1px solid #313244;
        margin-bottom: 20px;
    }
    
    /* 上传区域样式 */
    .upload-box {
        background-color: #181825;
        border: 2px dashed #45475a;
        border-radius: 12px;
        padding: 30px;
        text-align: center;
        transition: border-color 0.3s ease;
    }
    
    .upload-box:hover {
        border-color: #89dceb;
    }
    
    /* 按钮样式 */
    .stButton > button {
        background-color: #89dceb;
        color: #11111b;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background-color: #74c7ec;
        color: #11111b;
    }
    
    /* 输入框样式 */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stDateInput > div > div > input,
    .stSelectbox > div > div > select,
    .stMultiSelect > div > div > div {
        background-color: #181825;
        color: #cdd6f4;
        border: 1px solid #313244;
        border-radius: 8px;
    }
    
    /* 警告提示样式 */
    .custom-warning {
        background-color: #181825;
        border-left: 4px solid #f9e2af;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 20px;
    }
    
    .custom-error {
        background-color: #181825;
        border-left: 4px solid #f38ba8;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 20px;
    }
    
    .custom-success {
        background-color: #181825;
        border-left: 4px solid #a6e3a1;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 20px;
    }
    
    /* 数据表格样式 */
    .dataframe {
        background-color: #181825 !important;
        color: #cdd6f4 !important;
    }
    
    /* 分割线 */
    .divider {
        height: 1px;
        background-color: #313244;
        margin: 20px 0;
    }
    
    /* 图标容器 */
    .icon-container {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 40px;
        height: 40px;
        border-radius: 10px;
        margin-bottom: 12px;
    }
    
    .icon-blue {
        background-color: rgba(137, 220, 235, 0.2);
    }
    
    .icon-green {
        background-color: rgba(166, 227, 161, 0.2);
    }
    
    .icon-red {
        background-color: rgba(243, 139, 168, 0.2);
    }
    
    .icon-yellow {
        background-color: rgba(249, 226, 175, 0.2);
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

# 过滤数据
def filter_data(df, start_date, end_date, selected_categories):
    filtered = df.copy()
    
    # 日期过滤
    if start_date and end_date:
        filtered = filtered[(filtered['日期'] >= pd.to_datetime(start_date)) & 
                           (filtered['日期'] <= pd.to_datetime(end_date))]
    
    # 类别过滤
    if selected_categories:
        filtered = filtered[filtered['类别'].isin(selected_categories)]
    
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

# 主应用
def main():
    # 标题
    st.markdown("<h1 style='text-align: center; margin-bottom: 30px;'>💰 个人消费分析仪表盘</h1>", unsafe_allow_html=True)
    
    # 初始化会话状态
    if 'data' not in st.session_state:
        st.session_state.data = load_default_data()
        st.session_state.using_default = True
    
    # 侧边栏 - 数据上传和筛选
    with st.sidebar:
        st.markdown("<h2 style='margin-bottom: 20px;'>📊 数据管理</h2>", unsafe_allow_html=True)
        
        # 数据上传区域
        st.markdown("### 上传数据文件")
        uploaded_file = st.file_uploader(
            "选择 CSV 文件",
            type=['csv'],
            help="支持 CSV 格式，必填字段：日期、类型、类别、金额"
        )
        
        if uploaded_file is not None:
            try:
                # 读取上传的文件
                df = pd.read_csv(uploaded_file, encoding='utf-8')
                
                # 验证数据
                is_valid, message = validate_data(df)
                
                if is_valid:
                    st.session_state.data = df
                    st.session_state.using_default = False
                    st.markdown(f'<div class="custom-success">✅ {message}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="custom-error">❌ {message}</div>', unsafe_allow_html=True)
            except Exception as e:
                st.markdown(f'<div class="custom-error">❌ 文件读取失败: {str(e)}</div>', unsafe_allow_html=True)
        
        # 重置为默认数据按钮
        if not st.session_state.using_default:
            if st.button("使用默认数据"):
                st.session_state.data = load_default_data()
                st.session_state.using_default = True
                st.rerun()
        
        st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
        
        # 筛选区域
        st.markdown("<h2>🔍 数据筛选</h2>", unsafe_allow_html=True)
        
        if st.session_state.data is not None and not st.session_state.data.empty:
            df = st.session_state.data
            df['日期'] = pd.to_datetime(df['日期'])
            
            # 日期范围筛选
            st.markdown("### 日期范围")
            min_date = df['日期'].min().date()
            max_date = df['日期'].max().date()
            
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input(
                    "开始日期",
                    value=min_date,
                    min_value=min_date,
                    max_value=max_date
                )
            with col2:
                end_date = st.date_input(
                    "结束日期",
                    value=max_date,
                    min_value=min_date,
                    max_value=max_date
                )
            
            # 类别筛选
            st.markdown("### 消费类别")
            categories = sorted(df['类别'].unique().tolist())
            selected_categories = st.multiselect(
                "选择类别（不选则显示全部）",
                categories,
                default=[]
            )
            
            # 应用筛选
            filtered_df = filter_data(df, start_date, end_date, selected_categories)
            
            st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
            
            # 数据导出
            st.markdown("<h2>📥 数据导出</h2>", unsafe_allow_html=True)
            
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
                st.markdown('<div class="custom-warning">⚠️ 当前筛选条件下无数据可导出</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="custom-warning">⚠️ 暂无数据，请上传 CSV 文件</div>', unsafe_allow_html=True)
            filtered_df = None
    
    # 主内容区域
    if st.session_state.data is None or st.session_state.data.empty:
        st.markdown("""
        <div style="text-align: center; padding: 60px;">
            <h2>📁 欢迎使用个人消费分析</h2>
            <p style="margin-top: 20px; color: #a6adc8; font-size: 16px;">
                请在左侧侧边栏上传您的消费数据 CSV 文件<br>
                或使用默认的示例数据进行体验
            </p>
            <div style="margin-top: 40px; text-align: left; background-color: #181825; padding: 24px; border-radius: 12px;">
                <h3 style="color: #89dceb;">📋 CSV 文件格式要求</h3>
                <ul style="margin-top: 16px; color: #cdd6f4; line-height: 2;">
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
    
    # 统计卡片区域
    st.markdown("<h2 style='margin-bottom: 20px;'>📈 数据概览</h2>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="icon-container icon-red">
                <span style="font-size: 20px;">💸</span>
            </div>
            <div class="stat-title">总支出</div>
            <div class="stat-value">¥{stats['total_expense']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="icon-container icon-green">
                <span style="font-size: 20px;">💰</span>
            </div>
            <div class="stat-title">总收入</div>
            <div class="stat-value">¥{stats['total_income']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        balance_color = "stat-positive" if stats['balance'] >= 0 else "stat-negative"
        balance_sign = "+" if stats['balance'] >= 0 else ""
        st.markdown(f"""
        <div class="stat-card">
            <div class="icon-container icon-blue">
                <span style="font-size: 20px;">📊</span>
            </div>
            <div class="stat-title">结余</div>
            <div class="stat-value">¥{balance_sign}{stats['balance']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="icon-container icon-yellow">
                <span style="font-size: 20px;">📅</span>
            </div>
            <div class="stat-title">日均支出</div>
            <div class="stat-value">¥{stats['avg_daily_expense']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # 图表区域
    if filtered_df is not None and not filtered_df.empty:
        st.markdown("<h2 style='margin: 30px 0 20px 0;'>📊 数据可视化</h2>", unsafe_allow_html=True)
        
        # 第一行图表
        row1_col1, row1_col2 = st.columns(2)
        
        with row1_col1:
            st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
            st.markdown("<h3 style='margin-bottom: 16px;'>🥧 消费类别分布</h3>", unsafe_allow_html=True)
            
            # 支出数据
            expense_df = filtered_df[filtered_df['类型'] == '支出']
            if not expense_df.empty:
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
                    font=dict(color='#cdd6f4'),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=-0.2,
                        xanchor="center",
                        x=0.5
                    )
                )
                
                fig.update_traces(
                    textposition='inside',
                    textinfo='percent+label',
                    marker=dict(line=dict(color='#181825', width=2))
                )
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.markdown('<div class="custom-warning">⚠️ 暂无支出数据</div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        with row1_col2:
            st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
            st.markdown("<h3 style='margin-bottom: 16px;'>📈 近30天消费趋势</h3>", unsafe_allow_html=True)
            
            # 获取最近30天数据
            end_date_trend = filtered_df['日期'].max()
            start_date_trend = end_date_trend - timedelta(days=29)
            
            # 按日期聚合
            daily_expense = filtered_df[
                (filtered_df['日期'] >= start_date_trend) & 
                (filtered_df['类型'] == '支出')
            ].groupby('日期')['金额'].sum().resample('D').sum().fillna(0)
            
            # 计算30天移动平均
            if len(daily_expense) > 0:
                daily_expense_df = pd.DataFrame({
                    '日期': daily_expense.index,
                    '金额': daily_expense.values
                })
                
                fig = px.line(
                    daily_expense_df,
                    x='日期',
                    y='金额',
                    labels={'金额': '支出金额 (元)', '日期': '日期'},
                    color_discrete_sequence=['#89dceb']
                )
                
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#cdd6f4'),
                    xaxis=dict(
                        gridcolor='#313244',
                        tickfont=dict(color='#a6adc8')
                    ),
                    yaxis=dict(
                        gridcolor='#313244',
                        tickfont=dict(color='#a6adc8')
                    )
                )
                
                fig.update_traces(
                    mode='lines+markers',
                    line=dict(width=3),
                    marker=dict(size=6)
                )
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.markdown('<div class="custom-warning">⚠️ 暂无趋势数据</div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        # 第二行图表
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.markdown("<h3 style='margin-bottom: 16px;'>📊 收入与支出对比</h3>", unsafe_allow_html=True)
        
        # 按月聚合数据
        filtered_df['月份'] = filtered_df['日期'].dt.to_period('M')
        
        monthly_data = filtered_df.groupby(['月份', '类型'])['金额'].sum().unstack().fillna(0)
        monthly_data.index = monthly_data.index.astype(str)
        
        if not monthly_data.empty:
            # 确保有收入和支出列
            if '收入' not in monthly_data.columns:
                monthly_data['收入'] = 0
            if '支出' not in monthly_data.columns:
                monthly_data['支出'] = 0
            
            # 重新排序列
            monthly_data = monthly_data[['收入', '支出']]
            
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=monthly_data.index,
                y=monthly_data['收入'],
                name='收入',
                marker_color='#a6e3a1',
                opacity=0.9
            ))
            
            fig.add_trace(go.Bar(
                x=monthly_data.index,
                y=monthly_data['支出'],
                name='支出',
                marker_color='#f38ba8',
                opacity=0.9
            ))
            
            fig.update_layout(
                barmode='group',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#cdd6f4'),
                xaxis=dict(
                    gridcolor='#313244',
                    tickfont=dict(color='#a6adc8'),
                    title=dict(text='月份')
                ),
                yaxis=dict(
                    gridcolor='#313244',
                    tickfont=dict(color='#a6adc8'),
                    title=dict(text='金额 (元)')
                ),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                )
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.markdown('<div class="custom-warning">⚠️ 暂无对比数据</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        # 数据表格
        st.markdown("<h2 style='margin: 30px 0 20px 0;'>📋 详细数据</h2>", unsafe_allow_html=True)
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        
        # 显示数据表格
        display_df = filtered_df.copy()
        display_df['日期'] = display_df['日期'].dt.strftime('%Y-%m-%d')
        display_df = display_df[['日期', '类型', '类别', '金额', '备注']] if '备注' in display_df.columns else display_df[['日期', '类型', '类别', '金额']]
        
        # 为类型添加颜色
        def highlight_type(row):
            color = '#a6e3a1' if row['类型'] == '收入' else '#f38ba8'
            return [f'color: {color}' if col == '金额' else '' for col in row.index]
        
        # 格式化金额
        display_df['金额'] = display_df['金额'].apply(lambda x: f"¥{x:,.2f}")
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )
        
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown('<div class="custom-warning" style="margin-top: 30px;">⚠️ 当前筛选条件下无数据</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
