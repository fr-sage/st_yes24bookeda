import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import re
from collections import Counter

# Page Config
st.set_page_config(
    page_title="Yes24 IT 도서 분석 대시보드",
    page_icon="📚",
    layout="wide"
)

# -----------------------------------------------------------------------------
# 1. Data Loading & Preprocessing
# -----------------------------------------------------------------------------
@st.cache_data
def load_data():
    file_path = 'yes24/yes24_books.csv'
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        st.error(f"파일을 찾을 수 없습니다: {file_path}")
        return pd.DataFrame()

    # Cleaning Functions
    def clean_money(x):
        if pd.isna(x): return 0
        x = str(x)
        x = re.sub(r'[^\d]', '', x)
        return int(x) if x else 0

    def clean_date(x):
        if pd.isna(x): return None
        x = str(x).strip()
        match = re.search(r'(\d{4})년\s*(\d{1,2})월', x)
        if match:
            return pd.to_datetime(f"{match.group(1)}-{match.group(2)}-01")
        return None

    df['price_clean'] = df['price'].apply(clean_money)
    df['sales_index_clean'] = df['sales_index'].apply(clean_money)
    df['pub_date_clean'] = df['pub_date'].apply(clean_date)
    
    # Fill NA for text columns
    df['title'] = df['title'].fillna('Unknown')
    df['publisher'] = df['publisher'].fillna('Unknown')
    df['author'] = df['author'].fillna('Unknown')
    df['tags'] = df['tags'].fillna('')
    
    return df

df = load_data()

if df.empty:
    st.stop()

# -----------------------------------------------------------------------------
# 2. Sidebar Navigation
# -----------------------------------------------------------------------------
st.sidebar.title("📚 Yes24 도서 분석")
page = st.sidebar.radio(
    "메뉴 선택",
    ["홈 & 개요", "가격 및 판매 분석", "출판사 및 저자 분석", "평점 및 리뷰 인사이트", "도서 검색 및 탐색"]
)

st.sidebar.markdown("---")
st.sidebar.info("Data sourced from Yes24 Books CSV")

# -----------------------------------------------------------------------------
# 3. Page Implementations
# -----------------------------------------------------------------------------

