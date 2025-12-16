import duckdb
import json
import os

def init_data():
    with duckdb.connect('./database/metadata.duckdb') as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS models (
                id          VARCHAR PRIMARY KEY,
                name        VARCHAR,
                description VARCHAR,
                creator     VARCHAR,
                license     VARCHAR
            );
            CREATE SEQUENCE IF NOT EXISTS label_ids START 1;
            CREATE TABLE IF NOT EXISTS labels (
                id   INTEGER PRIMARY KEY DEFAULT nextval('label_ids'),
                text VARCHAR(255) UNIQUE
            );
            CREATE TABLE IF NOT EXISTS model_label (
                model_id VARCHAR,
                label_id INTEGER,
                FOREIGN KEY (model_id) REFERENCES models(id),
                FOREIGN KEY (label_id) REFERENCES labels(id),
                PRIMARY KEY (model_id, label_id)
            );
        """)


def search_one(file_uuid):
    with duckdb.connect('./database/metadata.duckdb') as con:
        result = con.execute(f"""
            SELECT * FROM models WHERE id = ?;
        """, (file_uuid,)).fetchone()
    return result


def create(file_uuid, file, meta):
    with duckdb.connect('./database/metadata.duckdb') as con:
        extra_labels = [l['text'] for l in json.loads(meta['keywords']) if l['id'] == '0']
        extra_ids = []
        if extra_labels:
            con.executemany(f"""
                INSERT INTO labels (text) VALUES (?);
            """, [(label,) for label in extra_labels])
            extra_ids = con.execute(f"""
                SELECT id FROM labels WHERE text IN ({','.join(['?'] * len(extra_labels))})
            """, extra_labels).fetchall()

        all_ids = [id[0] for id in extra_ids] + [int(l['id']) for l in json.loads(meta['keywords']) if l['id'] != '0']
        con.execute(f"""
            INSERT INTO models (id, name, description, creator, license) VALUES (?, ?, ?, ?, ?);
        """, (file_uuid, meta['name'], meta['description'], meta['creator'], meta['license']))
        con.executemany(f"""
            INSERT INTO model_label (model_id, label_id) VALUES (?, ?);
        """, [(file_uuid, label_id) for label_id in all_ids])

    file.seek(0)
    _, ext = os.path.splitext(file.filename)
    file.save(os.path.join('./database/models', file_uuid + ext))


def delete(file_uuid):
    with duckdb.connect('./database/metadata.duckdb') as con:
        con.execute("""
            DELETE FROM model_label WHERE model_id = ?;
        """, (file_uuid, ))
        con.execute("""
            DELETE FROM models WHERE id = ?;
        """, (file_uuid, ))


def get_cols(table, cols=('*')):
    with duckdb.connect('./database/metadata.duckdb') as con:
        result = con.execute(f"""
            SELECT {','.join(cols)} FROM {table};
        """).fetchall()
    return result

def search_all(name, labels):
    with duckdb.connect('./database/metadata.duckdb') as con:
        result = con.execute(f"""
            SELECT DISTINCT m.id, m.name, m.description, m.creator, m.license
            FROM models m
            JOIN model_label ml ON m.id = ml.model_id
            WHERE m.name LIKE '%' || ? || '%' AND ml.label_id = ANY(?);
        """, (name, labels)).fetchall()
    return result

