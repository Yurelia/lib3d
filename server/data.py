import duckdb

def data_init():
    with duckdb.connect('./database/metadata.duckdb') as con:
        con.execute("""
            CREATE SEQUENCE IF NOT EXISTS model_ids START 1;
            CREATE TABLE IF NOT EXISTS models (
                id          INTEGER PRIMARY KEY DEFAULT nextval('model_ids'),
                name        VARCHAR,
                description VARCHAR,
                filetype    VARCHAR
            );
            CREATE SEQUENCE IF NOT EXISTS label_ids START 1;
            CREATE TABLE IF NOT EXISTS labels (
                id   INTEGER PRIMARY KEY DEFAULT nextval('label_ids'),
                text VARCHAR(255) UNIQUE
            );
            CREATE TABLE IF NOT EXISTS model_label (
                model_id INTEGER,
                label_id INTEGER,
                FOREIGN KEY (model_id) REFERENCES models(id),
                FOREIGN KEY (label_id) REFERENCES labels(id),
                PRIMARY KEY (model_id, label_id)
            );
        """)

def data_change():
    with duckdb.connect('./database/metadata.duckdb') as con:
        #ALTER TABLE table_name RENAME COLUMN old_column_name TO new_column_name;
        #ALTER TABLE table_name ADD COLUMN new_column_name column_type;
        #ALTER TABLE table_name DROP column_name;
        con.execute("""
            INSERT INTO labels (text) VALUES ('bed'), ('door'), ('chair'), ('sofa'), ('vehicle'), ('furniture'), ('real life')
            ON CONFLICT(text) DO NOTHING;
            INSERT INTO models (name,description,filetype) VALUES
            ('bed0', 'This is description of bed0', 'glb'),
            ('door0', '', 'glb'),
            ('chair0', 'This is description of chair0', 'glb'),
            ('sofa0', 'This is description of sofa0', 'obj'),
            ('vehicle0', 'This is description of vehicle0', 'glb');
            INSERT INTO model_label (model_id, label_id) VALUES
            (1,1),(2,2),(3,3),(4,4),(5,5),(1,6),(2,6),(3,6),(4,6)
            ON CONFLICT(model_id, label_id) DO NOTHING;
        """)

def data_get_cols(table, cols=('*')):
    with duckdb.connect('./database/metadata.duckdb') as con:
        result = con.execute(f"""
            SELECT {','.join(cols)} FROM {table};
        """).fetchall()
    return result

def data_search(name, labels):
    with duckdb.connect('./database/metadata.duckdb') as con:
        result = con.execute(f"""
            SELECT DISTINCT m.id, m.name, m.description, m.filetype
            FROM models m
            JOIN model_label ml ON m.id = ml.model_id
            WHERE m.name LIKE '%' || ? || '%' AND ml.label_id = ANY(?);
        """, (name, labels)).fetchall()
    return result