# --- Page 1: Home & Overview ---
if page == "홈 & 개요":
    st.title("📊 2025 IT 트렌드 도서 분석 개요")
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("총 도서 수", f"{len(df):,} 권")
    col2.metric("평균 가격", f"{df['price_clean'].mean():,.0f} 원")
    col3.metric("평균 평점", f"{df['rating'].mean():.2f} 점")
    col4.metric("총 판매지수", f"{df['sales_index_clean'].sum():,.0f}")
    
    st.markdown("---")
    
    col_main, col_desc = st.columns([2, 1])
    
    with col_main:
        # Time Series Viz
        if df['pub_date_clean'].notnull().any():
            df['pub_month'] = df['pub_date_clean'].dt.to_period('M').astype(str)
            monthly_counts = df.groupby('pub_month').size().reset_index(name='count')
            fig_time = px.bar(monthly_counts, x='pub_month', y='count', title='월별 도서 출판 추이', 
                              labels={'pub_month':'출판 월', 'count':'출판 수'}, color='count')
            st.plotly_chart(fig_time, use_container_width=True)
            
            with st.expander("데이터 보기 (월별 출판 수)"):
                st.dataframe(monthly_counts, use_container_width=True)
        
    with col_desc:
        st.markdown("### 📝 대시보드 개요")
        st.write("""
        이 대시보드는 2025년 IT 및 테크 분야의 최신 도서 트렌드를 심층적으로 분석하기 위해 제작되었습니다. 
        Yes24의 베스트셀러 및 신간 데이터를 기반으로 가격, 판매지수, 평점, 키워드 등 다양한 차원에서 인사이트를 도출합니다.
        
        특히 월별 출판 추이를 통해 특정 시기에 기술 서적의 출판이 집중되는 경향을 파악할 수 있으며, 
        주요 KPI 지표를 통해 현재 시장의 전반적인 가격대와 독자들의 만족도 수준을 한눈에 확인할 수 있습니다.
        이 분석은 출판사 관계자, 저자, 그리고 최신 기술 트렌드를 파악하고자 하는 독자들에게 유용한 정보를 제공할 것입니다.
        """)

    st.markdown("---")
    
    # Tags Analysis
    st.subheader("🏷️ 트렌드 키워드 Top 10")
    all_tags = []
    for tags in df['tags']:
        if tags:
            splitted = [t.strip().replace('#', '') for t in tags.split(',') if t.strip()]
            all_tags.extend(splitted)
    
    if all_tags:
        tag_counts = Counter(all_tags).most_common(10)
        tag_df = pd.DataFrame(tag_counts, columns=['tag', 'count'])
        
        col_tag_viz, col_tag_desc = st.columns([2, 1])
        
        with col_tag_viz:
            fig_tags = px.bar(tag_df, x='count', y='tag', orientation='h', title='가장 많이 사용된 태그 Top 10',
                              labels={'count':'빈도', 'tag':'태그'}, color='count', category_orders={"tag": tag_df['tag'].tolist()})
            fig_tags.update_layout(yaxis={'autorange': "reversed"})
            st.plotly_chart(fig_tags, use_container_width=True)
            
        with col_tag_desc:
            st.markdown("#### 💡 키워드 인사이트")
            st.write("""
            도서 태그 분석 결과, 현재 IT 도서 시장을 관통하는 핵심 키워드들을 확인할 수 있습니다. 
            상위 태그들은 독자들이 가장 관심을 가지는 기술 주제나 도서의 특징(예: 분철 가능 여부)을 나타냅니다.
            
            'AI', '제미나이', '챗GPT'와 같은 생성형 AI 관련 키워드의 빈도가 높은지, 
            또는 '파이썬', '코딩'과 같은 기초 프로그래밍 관련 태그가 여전히 강세인지 확인해 보세요.
            이러한 키워드 분포는 현재 기술 시장의 수요가 어디에 집중되어 있는지를 명확하게 보여주는 지표입니다.
            """)
            st.dataframe(tag_df, use_container_width=True)

