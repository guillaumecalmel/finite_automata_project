// ==========================================================================
// script.js - Frontend Logic for Automata Studio
// ==========================================================================

// --- State ---
let currentAutomaton = null;
let network = null;
let currentFaId = null;

// --- DOM Elements ---
const dom = {
    faSelect: document.getElementById('fa-select'),
    detailsCard: document.getElementById('fa-details-card'),
    detAlphabet: document.getElementById('det-alphabet'),
    detStates: document.getElementById('det-states'),
    detInit: document.getElementById('det-init'),
    detFinal: document.getElementById('det-final'),
    detStatus: document.getElementById('det-status'),

    actionButtons: document.getElementById('action-buttons'),
    btnAnalyze: document.getElementById('btn-analyze'),
    btnStandardize: document.getElementById('btn-standardize'),
    btnDeterminize: document.getElementById('btn-determinize'),
    btnMinimize: document.getElementById('btn-minimize'),
    btnComplementary: document.getElementById('btn-complementary'),

    tabBtns: document.querySelectorAll('.tab-btn'),
    viewPanels: document.querySelectorAll('.view-panel'),
    graphPlaceholder: document.getElementById('graph-placeholder'),
    networkContainer: document.getElementById('network-container'),
    tableContainer: document.getElementById('table-container'),

    currentFaTitle: document.getElementById('current-fa-title'),

    wordInput: document.getElementById('word-input'),
    btnRecognize: document.getElementById('btn-recognize'),
    wordResult: document.getElementById('word-result'),

    traceOutput: document.getElementById('trace-output'),
    btnClearTrace: document.getElementById('btn-clear-trace'),

    toast: document.getElementById('toast')
};

// --- API Service ---
const api = {
    async get(url) {
        try {
            const res = await fetch(url);
            return await res.json();
        } catch (e) {
            showToast('Network error!', 'error');
            console.error(e);
            return null;
        }
    },
    async post(url, body) {
        try {
            const res = await fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body)
            });
            return await res.json();
        } catch (e) {
            showToast('Network error!', 'error');
            console.error(e);
            return null;
        }
    }
};

// --- Initialization ---
async function init() {
    setupEventListeners();
    const data = await api.get('/api/automata');
    if (data && data.length > 0) {
        dom.faSelect.innerHTML = '<option value="" disabled selected>Select an FA...</option>';
        data.forEach(fa => {
            const opt = document.createElement('option');
            opt.value = fa.id;
            opt.textContent = `FA ${fa.id.toString().padStart(2, '0')}`;
            dom.faSelect.appendChild(opt);
        });
    } else {
        dom.faSelect.innerHTML = '<option value="" disabled>No FA files found.</option>';
    }
}

function setupEventListeners() {
    // Select FA
    dom.faSelect.addEventListener('change', async (e) => {
        const id = e.target.value;
        if (!id) return;
        currentFaId = id;
        loadAutomaton(id);
    });

    // Tabs
    dom.tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            dom.tabBtns.forEach(b => b.classList.remove('active'));
            dom.viewPanels.forEach(p => p.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById(btn.dataset.target).classList.add('active');
            if (btn.dataset.target === 'graph-view' && network) {
                // Resize trick for vis.js when unhidden
                network.fit();
            }
        });
    });

    // Operations
    dom.btnAnalyze.addEventListener('click', () => runOperation('analyze'));
    dom.btnStandardize.addEventListener('click', () => runOperation('standardize', 'Standardized'));
    dom.btnDeterminize.addEventListener('click', () => runOperation('determinize', 'CDFA'));
    dom.btnMinimize.addEventListener('click', () => runOperation('minimize', 'MCDFA'));
    dom.btnComplementary.addEventListener('click', () => runOperation('complementary', 'Complementary'));

    // Recognition
    dom.btnRecognize.addEventListener('click', runRecognition);
    dom.wordInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') runRecognition();
    });

    // Clear Trace
    dom.btnClearTrace.addEventListener('click', () => {
        dom.traceOutput.innerHTML = 'System initialized. Waiting for input...';
        dom.wordResult.innerHTML = '';
        dom.wordInput.value = '';
    });
}

// --- Core Functions ---

