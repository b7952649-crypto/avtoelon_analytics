import asyncio
import sys
import os
import subprocess
import re
import pandas as pd
import plotly.express as px
import streamlit as st

# --- 1. АВТО-УСТАНОВКА БРАУЗЕРА (ДЛЯ ОБЛАКА) ---
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
    subprocess.run(["playwright", "install", "chromium"])

if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from main import get_cars

# --- 2. НАСТРОЙКИ ---
st.set_page_config(page_title="Avto Analytics Pro", page_icon="📊", layout="wide")

# CSS для красоты
st.markdown("""
    <style>
    .metric-card {background-color: #f0f2f6; padding: 20px; border-radius: 10px; border-left: 5px solid #ff4b4b;}
    </style>
    """, unsafe_allow_html=True)

st.title("📊 Avtoelon Analytics: Профессиональный обзор")

# --- 3. ФУНКЦИИ ---
def clean_price(price_str):
    if pd.isna(price_str): return 0
    clean = re.sub(r'\D', '', str(price_str))
    return int(clean) if clean else 0

@st.cache_data(show_spinner=False) # КЭШИРОВАНИЕ (чтобы не парсить каждый раз)
def load_data(url):
    return get_cars(url, "current_data.xlsx")

# --- 4. МЕНЮ ---
with st.sidebar:
    st.header("⚙️ Параметры поиска")
    car_options = {
        "Chevrolet Cobalt": "https://avtoelon.uz/avto/chevrolet/cobalt/",
        "Chevrolet Gentra": "https://avtoelon.uz/avto/chevrolet/lacetti-gentra/",
        "Chevrolet Malibu 2": "https://avtoelon.uz/avto/chevrolet/malibu/",
        "KIA K5": "https://avtoelon.uz/avto/kia/k5/",
        "Lada Vesta": "https://avtoelon.uz/avto/vaz/vesta/",
        "Своя ссылка": "custom"
    }
    choice = st.radio("Выберите модель:", list(car_options.keys()))
    
    if choice == "Своя ссылка":
        url = st.text_input("Вставьте ссылку с Avtoelon:")
    else:
        url = car_options[choice]
        
    search_btn = st.button("🚀 Запустить анализ", type="primary")

# --- 5. ГЛАВНАЯ ЛОГИКА ---
if search_btn and url:
    with st.spinner("🤖 Робот сканирует рынок... Подождите 10-20 секунд..."):
        df = load_data(url)
        
        if df.empty:
            st.error("Ничего не найдено! Проверьте ссылку.")
        else:
            # Предобработка
            df['clean_price'] = df['Цена'].apply(clean_price)
            df = df[df['clean_price'] > 500] # Фильтр мусора
            
            # Метрики
            avg_price = df['clean_price'].mean()
            count = len(df)
            
            # --- БЛОК 1: KPI (Верхние цифры) ---
            col1, col2, col3 = st.columns(3)
            col1.metric("🚗 Найдено машин", count)
            col2.metric("💰 Средняя цена", f"{int(avg_price):,} у.е.".replace(",", " "))
            col3.metric("📉 Мин. цена", f"{df['clean_price'].min():,} у.е.")
            
            st.divider()
            
            # --- БЛОК 2: ГРАФИКИ (ДВЕ КОЛОНКИ) ---
            c1, c2 = st.columns([2, 1])
            
            with c1:
                st.subheader("📈 Тренды рынка: Цена vs Год")
                if 'Год' in df.columns and df['Год'].notnull().any():
                    # График разброса (Scatter Plot)
                    fig_scatter = px.scatter(
                        df, x="Год", y="clean_price",
                        size="clean_price", color="clean_price",
                        title=f"Зависимость цены от года выпуска ({choice})",
                        labels={"clean_price": "Цена ($)", "Год": "Год выпуска"},
                        template="plotly_white"
                    )
                    st.plotly_chart(fig_scatter, use_container_width=True)
                else:
                    st.warning("Не удалось определить года выпуска для графика.")

            with c2:
                st.subheader("📊 Распределение цен")
                # Гистограмма
                fig_hist = px.histogram(
                    df, x="clean_price", nbins=15,
                    title="Где больше всего предложений?",
                    color_discrete_sequence=['#FF4B4B']
                )
                st.plotly_chart(fig_hist, use_container_width=True)

            # --- БЛОК 3: ТАБЛИЦА ---
            with st.expander("🔍 Посмотреть сырые данные (Excel)"):
                st.dataframe(df)
                
            # Скачивание
            with open("current_data.xlsx", "rb") as f:
                st.download_button("📥 Скачать полный отчет", f, "report.xlsx")

elif not search_btn:
    st.info("👈 Выберите машину в меню слева и нажмите кнопку старт!")