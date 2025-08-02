from fpdf import FPDF
import base64
import json
import re
from datetime import datetime

def clean_text_for_pdf(text):
    """Remove Unicode characters and emojis that cause encoding issues"""
    if not text:
        return ""
    
    # First, replace specific problematic characters
    replacements = {
        '✅': '[OK]',
        '⚠️': '[WARNING]',
        '🚨': '[ALERT]',
        '💡': '[TIP]',
        '💰': '[MONEY]',
        '📊': '[CHART]',
        '🎯': '[TARGET]',
        '🔧': '[TOOL]',
        '📈': '[TREND]',
        '📋': '[LIST]',
        '📝': '[NOTE]',
        '🤖': '[AI]',
        '💬': '[CHAT]',
        '📥': '[DOWNLOAD]',
        '🏥': '[HEALTH]',
        '→': '->',
        '←': '<-',
        '⇒': '=>',
        '⇐': '<=',
        '–': '-',
        '—': '-',
        '"': '"',
        '"': '"',
        ''': "'",
        ''': "'",
        '…': '...',
        '°': ' degrees',
        '×': 'x',
        '÷': '/',
        '±': '+/-',
        '≤': '<=',
        '≥': '>=',
        '≠': '!=',
        '≈': '~',
        '∞': 'infinity',
        '∑': 'sum',
        '∏': 'product',
        '√': 'sqrt',
        '∫': 'integral',
        '∂': 'partial',
        '∆': 'delta',
        '∇': 'nabla',
        'α': 'alpha',
        'β': 'beta',
        'γ': 'gamma',
        'δ': 'delta',
        'ε': 'epsilon',
        'θ': 'theta',
        'λ': 'lambda',
        'μ': 'mu',
        'π': 'pi',
        'σ': 'sigma',
        'φ': 'phi',
        'ω': 'omega',
        '₀': '0',
        '₁': '1',
        '₂': '2',
        '₃': '3',
        '₄': '4',
        '₅': '5',
        '₆': '6',
        '₇': '7',
        '₈': '8',
        '₉': '9',
        '⁰': '0',
        '¹': '1',
        '²': '2',
        '³': '3',
        '⁴': '4',
        '⁵': '5',
        '⁶': '6',
        '⁷': '7',
        '⁸': '8',
        '⁹': '9',
    }
    
    # Apply replacements
    for unicode_char, replacement in replacements.items():
        text = text.replace(unicode_char, replacement)
    
    # Remove any remaining non-ASCII characters
    text = re.sub(r'[^\x00-\x7F]+', '', text)
    
    return text

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'Laporan Perencanaan Keuangan', 0, 1, 'C')
        self.set_font('Arial', '', 12)
        self.cell(0, 10, f"Tanggal: {datetime.now().strftime('%d %B %Y')}", 0, 1, 'C')
        self.ln(10)
    
    def chapter_title(self, title):
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, title, 0, 1)
        self.ln(4)
    
    def chapter_body(self, body):
        self.set_font('Arial', '', 12)
        self.multi_cell(0, 8, body)
        self.ln()

def generate_pdf_report(user_data):
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Profil Klien
    pdf.chapter_title('Profil Klien')
    profile_data = [
        f"Nama: {clean_text_for_pdf(user_data['nama'])}",
        f"Usia: {user_data['usia']} tahun",
        f"Usia Pensiun: {user_data['usia_pensiun']} tahun",
        f"Status Keluarga: {clean_text_for_pdf(user_data['status_keluarga'])}"
    ]
    pdf.chapter_body("\n".join(profile_data))
    
    # Analisis Keuangan
    analysis = user_data['analysis']
    pdf.chapter_title('Analisis Keuangan')
    financial_data = [
        f"Net Worth: Rp {analysis['net_worth']:,.0f}",
        f"Rasio Likuiditas: {analysis['liquidity_ratio']} bulan",
        f"Debt-to-Income Ratio: {analysis['dti_ratio']:.2f}",
        f"Savings Rate: {analysis['savings_rate']:.2%}",
        f"Dana Darurat: {analysis['emergency_fund_ratio']} bulan",
        f"Rasio Investasi: {analysis['investment_ratio']:.1%}",
        f"Rasio Utang: {analysis['debt_ratio']:.1%}",
        f"Cash Flow Ratio: {analysis['cash_flow_ratio']:.1%}"
    ]
    pdf.chapter_body("\n".join(financial_data))
    
    # Financial Health Score
    pdf.chapter_title('Skor Kesehatan Keuangan')
    health_score = analysis['financial_health_score']
    if health_score >= 80:
        status = "Excellent"
    elif health_score >= 60:
        status = "Good"
    elif health_score >= 40:
        status = "Fair"
    else:
        status = "Poor"
    
    pdf.chapter_body(f"Skor: {health_score}/100 - Status: {status}")
    
    # Risk Assessment
    pdf.chapter_title('Penilaian Risiko')
    risk_level = analysis['risk_assessment']
    pdf.chapter_body(f"Tingkat Risiko: {risk_level}")
    
    # Rekomendasi
    pdf.chapter_title('Rekomendasi')
    pdf.chapter_body(clean_text_for_pdf(analysis['recommendations']))
    
    # Action Plan
    pdf.chapter_title('Rencana Aksi')
    pdf.chapter_body(clean_text_for_pdf(analysis['action_plan']))
    
    # Tujuan Keuangan
    pdf.chapter_title('Tujuan Keuangan')
    goals = []
    for goal in analysis['goal_projections']:
        goals.append(
            f"{clean_text_for_pdf(goal['nama'])}: "
            f"Target Rp {goal['target_sekarang']:,.0f} -> "
            f"Rp {goal['target_masa_depan']:,.0f} "
            f"({goal['jangka_waktu']} tahun) - "
            f"Setoran: Rp {goal['setoran_bulanan']:,.0f}/bulan"
        )
    pdf.chapter_body("\n".join(goals))
    
    # Chat History (if available)
    if 'messages' in user_data and user_data['messages']:
        pdf.add_page()
        pdf.chapter_title('Riwayat Konsultasi AI')
        chat_content = []
        for i, msg in enumerate(user_data['messages'], 1):
            role = "Klien" if msg['role'] == 'user' else "AI Advisor"
            content = clean_text_for_pdf(msg['content'])
            chat_content.append(f"{i}. [{role}]: {content}")
        pdf.chapter_body("\n\n".join(chat_content))
    
    try:
        return pdf.output(dest='S').encode('latin1')
    except UnicodeEncodeError as e:
        # Fallback: try with utf-8 encoding
        try:
            return pdf.output(dest='S').encode('utf-8')
        except Exception as e2:
            # Last resort: return a simple error message
            error_pdf = PDFReport()
            error_pdf.add_page()
            error_pdf.chapter_title('Error Generating Report')
            error_pdf.chapter_body(f"Tidak dapat menghasilkan laporan PDF: {str(e)}")
            return error_pdf.output(dest='S').encode('latin1')