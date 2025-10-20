from flask import Flask, jsonify, request
from dash import Dash, html, dcc, Input, Output, State, callback_context
import json
import requests
import base64
import tempfile
from file_reader import read_chunks 
import os
from dotenv import load_dotenv

# Load .env file (if present)
load_dotenv()

# Get endpoint from env variable (fallback optional)
INGEST_ENDPOINT = os.getenv("INGEST_ENDPOINT", "https://httpbin.org/post")



server = Flask(__name__)

app = Dash(__name__, server=server, url_base_pathname='/')

app.layout = html.Div([
    html.H2("File Processor Dashboard", style={'textAlign': 'center'}),

    html.Div([
        # Left section: File Upload
        html.Div([
            html.H4("Upload File"),
            dcc.Upload(
                id='upload-file',
                children=html.Div([
                    '📁 Drag and Drop or ',
                    html.A('Select File')
                ]),
                style={
                    'width': '90%',
                    'height': '200px',
                    'lineHeight': '200px',
                    'borderWidth': '2px',
                    'borderStyle': 'dashed',
                    'borderRadius': '5px',
                    'textAlign': 'center',
                    'margin': '10px'
                },
                multiple=False
            ),
        ], style={'flex': '40%', 'padding': '20px'}),

        # Right section: JSON output
        html.Div([
            html.H4("Processed Output"),
            dcc.Textarea(
                id='output-json',
                value="Upload a file to begin.",
                style={
                    'width': '100%',
                    'height': '300px',
                    'border': '1px solid #ccc',
                    'padding': '10px',
                    'backgroundColor': '#f9f9f9',
                    'whiteSpace': 'pre-wrap',      # preserves formatting & wraps text
                    'wordWrap': 'break-word',      # breaks long words
                    'fontFamily': 'monospace',
                    'fontSize': '13px',
                    'overflowY': 'scroll'
                }
            ),
            html.Button('Ingest', id='ingest-btn', n_clicks=0,
                        style={'marginTop': '10px', 'width': '100%'}),
            html.Div(id='ingest-status', style={'marginTop': '10px', 'color': 'green'})
        ], style={'flex': '60%', 'padding': '20px'}),
    ], style={'display': 'flex', 'flexDirection': 'row'})
])


# -------------------------
# Callbacks
# -------------------------
@app.callback(
    Output('output-json', 'value'),
    Input('upload-file', 'contents'),
    State('upload-file', 'filename'),
)
def process_file(contents, filename):
    if contents is None:
        return "Upload a file to begin."

    try:
        # Decode and write to a temporary file
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{filename}") as tmp:
            tmp.write(decoded)
            tmp_path = tmp.name

        # Use your custom reader/chunker
        chunks_data = read_chunks(tmp_path, ocr=False, max_chars=1200)

        # Pretty-print the JSON for the output box
        formatted = json.dumps(chunks_data, indent=2, ensure_ascii=False)
        return formatted

    except Exception as e:
        return f"Error: {str(e)}"


@app.callback(
    Output('ingest-status', 'children'),
    Input('ingest-btn', 'n_clicks'),
    State('output-json', 'value'),
    prevent_initial_call=True
)
def send_to_endpoint(n_clicks, json_body):
    if not json_body:
        return "No data to send."

    try:
        data = json.loads(json_body)
        response = requests.post(INGEST_ENDPOINT, json=data, timeout=10)
        if response.status_code == 200:
            return "✅ Data successfully sent!"
        else:
            return f"⚠️ Failed (status {response.status_code})"
    except Exception as e:
        return f"❌ Error: {str(e)}"



@server.route('/')
def index():
    return jsonify({"message": "Flask is running. Go to /parsingstation/ for the Dash UI."})


if __name__ == '__main__':
    server.run(debug=True, host='0.0.0.0', port=8050)