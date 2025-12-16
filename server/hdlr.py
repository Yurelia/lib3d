from flask import Flask, jsonify, redirect, render_template, request, url_for
from jsonschema import validate, ValidationError
import hashlib
import json
import os
import uuid
from . import data


app = Flask(__name__,
            template_folder='../webpage/html',
            static_folder='../webpage/static')


def init_hdlr():
    app.run(host='0.0.0.0', port=5000, debug=True)


@app.route('/')
def default():
    return redirect('/p/home')


@app.route('/p/home')
def p_home():
    return render_template('home.html')


@app.route('/p/upload')
def p_upload():
    return render_template('upload.html')


@app.route('/r/get_labels', methods=['GET'])
def hdlr_r_get_labels():
    col = ['id', 'text']
    result = [dict(zip(col, row)) for row in data.get_cols('labels', col)]
    return jsonify(result)


@app.route('/r/search_all', methods=['POST'])
def r_search_all():
    selected_labels = request.json.get('selected_labels', [])
    search_query = request.json.get('search_query', [])
    
    a = [row[0] for row in data.get_cols('labels')]
    selected_labels = [row[0] for row in data.get_cols('labels')] \
        if not selected_labels else list(map(int, selected_labels))
    results = data.search_all(search_query, selected_labels)
    return jsonify(results)


@app.route('/r/upload_models', methods=['POST'])
def r_upload_models():
    file, meta = request.files.get('file'), json.loads(request.form.get('meta'))

    if file is None:
        return 'No model file uploaded!'

    file_hash = hashlib.sha256(file.read()).hexdigest()
    file_uuid = uuid.uuid5(uuid.NAMESPACE_URL, file_hash).hex
    if data.search_one(file_uuid):
        return 'Model already exists! ID: ' + file_uuid

    with open('./server/model.schema.json') as f:
        schema = json.load(f)
    try:
        validate(meta, schema)
    except ValidationError as e:
        return e.json_path[2:] + ' not valid!'

    data.create(file_uuid, file, meta)
    return 'Model successfully added to the library! ID: ' + file_uuid


@app.route('/r/delete', methods=['POST'])
def r_delete():
    file_uuid = request.json.get('id')
    data.delete(file_uuid)
    return ''
