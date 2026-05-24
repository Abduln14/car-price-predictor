import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from styles import CSS

# Page Config
st.set_page_config(
    page_title="CarValue Pro | Advanced Valuation Dashboard",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply Premium Styles
st.markdown(CSS, unsafe_allow_html=True)

# Helper Class for UI Components
class UI:
    @staticmethod
    def metric_card(title, value, delta=None, delta_color="normal"):
        delta_html = f'<p class="metric-delta" style="color: {"#22c55e" if delta_color=="normal" else "#ef4444"};">{delta}</p>' if delta else ""
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-title">{title}</p>
            <p class="metric-value">{value}</p>
            {delta_html}
        </div>
        """, unsafe_allow_html=True)

# --- Resource Loading ---
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('car_data.csv')
        df.columns = [c.strip() for c in df.columns]
        return df
    except Exception as e:
        st.sidebar.error(f"Error loading car_data.csv: {e}")
        return None

@st.cache_resource
def load_model():
    try:
        return joblib.load('best_model.pkl')
    except Exception as e:
        st.sidebar.error(f"Error loading best_model.pkl: {e}")
        return None

df = load_data()
model = load_model()

# --- Sidebar Navigation ---
with st.sidebar:
    st.markdown('<h1 style="color: #6366f1; font-size: 2rem; margin-bottom: 0;">CarValue Pro(AN)</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748b; margin-top: 0;">Market Intelligence Engine</p>', unsafe_allow_html=True)
    st.divider()
    
    navigation = st.radio(
        "Navigation",
        ["🎯 Valuation Engine", "🗺️ State Intelligence", "📊 Market Dynamics", "📉 Depreciation Lab", "💰 Finance & UI"],
        label_visibility="collapsed"
    )
    
    st.sidebar.markdown("---")
    st.sidebar.caption("v2.6.0 - State Edition")

# --- Main Logic ---
if df is None or model is None:
    st.error("### ⚠️ System Initialization Error")
    st.info("Ensure 'car_data.csv' and 'best_model.pkl' are present in the directory.")
    if st.button("Attempt Training (Emergency Mode)"):
        with st.spinner("Training model..."):
            import os
            os.system("python train_model.py")
            st.rerun()
    st.stop()

# --- Shared Sidebar Controls for Valuation ---
def get_user_inputs():
    with st.sidebar:
        st.subheader("Vehicle Profile")
        brand = st.selectbox("Brand", sorted(df['Brand'].unique()))
        model_list = sorted(df[df['Brand'] == brand]['Model'].unique())
        car_model = st.selectbox("Model", model_list)
        
        col1, col2 = st.columns(2)
        with col1:
            year = st.number_input("Year", 2005, 2024, 2018)
        with col2:
            owner = st.selectbox("Previous Owners", [1, 2, 3, 4])
            
        fuel = st.selectbox("Fuel Type", df['Fuel_Type'].unique())
        transmission = st.selectbox("Transmission", df['Transmission'].unique())
        
        # State & Registration Year selection
        state = st.selectbox("State / UT", sorted(df['State'].unique()))
        reg_year = st.number_input("Registration Year", year, year + 2, year)
        
        km = st.number_input("Kilometers Driven", 0, 500000, 45000, step=5000)
        engine = st.slider("Engine (CC)", 600, 5000, 1500)
        mileage = st.slider("Mileage (kmpl)", 5.0, 35.0, 18.0)
        seats = st.selectbox("Seats", [2, 4, 5, 7, 8], index=2)
        
        state_rto_rate = float(df[df['State'] == state]['RTO_Tax_Rate'].iloc[0])
        
        return {
            'Brand': [brand], 'Model': [car_model], 'Year': [year],
            'State': [state], 'Fuel_Type': [fuel], 'Transmission': [transmission],
            'Kilometers_Driven': [km], 'Engine_CC': [engine],
            'Mileage': [mileage], 'Seats': [seats], 'Owner': [owner],
            'RTO_Tax_Rate': [state_rto_rate], 'Registration_Year': [reg_year]
        }

inputs = get_user_inputs()
input_df = pd.DataFrame(inputs)

# --- Pages ---

if "Valuation Engine" in navigation:
    st.markdown("## 🎯 Precision Price Estimator")
    st.markdown("Analyze the market value of your vehicle based on 10,000+ location-aware data points.")
    
    col_main, col_stats = st.columns([2, 1])
    
    with col_main:
        predict_btn = st.button("Generate Valuation 🚀", type="primary")
        
        if predict_btn or 'last_prediction' in st.session_state:
            if predict_btn:
                prediction = model.predict(input_df)[0]
                st.session_state['last_prediction'] = prediction
            else:
                prediction = st.session_state['last_prediction']
                
            low, high = prediction * 0.94, prediction * 1.06
            
            # Prediction Card
            st.markdown(f"""
            <div class="metric-card" style="background: linear-gradient(135deg, #6366f1 0%, #4338ca 100%); color: white;">
                <p class="metric-title" style="color: rgba(255,255,255,0.7);">Estimated Market Value</p>
                <p class="metric-value" style="color: white; font-size: 3.5rem;">₹ {prediction:,.0f}</p>
                <p style="margin-top: 10px; opacity: 0.9;">Confidence Range: ₹{low:,.0f} - ₹{high:,.0f}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # State Context Panel (Part 4)
            st.markdown("### 🗺️ State Context & Valuation Insights")
            
            brand_sel = inputs['Brand'][0]
            model_sel = inputs['Model'][0]
            state_sel = inputs['State'][0]
            rto_rate = inputs['RTO_Tax_Rate'][0]
            
            # Calculations
            state_model_df = df[(df['State'] == state_sel) & (df['Brand'] == brand_sel) & (df['Model'] == model_sel)]
            state_avg = state_model_df['Price'].mean() if len(state_model_df) > 0 else df[df['State'] == state_sel]['Price'].mean()
            
            nat_model_df = df[(df['Brand'] == brand_sel) & (df['Model'] == model_sel)]
            nat_avg = nat_model_df['Price'].mean() if len(nat_model_df) > 0 else df['Price'].mean()
            
            rto_cost = prediction * (rto_rate / 100)
            
            # Best states to sell this model
            top_states_df = df[(df['Brand'] == brand_sel) & (df['Model'] == model_sel)].groupby('State')['Price'].mean().reset_index()
            if len(top_states_df) < 3:
                top_states_df = df[df['Brand'] == brand_sel].groupby('State')['Price'].mean().reset_index()
            top_states = top_states_df.nlargest(3, 'Price')
            
            col_ind1, col_ind2 = st.columns(2)
            with col_ind1:
                st.markdown(
                    f'<div class="metric-card" style="background: rgba(99, 102, 241, 0.05); border: 1px solid rgba(99, 102, 241, 0.15); margin-bottom: 10px; padding: 24px; border-radius: 20px; box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.07);">'
                    f'<p class="metric-title" style="color: #6366f1; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 1.2px; font-weight: 600; margin-bottom: 8px;">📍 State Price Index ({state_sel})</p>'
                    f'<p style="font-size: 1.3rem; font-weight: bold; margin-bottom: 2px; color: #1e293b; margin: 0;">₹ {state_avg:,.0f} <span style="font-size:0.9rem; font-weight:normal; color:#64748b;">(State Avg)</span></p>'
                    f'<p style="font-size: 0.95rem; color: #64748b; margin: 4px 0 0 0;">National Avg: ₹ {nat_avg:,.0f}</p>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
            with col_ind2:
                st.markdown(
                    f'<div class="metric-card" style="background: rgba(14, 165, 233, 0.05); border: 1px solid rgba(14, 165, 233, 0.15); margin-bottom: 10px; padding: 24px; border-radius: 20px; box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.07);">'
                    f'<p class="metric-title" style="color: #0ea5e9; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 1.2px; font-weight: 600; margin-bottom: 8px;">💸 RTO Cost Estimator</p>'
                    f'<p style="font-size: 1.3rem; font-weight: bold; margin-bottom: 2px; color: #1e293b; margin: 0;">₹ {rto_cost:,.0f} <span style="font-size:0.9rem; font-weight:normal; color:#64748b;">(Est. Cost)</span></p>'
                    f'<p style="font-size: 0.95rem; color: #64748b; margin: 4px 0 0 0;">RTO Tax Rate: {rto_rate:.1f}%</p>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
            # Render best states to sell without newlines/indents
            top_state_cards = []
            for _, row in top_states.iterrows():
                top_state_cards.append(
                    f'<div style="text-align: center; flex: 1; padding: 10px; background: rgba(255,255,255,0.5); border-radius: 12px; margin: 0 5px; border: 1px solid rgba(0,0,0,0.05);">'
                    f'<p style="font-weight: bold; margin-bottom: 2px; color:#1e293b; font-size: 1rem; margin: 0;">{row["State"]}</p>'
                    f'<p style="color: #22c55e; font-size: 0.95rem; font-weight: 600; margin: 4px 0 0 0;">₹ {row["Price"]:,.0f}</p>'
                    f'</div>'
                )
                
            st.markdown(
                f'<div class="metric-card" style="background: rgba(34, 197, 94, 0.05); border: 1px solid rgba(34, 197, 94, 0.15); padding: 24px; border-radius: 20px; box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.07);">'
                f'<p class="metric-title" style="color: #22c55e; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 1.2px; font-weight: 600; margin-bottom: 8px;">📈 Best States to Sell a {brand_sel} {model_sel}</p>'
                f'<div style="display: flex; justify-content: space-between; margin-top: 10px;">'
                f'{"".join(top_state_cards)}'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True
            )
            
            # Impact Analysis
            st.markdown("### 📊 Value Drivers")
            impact = pd.DataFrame({
                'Feature': ['Vehicle Age', 'Engine Power', 'Efficiency', 'RTO Tax Level', 'Regional Pricing'],
                'Impact': [-(2024-inputs['Year'][0])*2.1, inputs['Engine_CC'][0]/100, inputs['Mileage'][0]*1.5, -inputs['RTO_Tax_Rate'][0]*1.2, (state_avg - nat_avg)/10000]
            })
            fig = px.bar(impact, x='Impact', y='Feature', orientation='h', color='Impact', 
                         color_continuous_scale='RdYlGn', template="plotly_white")
            fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=300)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Configure your vehicle details in the sidebar and click 'Generate Valuation'")
            st.image("https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&q=80&w=1000", use_container_width=True)

    with col_stats:
        if 'last_prediction' in st.session_state:
            st.markdown("### 📈 Quick Benchmarks")
            
            brand_sel = inputs['Brand'][0]
            model_sel = inputs['Model'][0]
            
            segment_df = df[df['Brand'] == brand_sel]
            if model_sel in segment_df['Model'].unique():
                segment_df = segment_df[segment_df['Model'] == model_sel]
                segment_label = f"{brand_sel} {model_sel}"
            else:
                segment_label = f"All {brand_sel}"
                
            avg_segment = segment_df['Price'].mean()
            min_segment = segment_df['Price'].min()
            
            UI.metric_card(f"Avg {segment_label}", f"₹ {avg_segment:,.0f}")
            
            pred = st.session_state['last_prediction']
            diff = pred - avg_segment
            diff_pct = (diff / avg_segment) * 100
            label = "Above Average" if diff > 0 else "Below Average"
            color = "normal" if diff > 0 else "inverse" 
            UI.metric_card("Market Position", f"{abs(diff_pct):.1f}% {label}", f"₹ {abs(diff):,.0f} vs Avg", delta_color=color)

            UI.metric_card("Segment Floor", f"₹ {min_segment:,.0f}")
            
            st.caption(f"Based on {len(segment_df)} similar listings")
        else:
            st.markdown("### 📈 Benchmarks")
            st.info("Benchmarks will unlock after valuation.")

elif "State Intelligence" in navigation:
    st.markdown("## 🗺️ State Market Intelligence Dashboard")
    st.markdown("Examine local price indexing, registrations, tax patterns, and benchmarks across Indian states.")
    
    # Pre-clean data for plotting to avoid Plotly NaN crashes
    plot_df = df.copy()
    plot_df['Engine_CC'] = plot_df['Engine_CC'].fillna(df['Engine_CC'].median())
    plot_df['Mileage'] = plot_df['Mileage'].fillna(df['Mileage'].median())
    
    t1, t2, t3, t4 = st.tabs(["🗺️ State Price Heatmap", "📊 State Market Share", "💸 RTO Tax Comparison", "⚖️ State vs National Benchmark"])
    
    user_state = inputs['State'][0]
    
    with t1:
        st.subheader("State Price Heatmap")
        st.markdown("Compare average resale price across different states. Highlighted border denotes your selected state.")
        
        state_prices = plot_df.groupby('State')['Price'].mean().reset_index().sort_values(by='Price', ascending=False).head(15)
        
        # Color gradient using Bluered, highlight user state using thick border
        fig_heatmap = px.bar(
            state_prices, 
            x='State', 
            y='Price', 
            color='Price',
            color_continuous_scale='Bluered',
            template="plotly_white",
            labels={'Price': 'Average Price (₹)'}
        )
        
        borders = [3 if s == user_state else 0 for s in state_prices['State']]
        fig_heatmap.update_traces(
            marker_line_color='#1e3a8a',
            marker_line_width=borders
        )
        fig_heatmap.update_layout(height=400, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
    with t2:
        st.subheader("State Market Share & Registration Velocity")
        c1, c2 = st.columns(2)
        
        with c1:
            state_shares = plot_df['State'].value_counts().reset_index()
            state_shares.columns = ['State', 'Registrations']
            fig_share = px.pie(
                state_shares.head(12), 
                names='State', 
                values='Registrations', 
                hole=0.4, 
                title='Active Vehicle Registration Share (%)',
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            fig_share.update_layout(margin=dict(l=0, r=0, t=40, b=0))
            st.plotly_chart(fig_share, use_container_width=True)
            
        with c2:
            st.markdown("#### 🥇 Top Brand per State / UT")
            brand_counts = plot_df.groupby(['State', 'Brand']).size().reset_index(name='Listings')
            idx = brand_counts.groupby('State')['Listings'].transform(max) == brand_counts['Listings']
            top_brands = brand_counts[idx].drop_duplicates(subset=['State']).sort_values(by='Listings', ascending=False)
            top_brands_display = top_brands[['State', 'Brand', 'Listings']].rename(columns={'Listings': 'Active Listings'})
            st.dataframe(top_brands_display, use_container_width=True, height=300)
            
    with t3:
        st.subheader("RTO Tax Rates across States")
        st.markdown("High-tax states reduce a buyer's secondary market purchase power, putting downward pressure on vehicle resale values.")
        
        rto_df = plot_df.groupby('State')['RTO_Tax_Rate'].first().reset_index().sort_values(by='RTO_Tax_Rate', ascending=True)
        fig_rto = px.bar(
            rto_df, 
            x='RTO_Tax_Rate', 
            y='State', 
            orientation='h', 
            title='RTO Tax Rates (%)',
            color='RTO_Tax_Rate', 
            color_continuous_scale='Reds', 
            template='plotly_white'
        )
        fig_rto.update_layout(height=600, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_rto, use_container_width=True)
        
        st.info("💡 **RTO Tax Correlation Insight:** Kerala (20%) and Karnataka (18%) charge the highest vehicle life tax rates in India. Secondary market buyers face steeper re-registration costs, causing models in these states to depreciate slightly faster relative to their initial retail cost.")
        
    with t4:
        st.subheader("🗺️ State vs National Benchmark Analysis")
        brand_sel = inputs['Brand'][0]
        model_sel = inputs['Model'][0]
        
        subset_national = plot_df[(plot_df['Brand'] == brand_sel) & (plot_df['Model'] == model_sel)]
        subset_state = subset_national[subset_national['State'] == user_state]
        
        avg_national = subset_national['Price'].mean() if len(subset_national) > 0 else plot_df['Price'].mean()
        avg_state = subset_state['Price'].mean() if len(subset_state) > 0 else plot_df[plot_df['State'] == user_state]['Price'].mean()
        
        predicted_val = model.predict(input_df)[0]
        
        state_vs_nat_pct = ((avg_state - avg_national) / avg_national) * 100
        direction = "above" if state_vs_nat_pct >= 0 else "below"
        
        pred_vs_nat_pct = ((predicted_val - avg_national) / avg_national) * 100
        pred_direction = "above" if pred_vs_nat_pct >= 0 else "below"
        
        col_bench1, col_bench2, col_bench3 = st.columns(3)
        with col_bench1:
            UI.metric_card("Your Predicted Price", f"₹ {predicted_val:,.0f}", f"{abs(pred_vs_nat_pct):.1f}% {pred_direction} National Avg", delta_color="normal" if pred_vs_nat_pct >= 0 else "inverse")
        with col_bench2:
            UI.metric_card(f"State Avg ({user_state})", f"₹ {avg_state:,.0f}", f"{abs(state_vs_nat_pct):.1f}% {direction} National Avg", delta_color="normal" if state_vs_nat_pct >= 0 else "inverse")
        with col_bench3:
            UI.metric_card("National Avg", f"₹ {avg_national:,.0f}")
            
        st.markdown(f"""
        <div class="metric-card" style="background: rgba(99, 102, 241, 0.05); border-left: 5px solid #6366f1; padding: 15px; margin-top: 15px;">
            <h4 style="color:#6366f1; margin:0 0 10px 0;">📊 Location Pricing Breakdown</h4>
            <p style="margin: 0 0 10px 0; color:#1e293b;">Your vehicle's secondary market value in <b>{user_state}</b> is estimated at <b>₹ {predicted_val:,.0f}</b>.</p>
            <ul style="color:#475569; padding-left: 20px;">
                <li>The average resale price in <b>{user_state}</b> for a <b>{brand_sel} {model_sel}</b> is <b>₹ {avg_state:,.0f}</b>, which is <b>{abs(state_vs_nat_pct):.1f}% {direction}</b> the national average of <b>₹ {avg_national:,.0f}</b>.</li>
                <li>Your specific car's custom valuation is <b>{abs(pred_vs_nat_pct):.1f}% {pred_direction}</b> than the national baseline model average.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

elif "Market Dynamics" in navigation:
    st.markdown("## 📊 Strategic Market Insights")
    
    plot_df = df.copy()
    plot_df['Engine_CC'] = plot_df['Engine_CC'].fillna(df['Engine_CC'].median())
    plot_df['Mileage'] = plot_df['Mileage'].fillna(df['Mileage'].median())
    
    tab1, tab2 = st.tabs(["🌎 Inventory Analytics", "📉 Price Trends"])
    
    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            fig_brand = px.pie(plot_df, names='Brand', title='Market Share by Brand (%)', hole=.4,
                               color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig_brand, use_container_width=True)
        with c2:
            fig_fuel = px.histogram(plot_df, x='Brand', color='Fuel_Type', barmode='group', title='Fuel Preference per Brand')
            st.plotly_chart(fig_fuel, use_container_width=True)

    with tab2:
        st.subheader("The Age vs Price Matrix")
        fig_scatter = px.scatter(plot_df.sample(min(2000, len(plot_df))), x='Year', y='Price', color='Transmission',
                                 size='Engine_CC', hover_data=['Model'], opacity=0.5,
                                 labels={'Year': 'Mfg Year', 'Price': 'Resale Value'})
        st.plotly_chart(fig_scatter, use_container_width=True)

elif "Depreciation Lab" in navigation:
    st.markdown("## 📉 Resale Value Forecasting")
    st.markdown("Predict the future value of this vehicle based on current market decay rates.")
    
    col_input, col_chart = st.columns([1, 2])
    
    with col_input:
        years_ahead = st.select_slider("Forecast Horizon (Years)", range(1, 11), value=5)
        st.divider()
        st.write("Current Value: ₹", f"{model.predict(input_df)[0]:,.0f}")
    
    with col_chart:
        curr_val = model.predict(input_df)[0]
        timeline = list(range(0, years_ahead + 1))
        values = [curr_val * (0.88 ** y) for y in timeline]
        
        fig_fore = go.Figure()
        fig_fore.add_trace(go.Scatter(x=timeline, y=values, mode='lines+markers', 
                                    line=dict(color='#6366f1', width=4),
                                    fill='tozeroy', fillcolor='rgba(99, 102, 241, 0.1)'))
        fig_fore.update_layout(title="Predicted Value Trajectory", xaxis_title="Years from Now", yaxis_title="Market Value (₹)")
        st.plotly_chart(fig_fore, use_container_width=True)
    
    UI.metric_card(f"Value after {years_ahead} years", f"₹ {values[-1]:,.0f}", f"-{((curr_val-values[-1])/curr_val)*100:.1f}% Depreciation")

elif "Finance & UI" in navigation:
    st.markdown("## 💰 Financial Intelligence & Relocation")
    
    valuation = model.predict(input_df)[0]
    
    t_loan, t_reloc = st.tabs(["💰 Loan & Health Analytics", "🌐 Relocation Advisor"])
    
    with t_loan:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Loan Calculator")
            down_payment = st.number_input("Down Payment (₹)", 0, int(valuation), int(valuation*0.2))
            loan_amt = valuation - down_payment
            tenure = st.slider("Tenure (Years)", 1, 7, 5)
            roi = st.slider("Interest Rate (%)", 5.0, 18.0, 9.5)
            
            r = roi / (12 * 100)
            n = tenure * 12
            emi = (loan_amt * r * ((1 + r)**n)) / (((1 + r)**n) - 1)
            
            st.metric("Estimated EMI", f"₹ {emi:,.0f} /mo")
            st.write(f"Total Repayment: ₹ {emi * n:,.0f}")
            st.write(f"Total Interest: ₹ {(emi * n) - loan_amt:,.0f}")

        with col2:
            st.subheader("Vehicle Health Index")
            age = 2024 - inputs['Year'][0]
            usage = inputs['Kilometers_Driven'][0] / (age if age > 0 else 1)
            
            health_score = 100 - (age * 5) - (usage / 1000) - (inputs['Owner'][0] * 3)
            health_score = max(min(health_score, 100), 10)
            
            fig_health = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = health_score,
                title = {'text': "Health Score"},
                gauge = {
                    'axis': {'range': [0, 100]},
                    'bar': {'color': "#6366f1"},
                    'steps': [
                        {'range': [0, 50], 'color': "#fca5a5"},
                        {'range': [50, 80], 'color': "#fde68a"},
                        {'range': [80, 100], 'color': "#86efac"}
                    ]
                }
            ))
            fig_health.update_layout(height=300)
            st.plotly_chart(fig_health, use_container_width=True)
        
        if health_score > 80:
            st.success("✨ This car is in **Pristine** condition based on its usage profile.")
        elif health_score > 50:
            st.warning("⚖️ Solid overall profile with typical signs of mechanical aging.")
        else:
            st.error("⚠️ High risk profile. Expect significant maintenance requirements.")
            
    with t_reloc:
        st.subheader("🌐 Indian State Relocation Advisor")
        st.markdown("Is it financially smart to relocate your vehicle to another state to sell it? Let's simulate the expected resale value and net profit after RTO re-registration costs!")
        
        current_state = inputs['State'][0]
        current_val = valuation
        
        advisor_records = []
        all_states = sorted(df['State'].unique())
        
        for st_name in all_states:
            if st_name == current_state:
                continue
                
            # Copy input profile
            state_input = input_df.copy()
            state_input['State'] = st_name
            target_rto_rate = float(df[df['State'] == st_name]['RTO_Tax_Rate'].iloc[0])
            state_input['RTO_Tax_Rate'] = target_rto_rate
            
            # Predict in new state
            predicted_price_target = model.predict(state_input)[0]
            
            # RTO cost in target state
            rto_re_reg_cost = predicted_price_target * (target_rto_rate / 100)
            
            # Differences
            price_diff = predicted_price_target - current_val
            price_diff_pct = (price_diff / current_val) * 100
            net_gain_loss = price_diff - rto_re_reg_cost
            
            advisor_records.append({
                'State': st_name,
                'Expected Resale Price': predicted_price_target,
                'Price Difference (₹)': price_diff,
                'Price Difference (%)': price_diff_pct,
                'RTO Re-Registration Cost': rto_re_reg_cost,
                'Net Gain / Loss (₹)': net_gain_loss
            })
            
        advisor_df = pd.DataFrame(advisor_records)
        top_relocations = advisor_df.sort_values(by='Expected Resale Price', ascending=False).head(5)
        
        # Formatting for streamlit display
        display_df = top_relocations.copy()
        display_df['Expected Resale Price'] = display_df['Expected Resale Price'].map(lambda x: f"₹ {x:,.0f}")
        display_df['Price Difference (₹)'] = display_df['Price Difference (₹)'].map(lambda x: f"+₹ {x:,.0f}" if x >= 0 else f"-₹ {abs(x):,.0f}")
        display_df['Price Difference (%)'] = display_df['Price Difference (%)'].map(lambda x: f"+{x:.1f}%" if x >= 0 else f"{x:.1f}%")
        display_df['RTO Re-Registration Cost'] = display_df['RTO Re-Registration Cost'].map(lambda x: f"₹ {x:,.0f}")
        display_df['Net Gain / Loss (₹)'] = display_df['Net Gain / Loss (₹)'].map(lambda x: f"+₹ {x:,.0f}" if x >= 0 else f"-₹ {abs(x):,.0f}")
        
        st.markdown("#### 📋 Top 5 States for High Resale")
        st.dataframe(display_df, use_container_width=True)
        
        # Recommendation
        best_target = advisor_df.sort_values(by='Net Gain / Loss (₹)', ascending=False).iloc[0]
        best_target_name = best_target['State']
        best_target_net_gain = best_target['Net Gain / Loss (₹)']
        
        if best_target_net_gain > 0:
            st.success(f"💡 **Relocation Recommendation:** Selling in **{best_target_name}** could earn you **₹ {best_target_net_gain:,.0f} more** in net profits after paying a target RTO re-registration tax of **₹ {best_target['RTO Re-Registration Cost']:,.0f}**!")
        else:
            st.warning(f"💡 **Relocation Recommendation:** Keep and sell your car in **{current_state}**! Although other states might offer higher gross resale values, the high RTO re-registration taxes completely wipe out the price differentials. Selling locally yields the best net returns.")

# --- Footer ---
st.divider()
st.caption("© 2026 CarValue Pro | Powered by Gradient Boosting Regression | Built with Design Excellence")
