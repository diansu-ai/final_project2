import numpy as np
import numpy_financial as npf
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for Streamlit
import matplotlib.pyplot as plt
import streamlit as st

def calculate_financials(user_data):
    # Hitung net worth
    assets = user_data['tabungan'] + user_data['investasi'] + user_data['properti']
    liabilities = user_data['kpr'] + user_data['kartu_kredit'] + user_data['pinjaman_lain']
    net_worth = assets - liabilities
    
    # Hitung rasio keuangan
    pendapatan_total = user_data['pendapatan_tetap'] + user_data['pendapatan_variabel']
    pengeluaran_total = user_data['pengeluaran_wajib'] + user_data['pengeluaran_diskresioner']
    
    liquidity_ratio = user_data['tabungan'] / (pengeluaran_total / 12)  # dalam bulan
    dti_ratio = (user_data['kpr'] + user_data['kartu_kredit'] + user_data['pinjaman_lain']) / pendapatan_total
    savings_rate = (pendapatan_total - pengeluaran_total) / pendapatan_total
    
    # Indikator tambahan
    emergency_fund_ratio = user_data['tabungan'] / (pengeluaran_total / 12)  # dalam bulan
    investment_ratio = user_data['investasi'] / assets if assets > 0 else 0
    debt_ratio = liabilities / assets if assets > 0 else 0
    cash_flow_ratio = (pendapatan_total - pengeluaran_total) / pendapatan_total
    
    # Proyeksi tujuan keuangan
    goal_projections = []
    for goal in user_data['tujuan']:
        future_val = future_value(
            goal['target'], 
            years=goal['tahun'], 
            inflation_rate=0.05  # asumsi inflasi 5%
        )
        monthly_payment = monthly_savings(
            future_val, 
            years=goal['tahun'], 
            return_rate=0.1  # asumsi return 10% p.a.
        )
        goal_projections.append({
            'nama': goal['nama'],
            'target_sekarang': goal['target'],
            'target_masa_depan': future_val,
            'setoran_bulanan': monthly_payment,
            'jangka_waktu': goal['tahun']
        })
    
    # Analisis AI yang lebih komprehensif
    ai_analysis = generate_ai_analysis(user_data, net_worth, dti_ratio, savings_rate, 
                                     emergency_fund_ratio, investment_ratio, debt_ratio, cash_flow_ratio)
    
    return {
        'net_worth': net_worth,
        'liquidity_ratio': round(liquidity_ratio, 1),
        'dti_ratio': round(dti_ratio, 2),
        'savings_rate': savings_rate,
        'emergency_fund_ratio': round(emergency_fund_ratio, 1),
        'investment_ratio': round(investment_ratio, 2),
        'debt_ratio': round(debt_ratio, 2),
        'cash_flow_ratio': round(cash_flow_ratio, 2),
        'goal_projections': goal_projections,
        'recommendations': ai_analysis['recommendations'],
        'risk_assessment': ai_analysis['risk_assessment'],
        'financial_health_score': ai_analysis['financial_health_score'],
        'action_plan': ai_analysis['action_plan']
    }

def future_value(present_value, years, inflation_rate):
    return present_value * (1 + inflation_rate) ** years

def monthly_savings(future_value, years, return_rate):
    n = years * 12
    r = return_rate / 12
    return (future_value * r) / ((1 + r) ** n - 1)

