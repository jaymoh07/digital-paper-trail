from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from parser import parse_history
from scorer import calculate_score
import traceback

app = Flask(__name__)
CORS(app)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/parse', methods=['POST'])
def parse():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded.'}), 400
    f = request.files['file']
    try:
        content = f.read().decode('utf-8', errors='replace')
        parsed = parse_history(f.filename, content)
        if 'error' in parsed:
            return jsonify(parsed), 422
        score_data = calculate_score(parsed)
        return jsonify({**parsed, 'scoring': score_data})
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)