async function loadAutomaton(id) {
    const data = await api.get(`/api/automata/${id}`);
    if (data && data.success) {
        updateCurrentAutomaton(data.automaton, `FA ${id.toString().padStart(2, '0')} (Original)`);
        dom.actionButtons.style.opacity = '1';
        dom.actionButtons.style.pointerEvents = 'all';
        dom.detailsCard.style.display = 'block';
        appendTrace(`\n>>> LOADED FA ${id} <<<\n`);
    } else {
        showToast(`Failed to load FA ${id}`, 'error');
    }
}

function updateCurrentAutomaton(fa, statusTitle) {
    currentAutomaton = fa;

    // Update Details
    dom.detAlphabet.textContent = `{${fa.alphabet.join(', ')}}`;
    dom.detStates.textContent = fa.nb_states;
    dom.detInit.textContent = fa.init_states.map(s => fa.state_labels[s] || s).join(', ');
    dom.detFinal.textContent = fa.final_states.map(s => fa.state_labels[s] || s).join(', ');
    dom.detStatus.textContent = statusTitle || 'Updated';

    dom.currentFaTitle.textContent = statusTitle || 'Current Automaton';

    // Render Visually
    renderTable(fa);
    renderGraph(fa);
}

async function runOperation(operation, newStatus) {
    if (!currentAutomaton) return;

    appendTrace(`\n--- Running [${operation.toUpperCase()}] ---\n`);

    const body = { current_automaton: currentAutomaton };
    const data = await api.post(`/api/automata/${currentFaId}/${operation}`, body);

    if (data) {
        if (data.trace) appendTrace(data.trace);

        if (data.success) {
            if (operation === 'analyze') {
                const res = data.result.analysis;
                showToast(`Analysis complete`, 'success');
                // Could update UI to show D, C, S badges
            } else if (data.automaton) {
                updateCurrentAutomaton(data.automaton, newStatus);
                showToast(`Operation ${operation} successful`, 'success');
            }
        } else {
            showToast(`Error: ${data.error}`, 'error');
            appendTrace(`\n[ERROR]: ${data.error}\n`);
        }
    }
}

async function runRecognition() {
    if (!currentAutomaton) return;
    const word = dom.wordInput.value.trim();

    appendTrace(`\n--- Testing Word: "${word}" ---\n`);

    const body = { current_automaton: currentAutomaton, word: word };
    const data = await api.post(`/api/automata/${currentFaId}/recognize`, body);

    if (data) {
        if (data.trace) appendTrace(data.trace);

        if (data.success) {
            const acc = data.result.accepted;
            if (acc) {
                dom.wordResult.innerHTML = `<span class="result-accepted"><i class="ph-fill ph-check-circle"></i> ACCEPTED</span>`;
                showToast('Word Accepted!', 'success');
            } else {
                dom.wordResult.innerHTML = `<span class="result-rejected"><i class="ph-fill ph-x-circle"></i> REJECTED</span>`;
                showToast('Word Rejected', 'error');
            }
        } else {
            dom.wordResult.innerHTML = `<span class="result-rejected">Error</span>`;
            showToast(data.error || 'Recognition failed', 'error');
        }
    }
}

function appendTrace(text) {
    dom.traceOutput.appendChild(document.createTextNode(text));
    dom.traceOutput.scrollTop = dom.traceOutput.scrollHeight;
}

function showToast(msg, type = 'success') {
    dom.toast.textContent = msg;
    dom.toast.className = `toast show ${type}`;
    setTimeout(() => {
        dom.toast.classList.remove('show');
    }, 3000);
}

// --- Renderers ---

function getLabel(fa, state) {
    return fa.state_labels && fa.state_labels[state] !== undefined
        ? fa.state_labels[state]
        : state.toString();
}