def plot_goals(goals, st_obj=None):
    """
    Plot financial goals with fallback to table display
    Args:
        goals: List of goal dictionaries
        st_obj: Streamlit object (optional, for better error handling)
    """
    if not goals:
        if st_obj:
            st_obj.warning("Tidak ada tujuan keuangan yang diinput")
        return
    
    # Create plot first
    try:
        fig, ax = plt.subplots(figsize=(12, 8))
        goal_names = [g['nama'] for g in goals]
        current_targets = [g['target_sekarang'] / 1e6 for g in goals]
        future_targets = [g['target_masa_depan'] / 1e6 for g in goals]
        
        x = np.arange(len(goal_names))
        width = 0.35
        
        # Create bars with better colors
        bars1 = ax.bar(x - width/2, current_targets, width, label='Target Sekarang', 
                       color='#6a11cb', alpha=0.8)
        bars2 = ax.bar(x + width/2, future_targets, width, label='Target Masa Depan', 
                       color='#2575fc', alpha=0.8)
        
        # Add value labels on bars
        def add_value_labels(bars):
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       f'{height:.1f}M', ha='center', va='bottom', fontsize=9)
        
        add_value_labels(bars1)
        add_value_labels(bars2)
        
        ax.set_ylabel('Juta IDR', fontsize=12, fontweight='bold')
        ax.set_title('Perbandingan Target Keuangan', fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(goal_names, rotation=45, ha='right')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        # Adjust layout
        plt.tight_layout()
        
        # Display plot
        if st_obj:
            st_obj.pyplot(fig, use_container_width=True)
        else:
            st.pyplot(fig)
        
        plt.close(fig)  # Clean up the figure
        
    except Exception as e:
        if st_obj:
            st_obj.error(f"Error creating plot: {str(e)}")
            # Fallback to table display
            st_obj.write("**Target Keuangan:**")
            for goal in goals:
                st_obj.write(f"- **{goal['nama']}**: Rp {goal['target_sekarang']:,.0f} → Rp {goal['target_masa_depan']:,.0f} (Setoran: Rp {goal['setoran_bulanan']:,.0f}/bulan)")
        else:
            print(f"Error creating plot: {str(e)}")
            print("**Target Keuangan:**")
            for goal in goals:
                print(f"- {goal['nama']}: Rp {goal['target_sekarang']:,.0f} → Rp {goal['target_masa_depan']:,.0f} (Setoran: Rp {goal['setoran_bulanan']:,.0f}/bulan)")

def generate_ai_analysis(user_data, net_worth, dti, savings_rate, emergency_fund_ratio, 
                        investment_ratio, debt_ratio, cash_flow_ratio):
    """Analisis AI yang lebih komprehensif dengan skor kesehatan keuangan"""
    
    # Hitung Financial Health Score (0-100)
    score = 0
    max_score = 100
    
    # Emergency Fund (25 points)
    if emergency_fund_ratio >= 6:
        score += 25
    elif emergency_fund_ratio >= 3:
        score += 15
    elif emergency_fund_ratio >= 1:
        score += 5
    
    # Debt-to-Income Ratio (20 points)
    if dti <= 0.3:
        score += 20
    elif dti <= 0.4:
        score += 15
    elif dti <= 0.5:
        score += 10
    elif dti <= 0.6:
        score += 5
    
    # Savings Rate (20 points)
    if savings_rate >= 0.3:
        score += 20
    elif savings_rate >= 0.2:
        score += 15
    elif savings_rate >= 0.1:
        score += 10
    elif savings_rate >= 0.05:
        score += 5
    
    # Investment Ratio (15 points)
    if investment_ratio >= 0.5:
        score += 15
    elif investment_ratio >= 0.3:
        score += 10
    elif investment_ratio >= 0.1:
        score += 5
    
    # Debt Ratio (20 points)
    if debt_ratio <= 0.3:
        score += 20
    elif debt_ratio <= 0.5:
        score += 15
    elif debt_ratio <= 0.7:
        score += 10
    elif debt_ratio <= 0.9:
        score += 5
    
    # Generate recommendations
    recommendations = []
    
    # Emergency Fund Analysis
    monthly_expenses = (user_data['pengeluaran_wajib'] + user_data['pengeluaran_diskresioner'])
    emergency_fund_target = monthly_expenses * 6
    if emergency_fund_ratio < 6:
        recommendations.append(f"🚨 **Dana Darurat**: Saat ini {emergency_fund_ratio:.1f} bulan. Target: 6 bulan (Rp {emergency_fund_target:,.0f})")
    
    # Debt Analysis
    if dti > 0.4:
        recommendations.append(f"⚠️ **Rasio Utang**: {dti:.2f} (tinggi). Target: <0.4")
    elif dti > 0.3:
        recommendations.append(f"📊 **Rasio Utang**: {dti:.2f} (sedang). Target: <0.3")
    else:
        recommendations.append(f"✅ **Rasio Utang**: {dti:.2f} (baik)")
    
    # Savings Analysis
    if savings_rate < 0.2:
        recommendations.append(f"💰 **Savings Rate**: {savings_rate:.1%} (rendah). Target: >20%")
    elif savings_rate < 0.3:
        recommendations.append(f"📈 **Savings Rate**: {savings_rate:.1%} (sedang). Target: >30%")
    else:
        recommendations.append(f"🎯 **Savings Rate**: {savings_rate:.1%} (excellent)")
    
    # Investment Analysis
    if investment_ratio < 0.3:
        recommendations.append(f"📊 **Alokasi Investasi**: {investment_ratio:.1%} (rendah). Target: >30%")
    else:
        recommendations.append(f"✅ **Alokasi Investasi**: {investment_ratio:.1%} (baik)")
    
    # Risk Assessment
    risk_level = "LOW"
    if dti > 0.5 or emergency_fund_ratio < 3 or savings_rate < 0.1:
        risk_level = "HIGH"
    elif dti > 0.4 or emergency_fund_ratio < 6 or savings_rate < 0.2:
        risk_level = "MEDIUM"
    
    # Action Plan
    action_plan = []
    if emergency_fund_ratio < 6:
        action_plan.append("1. **Prioritas Utama**: Bangun dana darurat 6 bulan pengeluaran")
    if dti > 0.4:
        action_plan.append("2. **Kendalikan Utang**: Lunasi utang berbiaya tinggi terlebih dahulu")
    if savings_rate < 0.2:
        action_plan.append("3. **Tingkatkan Tabungan**: Kurangi pengeluaran diskresioner")
    if investment_ratio < 0.3:
        action_plan.append("4. **Diversifikasi Investasi**: Alokasikan 30% aset untuk investasi")
    
    # Asset Allocation Recommendation berdasarkan profil risiko
    risk_profile = user_data.get('risk_profile', 3)
    risk_allocation = {
        1: (20, 80),  # Konservatif: 20% saham, 80% pendapatan tetap
        2: (35, 65),  # Moderat Konservatif: 35% saham, 65% pendapatan tetap
        3: (50, 50),  # Seimbang: 50% saham, 50% pendapatan tetap
        4: (70, 30),  # Agresif: 70% saham, 30% pendapatan tetap
        5: (90, 10)   # Sangat Agresif: 90% saham, 10% pendapatan tetap
    }
    
    equity_pct, fixed_pct = risk_allocation.get(risk_profile, (50, 50))
    action_plan.append(f"5. **Alokasi Aset**: {equity_pct}% saham, {fixed_pct}% pendapatan tetap (sesuai profil risiko)")
    
    return {
        'recommendations': "\n\n".join(recommendations),
        'risk_assessment': risk_level,
        'financial_health_score': score,
        'action_plan': "\n\n".join(action_plan)
    }