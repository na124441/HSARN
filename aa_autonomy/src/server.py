from flask import Flask, render_template, request, jsonify
import os
import subprocess
import json

app = Flask(__name__, template_folder=os.path.abspath('D:/HSARN/hsarn_inputv1/aa_autonomy/'), static_folder=os.path.abspath('D:/HSARN/hsarn_inputv1/aa_autonomy/'))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/evaluate')
def evaluate():
    # Get parameters from the request
    risk = request.args.get('risk', type=float)
    confidence = request.args.get('confidence', type=float)
    disaster = request.args.get('disaster', 'default_disaster') # default value
    
    # Build the command to execute the CLI
    command = [
        'python', '-m', 'src.cli', 'evaluate',
        '--disaster', disaster
    ]
    if risk is not None:
        command.extend(['--risk', str(risk)])
    if confidence is not None:
        command.extend(['--confidence', str(confidence)])

    # Execute the command
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            cwd='D:/HSARN/hsarn_inputv1/aa_autonomy'
        )
        # For now, just return the raw output
        return jsonify({'output': result.stdout})
    except subprocess.CalledProcessError as e:
        return jsonify({'error': e.stderr}), 500

if __name__ == '__main__':
    app.run(debug=True)