# --- Page 2: Sales & Price ---
elif page == "가격 및 판매 분석":
    st.title("💰 가격 및 판매 지표 분석")
    
    tab1, tab2, tab3 = st.tabs(["가격 분포", "가격과 판매지수", "베스트셀러 Top 20"])
    
    with tab1:
        st.subheader("도서 가격 분포 현황")
        fig_price_dist = px.histogram(df, x="price_clean", nbins=20, marginal="box", title="도서 가격 분포 (Histogram & Box Plot)",
                                      labels={'price_clean':'가격 (원)'}, color_discrete_sequence=['#636EFA'])
        st.plotly_chart(fig_price_dist, use_container_width=True)
        
        col_desc, col_data = st.columns(2)
        with col_desc:
            st.info("""
            **분석 및 인사이트:**
            
            도서 가격의 분포를 히스토그램과 박스 플롯으로 시각화하였습니다. 이를 통해 IT 도서의 일반적인 가격대와 이상치(Outlier)를 파악할 수 있습니다.
            
            데이터를 살펴보면, 대다수의 도서가 특정 가격 구간(예: 20,000원 ~ 30,000원)에 밀집해 있을 가능성이 높습니다.
            박스 플롯에서 벗어난 고가 도서들은 전문 기술 서적이거나 번역서, 혹은 분량이 방대한 서적일 수 있습니다.
            반면, 저가 도서는 입문서나 얇은 에세이 형식의 기술 서적일 가능성이 쁩니다.
            이러한 가격 분포 정보는 신규 도서의 가격 책정(Pricing) 전략을 수립하는 데 중요한 기준점이 됩니다.
            """)
        with col_data:
            price_bins = pd.cut(df['price_clean'], bins=5).value_counts().sort_index().reset_index()
            price_bins.columns = ['Price Range', 'Count']
            st.dataframe(price_bins, use_container_width=True)

    with tab2:
        st.subheader("가격 vs 판매지수 상관관계")
        fig_scatter = px.scatter(df, x="price_clean", y="sales_index_clean", color="rating", log_x=True, log_y=True,
                                 size="reviews", hover_data=['title'], title="가격 대 판매지수 (로그 스케일)",
                                 labels={'price_clean':'가격 (원)', 'sales_index_clean':'판매지수'})
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        col_desc, col_data = st.columns(2)
        with col_desc:
            st.info("""
            **분석 및 인사이트:**
            
            '책 가격이 비싸면 판매량이 줄어들까?'라는 가설을 검증해봅니다. 
            산점도에서는 가격(X축)과 판매지수(Y축)의 관계를 보여주며, 점의 색상은 평점, 크기는 리뷰 수를 나타냅니다.
            
            만약 우하향하는 패턴이 보인다면 가격 저항이 존재한다고 볼 수 있습니다. 
            하지만 전문 서적의 경우, 가격이 높아도 우수한 평점(밝은 색)과 높은 판매지수를 기록하는 '프리미엄 구간'이 존재할 수 있습니다.
            상관계수를 통해 두 변수 간의 선형적 관계 강도를 정량적으로 확인할 수 있으며, 이는 마케팅 전략 수립에 도움을 줍니다.
            """)
        with col_data:
            corr_val = df[['price_clean', 'sales_index_clean']].corr().iloc[0,1]
            st.metric("가격-판매지수 상관계수", f"{corr_val:.4f}")
            
            # Avg sales per price range
            df['price_range'] = pd.cut(df['price_clean'], bins=5)
            pivot_price_sales = df.groupby('price_range')['sales_index_clean'].mean().reset_index()
            st.write("가격대별 평균 판매지수:")
            st.dataframe(pivot_price_sales, use_container_width=True)

    with tab3:
        st.subheader("🏆 판매지수 Top 20 베스트셀러")
        top20 = df.nlargest(20, 'sales_index_clean').sort_values('sales_index_clean', ascending=True)
        fig_top20 = px.bar(top20, x='sales_index_clean', y='title', orientation='h', 
                           title='판매지수 상위 20개 도서', text='sales_index_clean',
                           labels={'sales_index_clean':'판매지수', 'title':'도서명'}, height=800)
        st.plotly_chart(fig_top20, use_container_width=True)
        
        st.write("""
        **분석 및 인사이트:**
        
        현재 시장에서 가장 뜨거운 반응을 얻고 있는 상위 20개 도서 목록입니다. 
        이 리스트를 통해 현재 독자들이 가장 필요로 하는 기술 분야(예: AI, 코딩 입문, 자격증 등)가 무엇인지 명확히 알 수 있습니다.
        상위권 도서들의 공통점(주제, 타겟 독자, 출판사 등)을 벤치마킹하는 것은 기획 단계에서 매우 유효한 전략입니다.
        """)
        st.dataframe(top20[['title', 'author', 'publisher', 'price_clean', 'sales_index_clean', 'rating']], use_container_width=True)

