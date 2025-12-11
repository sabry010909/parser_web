from flask import Flask, render_template, request, send_file
import os
from scanner_utils import tokenize_input
from my_parser import run_parser

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
OUTPUT_FILE = "output_tokens.txt"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def save_output(tokens):
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for token, ttype in tokens:
            f.write(f"{token} -> {ttype}\n")


@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    table = None
    parse_result = None
    parse_tree = None

    if request.method == 'POST':
        if 'file' in request.files and request.files['file'].filename != '':
            uploaded_file = request.files['file']
            filepath = os.path.join(UPLOAD_FOLDER, uploaded_file.filename)
            uploaded_file.save(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                user_input = f.read()
        else:
            user_input = request.form.get('text', '')

        tokens, symbol_table = tokenize_input(user_input)
        result = tokens
        table = symbol_table
        save_output(tokens)

        if 'run_parser' in request.form:
            parse_result, parse_tree, _, _ = run_parser(user_input)

    return render_template('index.html', result=result, table=table,
                           parse_result=parse_result, parse_tree=parse_tree)


@app.route('/download')
def download():
    return send_file(OUTPUT_FILE, as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True)
