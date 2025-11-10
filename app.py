import streamlit as st
import joblib
import pandas as pd
import numpy as np
from datetime import datetime

st.set_page_config(
    page_title="Car Price Predictor",
    page_icon="🚗",
    layout="wide"
)

@st.cache_resource
def load_model_and_columns():
    try:
        model = joblib.load('used_car_price_model.pkl')
        model_columns = joblib.load('model_columns.pkl')
        print("Model and columns loaded successfully")
        return model, model_columns
    except FileNotFoundError:
        st.error("ไม่พบไฟล์โมเดล (used_car_price_model.pkl) หรือไฟล์คอลัมน์ (model_columns.pkl)")
        st.stop()

model, model_columns = load_model_and_columns()

def get_options_from_prefix(prefix):
    options = [col.replace(prefix, '') for col in model_columns if col.startswith(prefix)]
    options.insert(0, 'Other (ไม่ระบุ / ไม่มีในลิสต์)')
    return sorted(list(set(options)))

st.title("🚗 โปรแกรมทำนายราคารถยนต์มือสองอัจฉริยะ")

try:
    st.image("car_banner.jpg", use_column_width=True) 
except Exception:
    pass 

st.divider()

col_left, col_center, col_right = st.columns([0.2, 0.6, 0.2])

with col_center:
    with st.form("car_input_form"):
        
        st.header("📝 กรอกข้อมูลรถของคุณที่นี่")
        
        current_year = datetime.now().year
        model_year_input = st.number_input(
            "ปีที่ผลิต (Model Year)", 
            min_value=current_year - 50, 
            max_value=current_year, 
            value=current_year - 5, 
            step=1
        )
        car_age = current_year - model_year_input 

        milage_km_input = st.number_input(
            "เลขไมล์ (กม.)", 
            min_value=0, 
            max_value=1000000, 
            value=100000, 
            step=1000
        )

        brand_options = get_options_from_prefix('brand_')
        selected_brand_input = st.selectbox("ยี่ห้อ (Brand)", options=brand_options)

        fuel_options = get_options_from_prefix('fuel_type_')
        selected_fuel_input = st.selectbox("ประเภทเชื้อเพลิง (Fuel Type)", options=fuel_options)

        trans_options = get_options_from_prefix('transmission_')
        if len(trans_options) > 1:
            selected_transmission_input = st.selectbox("เกียร์ (Transmission)", options=trans_options)
        else:
            selected_transmission_input = 'Other (ไม่ระบุ / ไม่มีในลิสต์)'

        accident_options_map = {
            "ไม่เคยมีอุบัติเหตุ (None reported)": "accident_None reported",
            "เคยมีอุบัติเหตุ (At least 1 accident)": "accident_At least 1 accident or damage reported"
        }
        selected_accident_display_input = st.selectbox(
            "ประวัติอุบัติเหตุ (Accident)", 
            options=list(accident_options_map.keys())
        )
        selected_accident_col = accident_options_map[selected_accident_display_input]

        clean_title_options_map = {
            "เล่มทะเบียนปกติ (Clean Title)": "clean_title_Yes",
            "เล่มทะเบียนมีปัญหา (Not Clean)": "clean_title_No"
        }
        selected_title_display_input = st.selectbox(
            "เล่มทะเบียน (Clean Title)", 
            options=list(clean_title_options_map.keys())
        )
        selected_title_col = clean_title_options_map[selected_title_display_input]

        st.divider()

        submit_button = st.form_submit_button(
            label="🚀 ทำนายราคาเลย!", 
            use_container_width=True
        )

result_placeholder = st.empty()

if submit_button:
    
    try:
        input_df = pd.DataFrame(columns=model_columns)
        input_df.loc[0] = 0 
        
        input_df['car_age'] = car_age
        input_df['milage_km'] = milage_km_input
        
        brand_column_name = f"brand_{selected_brand_input}"
        if brand_column_name in model_columns: input_df[brand_column_name] = 1
            
        fuel_column_name = f"fuel_type_{selected_fuel_input}"
        if fuel_column_name in model_columns: input_df[fuel_column_name] = 1
            
        trans_column_name = f"transmission_{selected_transmission_input}"
        if trans_column_name in model_columns: input_df[trans_column_name] = 1

        if selected_accident_col in model_columns: input_df[selected_accident_col] = 1

        if selected_title_col in model_columns: input_df[selected_title_col] = 1
            
        prediction = model.predict(input_df)
        
        with result_placeholder.container(border=True):
            st.success("🎉 ทำนายราคาสำเร็จ!")

            res_col1, res_col2 = st.columns([0.6, 0.4])

            with res_col1:
                st.metric(
                    label="ราคาประเมิน (บาท)",
                    value=f"{prediction[0]:,.0f} THB"
                )
                st.markdown("---")
                st.markdown(f"**หมายเหตุ:** ราคานี้เป็นราคาที่ประเมินโดยโมเดล AI")

            with res_col2:
                st.subheader("ข้อมูลที่คุณป้อน:")
                st.markdown(f"**ยี่ห้อ:** `{selected_brand_input}`")
                st.markdown(f"**ปีที่ผลิต:** `{model_year_input}` (อายุ {car_age} ปี)")
                st.markdown(f"**เลขไมล์:** `{milage_km_input:,.0f}` กม.")
                st.markdown(f"**ประวัติ:** `{selected_accident_display_input}`")
            
            with st.expander("ดูข้อมูลที่ป้อนเข้าโมเดล (สำหรับนักพัฒนา)"):
                st.dataframe(input_df[input_df.columns[input_df.iloc[0] != 0]])
        
    except Exception as e:
        result_placeholder.error(f"เกิดข้อผิดพลาดในการทำนาย: {e}")

else:
    with result_placeholder.container(border=True):
        st.info("👋 ยินดีต้อนรับ! กรุณากรอกข้อมูลรถในฟอร์มด้านบน และกด 'ทำนายราคา' เพื่อดูผลลัพธ์")
        st.markdown("""
        **โมเดลนี้ประเมินราคาโดยอิงจากปัจจัยหลัก:**
        * อายุของรถ, เลขไมล์, ยี่ห้อ, ประเภทเชื้อเพลิง, และประวัติอุบัติเหตุ
        """)

st.divider()