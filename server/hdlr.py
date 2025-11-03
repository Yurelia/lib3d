from flask import Flask, jsonify, redirect, render_template, request, url_for
import os

from .data import data_get_cols,data_search


app = Flask(__name__,
            template_folder='../webpage/html',
            static_folder='../webpage/static')


def hdlr_init():
    app.run(host='0.0.0.0', port=5000, debug=True)


@app.route('/')
def hdlr_default():
    return redirect('/p/models')


@app.route('/p/models')
def hdlr_p_models():
    return render_template('models.html')


@app.route('/p/upload')
def hdlr_p_upload():
    return render_template('upload.html')


@app.route('/r/get_labels', methods=['GET'])
def hdlr_r_get_labels():
    col = ['id', 'text']
    result = [dict(zip(col, row)) for row in data_get_cols('labels', col)]
    return jsonify(result)


@app.route('/r/search_models', methods=['POST'])
def hdlr_r_search_models():
    selected_labels = request.json.get('selected_labels', [])
    search_query = request.json.get('search_query', [])
    
    a = [row[0] for row in data_get_cols('labels')]
    selected_labels = [row[0] for row in data_get_cols('labels')] \
        if not selected_labels else list(map(int, selected_labels))
    search = data_search(search_query, selected_labels)
    return jsonify(search)
