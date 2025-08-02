import streamlit as st
import json
import time
import financial_calculator as fc
import report_generator as rg
import ai_chat as ai
from datetime import datetime
import locale

# Set locale untuk format angka Indonesia
try:
    locale.setlocale(locale.LC_ALL, 'id_ID.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_ALL, 'Indonesian_Indonesia.1252')
    except:
        pass

def format_number_with_separator(value):
    """Format angka dengan pemisah ribuan"""
    if value is None:
        return ""
    return f"{value:,}".replace(",", ".")

def format_currency_input(value):
    """Format input currency dengan pemisah ribuan"""
    if value is None or value == 0:
        return ""
    return f"{value:,}".replace(",", ".")

def parse_currency_input(input_str):
    """Parse input currency string ke integer"""
    if not input_str:
        return 0
    # Hapus semua karakter non-digit kecuali titik
    cleaned = ''.join(c for c in input_str if c.isdigit() or c == '.')
    # Hapus titik dan konversi ke integer
    return int(cleaned.replace('.', ''))

# Konfigurasi tampilan
st.set_page_config(
    page_title="Financial Planning Advisor",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS untuk tampilan Apple-style
st.markdown("""
<style>
    .stApp {
        max-width: 1200px;
        margin: 0 auto;
        font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .header {
        background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 2rem;
    }
    .card {
        background: white;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        padding: 1.5rem;
        margin-bottom: 1.5rem;
    }
    .stButton>button {
        background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    .chat-container {
        max-height: 600px;
        overflow-y: auto;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1rem;
        background: #f8f9fa;
    }
    .chat-message {
        margin-bottom: 1rem;
        padding: 0.5rem;
        border-radius: 8px;
    }
    .user-message {
        background: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
</style>
""", unsafe_allow_html=True)

# Session state management
def init_session_state():
    if 'step' not in st.session_state:
        st.session_state.step = 1
    if 'user_data' not in st.session_state:
        st.session_state.user_data = {}
    if 'analysis_done' not in st.session_state:
        st.session_state.analysis_done = False
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

# Header aplikasi
def show_header():
    st.markdown("""
    <div class="header">
        <h1>💰 Financial Planning Advisor</h1>
        <p>Solusi lengkap perencanaan keuangan pribadi berbasis AI</p>
    </div>
    """, unsafe_allow_html=True)

# Form input data klien
def client_info_form():
    with st.form("client_info"):
        st.subheader("📝 Profil Klien")
        cols = st.columns(2)
        st.session_state.user_data['nama'] = cols[0].text_input("Nama Lengkap")
        st.session_state.user_data['usia'] = cols[1].number_input("Usia", min_value=18, max_value=100, value=30)
        
        cols = st.columns(2)
        st.session_state.user_data['usia_pensiun'] = cols[0].number_input("Usia Pensiun", min_value=40, max_value=80, value=60)
        st.session_state.user_data['status_keluarga'] = cols[1].selectbox(
            "Status Keluarga", 
            ["Lajang", "Menikah", "Menikah + Anak"]
        )
        
        st.divider()
        st.subheader("💵 Arus Kas Bulanan (IDR)")
        cols = st.columns(2)
        
        # Pendapatan Tetap
        pendapatan_tetap_input = cols[0].text_input(
            "Pendapatan Tetap", 
            value="10.000.000",
            help="Masukkan angka dengan format: 10.000.000"
        )
        st.session_state.user_data['pendapatan_tetap'] = parse_currency_input(pendapatan_tetap_input)
        
        # Pendapatan Variabel
        pendapatan_variabel_input = cols[1].text_input(
            "Pendapatan Variabel", 
            value="2.000.000",
            help="Masukkan angka dengan format: 2.000.000"
        )
        st.session_state.user_data['pendapatan_variabel'] = parse_currency_input(pendapatan_variabel_input)
        
        cols = st.columns(2)
        
        # Pengeluaran Wajib
        pengeluaran_wajib_input = cols[0].text_input(
            "Pengeluaran Wajib", 
            value="5.000.000",
            help="Masukkan angka dengan format: 5.000.000"
        )
        st.session_state.user_data['pengeluaran_wajib'] = parse_currency_input(pengeluaran_wajib_input)
        
        # Pengeluaran Diskresioner
        pengeluaran_diskresioner_input = cols[1].text_input(
            "Pengeluaran Diskresioner", 
            value="3.000.000",
            help="Masukkan angka dengan format: 3.000.000"
        )
        st.session_state.user_data['pengeluaran_diskresioner'] = parse_currency_input(pengeluaran_diskresioner_input)
        
        st.divider()
        st.subheader("🏦 Aset & Liabilitas (IDR)")
        cols = st.columns(2)
        
        # Saldo Tabungan
        tabungan_input = cols[0].text_input(
            "Saldo Tabungan", 
            value="5.000.000",
            help="Masukkan angka dengan format: 5.000.000"
        )
        st.session_state.user_data['tabungan'] = parse_currency_input(tabungan_input)
        
        # Nilai Investasi
        investasi_input = cols[1].text_input(
            "Nilai Investasi", 
            value="10.000.000",
            help="Masukkan angka dengan format: 10.000.000"
        )
        st.session_state.user_data['investasi'] = parse_currency_input(investasi_input)
        
        cols = st.columns(2)
        
        # Nilai Properti
        properti_input = cols[0].text_input(
            "Nilai Properti", 
            value="0",
            help="Masukkan angka dengan format: 500.000.000"
        )
        st.session_state.user_data['properti'] = parse_currency_input(properti_input)
        
        # Sisa KPR
        kpr_input = cols[1].text_input(
            "Sisa KPR", 
            value="0",
            help="Masukkan angka dengan format: 200.000.000"
        )
        st.session_state.user_data['kpr'] = parse_currency_input(kpr_input)
        
        cols = st.columns(2)
        
        # Tagihan Kartu Kredit
        kartu_kredit_input = cols[0].text_input(
            "Tagihan Kartu Kredit", 
            value="0",
            help="Masukkan angka dengan format: 1.000.000"
        )
        st.session_state.user_data['kartu_kredit'] = parse_currency_input(kartu_kredit_input)
        
        # Pinjaman Lainnya
        pinjaman_lain_input = cols[1].text_input(
            "Pinjaman Lainnya", 
            value="0",
            help="Masukkan angka dengan format: 5.000.000"
        )
        st.session_state.user_data['pinjaman_lain'] = parse_currency_input(pinjaman_lain_input)
        
        st.divider()
        st.subheader("🎯 Tujuan Keuangan")
        goals = []
        with st.container():
            cols = st.columns([3,2,2,1])
            cols[0].markdown("**Nama Tujuan**")
            cols[1].markdown("**Target Dana (IDR)**")
            cols[2].markdown("**Jangka Waktu (Tahun)**")
            cols[3].markdown("**Prioritas**")
            
            for i in range(3):
                cols = st.columns([3,2,2,1])
                goal_name = cols[0].text_input(f"Tujuan {i+1}", key=f"goal_name_{i}", value="")
                
                # Goal Amount dengan format currency
                goal_amount_input = cols[1].text_input(
                    f"Jumlah", 
                    key=f"goal_amount_{i}", 
                    value="0",
                    help="Masukkan angka dengan format: 50.000.000"
                )
                goal_amount = parse_currency_input(goal_amount_input)
                
                # Tampilkan nilai yang sudah diformat
                if goal_amount > 0:
                    cols[1].write(f"💡 **{format_currency_input(goal_amount)}**")
                
                goal_years = cols[2].number_input(f"Tahun", key=f"goal_years_{i}", min_value=1, value=5)
                goal_priority = cols[3].selectbox(f"Prioritas", [1,2,3], key=f"goal_priority_{i}")
                
                if goal_name:
                    goals.append({
                        "nama": goal_name,
                        "target": goal_amount,
                        "tahun": goal_years,
                        "prioritas": goal_priority
                    })
        
        st.session_state.user_data['tujuan'] = goals
        
        st.divider()
        st.subheader("📊 Profil Risiko")
        
        # Risk profile options dengan keterangan
        risk_options = {
            1: "Sangat Rendah - Konservatif",
            2: "Rendah - Moderat Konservatif", 
            3: "Sedang - Seimbang",
            4: "Tinggi - Agresif",
            5: "Sangat Tinggi - Sangat Agresif"
        }
        
        selected_risk = st.selectbox(
            "Pilih Profil Risiko Anda",
            options=list(risk_options.keys()),
            format_func=lambda x: f"{x} - {risk_options[x]}",
            index=2  # Default ke level 3 (Sedang)
        )
        
        st.session_state.user_data['risk_profile'] = selected_risk
        
        # Tampilkan keterangan risiko
        risk_description = {
            1: "💚 **Konservatif**: Fokus pada keamanan modal, investasi di deposito dan obligasi pemerintah",
            2: "🟢 **Moderat Konservatif**: Kombinasi deposito dan reksadana pendapatan tetap",
            3: "🟡 **Seimbang**: Alokasi 50% saham, 50% pendapatan tetap",
            4: "🟠 **Agresif**: Mayoritas investasi di saham dan reksadana saham",
            5: "🔴 **Sangat Agresif**: Hampir seluruhnya investasi di saham dan instrumen berisiko tinggi"
        }
        
        st.info(risk_description[selected_risk])
        
        if st.form_submit_button("Lakukan Analisis Keuangan"):
            st.session_state.step = 2
            st.session_state.analysis_done = True
            st.rerun()

# Tampilkan hasil analisis
def show_financial_analysis():
    st.subheader("📊 Hasil Analisis Keuangan")
    
    # Lakukan perhitungan
    analysis = fc.calculate_financials(st.session_state.user_data)
    st.session_state.user_data['analysis'] = analysis
    
    # Tampilkan metrik utama
    st.subheader("📊 Indikator Keuangan Utama")
    cols = st.columns(4)
    cols[0].metric("Net Worth", f"Rp {analysis['net_worth']:,.0f}")
    cols[1].metric("Rasio Likuiditas", f"{analysis['liquidity_ratio']} bulan")
    cols[2].metric("Debt-to-Income", f"{analysis['dti_ratio']:.2f}")
    cols[3].metric("Savings Rate", f"{analysis['savings_rate']:.2%}")
    
    # Tampilkan indikator tambahan
    st.subheader("📈 Indikator Tambahan")
    cols = st.columns(4)
    cols[0].metric("Dana Darurat", f"{analysis['emergency_fund_ratio']} bulan")
    cols[1].metric("Rasio Investasi", f"{analysis['investment_ratio']:.1%}")
    cols[2].metric("Rasio Utang", f"{analysis['debt_ratio']:.1%}")
    cols[3].metric("Cash Flow Ratio", f"{analysis['cash_flow_ratio']:.1%}")
    
    # Financial Health Score
    st.subheader("🏥 Financial Health Score")
    health_score = analysis['financial_health_score']
    if health_score >= 80:
        color = "green"
        status = "Excellent"
    elif health_score >= 60:
        color = "orange"
        status = "Good"
    elif health_score >= 40:
        color = "yellow"
        status = "Fair"
    else:
        color = "red"
        status = "Poor"
    
    st.metric("Skor Kesehatan Keuangan", f"{health_score}/100", delta=status)
    
    # Risk Assessment
    risk_level = analysis['risk_assessment']
    if risk_level == "LOW":
        risk_color = "green"
        risk_icon = "✅"
    elif risk_level == "MEDIUM":
        risk_color = "orange"
        risk_icon = "⚠️"
    else:
        risk_color = "red"
        risk_icon = "🚨"
    
    st.metric("Tingkat Risiko", f"{risk_icon} {risk_level}")
    
    # Profil Risiko User
    user_risk_profile = st.session_state.user_data.get('risk_profile', 3)
    risk_profile_names = {
        1: "Konservatif",
        2: "Moderat Konservatif",
        3: "Seimbang", 
        4: "Agresif",
        5: "Sangat Agresif"
    }
    
    risk_profile_colors = {
        1: "💚",
        2: "🟢", 
        3: "🟡",
        4: "🟠",
        5: "🔴"
    }
    
    st.metric(
        "Profil Risiko Anda", 
        f"{risk_profile_colors[user_risk_profile]} {risk_profile_names[user_risk_profile]}"
    )
    
    # Tampilkan grafik
    st.subheader("🎯 Proyeksi Tujuan Keuangan")
    try:
        fc.plot_goals(analysis['goal_projections'], st)
    except Exception as e:
        st.error(f"Error displaying financial projections: {str(e)}")
        # Fallback: show goals as table
        st.write("**Target Keuangan:**")
        for goal in analysis['goal_projections']:
            st.write(f"- **{goal['nama']}**: Rp {goal['target_sekarang']:,.0f} → Rp {goal['target_masa_depan']:,.0f} (Setoran: Rp {goal['setoran_bulanan']:,.0f}/bulan)")
    
    # AI Analysis
    st.subheader("🤖 AI Powered Analysis")
    
    # Recommendations
    with st.expander("📋 Rekomendasi Keuangan", expanded=True):
        st.markdown(analysis['recommendations'])
    
    # Action Plan
    with st.expander("📝 Rencana Aksi", expanded=True):
        st.markdown(analysis['action_plan'])
    
    # Chat konsultasi
    st.divider()
    st.subheader("💬 Konsultasi dengan AI Advisor")
    ai_chat_section()
    
    # Download report section at the bottom
    st.divider()
    st.subheader("📥 Unduh Laporan Lengkap")
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if st.button("📄 Generate PDF Report", use_container_width=True):
            # Add chat history to user_data for PDF
            user_data_with_chat = st.session_state.user_data.copy()
            if 'messages' in st.session_state:
                user_data_with_chat['messages'] = st.session_state.messages
            
            report_bytes = rg.generate_pdf_report(user_data_with_chat)
            st.session_state.report_bytes = report_bytes
            st.success("✅ Laporan PDF berhasil dibuat!")
    
    with col2:
        if 'report_bytes' in st.session_state:
            st.download_button(
                label="📥 Download PDF",
                data=st.session_state.report_bytes,
                file_name="financial_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        else:
            st.info("Klik 'Generate PDF Report' terlebih dahulu")

# Section AI Chat
def ai_chat_section():
    st.info("Anda dapat berkonsultasi lebih lanjut dengan AI Financial Advisor")
    
    # Input OpenRouter API Key
    with st.expander("🔑 Konfigurasi API Key", expanded=False):
        api_key = st.text_input(
            "OpenRouter API Key", 
            type="password",
            help="Masukkan API key dari OpenRouter. Dapatkan di https://openrouter.ai/keys"
        )
        
        if not api_key:
            st.warning("⚠️ Masukkan API Key untuk menggunakan fitur chat AI")
            return
    
    # Pilih model AI
    model_options = {
        "deepseek/deepseek-r1-0528-qwen3-8b:free": "DeepSeek R1",
        "qwen/qwen3-235b-a22b:free": "Qwen 3 235B",
        "google/gemma-3-12b-it:free": "Gemma 3 12B"
    }
    selected_model = st.selectbox(
        "Pilih Model AI", 
        list(model_options.keys()), 
        format_func=lambda x: model_options[x]
    )
    
    # Inisialisasi chat dengan persistent storage
    if 'messages' not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hai! Saya AI Financial Advisor. Bagaimana saya bisa membantu perencanaan keuangan Anda hari ini?"}
        ]
    
    # Chat controls
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("🗑️ Clear Chat", help="Hapus semua riwayat chat", use_container_width=True):
            st.session_state.messages = [
                {"role": "assistant", "content": "Hai! Saya AI Financial Advisor. Bagaimana saya bisa membantu perencanaan keuangan Anda hari ini?"}
            ]
            st.rerun()
    
    with col2:
        st.write(f"💬 **{len(st.session_state.messages)} pesan dalam chat**")
    
    with col3:
        if st.button("📋 Export Chat", help="Ekspor riwayat chat", use_container_width=True):
            chat_text = ""
            for msg in st.session_state.messages:
                role = "Klien" if msg['role'] == 'user' else "AI Advisor"
                chat_text += f"[{role}]: {msg['content']}\n\n"
            
            st.download_button(
                label="📥 Download Chat",
                data=chat_text,
                file_name="chat_history.txt",
                mime="text/plain",
                use_container_width=True
            )
    
    # Chat container dengan scrollable area
    st.markdown("---")
    st.markdown("### 💬 Riwayat Percakapan")
    
    # Container untuk chat messages
    chat_container = st.container()
    with chat_container:
        # Tampilkan semua pesan dengan auto-scroll
        for i, msg in enumerate(st.session_state.messages):
            if msg["role"] == "user":
                st.chat_message("user").write(msg["content"])
            else:
                st.chat_message("assistant").write(msg["content"])
    
    # Input pengguna di bagian bawah
    st.markdown("---")
    st.markdown("### 💭 Tanya AI Advisor")
    
    if prompt := st.chat_input("Tanyakan seputar perencanaan keuangan...", key="chat_input"):
        # Tambahkan pesan user
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Tampilkan pesan user
        st.chat_message("user").write(prompt)
        
        # Dapatkan respons dari AI
        with st.spinner("🤖 AI Advisor sedang berpikir..."):
            context = json.dumps(st.session_state.user_data)
            full_prompt = f"""
            Anda adalah financial advisor profesional. Berikut data klien:
            {context}
            
            Pertanyaan: {prompt}
            
            Berikan jawaban yang informatif dan praktis dalam bahasa Indonesia.
            """
            response = ai.get_ai_response(full_prompt, selected_model, api_key)
        
        # Tambahkan dan tampilkan respons AI
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.chat_message("assistant").write(response)
        
        # Auto-scroll ke bawah
        st.rerun()

# Main App Flow
def main():
    init_session_state()
    show_header()
    
    if st.session_state.step == 1:
        client_info_form()
    elif st.session_state.step == 2:
        show_financial_analysis()

if __name__ == "__main__":
    main()