function renderTable(fa) {
    let columns = [...fa.alphabet];
    // Check if epsilon transitions exist
    const hasEpsilon = fa.transitions.some(t => t.symbol === '*');
    if (hasEpsilon && !columns.includes('*')) columns.push('*');

    let html = `<table class="transition-table">
        <thead>
            <tr>
                <th></th>
                <th>State</th>
                ${columns.map(sym => `<th>${sym}</th>`).join('')}
            </tr>
        </thead>
        <tbody>`;

    for (let s = 0; s < fa.nb_states; s++) {
        const isInit = fa.init_states.includes(s);
        const isFinal = fa.final_states.includes(s);

        let marker = '';
        if (isInit && isFinal) marker = '<span class="state-marker state-both"><i class="ph-bold ph-arrows-left-right"></i></span>';
        else if (isInit) marker = '<span class="state-marker state-init"><i class="ph-bold ph-arrow-right"></i></span>';
        else if (isFinal) marker = '<span class="state-marker state-final"><i class="ph-bold ph-arrow-left"></i></span>';

        html += `<tr>
            <td>${marker}</td>
            <td><strong>${getLabel(fa, s)}</strong></td>`;

        columns.forEach(sym => {
            const targets = fa.transitions
                .filter(t => t.source === s && t.symbol === sym)
                .map(t => getLabel(fa, t.target));

            if (targets.length > 0) {
                // distinct arrays
                const uniqueTargets = [...new Set(targets)].sort();
                html += `<td>${uniqueTargets.join(', ')}</td>`;
            } else {
                html += `<td class="cell-empty">--</td>`;
            }
        });

        html += `</tr>`;
    }

    html += `</tbody></table>`;
    dom.tableContainer.innerHTML = html;
}

function renderGraph(fa) {
    dom.graphPlaceholder.style.display = 'none';

    // Nodes
    const nodesArray = [];
    for (let s = 0; s < fa.nb_states; s++) {
        const isInit = fa.init_states.includes(s);
        const isFinal = fa.final_states.includes(s);

        let color = { background: '#1e293b', border: '#475569' };
        let borderWidth = 2;
        let shape = 'circle';
        let fontColor = '#f8fafc';

        // Double circle for final
        if (isFinal) {
            borderWidth = 4;
            color.border = getComputedStyle(document.documentElement).getPropertyValue('--accent-purple').trim();
        }

        if (isInit) {
            color.background = getComputedStyle(document.documentElement).getPropertyValue('--bg-glass').trim();
            color.border = getComputedStyle(document.documentElement).getPropertyValue('--accent-cyan').trim();
        }

        if (getLabel(fa, s) === "SINK") {
            color.background = '#450a0a';
            color.border = '#ef4444';
            fontColor = '#fca5a5';
        }

        nodesArray.push({
            id: s,
            label: getLabel(fa, s),
            shape: shape,
            color: color,
            borderWidth: borderWidth,
            font: { color: fontColor, face: 'Fira Code' }
        });
    }

    // Add invisible start node for initial states arrows if possible, or just style them
    // edges
    const edgesMap = {}; // map "src-tgt" -> array of symbols

    fa.transitions.forEach(t => {
        const key = `${t.source}-${t.target}`;
        if (!edgesMap[key]) edgesMap[key] = [];
        if (!edgesMap[key].includes(t.symbol)) {
            edgesMap[key].push(t.symbol);
        }
    });

    const edgesArray = [];

    // Add fake edges for initial states arrows
    fa.init_states.forEach(s => {
        nodesArray.push({
            id: `start_${s}`,
            label: 'START',
            shape: 'text',
            font: { color: getComputedStyle(document.documentElement).getPropertyValue('--accent-cyan').trim() }
        });
        edgesArray.push({
            from: `start_${s}`,
            to: s,
            arrows: 'to',
            color: { color: getComputedStyle(document.documentElement).getPropertyValue('--accent-cyan').trim() },
            dashes: true
        });
    });

    Object.keys(edgesMap).forEach(key => {
        const [src, tgt] = key.split('-');
        const symbols = edgesMap[key].sort().join(', ');
        const isSelfLoop = src === tgt;

        edgesArray.push({
            from: parseInt(src),
            to: parseInt(tgt),
            label: symbols,
            arrows: 'to',
            font: { align: 'top', color: '#94a3b8', background: '#0f172a', face: 'Fira Code' },
            color: { color: '#64748b', highlight: '#06b6d4' },
            smooth: { type: isSelfLoop ? 'discrete' : 'curvedCW', roundness: isSelfLoop ? 1.0 : 0.2 }
        });
    });

    const container = dom.networkContainer;
    const data = {
        nodes: new vis.DataSet(nodesArray),
        edges: new vis.DataSet(edgesArray)
    };
    const options = {
        physics: {
            barnesHut: { gravitationalConstant: -3000, centralGravity: 0.3, springLength: 150 },
            stabilization: { iterations: 150 }
        },
        interaction: { hover: true }
    };

    if (network) {
        network.destroy();
    }
    network = new vis.Network(container, data, options);
}

// Start
document.addEventListener('DOMContentLoaded', init);
