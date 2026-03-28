-- ═══════════════════════════════════════════════════════════════════════════════
-- Inicialización de DB_MyAPI (sincronizado con Pi_widata)
-- ═══════════════════════════════════════════════════════════════════════════════

-- Tipos de Institución
CREATE TABLE IF NOT EXISTS tipos_institucion (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE
);

-- Instituciones (antes "bancos")
CREATE TABLE IF NOT EXISTS instituciones (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL UNIQUE,
    tipo_id INTEGER NOT NULL REFERENCES tipos_institucion(id) ON DELETE CASCADE
);

-- Categorías de Gasto
CREATE TABLE IF NOT EXISTS categorias_gasto (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL UNIQUE
);

-- ─── Datos Iniciales ──────────────────────────────────────────────────────────

INSERT INTO tipos_institucion (nombre) VALUES
    ('Banco Múltiple'),
    ('Sociedad Financiera Popular (SOFIPO)'),
    ('Fintech')
ON CONFLICT (nombre) DO NOTHING;

INSERT INTO instituciones (nombre, tipo_id) VALUES
    ('BBVA Bancomer', 1),
    ('Banamex', 1),
    ('Santander', 1),
    ('HSBC', 1),
    ('Nu México', 3),
    ('Klar', 3),
    ('Stori', 3)
ON CONFLICT (nombre) DO NOTHING;

INSERT INTO categorias_gasto (nombre) VALUES
    ('Hormiga'),
    ('Fijo'),
    ('Variable')
ON CONFLICT (nombre) DO NOTHING;
