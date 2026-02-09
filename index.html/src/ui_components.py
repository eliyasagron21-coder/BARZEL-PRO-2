import streamlit as st
import pandas as pd
import plotly.express as px
from src.constants import VALID_DIAMETERS, MESH_CATALOG
from src.models import WasteSettings, RebarItem

def render_sidebar():
    """Renders the sidebar settings and returns the configuration."""
    st.sidebar.title("IronCalc 🏗️")
    st.sidebar.markdown("### הגדרות פרויקט")
    project_name = st.sidebar.text_input("שם הפרויקט", "פרויקט חדש")
    price_per_ton = st.sidebar.number_input("מחיר לטון (₪)", value=3500, step=100)
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### מקדמי פחת (גלובלי)")
    
    w_straight = st.sidebar.slider("מוטות ישרים (%)", 0, 10, 3) / 100.0
    w_bent = st.sidebar.slider("ברזל מכופף/חישוקים (%)", 0, 15, 5) / 100.0
    w_complex = st.sidebar.slider("צורות מיוחדות (%)", 0, 20, 10) / 100.0
    
    return {
        "project_name": project_name,
        "price_per_ton": price_per_ton,
        "waste_settings": WasteSettings(w_straight, w_bent, w_complex)
    }

def render_rebar_input(key_suffix="main"):
    """
    Renders the Data Editor for Rebar items.
    Handles data persistence in session state.
    """
    # Initialize session state for this df if not exists
    key = f"rebar_data_{key_suffix}"
    if key not in st.session_state:
        # Default empty row
        st.session_state[key] = pd.DataFrame([
            {"element_label": "קורה 101", "diameter": 12, "length_cm": 500.0, "quantity": 10, "shape_type": "ישר"}
        ])

    st.subheader("📋 רשימת ברזל")
    
    column_config = {
        "element_label": st.column_config.TextColumn("שם האלמנט"),
        "diameter": st.column_config.SelectboxColumn(
            "קוטר (מ\"מ)",
            options=VALID_DIAMETERS,
            required=True
        ),
        "shape_type": st.column_config.SelectboxColumn(
            "צורת ברזל",
            options=["ישר", "כפוף", "מיוחד"],
            required=True
        ),
        "length_cm": st.column_config.NumberColumn(
            "אורך (ס\"מ)",
            min_value=1.0,
            max_value=2000.0, # Soft limit, we handle >1200 via logic
            step=10.0
        ),
         "quantity": st.column_config.NumberColumn(
            "כמות",
            min_value=1,
            step=1
        )
    }

    # Data Editor
    edited_df = st.data_editor(
        st.session_state[key],
        num_rows="dynamic",
        column_config=column_config,
        use_container_width=True,
        key=f"editor_{key_suffix}"
    )
    
    return edited_df

def render_dashboard(df: pd.DataFrame, settings):
    """Renders the summary dashboard metrics and charts."""
    if df.empty:
        st.info("התחל להזין נתונים בטבלה למעלה.")
        return

    total_weight = df['total_weight_kg'].sum()
    total_waste = df['waste_kg'].sum()
    nominal_weight = df['nominal_weight_kg'].sum()
    
    price = (total_weight / 1000.0) * settings['price_per_ton']
    
    st.markdown("---")
    st.subheader("📊 סיכום מנהלים")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("סה\"כ להזמנה (ק\"ג)", f"{total_weight:,.1f}", help="כולל חפיפות ופחת")
    col2.metric("משקל נטו (ק\"ג)", f"{nominal_weight:,.1f}", help="משקל תיאורטי לפי הספר")
    col3.metric("אומדן פחת (ק\"ג)", f"{total_waste:,.1f}", delta_color="inverse")
    col4.metric("אומדן עלות (₪)", f"₪{price:,.0f}")
    
    # Graphs
    if not df.empty:
        col_graph1, col_graph2 = st.columns(2)
        
        with col_graph1:
            st.caption("התפלגות משקל לפי קוטר")
            # Group by diameter
            grp_dia = df.groupby("diameter")['total_weight_kg'].sum().reset_index()
            fig1 = px.bar(grp_dia, x="diameter", y="total_weight_kg", text_auto='.2s')
            st.plotly_chart(fig1, use_container_width=True)
            
        with col_graph2:
            st.caption("התפלגות משקל לפי סוג צורה")
            grp_shape = df.groupby("shape_type")['total_weight_kg'].sum().reset_index()
            fig2 = px.pie(grp_shape, values='total_weight_kg', names='shape_type')
            st.plotly_chart(fig2, use_container_width=True)

def render_export(df: pd.DataFrame):
    """Stub for export functionality."""
    st.markdown("### ייצוא והזמנה")
    if st.button("הפקת הזמנת רכש (PDF)"):
        st.toast("מייצר PDF... (סימולציה)", icon="📄")
        # Real PDF generation would go here using reportlab or similar
        st.success("הזמנה #PR-2024-001 נוצרה בהצלחה!")
