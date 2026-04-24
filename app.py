from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from parser import parse_history
from scorer import calculate_score
from profiler import generate_profile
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
        profile = generate_profile(parsed, score_data)
        return jsonify({**parsed, 'scoring': score_data, 'ai_profile': profile})
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)