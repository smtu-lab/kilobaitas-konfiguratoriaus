import sqlite3
from datetime import datetime

def init_db():
    """Initialize database"""
    conn = sqlite3.connect('kilobaitas.db')
    c = conn.cursor()
    
    # Components table
    c.execute('''CREATE TABLE IF NOT EXISTS components
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  type TEXT NOT NULL,
                  brand TEXT NOT NULL,
                  model TEXT NOT NULL,
                  price REAL NOT NULL,
                  image_url TEXT,
                  stock_quantity INTEGER DEFAULT 0,
                  is_available INTEGER DEFAULT 1,
                  specifications TEXT,
                  created_date TEXT)''')
    
    # Builds table
    c.execute('''CREATE TABLE IF NOT EXISTS builds
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  build_id TEXT UNIQUE NOT NULL,
                  client_name TEXT NOT NULL,
                  client_email TEXT NOT NULL,
                  client_phone TEXT NOT NULL,
                  client_company TEXT,
                  purpose TEXT NOT NULL,
                  cpu_id INTEGER,
                  motherboard_id INTEGER,
                  ram_id INTEGER,
                  gpu_id INTEGER,
                  storage_id INTEGER,
                  case_id INTEGER,
                  psu_id INTEGER,
                  cooling_id INTEGER,
                  os_id INTEGER,
                  total_price_no_vat REAL,
                  total_price_with_vat REAL,
                  assembly_fee REAL DEFAULT 50,
                  warranty_fee REAL DEFAULT 30,
                  ai_analysis TEXT,
                  status TEXT DEFAULT 'Naujas',
                  invoice_number TEXT,
                  is_paid INTEGER DEFAULT 0,
                  created_date TEXT,
                  notes TEXT)''')
    
    # Company settings table
    c.execute('''CREATE TABLE IF NOT EXISTS company_settings
                 (id INTEGER PRIMARY KEY CHECK (id = 1),
                  company_name TEXT DEFAULT 'UAB Kilobaitas',
                  company_code TEXT,
                  vat_code TEXT,
                  address TEXT,
                  phone TEXT,
                  email TEXT,
                  website TEXT,
                  bank_name TEXT,
                  bank_account TEXT,
                  bank_swift TEXT,
                  invoice_counter INTEGER DEFAULT 0)''')
    
    # Insert default company settings if not exists
    c.execute("SELECT COUNT(*) FROM company_settings")
    if c.fetchone()[0] == 0:
        c.execute('''INSERT INTO company_settings 
                     (id, company_name, company_code, vat_code, address, phone, email, website, bank_name, bank_account, bank_swift)
                     VALUES (1, 'UAB Kilobaitas', '123456789', 'LT123456789', 
                     'Vilnius, Lietuva', '+370 600 00000', 'info@kilobaitas.lt', 
                     'www.kilobaitas.lt', 'Swedbank', 'LT00 0000 0000 0000 0000', 'HABALT22')''')
    
    conn.commit()
    conn.close()
    print("✅ Database initialized!")


