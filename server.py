import os
import sys
import json
import io
import contextlib
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

# Import functions from the project
from automaton import read_automaton, Automaton
from analysis import full_analysis, is_deterministic, is_complete, is_standard
from operations import standardize, complete, determinize, minimize
from recognition import recognize_word, complementary

AUTOMATA_FOLDER = "automata"

def serialize_fa(fa):
    """Serialize an Automaton object to a JSON-friendly dictionary."""
    if not fa: return None
    transitions = []
    for (src, sym), tgts in fa.transitions.items():
        for t in tgts:
            transitions.append({"source": src, "symbol": sym, "target": t})
            
    return {
        "number": fa.number,
        "nb_symbols": fa.nb_symbols,
        "alphabet": fa.alphabet,
        "nb_states": fa.nb_states,
        "init_states": fa.init_states,
        "final_states": fa.final_states,
        "transitions": transitions,
        "state_labels": fa.state_labels
    }

class AutomataAPIHandler(SimpleHTTPRequestHandler):
    
    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        # Allow CORS if needed, but we run locally
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        # API: List all automata
        if path == '/api/automata':
            files = []
            if os.path.exists(AUTOMATA_FOLDER):
                files = sorted([f for f in os.listdir(AUTOMATA_FOLDER) if f.endswith('.txt')])
            
            data = [{"id": int(f.replace('fa', '').replace('.txt', '')), "name": f} for f in files]
            self._send_json(data)
            return

        # API: Get specific automaton by ID
        if path.startswith('/api/automata/'):
            try:
                fa_id = int(path.split('/')[-1])
                filename = os.path.join(AUTOMATA_FOLDER, f"fa{fa_id:02d}.txt")
                fa = read_automaton(filename, number=fa_id)
                if fa:
                    self._send_json({"success": True, "automaton": serialize_fa(fa)})
                else:
                    self._send_json({"success": False, "error": "Automaton not found"}, status=404)
            except ValueError:
                self._send_json({"success": False, "error": "Invalid ID"}, status=400)
            return

        # Default: Serve static files (index.html, style.css, script.js)
        # We override directory serving to return index.html
        if path == '/':
            self.path = '/index.html'
        
        # Call the parent method to serve the file
        super().do_GET()

    def do_POST(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        parts = path.split('/')

        # Ensure it's an API route /api/automata/<id>/<operation>
        if len(parts) >= 5 and parts[1] == 'api' and parts[2] == 'automata':
            try:
                fa_id = int(parts[3])
                operation = parts[4]
                
                # Load the automaton
                filename = os.path.join(AUTOMATA_FOLDER, f"fa{fa_id:02d}.txt")
                fa = read_automaton(filename, number=fa_id)
                
                if not fa:
                    self._send_json({"success": False, "error": "Automaton not found"}, status=404)
                    return
                
                # Read JSON body if present (for word recognition or passing the current FA state)
                content_length = int(self.headers.get('Content-Length', 0))
                body = {}
                if content_length > 0:
                    post_data = self.rfile.read(content_length)
                    body = json.loads(post_data.decode('utf-8'))

                # We can optionally accept a serialized automaton in the body to chain operations!
                # If the UI sends "current_automaton", we should reconstruct it instead of reading from file.
                if "current_automaton" in body:
                    # Reconstruct FA from JSON
                    ca = body["current_automaton"]
                    fa = Automaton()
                    fa.number = ca.get("number")
                    fa.nb_symbols = ca.get("nb_symbols")
                    fa.alphabet = ca.get("alphabet")
                    fa.nb_states = ca.get("nb_states")
                    fa.init_states = ca.get("init_states")
                    fa.final_states = ca.get("final_states")
                    fa.state_labels = {int(k): v for k, v in ca.get("state_labels", {}).items()}
                    for t in ca.get("transitions", []):
                        fa.add_transition(t["source"], t["symbol"], t["target"])

                # Capture stdout
                f = io.StringIO()
                result_data = {}
                new_fa = None
                
                with contextlib.redirect_stdout(f):
                    try:
                        if operation == 'analyze':
                            res = full_analysis(fa)
                            result_data = {"analysis": res}
                        
                        elif operation == 'standardize':
                            new_fa = standardize(fa)
                            
                        elif operation == 'determinize':
                            # Check rule: cannot determinize a DFA
                            if is_deterministic(fa, verbose=False):
                                if is_complete(fa, verbose=False):
                                    print("  Error: This FA is already a complete DFA.")
                                    new_fa = fa
                                else:
                                    print("  FA is a DFA but incomplete. Completing...")
                                    new_fa = complete(fa)
                            else:
                                new_fa = determinize(fa)
                                
                        elif operation == 'minimize':
                            # Check rule: must be CDFA
                            det = is_deterministic(fa, verbose=False)
                            comp = is_complete(fa, verbose=False) if det else False
                            if not (det and comp):
                                print("  Error: You must provide a complete DFA to minimize.")
                            else:
                                new_fa = minimize(fa)
                                
                        elif operation == 'complementary':
                            det = is_deterministic(fa, verbose=False)
                            comp = is_complete(fa, verbose=False) if det else False
                            if not (det and comp):
                                print("  Error: You must provide a complete DFA for complementary.")
                            else:
                                new_fa = complementary(fa)
                                
                        elif operation == 'recognize':
                            word = body.get("word", "")
                            # Check rule: must be CDFA
                            det = is_deterministic(fa, verbose=False)
                            comp = is_complete(fa, verbose=False) if det else False
                            if not (det and comp):
                                print("  Error: Word recognition requires a complete DFA.")
                            else:
                                accepted = recognize_word(word, fa)
                                result_data = {"accepted": accepted}
                        else:
                            self._send_json({"success": False, "error": "Unknown operation"}, status=400)
                            return
                            
                    except Exception as e:
                        print(f"Exception during {operation}: {str(e)}")
                        self._send_json({"success": False, "error": str(e), "trace": f.getvalue()})
                        return

                output = f.getvalue()
                response = {
                    "success": True,
                    "trace": output,
                    "result": result_data
                }
                
                if new_fa:
                    response["automaton"] = serialize_fa(new_fa)
                    
                self._send_json(response)
                
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, status=500)
            return
            
        self._send_json({"success": False, "error": "Not Found"}, status=404)

if __name__ == '__main__':
    PORT = 8000
    server_address = ('', PORT)
    httpd = HTTPServer(server_address, AutomataAPIHandler)
    print(f"Starting server on http://localhost:{PORT}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    httpd.server_close()
    print("Server stopped.")
