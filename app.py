import streamlit as st
import pandas as pd
from difflib import get_close_matches

# إعداد الصفحة
st.set_page_config(page_title="عطورات عمار", layout="wide", page_icon="✨")

st.markdown("""
    <style>
    .stApp { background-color: #0f172a; color: #f8fafc; direction: ltr; text-align: left; }
    .perfume-card {
        background: #1e293b; padding: 20px; border-radius: 15px;
        border-left: 8px solid #38bdf8; margin-bottom: 15px;
    }
    .price-tag { color: #2dd4bf; font-size: 22px; font-weight: bold; }
    .category-badge {
        background: #38bdf8; color: #0f172a; padding: 4px 12px;
        border-radius: 20px; font-size: 13px; font-weight: bold;
    }
    .info-label { color: #94a3b8; font-size: 14px; margin-top: 5px; }
    p, span, div, h1, h2, h3, .stMetric { text-align: left !important; }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_perfume_data():
    file_path = "perfumes.xlsx"
    try:
        df_raw = pd.read_excel(file_path, header=None)
        df = pd.DataFrame({
            'الاسم': df_raw[0],
            'الشركة': df_raw[1],
            'الوكالة': df_raw[2],
            'السعر': df_raw[3],
            'التصنيف': df_raw[7]
        })
        df = df.dropna(subset=['الاسم'])
        df = df[df['الاسم'] != "اسم العطر"]
        df['الاسم'] = df['الاسم'].astype(str).str.strip()
        df['الشركة'] = df['الشركة'].fillna('غير محدد').astype(str).str.strip()
        df['الوكالة'] = df['الوكالة'].fillna('غير محدد').astype(str).str.strip()
        df['التصنيف'] = df['التصنيف'].fillna('عام').astype(str).str.strip()
        df['السعر'] = pd.to_numeric(df['السعر'], errors='coerce').fillna(0)
        return df
    except Exception as e:
        st.error(f"Error: {e}")
        return pd.DataFrame()

df = load_perfume_data()

if not df.empty:
    with st.sidebar:
        st.title("🧴 عطورات عمار")
        st.divider()
        menu = st.radio("القائمة الرئيسية:", ["🏠 لوحة التحكم", "🔍 البحث الذكي", "✨ قائمة الأسماء الفريدة", "📊 الجرد الكامل"])
        
        st.divider()
        enable_fuzzy = st.toggle("تفعيل البحث التقريبي (الذكي)", value=True)
        
        if st.button("🔄 تحديث البيانات"):
            st.cache_data.clear()
            st.rerun()

    # --- 1. لوحة التحكم ---
    if menu == "🏠 لوحة التحكم":
        st.title("📊 ملخص المجموعات")
        target_cats = ['رجالي', 'نسائي', 'نيش', 'شرقية', 'الرصاصي ولطافة', 'ملطف جو']
        cols = st.columns(3)
        for i, cat in enumerate(target_cats):
            count = len(df[df['التصنيف'].str.contains(cat, na=False)])
            cols[i % 3].metric(f"مجموعة {cat}", f"{count} صنف")

    # --- 2. البحث الذكي ---
    elif menu == "🔍 البحث الذكي":
        st.title("🔍 البحث والفرز المخصص")
        search_scope = st.radio("نطاق البحث:", ["الكل", "اسم العطر فقط", "الشركة المصنعة فقط"], horizontal=True)
        q = st.text_input("🔎 ابحث هنا...")
        
        c1, c2 = st.columns(2)
        with c1:
            sort_by = st.selectbox("رتب حسب:", ["الاسم", "السعر", "الشركة"])
        with c2:
            order = st.selectbox("اتجاه الترتيب:", ["من الأقل إلى الأعلى", "من الأعلى إلى الأقل"])
        
        if q:
            # البحث الحرفي
            if search_scope == "اسم العطر فقط":
                results = df[df['الاسم'].str.contains(q, case=False, na=False)].copy()
            elif search_scope == "الشركة المصنعة فقط":
                results = df[df['الشركة'].str.contains(q, case=False, na=False)].copy()
            else:
                results = df[df.apply(lambda row: q.lower() in str(row).lower(), axis=1)].copy()

            # دمج البحث التقريبي
            if enable_fuzzy:
                all_names = df['الاسم'].unique().tolist()
                fuzzy_matches = get_close_matches(q, all_names, n=5, cutoff=0.4)
                if fuzzy_matches:
                    fuzzy_results = df[df['الاسم'].isin(fuzzy_matches)].copy()
                    results = pd.concat([results, fuzzy_results]).drop_duplicates().reset_index(drop=True)

            if not results.empty:
                ascending = True if order == "من الأقل إلى الأعلى" else False
                results = results.sort_values(by=sort_by, ascending=ascending)
                for _, row in results.iterrows():
                    st.markdown(f"""
                    <div class="perfume-card">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <b>{row['الاسم']}</b>
                            <span class="category-badge">{row['التصنيف']}</span>
                        </div>
                        <div style="display: flex; justify-content: space-between; margin-top: 10px;">
                            <div class="info-label">
                                <div>🏭 الشركة: {row['الشركة']}</div>
                                <div>🤝 الوكالة: {row['الوكالة']}</div>
                            </div>
                            <div class="price-tag">${float(row['السعر']):,.2f}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.warning("لا توجد نتائج مطابقة.")

    # --- 3. قائمة الأسماء الفريدة ---
    elif menu == "✨ قائمة الأسماء الفريدة":
        st.title("✨ قائمة الأسماء الفريدة")
        unique_df = df.groupby(['الاسم', 'التصنيف']).size().reset_index()
        name_counts = unique_df.groupby('الاسم')['التصنيف'].count()
        
        raw_list = []
        for name in name_counts.index:
            if name_counts[name] > 1:
                cats = unique_df[unique_df['الاسم'] == name]['التصنيف'].unique()
                for c in cats: raw_list.append(f"{name} ({c})")
            else:
                raw_list.append(str(name))

        search_term = st.text_input("🔎 ابحث عن اسم محدد:")
        display_list = raw_list
        if search_term:
            if enable_fuzzy:
                display_list = get_close_matches(search_term, raw_list, n=15, cutoff=0.5)
            else:
                display_list = [item for item in raw_list if search_term.lower() in item.lower()]

        cols = st.columns(2)
        for i, item in enumerate(display_list):
            with cols[i % 2]:
                st.markdown(f"<div style='padding:8px; border-bottom:1px solid #334155;'>🔹 {item}</div>", unsafe_allow_html=True)

    # --- 4. الجرد الكامل ---
    elif menu == "📊 الجرد الكامل":
        st.title("📋 سجل الجرد الكامل")
        c1, c2 = st.columns(2)
        with c1:
            table_sort_by = st.selectbox("فرز الجدول حسب:", ["الاسم", "السعر", "التصنيف", "الشركة", "الوكالة"])
        with c2:
            table_order = st.selectbox("الاتجاه:", ["تصاعدي", "تنازلي"])
        
        display_df = df.copy()
        asc = True if table_order == "تصاعدي" else False
        display_df = display_df.sort_values(by=table_sort_by, ascending=asc)
        
        formatted_df = display_df.copy()
        formatted_df['السعر'] = formatted_df['السعر'].apply(lambda x: f"${x:,.2f}")
        st.dataframe(formatted_df, use_container_width=True, height=600)