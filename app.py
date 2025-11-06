from flask import Flask, jsonify, request
from dash import Dash, html, dcc, Input, Output, State, callback_context
import json
import requests
import base64
import tempfile
from file_reader import read_chunks 
import os
from dotenv import load_dotenv
from store import get_conn   

# Load .env file (if present)
load_dotenv()

# Get endpoint from env variable (fallback optional)
INGEST_ENDPOINT = os.getenv("INGEST_ENDPOINT", "https://httpbin.org/post")



server = Flask(__name__)

app = Dash(__name__, server=server, url_base_pathname='/')

app.layout = html.Div([
    html.H2("Parse Station", style={'textAlign': 'center'}),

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
            dcc.Loading(
                dcc.Dropdown(id='domain', placeholder="Loading options..."),
                type="circle"
                ),
                # --- Modal container ---
            html.Div(
                id='modal',
                children=[
                    html.Div(
                        children=[
                            html.H4("Create New Domain"),
                            dcc.Input(
                                id='new-domain-name',
                                type='text',
                                placeholder='Enter new domain name',
                                style={'width': '100%', 'marginBottom': '10px'}
                            ),
                            dcc.Input(
                                id='new-domain-description',
                                type='text',
                                placeholder='Enter new domain description',
                                style={'width': '100%', 'marginBottom': '10px'}
                            ),
                            html.Button('Create', id='create-domain-btn', n_clicks=0),
                            html.Button('Cancel', id='close-modal-btn', style={'marginLeft': '10px'})
                        ],
                        style={
                            'backgroundColor': 'white',
                            'padding': '20px',
                            'borderRadius': '8px',
                            'width': '400px',
                            'textAlign': 'center'
                        }
                    )
                ],
                style={
                    'position': 'fixed',
                    'top': 0,
                    'left': 0,
                    'width': '100%',
                    'height': '100%',
                    'display': 'none',  # hidden by default
                    'alignItems': 'center',
                    'justifyContent': 'center',
                    'backgroundColor': 'rgba(0,0,0,0.5)',
                    'zIndex': 9999
                }
            ),
            html.Button('Process', id='process-btn', n_clicks=0,
                style={'marginTop': '10px', 'width': '100%'}),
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
    State('upload-file', 'contents'),
    State('upload-file', 'filename'),
    State('domain','value'),
    Input('process-btn','n_clicks'),
    prevent_initial_call=True
)
def process_file(contents, filename,domain,clicks):
    if any(x is None for x in [contents,domain]):
        return "Upload a file and select a domain to begin."

    try:
        print(type(json.loads(domain)))
        # Decode and write to a temporary file
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{filename}") as tmp:
            tmp.write(decoded)
            tmp_path = tmp.name

        # Use your custom reader/chunker
        chunks_data = read_chunks(json.loads(domain),tmp_path,filename, ocr=False, max_chars=1200)
        # print(chunks_data)

        # Pretty-print the JSON for the output box
        formatted = json.dumps(chunks_data, indent=2, ensure_ascii=False)
        # print(formatted)
        return formatted

    except Exception as e:
        return f"Error: {str(e)}"

@app.callback(
    Output('domain', 'options'),
    Input('domain', 'id')  # dummy trigger on load
)
def load_dropdown(_):
    try:
        print('hi')
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute('select 1')
                cur.execute("SELECT domain_name,description FROM domains")
                rows = cur.fetchall()
                # print(f"✅ Connection successful. Server time: {rows}")
        # convert to dash dropdown format
                op = [{'label': row['domain_name'], 'value': json.dumps(row)} for row in rows]
                print(op)
                op.append({'label': 'Create New Domaon','value':'__new__'})
        return op
    except Exception as e:
        print("DB error:", e)
        return []

@app.callback(
    Output('modal', 'style'),
    Input('domain', 'value'),
    State('modal', 'style')
)
def toggle_modal(selected_value, style):
    if selected_value == '__new__':
        # show modal
        style['display'] = 'flex'
    else:
        # hide modal
        style['display'] = 'none'
    return style

@app.callback(
    Output('modal', 'style', allow_duplicate=True),
    Input('close-modal-btn', 'n_clicks'),
    State('modal', 'style'),
    prevent_initial_call=True
)
def close_modal(n_clicks, style):
    style['display'] = 'none'
    return style

@app.callback(
    Output('modal', 'style', allow_duplicate=True),
    Output('domain','options', allow_duplicate=True),
    Output('domain','value'),
    Input('create-domain-btn', 'n_clicks'),
    State('modal', 'style'),
    State('domain', 'options'),
    State('new-domain-name', 'value'),
    State('new-domain-description', 'value'),
    prevent_initial_call=True
)
def create_domain(n_clicks, style,options,newDomain,description):
    new_op = {'label': newDomain,'value': json.dumps({"domain_name": newDomain, "description": description})}
    options.append(new_op)
    style['display'] = 'none'
    return style,options,newDomain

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
        response = requests.post(INGEST_ENDPOINT, json=data, timeout=20)
        if response.status_code == 200:
            return "✅ Data successfully sent!"
        else:
            return f"⚠️ Failed (status {response.status_code})"
    except Exception as e:
        return f"❌ Error: {str(e)}"



@server.route('/')
def index():
    return jsonify({"message": "Flask is running. Go to / for the Dash UI."})


if __name__ == '__main__':
    server.run(debug=True, host='0.0.0.0', port=8050)