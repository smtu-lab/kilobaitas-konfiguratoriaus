from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import openai
import sqlite3
import os
from datetime import datetime
import secrets
from database import init_db, add_sample_components
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app)

openai.api_key = os.getenv('OPENAI_API_KEY')

# Initialize database on startup
with app.app_context():
    init_db()
    add_sample_components()


def get_db():
    """Get database connection"""
    conn = sqlite3.connect('kilobaitas.db')
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/')
def index():
    """Main configurator page"""
    return render_template('index.html')


@app.route('/admin')
def admin():
    """Admin dashboard"""
    return render_template('admin.html')


@app.route('/api/components/<component_type>')
def get_components(component_type):
    """Get components by type"""
    conn = get_db()
    components = conn.execute(
        'SELECT * FROM components WHERE type = ? AND is_available = 1 ORDER BY price',
        (component_type,)
    ).fetchall()
    conn.close()
    return jsonify([dict(comp) for comp in components])


@app.route('/api/ai-analysis', methods=['POST'])
def ai_analysis():
    """OpenAI analysis in Lithuanian"""
    data = request.json
    
    config_text = f"""
**KONFIGŪRACIJA:**
- Procesorius: {data.get('cpu_brand', 'N/A')} {data.get('cpu_model', 'N/A')}
- Pagrindinė plokštė: {data.get('motherboard_brand', 'N/A')} {data.get('motherboard_model', 'N/A')}
- RAM: {data.get('ram_brand', 'N/A')} {data.get('ram_model', 'N/A')}
- Vaizdo plokštė: {data.get('gpu_brand', 'N/A')} {data.get('gpu_model', 'N/A')}
- Kaupiklis: {data.get('storage_brand', 'N/A')} {data.get('storage_model', 'N/A')}
- Korpusas: {data.get('case_brand', 'N/A')} {data.get('case_model', 'N/A')}
- Maitinimo blokas: {data.get('psu_brand', 'N/A')} {data.get('psu_model', 'N/A')}
- Aušinimas: {data.get('cooling_brand', 'N/A')} {data.get('cooling_model', 'N/A')}
- OS: {data.get('os_brand', 'N/A')} {data.get('os_model', 'N/A')}

**BENDRA KAINA:** {data.get('total_price', 0)} € (su PVM)
**PASKIRTIS:** {data.get('purpose', 'Bendras naudojimas')}
"""

    prompt = f"""Išanalizuok šią kompiuterio konfigūraciją ir pateik išsamią ataskaitą LIETUVIŲ kalba:

{config_text}

Pateik analizę pagal šią struktūrą:

📊 **BENDRAS ĮVERTINIMAS**
(1-2 sakiniai apie konfigūracijos kokybę)

🎮 **NAŠUMO CHARAKTERISTIKA**
(Kaip ši sistema veiks nurodytai paskirčiai? FPS žaidimuose, renderinimo greitis)

⚠️ **SĄKIRTINGOS VIETOS (BOTTLENECKS)**
(Ar koks komponentas riboja sistemos galimybes?)

💰 **TAUPYMO GALIMYBĖS**
(Ar yra perteklinių komponentų? Kur galima sutaupyti be našumo praradimo?)

⚡ **ENERGIJA IR TEMPERATŪROS**
(Įvertink energijos suvartojimą W, ar pakankamas PSU, ar aušinimas tinkamas)

✅ **SUDERINAMUMAS**
(Ar visi komponentai dera tarpusavyje? Pastabos apie BIOS, drivers)

🎯 **GALUTINĖ REKOMENDACIJA**
(Ar rekomenduoji šią konfigūraciją? Kas turėtų būti pakeista?)

Atsakyk TIKTAI lietuvių kalba. Būk konkretus ir profesionalus."""

    try:
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "Esi profesionalus kompiuterių techninės įrangos specialistas iš Lietuvos su daugiau nei 15 metų patirtimi. Analizuoji kompiuterių konfigūracijas ir teiki ekspertines rekomendacijas TIKTAI LIETUVIŲ kalba. Būk konkretus, profesionalus ir naudingas."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=1500
        )
        
        analysis = response.choices[0].message.content
        return jsonify({'success': True, 'analysis': analysis})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/save-build', methods=['POST'])
def save_build():
    """Save build and send proposal"""
    data = request.json
    
    conn = get_db()
    
    # Generate build ID
    build_id = f"BUILD-{datetime.now().strftime('%Y%m')}-{secrets.token_hex(3).upper()}"
    
    # Get invoice counter
    settings = conn.execute('SELECT * FROM company_settings WHERE id = 1').fetchone()
    invoice_counter = settings['invoice_counter'] + 1
    invoice_number = f"SF-{datetime.now().year}-{str(invoice_counter).zfill(4)}"
    
    # Save build
    conn.execute('''INSERT INTO builds 
                    (build_id, client_name, client_email, client_phone, client_company, purpose,
                     cpu_id, motherboard_id, ram_id, gpu_id, storage_id, case_id, psu_id, cooling_id, os_id,
                     total_price_no_vat, total_price_with_vat, ai_analysis, invoice_number, created_date, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                 (build_id, data['client_name'], data['client_email'], data['client_phone'],
                  data.get('client_company', ''), data['purpose'],
                  data['cpu_id'], data['motherboard_id'], data['ram_id'], data['gpu_id'],
                  data['storage_id'], data['case_id'], data['psu_id'], data['cooling_id'], data['os_id'],
                  data['total_no_vat'], data['total_with_vat'], data.get('ai_analysis', ''),
                  invoice_number, datetime.now().isoformat(), 'Naujas'))
    
    # Update invoice counter
    conn.execute('UPDATE company_settings SET invoice_counter = ? WHERE id = 1', (invoice_counter,))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'success': True,
        'build_id': build_id,
        'invoice_number': invoice_number
    })


@app.route('/api/builds')
def get_builds():
    """Get all builds for admin panel"""
    conn = get_db()
    builds = conn.execute('''
        SELECT b.*, 
               cpu.name as cpu_name, 
               gpu.name as gpu_name
        FROM builds b
        LEFT JOIN components cpu ON b.cpu_id = cpu.id
        LEFT JOIN components gpu ON b.gpu_id = gpu.id
        ORDER BY b.created_date DESC
    ''').fetchall()
    conn.close()
    
    return jsonify([dict(build) for build in builds])


@app.route('/api/update-build-status', methods=['POST'])
def update_build_status():
    """Update build status"""
    data = request.json
    conn = get_db()
    conn.execute('UPDATE builds SET status = ? WHERE build_id = ?',
                 (data['status'], data['build_id']))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)