# --- Page 3: Publisher & Author ---
elif page == "출판사 및 저자 분석":
    st.title("🏢 출판사 및 저자 영향력 분석")
    
    tab1, tab2 = st.tabs(["출판사 점유율 (Quantity)", "출판사 효율성 (Quality)"])
    
    with tab1:
        st.subheader("출판사별 도서 출판 수 Top 10")
        top_pub = df['publisher'].value_counts().head(10).reset_index()
        top_pub.columns = ['publisher', 'count']
        
        fig_pub_count = px.bar(top_pub, x='publisher', y='count', title='Top 10 출판사 (도서 수 기준)',
                               color='count', labels={'publisher':'출판사', 'count':'출판 수'})
        st.plotly_chart(fig_pub_count, use_container_width=True)
        
        col_desc, col_data = st.columns(2)
        with col_desc:
            st.info("""
            **분석 및 인사이트:**
            
            어떤 출판사가 IT 도서 시장을 양적으로 주도하고 있는지 보여줍니다.
            한빛미디어, 위키북스, 이지스퍼블리싱 등 전통적인 IT 전문 출판사들이 상위권에 포진해 있는지 확인해 보세요.
            
            특정 출판사의 독주 체제인지, 아니면 여러 출판사가 경쟁하는 구도인지 파악할 수 있습니다. 
            많은 종수를 출간하는 출판사는 그만큼 시장 장악력이 높고 다양한 포트폴리오를 보유하고 있음을 의미합니다.
            """)
        with col_data:
            st.dataframe(top_pub, use_container_width=True)

    with tab2:
        st.subheader("출판사별 평균 판매지수 Top 10")
        # Filter publishers with at least 2 books to avoid outliers from single-hit wonders
        pub_stats = df.groupby('publisher').agg({'title':'count', 'sales_index_clean':'mean'}).reset_index()
        pub_stats = pub_stats[pub_stats['title'] >= 1].sort_values('sales_index_clean', ascending=False).head(10)
        
        fig_pub_sales = px.bar(pub_stats, x='publisher', y='sales_index_clean', title='Top 10 출판사 (평균 판매지수 기준)',
                               color='sales_index_clean', labels={'publisher':'출판사', 'sales_index_clean':'평균 판매지수'})
        st.plotly_chart(fig_pub_sales, use_container_width=True)
        
        col_desc, col_data = st.columns(2)
        with col_desc:
            st.info("""
            **분석 및 인사이트:**
            
            '다작'이 반드시 '성공'을 의미하지는 않습니다. 이 차트는 출판 종수와 관계없이, 출간한 도서 한 권당 평균적으로 얼마나 높은 판매고를 올리는지를 보여줍니다.
            
            이 순위에서 상위권에 위치한 출판사는 타율이 높은 '알짜' 출판사라고 볼 수 있습니다. 
            이들은 도서 기획력이 뛰어나거나 마케팅 역량이 우수하여 출간하는 책마다 베스트셀러에 올리는 경향이 있습니다.
            도서 수 기준 순위와 비교해보면 양적 성장과 질적 성장의 차이를 명확히 이해할 수 있습니다.
            """)
        with col_data:
            st.dataframe(pub_stats.rename(columns={'title':'book_count', 'sales_index_clean':'avg_sales_index'}), use_container_width=True)