def add_sample_components():
    """Add sample components"""
    conn = sqlite3.connect('kilobaitas.db')
    c = conn.cursor()
    
    # Check if components already exist
    c.execute("SELECT COUNT(*) FROM components")
    if c.fetchone()[0] > 0:
        print("ℹ️ Components already exist")
        conn.close()
        return
    
    sample_components = [
        # CPUs
        ('AMD Ryzen 7 7800X3D', 'CPU', 'AMD', 'Ryzen 7 7800X3D', 389.99, 'https://via.placeholder.com/200', 5, 1, '{"socket":"AM5","cores":8}'),
        ('Intel Core i7-14700K', 'CPU', 'Intel', 'Core i7-14700K', 419.99, 'https://via.placeholder.com/200', 3, 1, '{"socket":"LGA1700","cores":20}'),
        ('AMD Ryzen 5 7600X', 'CPU', 'AMD', 'Ryzen 5 7600X', 249.99, 'https://via.placeholder.com/200', 8, 1, '{"socket":"AM5","cores":6}'),
        
        # Motherboards
        ('ASUS ROG STRIX B650E-F', 'Motherboard', 'ASUS', 'ROG STRIX B650E-F', 299.99, 'https://via.placeholder.com/200', 4, 1, '{"socket":"AM5"}'),
        ('MSI MAG Z790', 'Motherboard', 'MSI', 'MAG Z790 Tomahawk', 349.99, 'https://via.placeholder.com/200', 3, 1, '{"socket":"LGA1700"}'),
        
        # RAM
        ('Corsair Vengeance 32GB', 'RAM', 'Corsair', 'Vengeance DDR5 32GB 6000MHz', 129.99, 'https://via.placeholder.com/200', 10, 1, '{"type":"DDR5"}'),
        ('G.Skill Trident Z5 32GB', 'RAM', 'G.Skill', 'Trident Z5 32GB 6400MHz', 159.99, 'https://via.placeholder.com/200', 6, 1, '{"type":"DDR5"}'),
        
        # GPUs
        ('RTX 4070 Ti', 'GPU', 'NVIDIA', 'GeForce RTX 4070 Ti 12GB', 799.99, 'https://via.placeholder.com/200', 2, 1, '{"vram":12}'),
        ('RX 7800 XT', 'GPU', 'AMD', 'Radeon RX 7800 XT 16GB', 549.99, 'https://via.placeholder.com/200', 4, 1, '{"vram":16}'),
        ('RTX 4060 Ti', 'GPU', 'NVIDIA', 'GeForce RTX 4060 Ti 8GB', 449.99, 'https://via.placeholder.com/200', 8, 1, '{"vram":8}'),
        
        # Storage
        ('Samsung 990 PRO 1TB', 'Storage', 'Samsung', '990 PRO NVMe 1TB', 119.99, 'https://via.placeholder.com/200', 15, 1, '{"type":"NVMe"}'),
        ('WD Black SN850X 2TB', 'Storage', 'WD', 'BLACK SN850X 2TB', 189.99, 'https://via.placeholder.com/200', 8, 1, '{"type":"NVMe"}'),
        
        # Cases
        ('Fractal Torrent', 'Case', 'Fractal Design', 'Torrent RGB Black', 189.99, 'https://via.placeholder.com/200', 5, 1, '{"size":"ATX"}'),
        ('NZXT H7 Flow', 'Case', 'NZXT', 'H7 Flow White', 129.99, 'https://via.placeholder.com/200', 7, 1, '{"size":"ATX"}'),
        
        # PSU
        ('Corsair RM850x', 'PSU', 'Corsair', 'RM850x 850W Gold', 139.99, 'https://via.placeholder.com/200', 6, 1, '{"wattage":850}'),
        ('Seasonic Focus GX-750', 'PSU', 'Seasonic', 'Focus GX-750 750W', 119.99, 'https://via.placeholder.com/200', 8, 1, '{"wattage":750}'),
        
        # Cooling
        ('Noctua NH-D15', 'Cooling', 'Noctua', 'NH-D15 chromax.black', 109.99, 'https://via.placeholder.com/200', 12, 1, '{"type":"Air"}'),
        ('Arctic Freezer III 360', 'Cooling', 'Arctic', 'Liquid Freezer III 360', 129.99, 'https://via.placeholder.com/200', 9, 1, '{"type":"AIO"}'),
        
        # OS
        ('Windows 11 Home', 'OS', 'Microsoft', 'Windows 11 Home OEM', 119.99, 'https://via.placeholder.com/200', 50, 1, '{"version":"Home"}'),
        ('Windows 11 Pro', 'OS', 'Microsoft', 'Windows 11 Pro OEM', 149.99, 'https://via.placeholder.com/200', 30, 1, '{"version":"Pro"}'),
    ]
    
    for comp in sample_components:
        c.execute('''INSERT INTO components 
                     (name, type, brand, model, price, image_url, stock_quantity, is_available, specifications, created_date)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (*comp, datetime.now().isoformat()))
    
    conn.commit()
    conn.close()
    print(f"✅ Added {len(sample_components)} sample components!")