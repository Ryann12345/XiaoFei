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

# 页面配置
st.set_page_config(
    page_title="个人消费分析",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS 样式 - 全面优化修复版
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
    
    /* 侧边栏背景 - 收窄侧边栏，优化内边距 */
    [data-testid="stSidebar"] {
        background-color: #11111b;
        width: 320px !important;
    }
    
    [data-testid="stSidebar"] > div:first-child {
        background-color: #11111b;
        width: 320px !important;
        padding: 1.5rem 1.25rem !important;
    }
    
    /* 主内容区 - 自然双栏布局，确保与侧边栏之间只有合理间距 */
    .main .block-container {
        max-width: none !important;
        width: calc(100% - 320px - 2rem) !important;
        padding-top: 3rem !important;
        padding-bottom: 2rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        margin-left: 320px !important;
    }
    
    /* 标题样式 */
    h1, h2, h3, h4, h5, h6 {
        color: #89dceb;
        font-weight: 600;
        margin: 0;
        padding: 0;
    }
    
    /* 页面标题 - 确保完整显示，不被截断，增加足够间距 */
    .page-header {
        text-align: center;
        padding: 1.5rem 0 2rem 0;
        border-bottom: 1px solid #313244;
        margin-bottom: 2rem;
        white-space: nowrap;
        overflow: visible;
        width: 100%;
    }
    
    .page-header h1 {
        font-size: 1.5rem;
        margin-bottom: 0;
        display: inline-block;
        white-space: normal;
        overflow: visible;
        text-overflow: clip;
        line-height: 1.5;
        word-wrap: break-word;
    }
    
    /* 区域标题 - 统一间距 */
    .section-title {
        color: #89dceb;
        font-size: 1.125rem;
        font-weight: 600;
        margin-bottom: 1rem;
        margin-top: 2rem;
        padding-left: 0.25rem;
        line-height: 1.4;
    }
    
    /* 第一个区域标题不需要上边距 */
    .first-section-title {
        margin-top: 0 !important;
    }
    
    /* 卡片标题 - 统一间距 */
    .card-title {
        color: #89dceb;
        font-size: 0.95rem;
        font-weight: 600;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        line-height: 1.4;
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
        margin-bottom: 1rem;
    }
    
    /* 统计卡片样式 - 统一内边距和间距 */
    .stat-card {
        background-color: #181825;
        border-radius: 12px;
        padding: 1.25rem;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        border: 1px solid #313244;
        transition: all 0.2s ease;
        height: 100%;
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
        width: 32px;
        height: 32px;
        border-radius: 8px;
        margin-bottom: 0.5rem;
    }
    
    .stat-icon-red { background-color: rgba(243, 139, 168, 0.15); }
    .stat-icon-green { background-color: rgba(166, 227, 161, 0.15); }
    .stat-icon-blue { background-color: rgba(137, 220, 235, 0.15); }
    .stat-icon-yellow { background-color: rgba(249, 226, 175, 0.15); }
    
    .stat-label {
        color: #a6adc8;
        font-size: 0.75rem;
        font-weight: 500;
        margin-bottom: 0.25rem;
    }
    
    .stat-value {
        color: #89dceb;
        font-size: 1.375rem;
        font-weight: 700;
    }
    
    .stat-value-positive { color: #a6e3a1; }
    .stat-value-negative { color: #f38ba8; }
    
    /* ============================================
       侧边栏样式优化
       ============================================ */
    
    /* 侧边栏标题 - 统一间距 */
    .sidebar-title {
        color: #89dceb;
        font-size: 0.95rem;
        font-weight: 600;
        margin-bottom: 1rem;
        margin-top: 0;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid #313244;
        line-height: 1.4;
    }
    
    .sidebar-subtitle {
        color: #a6adc8;
        font-size: 0.8rem;
        font-weight: 500;
        margin-bottom: 0.5rem;
        margin-top: 1rem;
        line-height: 1.4;
    }
    
    /* 分割线 - 统一间距 */
    .sidebar-divider {
        height: 1px;
        background-color: #313244;
        margin: 1.5rem 0;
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
        height: 34px;
        min-height: 34px;
        font-size: 0.8rem;
        padding: 0.4rem 0.6rem;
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
        font-size: 0.8rem;
        padding: 0.4rem 0.6rem;
    }
    
    [data-baseweb="option"]:hover {
        background-color: #313244 !important;
    }
    
    /* 多选择器已选项 */
    [data-baseweb="tag"] {
        background-color: rgba(137, 220, 235, 0.15) !important;
        color: #89dceb !important;
        border-radius: 6px;
        font-size: 0.75rem;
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
        font-size: 0.8rem;
    }
    
    /* ============================================
       按钮样式 - 优化
       ============================================ */
    
    .stButton > button {
        background-color: #181825;
        color: #cdd6f4;
        border: 1px solid #313244;
        border-radius: 8px;
        padding: 0.4rem 0.75rem;
        font-weight: 500;
        font-size: 0.8rem;
        transition: all 0.3s ease;
        width: 100%;
        height: 34px;
    }
    
    .stButton > button:hover {
        background-color: rgba(137, 220, 235, 0.15);
        color: #89dceb;
        border-color: #89dceb;
        box-shadow: none;
    }
    
    /* 快捷按钮选中态 */
    .quick-btn-active > button {
        background-color: rgba(137, 220, 235, 0.2) !important;
        color: #89dceb !important;
        border-color: #89dceb !important;
        font-weight: 600;
    }
    
    /* 下载按钮样式 */
    .stDownloadButton > button {
        background-color: #89dceb;
        color: #11111b;
        border: none;
        border-radius: 8px;
        padding: 0.4rem 0.75rem;
        font-weight: 600;
        font-size: 0.8rem;
        transition: all 0.3s ease;
        width: 100%;
        height: 34px;
    }
    
    .stDownloadButton > button:hover {
        background-color: #74c7ec;
        color: #11111b;
        box-shadow: 0 4px 12px rgba(137, 220, 235, 0.3);
    }
    
    /* ============================================
       提示信息样式
       ============================================ */
    
    .info-box {
        border-radius: 8px;
        padding: 0.6rem 0.75rem;
        margin-bottom: 0.6rem;
        font-size: 0.75rem;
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
        padding: 0.6rem 0.75rem;
        margin-bottom: 0.5rem;
    }
    
    .budget-alert-title {
        color: #f38ba8;
        font-weight: 600;
        font-size: 0.8rem;
        margin-bottom: 0.25rem;
        display: flex;
        align-items: center;
        gap: 0.375rem;
    }
    
    .budget-alert-content {
        color: #cdd6f4;
        font-size: 0.75rem;
        line-height: 1.5;
    }
    
    /* ============================================
       空数据提示
       ============================================ */
    
    .empty-state {
        text-align: center;
        padding: 1.5rem 1rem;
        color: #a6adc8;
    }
    
    .empty-state-icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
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
        padding: 0.875rem;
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
        font-size: 1.375rem;
        margin-bottom: 0.25rem;
        color: #89dceb;
    }
    
    .custom-upload-text {
        color: #a6adc8;
        font-size: 0.75rem;
    }
    
    .custom-upload-hint {
        color: #6c7086;
        font-size: 0.65rem;
        margin-top: 0.125rem;
    }
    
    /* ============================================
       欢迎页面
       ============================================ */
    
    .welcome-container {
        text-align: center;
        padding: 2rem 1rem;
        max-width: 600px;
        margin: 0 auto;
    }
    
    .welcome-title {
        color: #89dceb;
        font-size: 1.375rem;
        margin-bottom: 0.75rem;
    }
    
    .welcome-desc {
        color: #a6adc8;
        font-size: 0.875rem;
        line-height: 1.6;
        margin-bottom: 1.25rem;
    }
    
    .format-guide {
        background-color: #181825;
        border-radius: 10px;
        padding: 1rem;
        text-align: left;
        border: 1px solid #313244;
    }
    
    .format-guide h3 {
        color: #89dceb;
        margin-bottom: 0.6rem;
        font-size: 0.95rem;
    }
    
    .format-guide ul {
        list-style: none;
        padding: 0;
        margin: 0;
    }
    
    .format-guide li {
        color: #cdd6f4;
        padding: 0.3rem 0;
        line-height: 1.5;
        font-size: 0.8rem;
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
        padding-bottom: 1.25rem;
    }
    
    /* 列间距 */
    [data-testid="column"] {
        padding: 0 0.25rem;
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
    
    /* ============================================
       隐藏默认的标签和小提示 - 关键：隐藏 "Press Enter to apply"
       ============================================ */
    
    /* 隐藏所有标签 */
    .stTextInput label,
    .stNumberInput label,
    .stDateInput label,
    .stSelectbox label,
    .stMultiSelect label,
    .stFileUploader label {
        display: none !important;
    }
    
    /* 隐藏小提示文字 - 包括 "Press Enter to apply" */
    .stTextInput small,
    .stNumberInput small,
    .stDateInput small,
    .stSelectbox small,
    .stMultiSelect small {
        display: none !important;
    }
    
    /* 彻底隐藏 Streamlit 内部的 "Press Enter to apply" 提示 */
    [data-testid="stTextInput"] + div,
    [data-testid="stTextInput"] ~ div,
    [data-testid="stTextInput"] + [data-testid="stMarkdownContainer"],
    [data-testid="stTextInput"] + [data-testid="stElementContainer"],
    [data-testid="stTextInput"] + * {
        display: none !important;
    }
    
    /* 隐藏输入框下方的帮助文字容器 */
    [data-testid="stForm"] [data-testid="stTextInput"] + div {
        display: none !important;
    }
    
    /* 额外：隐藏所有可能包含英文提示的元素 */
    [data-testid="stTextInput"] {
        margin-bottom: 0 !important;
    }
    
    /* 隐藏输入框的帮助文字 */
    .stTextInput div[data-testid="stInputHelpTooltip"],
    .stTextInput [role="tooltip"],
    .stTextInput [aria-label*="Press"],
    .stTextInput [aria-label*="enter"] {
        display: none !important;
    }
    
    /* ============================================
       排序控件样式 - 优化布局
       ============================================ */
    
    .sort-controls {
        background-color: rgba(24, 24, 37, 0.5);
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 1rem;
        border: 1px solid #313244;
    }
    
    .sort-label {
        color: #a6adc8;
        font-size: 0.75rem;
        margin-bottom: 0.25rem;
        font-weight: 500;
    }
    
    .sort-section-title {
        color: #89dceb;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    
    /* ============================================
       预算设置区域优化 - 统一对齐
       ============================================ */
    
    .budget-section {
        background-color: rgba(24, 24, 37, 0.5);
        border-radius: 8px;
        padding: 1rem;
        border: 1px solid #313244;
    }
    
    .budget-item {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.5rem 0;
    }
    
    .budget-item:not(:last-child) {
        border-bottom: 1px solid #313244;
    }
    
    .budget-item-label {
        color: #a6adc8;
        font-size: 0.8rem;
        font-weight: 500;
    }
    
    .budget-item-input {
        width: 90px;
    }
    
    /* 确保预算输入框宽度统一 */
    .budget-section .stNumberInput {
        width: 100% !important;
    }
    
    /* ============================================
       快捷筛选按钮容器 - 优化布局
       ============================================ */
    
    .quick-buttons-container {
        margin-bottom: 1rem;
    }
    
    /* 确保快捷按钮文字完整显示 */
    .stButton > button {
        background-color: #181825;
        color: #cdd6f4;
        border: 1px solid #313244;
        border-radius: 8px;
        padding: 0.5rem 0.75rem;
        font-weight: 500;
        font-size: 0.85rem;
        transition: all 0.3s ease;
        width: 100%;
        height: 38px;
        white-space: nowrap;
        overflow: visible;
    }
    
    /* 日期标签样式 */
    .date-label {
        text-align: center;
        color: #a6adc8;
        font-size: 0.75rem;
        margin-top: 0.5rem;
        line-height: 1.4;
    }
    
    /* ============================================
       搜索区域容器 - 统一布局
       ============================================ */
    
    .search-section {
        background-color: rgba(24, 24, 37, 0.5);
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1rem;
        border: 1px solid #313244;
    }
    
    .search-input-container {
        margin-bottom: 0.75rem;
    }
    
    .search-buttons-container {
        display: flex;
        gap: 0.75rem;
    }
    
    .search-buttons-container > div {
        flex: 1;
    }
    
    /* ============================================
       日期输入框和控件优化
       ============================================ */
    
    /* 确保日期输入框宽度足够 */
    .stDateInput > div {
        width: 100% !important;
    }
    
    .stDateInput > div > div > input {
        width: 100% !important;
        min-width: 120px;
    }
    
    /* 统一所有输入控件的间距 */
    .stTextInput,
    .stDateInput,
    .stSelectbox,
    .stMultiSelect,
    .stNumberInput {
        margin-bottom: 0.25rem !important;
    }
    
    /* 统一小标题和控件之间的间距 */
    .sidebar-subtitle + div {
        margin-top: 0.25rem !important;
    }
    
    /* ============================================
       预算设置区域优化
       ============================================ */
    
    .budget-section {
        background-color: rgba(24, 24, 37, 0.5);
        border-radius: 8px;
        padding: 1rem;
        border: 1px solid #313244;
    }
    
    .budget-item {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.5rem 0;
    }
    
    .budget-item:not(:last-child) {
        border-bottom: 1px solid #313244;
    }
    
    .budget-item-label {
        color: #a6adc8;
        font-size: 0.8rem;
        font-weight: 500;
    }
    
    .budget-item-input {
        width: 90px;
    }
    
    .budget-item-unit {
        color: #a6adc8;
        font-size: 0.75rem;
        text-align: center;
        margin-left: 0.25rem;
    }
    
    /* 确保预算输入框宽度统一 */
    .budget-section .stNumberInput {
        width: 100% !important;
    }
    
    .budget-section .stNumberInput > div > div > input {
        width: 100% !important;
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
        font=dict(color='#cdd6f4', size=10),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.25,
            xanchor="center",
            x=0.5,
            font=dict(size=9),
            traceorder='normal'
        ),
        margin=dict(l=15, r=15, t=15, b=60)
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        textfont=dict(size=9, color='#11111b'),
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
        font=dict(color='#cdd6f4', size=10),
        xaxis=dict(
            gridcolor='#313244',
            tickfont=dict(color='#a6adc8', size=9),
            showgrid=True,
            zeroline=False,
            showticklabels=True,
            tickformat='%m-%d',
            dtick='D10',
            tickangle=0,
            automargin=True,
            title=dict(text='', font=dict(size=9))
        ),
        yaxis=dict(
            gridcolor='#313244',
            tickfont=dict(color='#a6adc8', size=9),
            showgrid=True,
            zeroline=False,
            title=dict(text='金额 (元)', font=dict(size=10))
        ),
        margin=dict(l=15, r=15, t=20, b=30),
        showlegend=False
    )
    
    fig.update_traces(
        mode='lines+markers',
        line=dict(width=2, shape='spline'),
        marker=dict(size=4, color='#89dceb', line=dict(width=1, color='#74c7ec')),
        hovertemplate='<b>%{x|%m月%d日}</b><br>支出: ¥%{y:,.2f}<extra></extra>'
    )
    
    return fig

# 创建收入与支出对比柱状图 - 修复版
def create_comparison_bar_chart(filtered_df):
    """
    修复版：使用正确的分组柱状图
    问题：之前的图表显示为整块柱子，是因为数据处理有问题
    修复：使用 pivot_table 和正确的宽格式转换
    """
    # 复制数据
    filtered_df_copy = filtered_df.copy()
    
    # 创建月份列（格式：YYYY-MM）
    filtered_df_copy['月份'] = filtered_df_copy['日期'].dt.strftime('%Y-%m')
    
    # 使用 pivot_table 聚合数据 - 更可靠
    monthly_data = filtered_df_copy.pivot_table(
        index='月份',
        columns='类型',
        values='金额',
        aggfunc='sum',
        fill_value=0
    )
    
    # 确保有收入和支出列
    for col in ['收入', '支出']:
        if col not in monthly_data.columns:
            monthly_data[col] = 0
    
    # 重新排序列
    monthly_data = monthly_data[['收入', '支出']]
    
    # 检查数据是否为空
    if monthly_data.empty:
        return None
    
    # 转换月份为中文格式（如 2026-01 -> 2026年1月）
    def format_month_label(month_str):
        parts = month_str.split('-')
        if len(parts) == 2:
            year = parts[0]
            month = int(parts[1])
            return f"{year}年{MONTH_NAMES[month]}"
        return month_str
    
    monthly_data.index = [format_month_label(idx) for idx in monthly_data.index]
    
    # 重置索引，方便绘图
    monthly_data_reset = monthly_data.reset_index()
    monthly_data_reset = monthly_data_reset.rename(columns={'index': '月份'})
    
    # 使用 plotly express 的分组柱状图 - 更可靠
    fig = px.bar(
        monthly_data_reset,
        x='月份',
        y=['收入', '支出'],
        barmode='group',
        color_discrete_map={
            '收入': '#a6e3a1',
            '支出': '#f38ba8'
        },
        labels={'value': '金额 (元)', 'variable': '类型', '月份': ''}
    )
    
    # 更新布局
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#cdd6f4', size=10),
        xaxis=dict(
            gridcolor='#313244',
            tickfont=dict(color='#a6adc8', size=9),
            showgrid=False,
            zeroline=False,
            title=dict(text='', font=dict(size=9))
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
            font=dict(size=9)
        ),
        margin=dict(l=15, r=15, t=35, b=20),
        bargap=0.15,
        bargroupgap=0.1
    )
    
    # 更新悬停模板
    fig.update_traces(
        hovertemplate='<b>%{x}</b><br>%{fullData.name}: ¥%{y:,.2f}<extra></extra>'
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
    # 页面标题 - 确保完整显示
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
            st.markdown('<div style="margin-top: 0.5rem;"></div>', unsafe_allow_html=True)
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
            # 日期快捷选项 - 优化版
            # ============================================
            st.markdown('<div class="sidebar-subtitle">📅 快捷筛选</div>', unsafe_allow_html=True)
            
            # 创建快捷按钮行 - 更紧凑的布局
            quick_col1, quick_col2 = st.columns(2)
            
            today = date.today()
            
            # 计算当前选择的日期范围（用于判断选中态）
            current_start = st.session_state.get('start_date', min_date)
            current_end = st.session_state.get('end_date', max_date)
            
            with quick_col1:
                # 近7天：从数据最新日期往前推7天
                if st.button("近7天", key="quick_7d", use_container_width=True):
                    end = max_date
                    start = end - timedelta(days=6)
                    st.session_state.start_date = start
                    st.session_state.end_date = end
                    st.rerun()
            
            with quick_col2:
                # 近30天：从数据最新日期往前推30天
                if st.button("近30天", key="quick_30d", use_container_width=True):
                    end = max_date
                    start = end - timedelta(days=29)
                    st.session_state.start_date = start
                    st.session_state.end_date = end
                    st.rerun()
            
            # 第二行按钮
            quick_col3, quick_col4 = st.columns(2)
            
            with quick_col3:
                # 本月数据：从数据中找最近的月份
                if st.button("本月数据", key="quick_month", use_container_width=True):
                    # 找到数据中最新的月份
                    latest_month_start = max_date.replace(day=1)
                    start = latest_month_start
                    end = max_date
                    # 检查是否在数据范围内
                    if start < min_date:
                        start = min_date
                    st.session_state.start_date = start
                    st.session_state.end_date = end
                    st.rerun()
            
            with quick_col4:
                # 上月数据
                if st.button("上月数据", key="quick_prev_month", use_container_width=True):
                    # 找到数据中最新月份的上个月
                    latest_month_start = max_date.replace(day=1)
                    last_month_end = latest_month_start - timedelta(days=1)
                    last_month_start = last_month_end.replace(day=1)
                    
                    start = last_month_start
                    end = last_month_end
                    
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
                st.markdown('<p class="date-label">开始日期</p>', unsafe_allow_html=True)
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
                st.markdown('<p class="date-label">结束日期</p>', unsafe_allow_html=True)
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
            
            # 只显示支出类别，因为名称是"消费类别"
            expense_categories_for_filter = sorted(df[df['类型'] == '支出']['类别'].unique().tolist())
            selected_categories = st.multiselect(
                "category_filter",
                expense_categories_for_filter,
                default=[],
                placeholder="选择类别（不选则显示全部）",
                label_visibility="collapsed"
            )
            
            # ============================================
            # 备注关键词搜索 - 使用按钮避免 "Press Enter to apply"
            # ============================================
            st.markdown('<div class="sidebar-subtitle">🔍 关键词搜索</div>', unsafe_allow_html=True)
            
            # 初始化搜索关键词会话状态
            if 'search_keyword' not in st.session_state:
                st.session_state.search_keyword = ""
            
            # 搜索区域容器
            st.markdown('<div class="search-section">', unsafe_allow_html=True)
            
            # 搜索输入框
            st.markdown('<div class="search-input-container">', unsafe_allow_html=True)
            search_input = st.text_input(
                "search_keyword_input",
                value=st.session_state.search_keyword,
                placeholder="输入备注关键词搜索...",
                label_visibility="collapsed"
            )
            st.markdown('</div>', unsafe_allow_html=True)
            
            # 搜索按钮 - 点击后才应用搜索
            search_col1, search_col2 = st.columns(2)
            with search_col1:
                if st.button("搜索", key="search_btn", use_container_width=True):
                    st.session_state.search_keyword = search_input
            with search_col2:
                if st.button("清除", key="clear_search_btn", use_container_width=True):
                    st.session_state.search_keyword = ""
                    st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # 使用会话状态中的关键词
            search_keyword = st.session_state.search_keyword
            
            # ============================================
            # 应用筛选
            # ============================================
            filtered_df = filter_data(df, start_date, end_date, selected_categories, trans_type, search_keyword)
            
            # 分割线
            st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)
            
            # ============================================
            # 预算设置 - 优化版
            # ============================================
            st.markdown('<div class="sidebar-title">💰 预算设置</div>', unsafe_allow_html=True)
            
            # 获取支出类别
            expense_categories = sorted(df[df['类型'] == '支出']['类别'].unique().tolist())
            
            # 清理会话状态中不存在的类别
            if 'budget_settings' in st.session_state:
                # 获取所有存在的类别
                all_categories = set(st.session_state.budget_settings.keys())
                valid_categories = set(expense_categories)
                # 删除不存在的类别
                for cat in list(all_categories - valid_categories):
                    if cat != '餐饮' and cat != '交通' and cat != '购物' and cat != '娱乐' and cat != '其他':
                        # 只保留默认类别和实际存在的类别
                        pass
            
            # 使用 container 确保布局正确
            with st.container():
                st.markdown('<div class="budget-section">', unsafe_allow_html=True)
                
                # 只渲染实际存在的支出类别
                for idx, category in enumerate(expense_categories):
                    # 如果类别不在预算设置中，添加默认值
                    if category not in st.session_state.budget_settings:
                        st.session_state.budget_settings[category] = 1000
                    
                    # 使用更合理的列宽比例：标签占 40%，输入框占 50%，单位占 10%
                    col_label, col_input, col_unit = st.columns([2, 2, 1])
                    with col_label:
                        st.markdown(f'<p style="color: #a6adc8; font-size: 0.8rem; font-weight: 500; margin-top: 8px;">{category}</p>', unsafe_allow_html=True)
                    with col_input:
                        # 使用更可靠的 key
                        unique_key = f"budget_input_{category}_{idx}"
                        budget = st.number_input(
                            f"预算_{category}",
                            min_value=0,
                            max_value=100000,
                            value=st.session_state.budget_settings[category],
                            step=100,
                            label_visibility="collapsed",
                            key=unique_key
                        )
                        st.session_state.budget_settings[category] = budget
                    with col_unit:
                        st.markdown('<p style="color: #a6adc8; font-size: 0.75rem; margin-top: 8px; text-align: center;">元</p>', unsafe_allow_html=True)
                
                st.markdown('</div>', unsafe_allow_html=True)
            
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
        st.markdown('<div class="section-title first-section-title">⚠️ 预算提醒</div>', unsafe_allow_html=True)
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
        st.markdown('<div style="margin-bottom: 0.75rem;"></div>', unsafe_allow_html=True)
    
    # 数据概览区域
    if budget_alerts:
        st.markdown('<div class="section-title">📈 数据概览</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="section-title first-section-title">📈 数据概览</div>', unsafe_allow_html=True)
    render_stat_cards(stats)
    
    # 图表区域 - 只在有数据时显示
    if filtered_df is not None and not filtered_df.empty:
        # 间距
        st.markdown('<div style="margin-top: 1rem;"></div>', unsafe_allow_html=True)
        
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
        
        # 排序控件 - 优化布局
        st.markdown('<div class="sort-controls">', unsafe_allow_html=True)
        
        # 排序标题
        st.markdown('<div class="sort-section-title">🔄 排序设置</div>', unsafe_allow_html=True)
        
        # 排序控件布局：标签 + 控件
        sort_col1, sort_col2 = st.columns([1, 1])
        
        with sort_col1:
            st.markdown('<p class="sort-label">排序字段</p>', unsafe_allow_html=True)
            sort_by = st.selectbox(
                "sort_by",
                options=["日期", "金额"],
                index=0,
                label_visibility="collapsed"
            )
        
        with sort_col2:
            st.markdown('<p class="sort-label">排序方式</p>', unsafe_allow_html=True)
            sort_order = st.selectbox(
                "sort_order",
                options=["降序", "升序"],
                index=0,
                label_visibility="collapsed"
            )
        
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
        <div style="margin-top: 1rem;">
            <div class="info-box info-warning">
                ⚠️ 当前筛选条件下无数据
            </div>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