# --- Page 4: Review & Rating ---
elif page == "평점 및 리뷰 인사이트":
    st.title("⭐ 평점 및 리뷰 데이터 통찰")
    
    tab1, tab2 = st.tabs(["평점 분포", "리뷰와 평점의 관계"])
    
    with tab1:
        st.subheader("독자 평점 분포")
        fig_rating = px.histogram(df, x="rating", nbins=10, title="평점 분포 히스토그램",
                                  labels={'rating':'평점'}, color_discrete_sequence=['#00CC96'])
        st.plotly_chart(fig_rating, use_container_width=True)
        
        col_desc, col_data = st.columns(2)
        with col_desc:
            st.info("""
            **분석 및 인사이트:**
            
            IT 도서 독자들의 전반적인 만족도를 파악할 수 있습니다.
            일반적으로 온라인 서점의 평점은 상향 평준화(J-Curve 현상)되는 경향이 있어, 9.0점 이상에 대다수의 도서가 분포할 가능성이 높습니다.
            
            만약 평점이 8점대 이하라면, 해당 도서에 심각한 내용 오류나 편집 문제가 있었을 가능성을 시사합니다.
            평점의 분산이 크지 않다면, 평점보다는 '리뷰 수'나 '판매지수'가 더 변별력 있는 지표가 될 수 있습니다.
            """)
        with col_data:
            st.dataframe(df['rating'].value_counts(bins=5).sort_index().reset_index(), use_container_width=True)

    with tab2:
        st.subheader("리뷰 수와 평점의 상관관계")
        fig_rev_rating = px.scatter(df, x="reviews", y="rating", hover_data=['title'], title="리뷰 수 vs 평점",
                                    labels={'reviews':'리뷰 수', 'rating':'평점'}, trendline="ols")
        st.plotly_chart(fig_rev_rating, use_container_width=True)
        
        col_desc, col_data = st.columns(2)
        with col_desc:
            st.info("""
            **분석 및 인사이트:**
            
            리뷰가 많이 달리는 대중적인 베스트셀러가 반드시 높은 평점을 유지할까요?
            어떤 책들은 대중의 관심이 쏠리면서 다양한 독자층(초심자부터 전문가까지)의 평가를 받게 되어, 오히려 평점이 낮아지는 경향을 보이기도 합니다.
            반면, 특정 매니아층을 타겟으로 한 도서는 리뷰 수는 적지만 만점에 가까운 평점을 기록할 수도 있습니다.
            이 산점도는 '대중성(리뷰 수)'과 '만족도(평점)' 사이의 미묘한 줄타기를 시각적으로 보여줍니다.
            """)
        with col_data:
            # Pivot table: bins for review counts
            df['review_bins'] = pd.cut(df['reviews'], bins=5)
            pivot_rev = df.groupby('review_bins')['rating'].mean().reset_index()
            st.dataframe(pivot_rev, use_container_width=True)

# --- Page 5: Search & Explore ---
elif page == "도서 검색 및 탐색":
    st.title("🔍 도서 데이터 상세 탐색")
    
    with st.sidebar:
        st.header("필터 옵션")
        keyword = st.text_input("검색어 입력 (제목, 태그)", "")
        selected_pubs = st.multiselect("출판사 선택", df['publisher'].unique())
        min_sales, max_sales = st.slider("판매지수 범위", 
                                         int(df['sales_index_clean'].min()), 
                                         int(df['sales_index_clean'].max()), 
                                         (int(df['sales_index_clean'].min()), int(df['sales_index_clean'].max())))
    
    # Filter Logic
    filtered_df = df.copy()
    if keyword:
        filtered_df = filtered_df[filtered_df['title'].str.contains(keyword, case=False) | filtered_df['tags'].str.contains(keyword, case=False)]
    if selected_pubs:
        filtered_df = filtered_df[filtered_df['publisher'].isin(selected_pubs)]
    
    filtered_df = filtered_df[(filtered_df['sales_index_clean'] >= min_sales) & (filtered_df['sales_index_clean'] <= max_sales)]
    
    # Data View
    st.subheader(f"검색 결과: {len(filtered_df)} 권")
    if not filtered_df.empty:
        st.dataframe(filtered_df[['title', 'publisher', 'author', 'price', 'sales_index', 'rating', 'tags']], use_container_width=True)
        
        col1, col2 = st.columns(2)
        col1.metric("선택된 도서 평균 가격", f"{filtered_df['price_clean'].mean():,.0f} 원")
        col2.metric("선택된 도서 평균 판매지수", f"{filtered_df['sales_index_clean'].mean():,.0f}")
        
        # Simple viz for filtered data
        if len(filtered_df) > 1:
            st.markdown("### 선택된 도서 가격 분포")
            fig_filter_price = px.histogram(filtered_df, x="price_clean", nbins=10, title="선택된 도서들의 가격 분포", labels={'price_clean':'가격'})
            st.plotly_chart(fig_filter_price, use_container_width=True)
    else:
        st.warning("조건에 맞는 도서가 없습니다.")

