/**
 * CritiPath Dashboard Application Controller
 * -------------------------------------------
 * Coordinates multi-environment state (Campus, Hospital, Mall), UI navigation,
 * SVG rendering, versioned localStorage persistence, and real C++ engine integration.
 */

const DEFAULT_ENVIRONMENTS = {
  campus: {
    id: 'campus',
    name: 'Campus Demo',
    nodes: [
      { id: 0, label: 'Main_Gate', x: 100, y: 200, isTarget: false, isEntrance: true },
      { id: 1, label: 'Admin', x: 280, y: 210, isTarget: false, isEntrance: false },
      { id: 2, label: 'Library', x: 480, y: 210, isTarget: false, isEntrance: false },
      { id: 3, label: 'Canteen', x: 520, y: 80, isTarget: true, isEntrance: false },
      { id: 4, label: 'Auditorium', x: 350, y: 320, isTarget: false, isEntrance: false },
      { id: 5, label: 'Lab_A', x: 700, y: 200, isTarget: true, isEntrance: false },
      { id: 6, label: 'Lab_B', x: 600, y: 320, isTarget: false, isEntrance: false },
      { id: 7, label: 'Parking', x: 300, y: 80, isTarget: false, isEntrance: false }
    ],
    edges: [
      { from: 0, to: 7, cost: 50, directed: 0, blocked: false },
      { from: 0, to: 1, cost: 70, directed: 0, blocked: false },
      { from: 1, to: 7, cost: 40, directed: 0, blocked: false },
      { from: 1, to: 2, cost: 75, directed: 0, blocked: false },
      { from: 1, to: 4, cost: 90, directed: 0, blocked: false },
      { from: 7, to: 3, cost: 60, directed: 0, blocked: false },
      { from: 3, to: 2, cost: 50, directed: 0, blocked: false },
      { from: 3, to: 5, cost: 80, directed: 0, blocked: false },
      { from: 2, to: 5, cost: 120, directed: 0, blocked: true },
      { from: 2, to: 6, cost: 100, directed: 0, blocked: false },
      { from: 4, to: 6, cost: 60, directed: 0, blocked: false }
    ]
  },
  hospital: {
    id: 'hospital',
    name: 'Hospital Demo',
    nodes: [
      { id: 0, label: 'Main_Entrance', x: 80, y: 190, isTarget: false, isEntrance: true },
      { id: 1, label: 'Reception', x: 220, y: 190, isTarget: false, isEntrance: false },
      { id: 2, label: 'Waiting_Area', x: 220, y: 80, isTarget: false, isEntrance: false },
      { id: 3, label: 'OPD', x: 390, y: 80, isTarget: false, isEntrance: false },
      { id: 4, label: 'Emergency_Dept', x: 390, y: 190, isTarget: true, isEntrance: false },
      { id: 5, label: 'Pharmacy', x: 220, y: 310, isTarget: true, isEntrance: false },
      { id: 6, label: 'Diagnostics', x: 550, y: 80, isTarget: false, isEntrance: false },
      { id: 7, label: 'Ward', x: 700, y: 130, isTarget: false, isEntrance: false },
      { id: 8, label: 'Lift_Lobby', x: 550, y: 260, isTarget: false, isEntrance: false },
      { id: 9, label: 'Cafeteria', x: 390, y: 310, isTarget: false, isEntrance: false }
    ],
    edges: [
      { from: 0, to: 1, cost: 15, directed: 0, blocked: false },
      { from: 1, to: 2, cost: 10, directed: 0, blocked: false },
      { from: 2, to: 3, cost: 15, directed: 0, blocked: false },
      { from: 1, to: 4, cost: 25, directed: 0, blocked: false },
      { from: 1, to: 5, cost: 20, directed: 0, blocked: false },
      { from: 3, to: 6, cost: 20, directed: 0, blocked: false },
      { from: 6, to: 7, cost: 25, directed: 0, blocked: false },
      { from: 7, to: 8, cost: 10, directed: 0, blocked: false },
      { from: 1, to: 8, cost: 30, directed: 0, blocked: false },
      { from: 8, to: 9, cost: 20, directed: 0, blocked: false },
      { from: 5, to: 9, cost: 25, directed: 0, blocked: false },
      { from: 4, to: 6, cost: 15, directed: 0, blocked: false }
    ]
  },
  mall: {
    id: 'mall',
    name: 'Mall Demo',
    nodes: [
      { id: 0, label: 'Main_Entrance', x: 90, y: 120, isTarget: false, isEntrance: true },
      { id: 1, label: 'Info_Desk', x: 220, y: 120, isTarget: false, isEntrance: false },
      { id: 2, label: 'Central_Atrium', x: 350, y: 180, isTarget: false, isEntrance: false },
      { id: 3, label: 'Fashion_Store', x: 480, y: 80, isTarget: false, isEntrance: false },
      { id: 4, label: 'Electronics', x: 480, y: 290, isTarget: false, isEntrance: false },
      { id: 5, label: 'Supermarket', x: 220, y: 270, isTarget: false, isEntrance: false },
      { id: 6, label: 'Food_Court', x: 605, y: 130, isTarget: true, isEntrance: false },
      { id: 7, label: 'Cinema', x: 715, y: 200, isTarget: false, isEntrance: false },
      { id: 8, label: 'Lift_Lobby', x: 480, y: 185, isTarget: false, isEntrance: false },
      { id: 9, label: 'Parking_Entrance', x: 90, y: 270, isTarget: true, isEntrance: false }
    ],
    edges: [
      { from: 0, to: 1, cost: 15, directed: 0, blocked: false },
      { from: 1, to: 2, cost: 15, directed: 0, blocked: false },
      { from: 2, to: 3, cost: 20, directed: 0, blocked: false },
      { from: 2, to: 4, cost: 25, directed: 0, blocked: false },
      { from: 2, to: 5, cost: 30, directed: 0, blocked: false },
      { from: 2, to: 8, cost: 15, directed: 0, blocked: false },
      { from: 8, to: 6, cost: 25, directed: 0, blocked: false },
      { from: 6, to: 7, cost: 20, directed: 0, blocked: false },
      { from: 4, to: 7, cost: 35, directed: 0, blocked: false },
      { from: 5, to: 9, cost: 25, directed: 0, blocked: false },
      { from: 9, to: 0, cost: 40, directed: 0, blocked: false },
      { from: 3, to: 6, cost: 30, directed: 0, blocked: false }
    ]
  }
};

const STORAGE_PREFIX = 'critipath_env_';
const ACTIVE_ENV_KEY = 'critipath_active_env_v1';

class CritiPathApp {
  constructor() {
    this.currentEnv = 'campus';
    this.currentView = 'route';

    // Three fully independent GraphEditor instances
    this.environments = {
      campus: new GraphEditor('campus', 'Campus Demo'),
      hospital: new GraphEditor('hospital', 'Hospital Demo'),
      mall: new GraphEditor('mall', 'Mall Demo')
    };

    // Attach persistence callback to each environment
    Object.keys(this.environments).forEach(key => {
      this.environments[key].onStateChange = () => this.saveEnvironment(key);
    });

    this.api = new ApiClient();
    this.view = null;

    this.selectedId = null;
    this.startId = null;
    this.destId = null;

    this.activeResult = null; // { command, parsed, graphVersion, envKey, isStale, execMs }
    this.currentResTab = 'multi';
    this.stressHighlight = null; // { nodes: [], edges: [] }
    this.previewRec = null; // { from, to, cost }
    this.engineConnected = false;

    this.init();
  }

  get editor() {
    return this.environments[this.currentEnv] || this.environments.campus;
  }

  async init() {
    this.initGraphView();
    this.bindEvents();

    // 1. Restore all environments from localStorage or initialize defaults
    this.initAllEnvironments();

    // 2. Restore active environment selection
    let savedEnv = 'campus';
    try {
      const stored = localStorage.getItem(ACTIVE_ENV_KEY);
      if (stored && this.environments[stored]) {
        savedEnv = stored;
      }
    } catch (e) {}

    this.currentEnv = savedEnv;
    this.updateEnvNavState();

    // 3. Set default start & dest if not set
    if (this.editor.nodes.length >= 2) {
      this.startId = 0;
      this.destId = Math.min(2, this.editor.nodes.length - 1);
    }

    this.refreshAll();
    this.view.fitView(this.editor.nodes);

    await this.checkEngineStatus();

    // Periodic heartbeat to verify engine connectivity truthfully
    setInterval(() => this.checkEngineStatus(), 6000);
  }

  $(id) {
    return document.getElementById(id);
  }

  initGraphView() {
    const svgEl = this.$('graph-svg');
    this.view = new GraphView(svgEl, {
      onSelect: (id) => this.handleNodeSelect(id),
      onMove: (id, x, y) => {
        this.editor.setPosition(id, x, y);
        this.renderGraph();
      }
    });
  }

  initAllEnvironments() {
    ['campus', 'hospital', 'mall'].forEach(envKey => {
      this.loadEnvironment(envKey);
    });
  }

  loadEnvironment(envKey) {
    const editor = this.environments[envKey];
    const storageKey = `${STORAGE_PREFIX}${envKey}_v1`;
    let loaded = false;

    try {
      const raw = localStorage.getItem(storageKey);
      if (raw) {
        const parsed = JSON.parse(raw);
        editor.deserializeState(parsed);
        const def = DEFAULT_ENVIRONMENTS[envKey];
        if (editor.nodes.every(n => n.isEntrance === undefined)) {
          editor.nodes.forEach(n => {
            const defNode = def && def.nodes.find(dn => dn.id === n.id && dn.label === n.label);
            n.isEntrance = defNode ? !!defNode.isEntrance : (n.id === 0);
          });
        }
        loaded = true;
      }
    } catch (err) {
      console.warn(`Could not restore localStorage for ${envKey}, loading default`, err);
    }

    if (!loaded) {
      const def = DEFAULT_ENVIRONMENTS[envKey] || DEFAULT_ENVIRONMENTS.campus;
      editor.load(def.nodes, def.edges, def.name, false);
      this.saveEnvironment(envKey);
    }
  }

  saveEnvironment(envKey) {
    try {
      const editor = this.environments[envKey];
      if (editor) {
        const storageKey = `${STORAGE_PREFIX}${envKey}_v1`;
        localStorage.setItem(storageKey, JSON.stringify(editor.serializeState()));
      }
    } catch (err) {
      console.warn(`Failed to persist ${envKey} to localStorage`, err);
    }
  }

  switchEnvironment(envKey) {
    if (!this.environments[envKey] || envKey === this.currentEnv) return;

    this.currentEnv = envKey;
    try {
      localStorage.setItem(ACTIVE_ENV_KEY, envKey);
    } catch (e) {}

    this.updateEnvNavState();

    // Clear transient selections & stale results to protect view integrity
    this.selectedId = null;
    this.activeResult = null;
    this.stressHighlight = null;
    this.previewRec = null;

    // Reset analysis result panels
    const routeContainer = this.$('route-result-container');
    if (routeContainer) {
      routeContainer.innerHTML = '<p class="hint-text">Select parameters and click "Find Route" to execute analysis on the C++ engine.</p>';
    }
    const netContainer = this.$('network-result-container');
    if (netContainer) {
      netContainer.innerHTML = '<p class="hint-text">Choose an analysis to run on the network.</p>';
    }
    const multiContainer = this.$('multi-result-container');
    if (multiContainer) {
      multiContainer.innerHTML = '<p class="hint-text">Select one or more failed nodes/edges to simulate concurrent infrastructure failures.</p>';
    }
    const stressContainer = this.$('stress-result-container');
    if (stressContainer) {
      stressContainer.innerHTML = '<p class="hint-text">Click "Run Stress Test" to compute resilience metrics and degradation curves.</p>';
    }
    const preventContainer = this.$('prevent-result-container');
    if (preventContainer) {
      preventContainer.innerHTML = '<p class="hint-text">Generate recommendations to preview and apply structural upgrades directly to the graph.</p>';
    }

    // Set intelligent default start & dest for the newly active environment
    if (this.editor.nodes.length >= 2) {
      this.startId = 0;
      this.destId = Math.min(2, this.editor.nodes.length - 1);
    } else {
      this.startId = null;
      this.destId = null;
    }

    this.refreshAll();
    this.view.fitView(this.editor.nodes);
  }

  updateEnvNavState() {
    document.querySelectorAll('.sidebar-env-list .env-item').forEach(item => {
      item.classList.toggle('active', item.dataset.env === this.currentEnv);
    });
    const chip = this.$('graph-name-chip');
    if (chip) {
      chip.textContent = this.editor.name;
    }
  }

  bindEvents() {
    // 1. Sidebar Environment Selection
    document.querySelectorAll('.sidebar-env-list .env-item').forEach(item => {
      item.addEventListener('click', () => {
        const env = item.dataset.env;
        this.switchEnvironment(env);
      });
      item.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          this.switchEnvironment(item.dataset.env);
        }
      });
    });

    // 2. Sidebar Navigation (Page switching)
    document.querySelectorAll('.sidebar-nav .nav-item').forEach(item => {
      item.addEventListener('click', () => {
        const view = item.dataset.view;
        this.switchView(view);
      });
      item.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          this.switchView(item.dataset.view);
        }
      });
    });

    // 3. Consolidated Graph Workspace Controls
    this.$('btn-fit-view').addEventListener('click', () => {
      this.view.fitView(this.editor.nodes);
    });
    this.$('zoom-in').addEventListener('click', () => this.view.zoom(0.85));
    this.$('zoom-out').addEventListener('click', () => this.view.zoom(1.15));
    this.$('zoom-reset').addEventListener('click', () => this.view.resetView());

    // 4. Top Bar Actions
    this.$('btn-reset-sample').addEventListener('click', () => {
      this.promptResetCurrentGraph();
    });

    this.$('btn-export-graph').addEventListener('click', () => {
      this.exportGraphFile();
    });

    // 5. Selection Bar Actions
    this.$('btn-set-start').addEventListener('click', () => {
      if (this.selectedId !== null) {
        this.startId = this.selectedId;
        this.syncDropdowns();
        this.renderSelection();
        this.renderGraph();
      }
    });

    this.$('btn-set-dest').addEventListener('click', () => {
      if (this.selectedId !== null) {
        this.destId = this.selectedId;
        this.syncDropdowns();
        this.renderSelection();
        this.renderGraph();
      }
    });

    this.$('btn-toggle-target').addEventListener('click', () => {
      if (this.selectedId !== null) {
        this.editor.toggleTarget(this.selectedId);
        this.invalidateResults();
        this.refreshAll();
      }
    });

    this.$('btn-clear-sel').addEventListener('click', () => {
      this.selectedId = null;
      this.renderSelection();
      this.renderGraph();
    });

    // 6. Route Analysis Controls
    this.$('route-mode-select').addEventListener('change', (e) => {
      const mode = e.target.value;
      this.$('route-p2p-fields').style.display = mode === 'point-to-point' ? 'block' : 'none';
      this.$('route-nearest-fields').style.display = mode === 'nearest-target' ? 'block' : 'none';
      this.$('btn-run-route').textContent = mode === 'point-to-point' ? 'Find Route' : 'Find Nearest Target';
    });

    this.$('btn-run-route').addEventListener('click', () => this.runRouteAnalysis());
    this.$('btn-clear-route-results').addEventListener('click', () => {
      this.activeResult = null;
      this.$('route-result-container').innerHTML = '<p class="hint-text">Results cleared.</p>';
      this.renderGraph();
    });

    // 7. Network Analysis Controls
    this.$('network-op-select').addEventListener('change', (e) => {
      const op = e.target.value;
      this.$('net-block-controls').style.display = op === 'block' ? 'block' : 'none';
      this.$('net-critical-controls').style.display = op === 'critical' ? 'block' : 'none';
      this.$('net-isolate-controls').style.display = op === 'isolate' ? 'block' : 'none';
    });

    this.$('btn-run-block').addEventListener('click', () => this.runBlockSimulation());
    this.$('btn-run-critical').addEventListener('click', () => this.runCriticalScan());
    this.$('btn-run-isolate').addEventListener('click', () => this.runIsolationImpact());

    // 8. Overview Quick Actions
    this.$('btn-quick-route').addEventListener('click', () => {
      this.switchView('route');
      this.syncDropdowns();
      this.runRouteAnalysis();
    });

    this.$('btn-quick-critical').addEventListener('click', () => {
      this.switchView('network');
      this.$('network-op-select').value = 'critical';
      this.$('network-op-select').dispatchEvent(new Event('change'));
      this.runCriticalScan();
    });

    this.$('btn-quick-resilience').addEventListener('click', () => {
      this.switchView('resilience');
      this.switchResilienceTab('stress');
      this.runStressTest();
    });

    this.$('btn-quick-editor').addEventListener('click', () => {
      this.switchView('editor');
    });

    // 8b. Resilience Suite Controls
    document.querySelectorAll('.seg-tab[data-res-tab]').forEach(btn => {
      btn.addEventListener('click', () => {
        this.switchResilienceTab(btn.dataset.resTab);
      });
    });

    this.$('btn-clear-multi').addEventListener('click', () => {
      document.querySelectorAll('#multi-nodes-list input[type="checkbox"], #multi-edges-list input[type="checkbox"]').forEach(cb => {
        cb.checked = false;
      });
      if (this.activeResult && this.activeResult.command === 'MULTI_INCIDENT') {
        this.activeResult = null;
        this.$('multi-result-container').innerHTML = '<p class="hint-text">Selections cleared. Choose failed nodes or edges to analyze.</p>';
        this.renderGraph();
      }
    });

    this.$('btn-run-multi').addEventListener('click', () => this.runMultiIncident());
    this.$('btn-run-stress').addEventListener('click', () => this.runStressTest());
    this.$('btn-run-prevent').addEventListener('click', () => this.runLinkRecommendations());

    // 9. Graph Editor Form Handlers
    this.$('form-add-node').addEventListener('submit', (e) => {
      e.preventDefault();
      const label = this.$('new-node-label').value;
      const isTarget = this.$('new-node-target').checked;
      const err = this.editor.addNode(label, isTarget);

      const msgEl = this.$('msg-node');
      if (err) {
        msgEl.textContent = err;
        msgEl.style.color = 'var(--error)';
      } else {
        msgEl.textContent = 'Node added successfully.';
        msgEl.style.color = 'var(--primary)';
        this.$('new-node-label').value = '';
        this.$('new-node-target').checked = false;
        this.invalidateResults();
        this.refreshAll();
      }
    });

    this.$('form-add-edge').addEventListener('submit', (e) => {
      e.preventDefault();
      const from = this.$('edge-from').value;
      const to = this.$('edge-to').value;
      const cost = this.$('edge-cost').value;
      const directed = this.$('edge-directed').checked;

      const err = this.editor.addEdge(from, to, cost, directed);
      const msgEl = this.$('msg-edge');
      if (err) {
        msgEl.textContent = err;
        msgEl.style.color = 'var(--error)';
      } else {
        msgEl.textContent = 'Edge added successfully.';
        msgEl.style.color = 'var(--primary)';
        this.$('edge-cost').value = '';
        this.$('edge-directed').checked = false;
        this.invalidateResults();
        this.refreshAll();
      }
    });

    this.$('ed-btn-reset-sample').addEventListener('click', () => this.promptResetCurrentGraph());
    this.$('ed-btn-clear-graph').addEventListener('click', () => {
      const def = DEFAULT_ENVIRONMENTS[this.currentEnv];
      const envTitle = def ? def.name : this.editor.name;
      if (confirm(`Clear all nodes and edges from ${envTitle}?`)) {
        this.editor.clear();
        this.selectedId = null;
        this.startId = null;
        this.destId = null;
        this.invalidateResults();
        this.refreshAll();
      }
    });

    // 10. Engine Connection Diagnostics
    this.$('btn-test-engine').addEventListener('click', () => this.runEngineDiagnosticTest());
    this.$('btn-refresh-log').addEventListener('click', () => this.loadEngineLog());
  }

  promptResetCurrentGraph() {
    const def = DEFAULT_ENVIRONMENTS[this.currentEnv];
    const envTitle = def ? def.name : this.editor.name;
    if (!confirm(`Reset "${envTitle}" to its default graph? This will discard your edits for this environment only.`)) {
      return;
    }

    this.editor.load(def.nodes, def.edges, def.name, false);
    this.saveEnvironment(this.currentEnv);

    this.selectedId = null;
    if (this.editor.nodes.length >= 2) {
      this.startId = 0;
      this.destId = Math.min(2, this.editor.nodes.length - 1);
    } else {
      this.startId = null;
      this.destId = null;
    }

    this.invalidateResults();
    this.refreshAll();
    this.view.fitView(this.editor.nodes);
  }

  switchView(viewName) {
    this.currentView = viewName;

    // Update Sidebar Navigation active state
    document.querySelectorAll('.sidebar-nav .nav-item').forEach(item => {
      item.classList.toggle('active', item.dataset.view === viewName);
    });

    // Update Topbar Title
    const titles = {
      overview: 'System Overview',
      route: 'Route Analysis',
      network: 'Network Analysis',
      resilience: 'Resilience & Prevention',
      editor: 'Graph Editor',
      engine: 'Engine Connection'
    };
    this.$('view-title').textContent = titles[viewName] || 'Graph Analysis';

    // Toggle Workspace & Right Panel vs Full Views
    const isFullEditor = viewName === 'editor';
    const isFullEngine = viewName === 'engine';

    this.$('workspace-card').style.display = (isFullEditor || isFullEngine) ? 'none' : 'flex';
    this.$('right-panel').style.display = (isFullEditor || isFullEngine) ? 'none' : 'flex';

    this.$('full-view-editor').classList.toggle('active', isFullEditor);
    this.$('full-view-engine').classList.toggle('active', isFullEngine);

    if (!isFullEditor && !isFullEngine) {
      this.$('panel-route').style.display = viewName === 'route' ? 'flex' : 'none';
      this.$('panel-network').style.display = viewName === 'network' ? 'flex' : 'none';
      this.$('panel-resilience').style.display = viewName === 'resilience' ? 'flex' : 'none';
      this.$('panel-overview').style.display = viewName === 'overview' ? 'flex' : 'none';
    }

    if (viewName === 'engine') {
      this.loadEngineLog();
    }

    this.renderGraph();
  }

  async checkEngineStatus() {
    const status = await this.api.getStatus();
    const pill = this.$('engine-status-pill');
    const text = this.$('engine-status-text');

    if (status.connected && status.engineReady) {
      this.engineConnected = true;
      pill.className = 'status-pill connected';
      text.textContent = 'C++ Engine Ready';
      this.$('diag-dosbox').innerHTML = `<span class="badge engine">Installed (${status.dosboxPath.split('\\').pop()})</span>`;
      this.$('diag-engine').innerHTML = `<span class="badge engine">Ready (ENGINE.EXE)</span>`;
    } else {
      this.engineConnected = false;
      pill.className = 'status-pill disconnected';
      text.textContent = status.connected ? 'Engine Missing' : 'Engine Offline';
      this.$('diag-dosbox').innerHTML = `<span class="badge stale">Not Detected</span>`;
      this.$('diag-engine').innerHTML = `<span class="badge stale">Not Compiled</span>`;
    }
  }

  handleNodeSelect(id) {
    this.selectedId = id;
    this.renderSelection();
    this.renderGraph();
  }

  renderSelection() {
    const node = this.editor.getNode(this.selectedId);
    const infoEl = this.$('selection-info');

    if (!node) {
      infoEl.innerHTML = '<span>No node selected. Click a node to inspect.</span>';
      ['btn-set-start', 'btn-set-dest', 'btn-toggle-target', 'btn-clear-sel'].forEach(id => {
        this.$(id).disabled = true;
      });
      return;
    }

    const targetBadge = node.isTarget ? '<span class="badge" style="background:#DEE7E1; color:var(--primary);">Target</span>' : '';
    infoEl.innerHTML = `<span>Selected: <b>Node ${node.id}</b> (${node.label.replace(/_/g, ' ')}) ${targetBadge}</span>`;

    ['btn-set-start', 'btn-set-dest', 'btn-toggle-target', 'btn-clear-sel'].forEach(id => {
      this.$(id).disabled = false;
    });
  }

  invalidateResults() {
    this.stressHighlight = null;
    this.previewRec = null;
    if (this.activeResult) {
      this.activeResult.isStale = true;

      const markStale = (id, msg) => {
        const el = this.$(id);
        if (el && el.querySelector('.result-box')) {
          el.innerHTML = `
            <div class="result-box">
              <div class="result-header"><span class="badge stale">Outdated Result</span></div>
              <p class="hint-text">${msg}</p>
            </div>`;
        }
      };

      markStale('route-result-container', 'The graph was modified after this route was computed. Click "Find Route" to calculate on the updated graph.');
      markStale('network-result-container', 'The graph was modified after this analysis was computed. Run the operation again to see updated results.');
      markStale('multi-result-container', 'The graph was modified. Re-run Multi-Incident Analysis for updated impact metrics.');
      markStale('stress-result-container', 'The graph was modified. Re-run Stress Test to recompute resilience scores.');
      markStale('prevent-result-container', 'The graph was modified. Re-run Link Recommendations on the updated topology.');

      this.renderGraph();
    }
  }

  refreshAll() {
    this.syncDropdowns();
    this.updateMetrics();
    this.renderTables();
    this.renderGraph();
    this.renderSelection();
  }

  syncDropdowns() {
    const nodes = this.editor.nodes;
    const nodeOptions = nodes.map(n => `<option value="${n.id}">${n.id} · ${n.label.replace(/_/g, ' ')}</option>`).join('');

    // Route Selects
    this.$('route-from').innerHTML = nodeOptions;
    this.$('route-to').innerHTML = nodeOptions;
    this.$('nearest-from').innerHTML = nodeOptions;

    if (this.startId !== null && this.editor.getNode(this.startId)) {
      this.$('route-from').value = this.startId;
      this.$('nearest-from').value = this.startId;
    } else if (nodes.length > 0) {
      this.startId = nodes[0].id;
      this.$('route-from').value = this.startId;
      this.$('nearest-from').value = this.startId;
    }

    if (this.destId !== null && this.editor.getNode(this.destId)) {
      this.$('route-to').value = this.destId;
    } else if (nodes.length > 1) {
      this.destId = nodes[1].id;
      this.$('route-to').value = this.destId;
    }

    // Network Selects
    this.$('net-block-from').innerHTML = nodeOptions;
    this.$('net-block-to').innerHTML = nodeOptions;
    if (nodes.length > 0) {
      this.$('net-block-from').value = this.startId !== null ? this.startId : nodes[0].id;
      this.$('net-block-to').value = this.destId !== null ? this.destId : (nodes.length > 1 ? nodes[1].id : nodes[0].id);
    }

    this.$('net-isolate-node').innerHTML = nodeOptions;
    this.$('net-isolate-ref').innerHTML = nodeOptions;
    if (nodes.length >= 2) {
      this.$('net-isolate-node').selectedIndex = 0;
      this.$('net-isolate-ref').selectedIndex = 1;
    }

    // Edge block select
    const edgeOptions = this.editor.edges.map(e => {
      const u = this.editor.getNode(e.from);
      const v = this.editor.getNode(e.to);
      const uLbl = u ? u.label.replace(/_/g, ' ') : e.from;
      const vLbl = v ? v.label.replace(/_/g, ' ') : e.to;
      const blk = e.blocked ? ' (blocked)' : '';
      return `<option value="${e.from}-${e.to}">${e.from}–${e.to} [${uLbl} → ${vLbl}, cost ${e.cost}]${blk}</option>`;
    }).join('');
    this.$('net-block-edge').innerHTML = edgeOptions;

    // Edge creation selects
    this.$('edge-from').innerHTML = nodeOptions;
    this.$('edge-to').innerHTML = nodeOptions;
    if (nodes.length >= 2) {
      this.$('edge-to').selectedIndex = 1;
    }

    // Resilience Suite Multi-Incident checklists & selects
    const multiNodesEl = this.$('multi-nodes-list');
    if (multiNodesEl) {
      const checkedNodes = new Set(
        Array.from(multiNodesEl.querySelectorAll('input:checked')).map(cb => Number(cb.value))
      );
      multiNodesEl.innerHTML = nodes.length
        ? nodes.map(n => `
            <label class="check-item">
              <input type="checkbox" value="${n.id}" ${checkedNodes.has(n.id) ? 'checked' : ''}>
              <span class="mono"><b>${n.id}</b></span>
              <span>${n.label.replace(/_/g, ' ')}</span>
            </label>`).join('')
        : '<p class="hint-text" style="padding:4px;">No nodes in graph.</p>';
    }

    const multiEdgesEl = this.$('multi-edges-list');
    if (multiEdgesEl) {
      const checkedEdges = new Set(
        Array.from(multiEdgesEl.querySelectorAll('input:checked')).map(cb => cb.value)
      );
      const activeEdges = this.editor.edges.filter(e => !e.blocked);
      multiEdgesEl.innerHTML = activeEdges.length
        ? activeEdges.map(e => {
            const val = `${e.from}-${e.to}`;
            const u = this.editor.getNode(e.from);
            const v = this.editor.getNode(e.to);
            const uLbl = u ? u.label.replace(/_/g, ' ') : e.from;
            const vLbl = v ? v.label.replace(/_/g, ' ') : e.to;
            return `
              <label class="check-item">
                <input type="checkbox" value="${val}" ${checkedEdges.has(val) ? 'checked' : ''}>
                <span class="mono"><b>${e.from}–${e.to}</b></span>
                <span>${uLbl} ↔ ${vLbl} (${e.cost})</span>
              </label>`;
          }).join('')
        : '<p class="hint-text" style="padding:4px;">No active edges.</p>';
    }

    const noneOpt = '<option value="">None</option>';
    const multiFrom = this.$('multi-route-from');
    const multiTo = this.$('multi-route-to');
    const multiRef = this.$('multi-ref-node');
    if (multiFrom && multiTo && multiRef) {
      multiFrom.innerHTML = noneOpt + nodeOptions;
      multiTo.innerHTML = noneOpt + nodeOptions;
      multiRef.innerHTML = noneOpt + nodeOptions;
      if (nodes.length >= 2) {
        multiFrom.value = this.startId !== null ? String(this.startId) : String(nodes[0].id);
        multiTo.value = this.destId !== null ? String(this.destId) : String(nodes[1].id);
      }
    }

    this.$('new-node-id').value = this.editor.nextId();
  }

  updateMetrics() {
    const n = this.editor.nodes.length;
    const m = this.editor.edges.length;
    const b = this.editor.edges.filter(e => e.blocked).length;
    const t = this.editor.nodes.filter(n => n.isTarget).length;

    this.$('stat-nodes').textContent = n;
    this.$('stat-edges').textContent = m;
    this.$('stat-blocked').textContent = b;
    this.$('stat-targets').textContent = t;

    // Header badge updated dynamically with active environment name
    this.$('graph-name-chip').textContent = this.editor.name;
  }

  renderTables() {
    // 1. Nodes Table
    const tbodyNodes = this.$('table-nodes').querySelector('tbody');
    tbodyNodes.innerHTML = this.editor.nodes.map(n => `
      <tr>
        <td class="mono"><b>${n.id}</b></td>
        <td>${n.label.replace(/_/g, ' ')}</td>
        <td>${n.isTarget ? '<span class="badge engine">Target</span>' : '—'}</td>
        <td>
          <button class="sm danger" onclick="app.removeNode(${n.id})">Delete</button>
        </td>
      </tr>
    `).join('');

    // 2. Edges Table
    const tbodyEdges = this.$('table-edges').querySelector('tbody');
    tbodyEdges.innerHTML = this.editor.edges.map(e => `
      <tr>
        <td class="mono"><b>${e.from}</b></td>
        <td class="mono"><b>${e.to}</b></td>
        <td>${e.cost}</td>
        <td>${e.directed ? '1-way' : '2-way'}</td>
        <td>${e.blocked ? '<span class="badge stale">Blocked</span>' : '<span class="badge engine">Open</span>'}</td>
        <td style="display:flex; gap:6px;">
          <button class="sm" onclick="app.toggleEdgeBlocked(${e.from}, ${e.to})">${e.blocked ? 'Unblock' : 'Block'}</button>
          <button class="sm danger" onclick="app.removeEdge(${e.from}, ${e.to})">Delete</button>
        </td>
      </tr>
    `).join('');
  }

  removeNode(id) {
    if (confirm(`Delete Node ${id}? Remaining nodes will be automatically renumbered to preserve contiguous 0..N-1 ordering.`)) {
      this.editor.removeNode(id);
      if (this.selectedId === id) this.selectedId = null;
      if (this.startId === id) this.startId = null;
      if (this.destId === id) this.destId = null;
      this.invalidateResults();
      this.refreshAll();
    }
  }

  removeEdge(from, to) {
    if (confirm(`Delete edge ${from}–${to}?`)) {
      this.editor.removeEdge(from, to);
      this.invalidateResults();
      this.refreshAll();
    }
  }

  toggleEdgeBlocked(from, to) {
    this.editor.toggleBlocked(from, to);
    this.invalidateResults();
    this.refreshAll();
  }

  renderGraph() {
    const r = this.activeResult;
    const isCurrent = r && !r.isStale && r.graphVersion === this.editor.version && r.envKey === this.currentEnv;

    let routePath = [];
    let criticalNodes = [];
    let bridgeEdges = [];
    let targetIds = [];
    let failedNodes = [];
    let affectedNodes = [];
    let failedEdges = [];
    let recommendedEdges = [];

    if (isCurrent && r.parsed) {
      if (r.command === 'ROUTE' || r.command === 'STEPS') {
        routePath = r.parsed.path || [];
      } else if (r.command === 'NEAREST') {
        if (r.parsed.nearest !== null && r.parsed.nearest !== undefined) {
          targetIds = [r.parsed.nearest];
        }
      } else if (r.command === 'BLOCK') {
        routePath = r.parsed.after || [];
      } else if (r.command === 'CRITICAL') {
        criticalNodes = r.parsed.criticalNodes || [];
        bridgeEdges = r.parsed.bridges || [];
      } else if (r.command === 'MULTI_INCIDENT') {
        failedNodes = r.parsed.failedNodes || [];
        failedEdges = r.parsed.failedEdges || [];
        affectedNodes = r.parsed.impact ? (r.parsed.impact.affectedNodes || []) : [];
        if (r.parsed.routeImpact && r.parsed.routeImpact.afterPath) {
          routePath = r.parsed.routeImpact.afterPath;
        }
      } else if (r.command === 'STRESS_TEST') {
        criticalNodes = r.parsed.articulationPoints || [];
        bridgeEdges = r.parsed.bridges || [];
        if (this.stressHighlight) {
          failedNodes = this.stressHighlight.nodes || [];
          failedEdges = this.stressHighlight.edges || [];
        }
      } else if (r.command === 'RECOMMEND_LINKS') {
        if (this.previewRec) {
          recommendedEdges = [{ ...this.previewRec, isPrimary: true }];
        } else if (r.parsed.recommendations && r.parsed.recommendations.length > 0) {
          const top = r.parsed.recommendations[0];
          recommendedEdges = [{ from: top.from, to: top.to, cost: top.estimatedCost, isPrimary: true }];
        }
      }
    }

    this.view.render({
      nodes: this.editor.nodes,
      edges: this.editor.edges,
      selectedId: this.selectedId,
      startId: this.startId,
      destId: this.destId,
      routePath,
      targetIds,
      criticalNodes,
      bridgeEdges,
      failedNodes,
      affectedNodes,
      failedEdges,
      recommendedEdges
    });
  }

  // ---- Real Engine Operations (Executed via 16-bit C++ Backend) ----

  async runRouteAnalysis() {
    const mode = this.$('route-mode-select').value;
    const container = this.$('route-result-container');
    const btn = this.$('btn-run-route');

    if (mode === 'point-to-point') {
      const from = Number(this.$('route-from').value);
      const to = Number(this.$('route-to').value);
      const strategy = this.$('route-strategy').value;

      if (from === to) {
        container.innerHTML = '<div class="result-box error"><p>Start and destination must be different nodes.</p></div>';
        return;
      }

      btn.disabled = true;
      btn.textContent = 'Executing on C++ Engine...';
      this.$('stat-last-op').textContent = 'Executing...';

      const cmd = strategy === 'BFS' ? 'STEPS' : 'ROUTE';
      const reqEnv = this.currentEnv;
      const reqVersion = this.editor.version;

      const res = await this.api.analyze(
        { nodes: this.editor.nodes, edges: this.editor.edges },
        cmd,
        [from, to],
        reqVersion,
        reqEnv
      );

      btn.disabled = false;
      btn.textContent = 'Find Route';

      // Staleness / Environment Race Check
      if (!res.isLatest || this.currentEnv !== reqEnv || this.editor.version !== reqVersion) {
        return;
      }

      this.activeResult = {
        command: cmd,
        parsed: res.parsed,
        graphVersion: reqVersion,
        envKey: reqEnv,
        isStale: false,
        execMs: res.executionMs,
        lastLog: res.lastLog
      };

      this.renderRouteResult(res.parsed, from, to, strategy, res.executionMs);
      
      const secStr = (res.executionMs / 1000).toFixed(2);
      this.$('stat-last-op').textContent = `Route · ${secStr} s (engine time)`;
      this.renderGraph();
    } else {
      // Nearest Target
      const from = Number(this.$('nearest-from').value);
      const targets = this.editor.nodes.filter(n => n.isTarget).map(n => n.id);

      if (targets.length === 0) {
        container.innerHTML = '<div class="result-box error"><p>No Target nodes found. Mark at least one node as Target (Toggle Target) in this environment first.</p></div>';
        return;
      }

      btn.disabled = true;
      btn.textContent = 'Searching Nearest on Engine...';

      const reqEnv = this.currentEnv;
      const reqVersion = this.editor.version;

      const res = await this.api.analyze(
        { nodes: this.editor.nodes, edges: this.editor.edges },
        'NEAREST',
        [from, ...targets],
        reqVersion,
        reqEnv
      );

      btn.disabled = false;
      btn.textContent = 'Find Nearest Target';

      // Staleness / Environment Race Check
      if (!res.isLatest || this.currentEnv !== reqEnv || this.editor.version !== reqVersion) {
        return;
      }

      this.activeResult = {
        command: 'NEAREST',
        parsed: res.parsed,
        graphVersion: reqVersion,
        envKey: reqEnv,
        isStale: false,
        execMs: res.executionMs
      };

      this.renderNearestResult(res.parsed, from, res.executionMs);
      const secStr = (res.executionMs / 1000).toFixed(2);
      this.$('stat-last-op').textContent = `Nearest · ${secStr} s (engine time)`;
      this.renderGraph();
    }
  }

  renderRouteResult(parsed, from, to, strategy, ms) {
    const container = this.$('route-result-container');

    if (parsed.status !== 'OK') {
      container.innerHTML = `
        <div class="result-box error">
          <div class="result-header">
            <span class="badge" style="background:#EABCB7; color:var(--error);">Engine Error</span>
          </div>
          <p style="font-size:12.5px;">${parsed.message || 'Operation failed.'}</p>
        </div>`;
      return;
    }

    if (!parsed.path || parsed.path.length === 0) {
      container.innerHTML = `
        <div class="result-box">
          <div class="result-header">
            <span class="badge engine">C++ Engine Output</span>
            <span class="mono" style="font-size:11px;">${(ms/1000).toFixed(2)} s</span>
          </div>
          <p>No valid path exists between Node ${from} and Node ${to}.</p>
        </div>`;
      return;
    }

    const chips = parsed.path.map(id => {
      const n = this.editor.getNode(id);
      const name = n ? n.label.replace(/_/g, ' ') : `Node ${id}`;
      return `<span class="node-chip"><b>${id}</b> ${name}</span>`;
    }).join('<span class="route-arrow"> → </span>');

    const costLabel = strategy === 'BFS' ? 'Fewest Steps' : 'Total Cost';
    const costValue = strategy === 'BFS' ? parsed.steps : parsed.cost;

    container.innerHTML = `
      <div class="result-box">
        <div class="result-header">
          <span class="badge engine">C++ Engine Output</span>
          <span class="mono" style="font-size:11.5px; color:var(--text-muted);">${(ms/1000).toFixed(2)} s</span>
        </div>
        <div class="route-chain">${chips}</div>
        <table class="stats-table">
          <tr><td>Strategy</td><td>${strategy === 'BFS' ? 'BFS (Fewest Steps)' : 'Dijkstra (Lowest Cost)'}</td></tr>
          <tr><td>${costLabel}</td><td class="mono" style="color:var(--primary); font-size:14px;">${costValue}</td></tr>
          <tr><td>Edges Traversed</td><td class="mono">${parsed.path.length - 1}</td></tr>
          <tr><td>Execution Time</td><td class="mono">${ms} ms (engine time)</td></tr>
        </table>
      </div>`;
  }

  renderNearestResult(parsed, from, ms) {
    const container = this.$('route-result-container');

    if (parsed.status !== 'OK') {
      container.innerHTML = `<div class="result-box error"><p>${parsed.message}</p></div>`;
      return;
    }

    if (parsed.nearest === null || parsed.nearest === undefined) {
      container.innerHTML = `
        <div class="result-box">
          <div class="result-header"><span class="badge engine">C++ Output</span></div>
          <p>No marked target node is reachable from Node ${from}.</p>
        </div>`;
      return;
    }

    const tNode = this.editor.getNode(parsed.nearest);
    const tName = tNode ? tNode.label.replace(/_/g, ' ') : `Node ${parsed.nearest}`;

    container.innerHTML = `
      <div class="result-box">
        <div class="result-header">
          <span class="badge engine">C++ Engine Output</span>
          <span class="mono" style="font-size:11.5px;">${(ms/1000).toFixed(2)} s</span>
        </div>
        <p style="font-size:12.5px; margin-bottom:6px;">Nearest Target identified via BFS traversal:</p>
        <div class="route-chain">
          <span class="node-chip" style="border-color:var(--primary);"><b>${parsed.nearest}</b> ${tName}</span>
        </div>
        <table class="stats-table" style="margin-top:8px;">
          <tr><td>Search Algorithm</td><td>BFS Early-Exit Queue</td></tr>
          <tr><td>Origin Node</td><td>${from}</td></tr>
          <tr><td>Execution Time</td><td class="mono">${ms} ms</td></tr>
        </table>
      </div>`;
  }

  async runBlockSimulation() {
    const from = Number(this.$('net-block-from').value);
    const to = Number(this.$('net-block-to').value);
    const edgeVal = this.$('net-block-edge').value;

    if (!edgeVal) {
      alert('Please select an edge to simulate closure.');
      return;
    }

    const [blockA, blockB] = edgeVal.split('-').map(Number);
    const btn = this.$('btn-run-block');
    const container = this.$('network-result-container');

    btn.disabled = true;
    btn.textContent = 'Simulating on Engine...';

    const reqEnv = this.currentEnv;
    const reqVersion = this.editor.version;

    const res = await this.api.analyze(
      { nodes: this.editor.nodes, edges: this.editor.edges },
      'BLOCK',
      [from, to, blockA, blockB],
      reqVersion,
      reqEnv
    );

    btn.disabled = false;
    btn.textContent = 'Simulate Closure';

    if (!res.isLatest || this.currentEnv !== reqEnv || this.editor.version !== reqVersion) {
      return;
    }

    this.activeResult = {
      command: 'BLOCK',
      parsed: res.parsed,
      graphVersion: reqVersion,
      envKey: reqEnv,
      isStale: false,
      execMs: res.executionMs
    };

    if (res.parsed.status !== 'OK') {
      container.innerHTML = `<div class="result-box error"><p>${res.parsed.message}</p></div>`;
      return;
    }

    const beforeChain = (res.parsed.before || []).map(id => {
      const n = this.editor.getNode(id);
      return `<b>${id}</b>${n ? ` (${n.label.replace(/_/g, ' ')})` : ''}`;
    }).join(' → ') || 'None';

    const afterChain = (res.parsed.after || []).map(id => {
      const n = this.editor.getNode(id);
      return `<b>${id}</b>${n ? ` (${n.label.replace(/_/g, ' ')})` : ''}`;
    }).join(' → ') || 'No alternative path (Disconnected)';

    container.innerHTML = `
      <div class="result-box">
        <div class="result-header">
          <span class="badge engine">Closure Simulation</span>
          <span class="mono" style="font-size:11.5px;">${(res.executionMs/1000).toFixed(2)} s</span>
        </div>
        <p style="font-size:12px;">Simulating closing edge <b>${blockA}–${blockB}</b>:</p>
        <div style="font-size:12.5px; margin: 6px 0;">
          <div><b>Before Closure:</b> ${beforeChain}</div>
          <div style="margin-top:6px; color:var(--primary);"><b>After Closure:</b> ${afterChain}</div>
        </div>
        <table class="stats-table">
          <tr><td>Original Hops</td><td class="mono">${(res.parsed.before || []).length - 1}</td></tr>
          <tr><td>Rerouted Hops</td><td class="mono">${(res.parsed.after || []).length ? (res.parsed.after.length - 1) : 'Disconnected'}</td></tr>
        </table>
      </div>`;

    const secStr = (res.executionMs / 1000).toFixed(2);
    this.$('stat-last-op').textContent = `Block · ${secStr} s (engine time)`;
    this.renderGraph();
  }

  async runCriticalScan() {
    const btn = this.$('btn-run-critical');
    const container = this.$('network-result-container');

    btn.disabled = true;
    btn.textContent = 'Scanning Tarjan Weak Points...';

    const reqEnv = this.currentEnv;
    const reqVersion = this.editor.version;

    const res = await this.api.analyze(
      { nodes: this.editor.nodes, edges: this.editor.edges },
      'CRITICAL',
      [],
      reqVersion,
      reqEnv
    );

    btn.disabled = false;
    btn.textContent = 'Find Critical Points';

    if (!res.isLatest || this.currentEnv !== reqEnv || this.editor.version !== reqVersion) {
      return;
    }

    this.activeResult = {
      command: 'CRITICAL',
      parsed: res.parsed,
      graphVersion: reqVersion,
      envKey: reqEnv,
      isStale: false,
      execMs: res.executionMs
    };

    if (res.parsed.status !== 'OK') {
      container.innerHTML = `<div class="result-box error"><p>${res.parsed.message}</p></div>`;
      return;
    }

    const nodesList = res.parsed.criticalNodes.length
      ? res.parsed.criticalNodes.map(id => {
          const n = this.editor.getNode(id);
          return `<span class="node-chip" style="border-color:var(--warning);"><b>${id}</b> ${n ? n.label.replace(/_/g, ' ') : ''}</span>`;
        }).join(' ')
      : 'None (Biconnected)';

    const bridgesList = res.parsed.bridges.length
      ? res.parsed.bridges.map(b => `<span class="node-chip" style="border-color:var(--warning); font-family:var(--font-mono);">${b}</span>`).join(' ')
      : 'None';

    container.innerHTML = `
      <div class="result-box">
        <div class="result-header">
          <span class="badge engine">Critical Points Scan</span>
          <span class="mono" style="font-size:11.5px;">${(res.executionMs/1000).toFixed(2)} s</span>
        </div>
        <p class="hint-text">Articulation nodes whose removal increases connected components:</p>
        <div style="margin: 6px 0;">${nodesList}</div>
        <p class="hint-text" style="margin-top:8px;">Bridges (critical connections):</p>
        <div style="margin: 6px 0;">${bridgesList}</div>
      </div>`;

    const secStr = (res.executionMs / 1000).toFixed(2);
    this.$('stat-last-op').textContent = `Critical · ${secStr} s (engine time)`;
    this.renderGraph();
  }

  async runIsolationImpact() {
    const node = Number(this.$('net-isolate-node').value);
    const ref = Number(this.$('net-isolate-ref').value);
    const container = this.$('network-result-container');
    const btn = this.$('btn-run-isolate');

    if (node === ref) {
      container.innerHTML = '<div class="result-box error"><p>Failing node and reference observer node must be different.</p></div>';
      return;
    }

    btn.disabled = true;
    btn.textContent = 'Calculating Reachability...';

    const reqEnv = this.currentEnv;
    const reqVersion = this.editor.version;

    const res = await this.api.analyze(
      { nodes: this.editor.nodes, edges: this.editor.edges },
      'ISOLATE',
      [node, ref],
      reqVersion,
      reqEnv
    );

    btn.disabled = false;
    btn.textContent = 'Calculate Isolation Impact';

    if (!res.isLatest || this.currentEnv !== reqEnv || this.editor.version !== reqVersion) {
      return;
    }

    if (res.parsed.status !== 'OK') {
      container.innerHTML = `<div class="result-box error"><p>${res.parsed.message}</p></div>`;
      return;
    }

    const impact = res.parsed.impact;
    const nodeObj = this.editor.getNode(node);
    const refObj = this.editor.getNode(ref);
    const nodeName = nodeObj ? nodeObj.label.replace(/_/g, ' ') : `Node ${node}`;
    const refName = refObj ? refObj.label.replace(/_/g, ' ') : `Node ${ref}`;

    container.innerHTML = `
      <div class="result-box">
        <div class="result-header">
          <span class="badge engine">Isolation Reachability</span>
          <span class="mono" style="font-size:11.5px;">${(res.executionMs/1000).toFixed(2)} s</span>
        </div>
        <p style="font-size:13px;">If <b>Node ${node} (${nodeName})</b> fails:</p>
        <div style="font-size:24px; font-weight:700; color:var(--error); margin: 6px 0;">
          ${impact} ${impact === 1 ? 'node' : 'nodes'}
        </div>
        <p class="hint-text">other nodes lose connection to the reference observer (Node ${ref}: ${refName}).</p>
      </div>`;

    const secStr = (res.executionMs / 1000).toFixed(2);
    this.$('stat-last-op').textContent = `Isolate · ${secStr} s (engine time)`;
  }

  // ---- Resilience Suite & Prevention (Python Analytics) ----

  switchResilienceTab(tab) {
    this.currentResTab = tab;
    document.querySelectorAll('.seg-tab[data-res-tab]').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.resTab === tab);
    });
    ['multi', 'stress', 'prevent'].forEach(t => {
      const el = this.$(`res-tab-${t}`);
      if (el) el.style.display = t === tab ? 'block' : 'none';
    });
    this.renderGraph();
  }

  _nodeName(id) {
    const n = this.editor.getNode(id);
    return n ? `${id} (${n.label.replace(/_/g, ' ')})` : `Node ${id}`;
  }

  async runMultiIncident() {
    const failedNodes = Array.from(document.querySelectorAll('#multi-nodes-list input:checked'))
      .map(cb => Number(cb.value));
    const failedEdges = Array.from(document.querySelectorAll('#multi-edges-list input:checked'))
      .map(cb => cb.value.split('-').map(Number));

    const container = this.$('multi-result-container');
    if (failedNodes.length === 0 && failedEdges.length === 0) {
      container.innerHTML = '<div class="result-box error"><p>Select at least one node or edge to simulate a concurrent incident.</p></div>';
      return;
    }

    const rfVal = this.$('multi-route-from').value;
    const rtVal = this.$('multi-route-to').value;
    const refVal = this.$('multi-ref-node').value;
    const checkRoute = rfVal !== '' && rtVal !== '';

    if ((rfVal !== '') !== (rtVal !== '')) {
      container.innerHTML = '<div class="result-box error"><p>Select both Route From and Route To, or set both to None.</p></div>';
      return;
    }
    if (checkRoute && rfVal === rtVal) {
      container.innerHTML = '<div class="result-box error"><p>Route From and Route To must be different nodes.</p></div>';
      return;
    }

    const btn = this.$('btn-run-multi');
    btn.disabled = true;
    btn.textContent = 'Analyzing Impact...';

    const reqEnv = this.currentEnv;
    const reqVersion = this.editor.version;

    const res = await this.api.analyzeMultiIncident({
      graph: { nodes: this.editor.nodes, edges: this.editor.edges },
      failedNodes,
      failedEdges,
      routeFrom: checkRoute ? Number(rfVal) : null,
      routeTo: checkRoute ? Number(rtVal) : null,
      referenceNode: refVal !== '' ? Number(refVal) : null
    }, reqVersion, reqEnv);

    btn.disabled = false;
    btn.textContent = 'Run Multi-Incident Analysis';

    if (!res.isLatest || this.currentEnv !== reqEnv || this.editor.version !== reqVersion) {
      return;
    }

    if (!res.httpOk || res.status !== 'OK' || !res.result) {
      container.innerHTML = `<div class="result-box error"><p>${res.message || 'Multi-incident analysis failed.'}</p></div>`;
      return;
    }

    const r = res.result;
    this.stressHighlight = null;
    this.previewRec = null;
    this.activeResult = {
      command: 'MULTI_INCIDENT',
      parsed: r,
      graphVersion: reqVersion,
      envKey: reqEnv,
      isStale: false,
      execMs: res.executionMs
    };

    const sevClass = `sev-${(r.severity || 'low').toLowerCase()}`;
    const baseCost = r.baseline.avgCost !== null ? r.baseline.avgCost : '—';
    const postCost = r.postIncident.avgCost !== null ? r.postIncident.avgCost : '—';

    let routeHtml = '';
    if (r.routeImpact) {
      const ri = r.routeImpact;
      const beforeTxt = ri.beforePath.length ? `${ri.beforePath.join(' → ')} (${ri.beforeCost})` : 'None';
      let afterTxt = 'Disconnected';
      if (ri.endpointFailed) {
        afterTxt = 'Start or destination failed';
      } else if (ri.afterPath.length) {
        const deltaStr = ri.costDelta !== null && ri.costDelta !== 0 ? ` (+${ri.costDelta} / +${ri.costDeltaPct}%)` : ' (no detour)';
        afterTxt = `${ri.afterPath.join(' → ')} (${ri.afterCost})${deltaStr}`;
      }
      routeHtml = `
        <div style="border-top:1px solid var(--border-subtle); padding-top:8px; font-size:12px;">
          <div style="font-weight:600; margin-bottom:4px;">Route Check (${ri.from} → ${ri.to})</div>
          <div><b>Before:</b> <span class="mono">${beforeTxt}</span></div>
          <div style="margin-top:3px; color:${ri.afterPath.length ? 'var(--primary)' : 'var(--error)'};">
            <b>After:</b> <span class="mono">${afterTxt}</span>
          </div>
        </div>`;
    }

    let isoHtml = '';
    if (r.isolation) {
      const iso = r.isolation;
      isoHtml = `
        <div style="border-top:1px solid var(--border-subtle); padding-top:8px; font-size:12px;">
          <div style="font-weight:600; margin-bottom:3px;">Observer Isolation (Ref: ${this._nodeName(iso.referenceNode)})</div>
          <div>${iso.referenceFailed
            ? `Observer node itself failed (${iso.lostCount} surviving nodes cut off).`
            : `<b>${iso.lostCount}</b> surviving node(s) lost connectivity: ${iso.lostNodes.length ? iso.lostNodes.join(', ') : 'None'}`
          }</div>
        </div>`;
    }

    const unreachList = r.impact.unreachableTargets || [];
    const unreachTxt = unreachList.length
      ? unreachList.map(id => this._nodeName(id)).join(', ')
      : 'None';
    const entList = (r.entrances || []).map(id => this._nodeName(id)).join(', ') || 'None';
    const entNote = r.entranceFallbackUsed ? ' (fallback: Node 0)' : '';
    const hasTargets = (r.originalTargets || []).length > 0;
    const baseTargetTxt = hasTargets ? `${r.baseline.targetCoveragePct}%` : 'N/A';
    const postTargetTxt = hasTargets ? `${r.postIncident.targetCoveragePct}%` : 'N/A';

    container.innerHTML = `
      <div class="result-box">
        <div class="result-header">
          <span class="badge py">Python Analytics</span>
          <span class="badge ${sevClass}">${r.severity} IMPACT</span>
        </div>
        <table class="data-table">
          <thead>
            <tr><th>Metric</th><th>Baseline</th><th>Post-Incident</th></tr>
          </thead>
          <tbody>
            <tr><td>Connectivity</td><td class="mono">${r.baseline.connectivityPct}%</td><td class="mono">${r.postIncident.connectivityPct}%</td></tr>
            <tr><td>Destination Access</td><td class="mono">${baseTargetTxt}</td><td class="mono">${postTargetTxt}</td></tr>
            <tr><td>Components</td><td class="mono">${r.baseline.components}</td><td class="mono">${r.postIncident.components}</td></tr>
            <tr><td>Avg Path Cost</td><td class="mono">${baseCost}</td><td class="mono">${postCost}</td></tr>
          </tbody>
        </table>
        <div style="font-size:12px; color:var(--text-muted);">
          <div><b>Designated Entrances:</b> ${entList}${entNote}</div>
          <div style="margin-top:3px;"><b>Pair Connectivity Loss:</b> <span class="mono" style="color:var(--text-main);">${r.impact.pairLossCount} pairs (${r.impact.pairLossPct}%)</span></div>
          <div style="margin-top:3px; color:${unreachList.length ? 'var(--error)' : 'var(--text-muted)'};"><b>Unreachable Destinations:</b> ${unreachTxt}</div>
        </div>
        ${routeHtml}
        ${isoHtml}
      </div>`;

    this.$('stat-last-op').textContent = `Multi-Incident · ${res.executionMs} ms`;
    this.renderGraph();
  }

  async runStressTest() {
    const btn = this.$('btn-run-stress');
    const container = this.$('stress-result-container');
    btn.disabled = true;
    btn.textContent = 'Running Stress Sweep...';

    const reqEnv = this.currentEnv;
    const reqVersion = this.editor.version;

    const res = await this.api.runStressTest(
      { nodes: this.editor.nodes, edges: this.editor.edges },
      reqVersion,
      reqEnv
    );

    btn.disabled = false;
    btn.textContent = 'Run Stress Test';

    if (!res.isLatest || this.currentEnv !== reqEnv || this.editor.version !== reqVersion) {
      return;
    }

    if (!res.httpOk || res.status !== 'OK' || !res.result) {
      container.innerHTML = `<div class="result-box error"><p>${res.message || 'Stress test failed.'}</p></div>`;
      return;
    }

    const r = res.result;
    this.stressHighlight = null;
    this.previewRec = null;
    this.activeResult = {
      command: 'STRESS_TEST',
      parsed: r,
      graphVersion: reqVersion,
      envKey: reqEnv,
      isStale: false,
      execMs: res.executionMs
    };

    const gradeMap = {
      RESILIENT: 'sev-low',
      MODERATE: 'sev-moderate',
      VULNERABLE: 'sev-high',
      CRITICAL: 'sev-critical'
    };
    const gradeCls = gradeMap[r.grade] || 'sev-moderate';

    const curveSvg = this.renderDegradationCurveSvg(r.degradationCurve || []);

    const topNodesRows = (r.topVulnerableNodes || []).slice(0, 4).map(nd => `
      <tr class="clickable-row" onclick="app.highlightStressTarget('node', ${nd.id})">
        <td><b>${nd.id}</b> · ${nd.label.replace(/_/g, ' ')} ${nd.isArticulation ? '(Cut)' : ''}</td>
        <td class="mono">-${nd.connectivityDropPct}%</td>
        <td class="mono">${nd.components} comp</td>
      </tr>`).join('');

    const n2Rows = (r.hiddenN2Pairs || []).slice(0, 4).map(p => `
      <tr class="clickable-row" onclick="app.highlightStressTarget('n2', [${p.edgeA[0]},${p.edgeA[1]},${p.edgeB[0]},${p.edgeB[1]}])">
        <td class="mono">${p.edgeA[0]}–${p.edgeA[1]} + ${p.edgeB[0]}–${p.edgeB[1]}</td>
        <td class="mono">-${p.connectivityDropPct}%</td>
        <td class="mono">${p.components} comp</td>
      </tr>`).join('');

    container.innerHTML = `
      <div class="result-box">
        <div class="result-header">
          <span class="badge py">CRI · Python</span>
          <span class="badge ${gradeCls}">${r.grade} · ${r.resilienceScore}/100</span>
        </div>

        <table class="stats-table">
          <tr><td>Baseline Connectivity</td><td class="mono">${r.metrics.baselineConnectivityPct}%</td></tr>
          <tr><td>Entrance-to-Target Access</td><td class="mono">${r.metrics.targetCoveragePct}%</td></tr>
          <tr><td>N-1 Node Survival (Avg / Worst)</td><td class="mono">${r.metrics.avgN1NodeSurvivalPct}% / ${r.metrics.worstN1NodeSurvivalPct}%</td></tr>
          <tr><td>N-1 Edge Survival (Avg / Worst)</td><td class="mono">${r.metrics.avgN1EdgeSurvivalPct}% / ${r.metrics.worstN1EdgeSurvivalPct}%</td></tr>
          <tr><td>Structural Redundancy</td><td class="mono">${r.metrics.structuralRedundancyPct}%</td></tr>
          <tr><td>SPOFs (Nodes / Bridges)</td><td class="mono">${r.metrics.articulationCount} / ${r.metrics.bridgeCount}</td></tr>
          <tr><td>Hidden N-2 Bottlenecks</td><td class="mono">${r.metrics.hiddenN2Vulnerabilities}</td></tr>
        </table>

        <p class="hint-text" style="font-size:11px;">
          <b>CritiPath Resilience Index (CRI):</b> Project-specific weighted analytical index (0–100): 25% baseline health, 30% N-1 node survival (15% avg + 15% worst), 30% N-1 edge survival (15% avg + 15% worst), 15% structural redundancy.
        </p>

        <div class="curve-box">
          <div style="font-size:11.5px; font-weight:600; margin-bottom:4px;">Connectivity Survival Curve</div>
          ${curveSvg}
          <div class="curve-legend">
            <span><span style="display:inline-block;width:12px;height:2px;background:var(--primary);vertical-align:middle;margin-right:4px;"></span>Random Failure</span>
            <span><span style="display:inline-block;width:12px;height:0;border-top:2px dashed var(--warning);vertical-align:middle;margin-right:4px;"></span>Targeted Attack</span>
          </div>
        </div>

        <div>
          <div style="font-size:11.5px; font-weight:600; margin-bottom:4px;">Highest-Impact Nodes (click to inspect)</div>
          <table class="data-table">
            <thead><tr><th>Node</th><th>Conn Loss</th><th>Result</th></tr></thead>
            <tbody>${topNodesRows || '<tr><td colspan="3">No nodes</td></tr>'}</tbody>
          </table>
        </div>

        <div>
          <div style="font-size:11.5px; font-weight:600; margin-bottom:4px;">Hidden N-2 Edge Pairs (non-bridges)</div>
          <table class="data-table">
            <thead><tr><th>Edge Pair</th><th>Conn Loss</th><th>Result</th></tr></thead>
            <tbody>${n2Rows || '<tr><td colspan="3" class="hint-text">None detected (strong N-2 redundancy)</td></tr>'}</tbody>
          </table>
        </div>
      </div>`;

    this.$('stat-last-op').textContent = `Stress Test · ${res.executionMs} ms`;
    this.renderGraph();
  }

  highlightStressTarget(kind, target) {
    if (kind === 'node') {
      this.stressHighlight = { nodes: [Number(target)], edges: [] };
    } else if (kind === 'n2' && Array.isArray(target) && target.length === 4) {
      this.stressHighlight = { nodes: [], edges: [[target[0], target[1]], [target[2], target[3]]] };
    }
    this.renderGraph();
  }

  renderDegradationCurveSvg(curve) {
    if (!curve.length) return '';
    const w = 290, h = 115;
    const padL = 28, padR = 10, padT = 10, padB = 20;
    const plotW = w - padL - padR;
    const plotH = h - padT - padB;

    const xFor = pct => padL + (pct / 50) * plotW;
    const yFor = val => padT + ((100 - val) / 100) * plotH;

    const randPts = curve.map(d => `${xFor(d.lossPct).toFixed(1)},${yFor(d.randomConnectivityPct).toFixed(1)}`).join(' ');
    const targPts = curve.map(d => `${xFor(d.lossPct).toFixed(1)},${yFor(d.targetedConnectivityPct).toFixed(1)}`).join(' ');

    const yTicks = [0, 50, 100].map(v => {
      const y = yFor(v).toFixed(1);
      return `<line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="#E6EAE4" stroke-width="1"/>
              <text x="${padL - 4}" y="${Number(y) + 3}" text-anchor="end" font-size="9" fill="#626B63">${v}%</text>`;
    }).join('');

    const xTicks = [0, 20, 40, 50].map(p => {
      const x = xFor(p).toFixed(1);
      return `<text x="${x}" y="${h - 4}" text-anchor="middle" font-size="9" fill="#626B63">${p}%</text>`;
    }).join('');

    const dots = curve.map(d => `
      <circle cx="${xFor(d.lossPct).toFixed(1)}" cy="${yFor(d.randomConnectivityPct).toFixed(1)}" r="2.5" fill="#38745B"/>
      <circle cx="${xFor(d.lossPct).toFixed(1)}" cy="${yFor(d.targetedConnectivityPct).toFixed(1)}" r="2.5" fill="#946519"/>
    `).join('');

    return `
      <svg viewBox="0 0 ${w} ${h}" width="100%" height="115" style="display:block;">
        ${yTicks}
        ${xTicks}
        <polyline fill="none" stroke="#38745B" stroke-width="2" points="${randPts}"/>
        <polyline fill="none" stroke="#946519" stroke-width="2" stroke-dasharray="4 3" points="${targPts}"/>
        ${dots}
      </svg>`;
  }

  async runLinkRecommendations() {
    const btn = this.$('btn-run-prevent');
    const container = this.$('prevent-result-container');
    btn.disabled = true;
    btn.textContent = 'Evaluating Candidate Links...';

    const reqEnv = this.currentEnv;
    const reqVersion = this.editor.version;

    const res = await this.api.recommendLinks(
      { nodes: this.editor.nodes, edges: this.editor.edges },
      reqVersion,
      reqEnv,
      5
    );

    btn.disabled = false;
    btn.textContent = 'Recommend Redundant Links';

    if (!res.isLatest || this.currentEnv !== reqEnv || this.editor.version !== reqVersion) {
      return;
    }

    if (!res.httpOk || res.status !== 'OK' || !res.result) {
      container.innerHTML = `<div class="result-box error"><p>${res.message || 'Recommendation failed.'}</p></div>`;
      return;
    }

    const r = res.result;
    const recs = r.recommendations || [];
    this.stressHighlight = null;
    this.previewRec = recs.length ? { from: recs[0].from, to: recs[0].to, cost: recs[0].estimatedCost } : null;

    this.activeResult = {
      command: 'RECOMMEND_LINKS',
      parsed: r,
      graphVersion: reqVersion,
      envKey: reqEnv,
      isStale: false,
      execMs: res.executionMs
    };

    if (recs.length === 0) {
      container.innerHTML = `
        <div class="result-box">
          <div class="result-header"><span class="badge py">Analytical Suggestions</span></div>
          <p class="hint-text">${r.message || `No additional link improves CRI further (CRI: ${r.baseline.score}/100, bridges: ${r.baseline.bridges}).`}</p>
        </div>`;
      this.renderGraph();
      return;
    }

    const recCards = recs.map((rec, idx) => {
      const isUnblock = rec.actionType === 'UNBLOCK_EXISTING';
      const activeCls = idx === 0 ? ' active-preview' : '';
      return `
        <div class="rec-item${activeCls}" data-rec-idx="${idx}">
          <div class="rec-head">
            <span>${rec.from} · ${rec.fromLabel.replace(/_/g, ' ')} ↔ ${rec.to} · ${rec.toLabel.replace(/_/g, ' ')}</span>
            <span class="badge sev-low">+${rec.scoreGain} CRI</span>
          </div>
          <div class="rec-meta">
            <span>Type: <b>${isUnblock ? 'Unblock Existing' : 'Suggested Link'}</b></span>
            <span>Est. Cost: <b class="mono">${rec.estimatedCost}</b></span>
            <span>CRI: <b class="mono">${rec.scoreBefore}→${rec.scoreAfter}</b></span>
            <span>Bridges: <b class="mono">${rec.bridgesBefore}→${rec.bridgesAfter}</b></span>
            <span>Cuts: <b class="mono">${rec.articulationsBefore}→${rec.articulationsAfter}</b></span>
          </div>
          <div class="hint-text">${rec.rationale}</div>
          <div class="rec-actions">
            <button class="sm" onclick="app.previewRecommendation(${idx})">Preview</button>
            <button class="sm primary" onclick="app.applyRecommendation(${idx})">${isUnblock ? 'Unblock Existing Link' : 'Add Link to Graph'}</button>
          </div>
        </div>`;
    }).join('');

    container.innerHTML = `
      <div class="result-box">
        <div class="result-header">
          <span class="badge py">Analytical Suggestions</span>
          <span class="mono" style="font-size:11px; color:var(--text-muted);">Base CRI: ${r.baseline.score}/100 · ${r.candidatesEvaluated} tested</span>
        </div>
        ${recCards}
        <p class="hint-text" style="font-size:11px;">${r.costHeuristicNote || ''}</p>
      </div>`;

    this.$('stat-last-op').textContent = `Prevention · ${res.executionMs} ms`;
    this.renderGraph();
  }

  previewRecommendation(idx) {
    if (!this.activeResult || this.activeResult.command !== 'RECOMMEND_LINKS') return;
    const rec = (this.activeResult.parsed.recommendations || [])[idx];
    if (!rec) return;
    this.previewRec = { from: rec.from, to: rec.to, cost: rec.estimatedCost };
    document.querySelectorAll('#prevent-result-container .rec-item').forEach(el => {
      el.classList.toggle('active-preview', Number(el.dataset.recIdx) === idx);
    });
    this.renderGraph();
  }

  applyRecommendation(idx) {
    if (!this.activeResult || this.activeResult.command !== 'RECOMMEND_LINKS') return;
    const rec = (this.activeResult.parsed.recommendations || [])[idx];
    if (!rec) return;

    if (rec.actionType === 'UNBLOCK_EXISTING') {
      const e = this.editor.findEdge(rec.from, rec.to);
      if (e && e.blocked) {
        this.editor.toggleBlocked(rec.from, rec.to);
      }
    } else {
      const err = this.editor.addEdge(rec.from, rec.to, rec.estimatedCost, false);
      if (err) {
        alert(err);
        return;
      }
    }

    this.invalidateResults();
    this.refreshAll();
    this.runLinkRecommendations();
  }

  // ---- Isolated Diagnostic Engine Test ----

  async runEngineDiagnosticTest() {
    const btn = this.$('btn-test-engine');
    const resBox = this.$('diag-test-result');

    btn.disabled = true;
    btn.textContent = 'Executing Test on DOSBox...';
    resBox.innerHTML = '<p class="hint-text">Running live test: ENGINE ROUTE 0 3...</p>';

    // Isolated test graph: guaranteed valid, doesn't mutate or corrupt active environment state
    const diagGraph = {
      nodes: [
        { id: 0, label: 'Test_Node_0' },
        { id: 1, label: 'Test_Node_1' },
        { id: 2, label: 'Test_Node_2' },
        { id: 3, label: 'Test_Node_3' }
      ],
      edges: [
        { from: 0, to: 1, cost: 70, directed: 0, blocked: false },
        { from: 1, to: 2, cost: 75, directed: 0, blocked: false },
        { from: 2, to: 3, cost: 50, directed: 0, blocked: false },
        { from: 0, to: 3, cost: 110, directed: 0, blocked: false }
      ]
    };

    const res = await this.api.analyze(
      diagGraph,
      'ROUTE',
      [0, 3],
      -1,
      'diagnostic'
    );

    btn.disabled = false;
    btn.textContent = 'Run Live Engine Diagnostic Test (ROUTE 0 3)';

    if (res.httpOk && res.parsed && res.parsed.status === 'OK') {
      resBox.innerHTML = `
        <div class="result-box" style="border-color:var(--primary);">
          <div class="result-header">
            <span class="badge engine">Test Successful</span>
            <span class="mono">${(res.executionMs/1000).toFixed(2)} s</span>
          </div>
          <pre class="mono" style="font-size:11px; margin-top:6px;">${res.rawResult.trim()}</pre>
          <p class="hint-text" style="margin-top:6px;">Log: ${res.lastLog}</p>
        </div>`;
    } else {
      resBox.innerHTML = `
        <div class="result-box error">
          <div class="result-header"><span class="badge" style="color:var(--error);">Failed</span></div>
          <p style="font-size:12px;">${res.message || 'Execution error'}</p>
        </div>`;
    }

    this.loadEngineLog();
  }

  async loadEngineLog() {
    const logData = await this.api.getLog();
    const viewer = this.$('log-viewer');
    if (logData.entries && logData.entries.length) {
      viewer.textContent = logData.entries.slice(-15).join('\n');
      viewer.scrollTop = viewer.scrollHeight;
    } else {
      viewer.textContent = 'No log entries found in LOG.TXT yet.';
    }
  }

  exportGraphFile() {
    const text = FileBridge.serializeGraph(this.editor.nodes, this.editor.edges);
    const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `GRAPH_${this.currentEnv.toUpperCase()}.TXT`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }
}

// Global instance
let app;
window.addEventListener('DOMContentLoaded', () => {
  app = new CritiPathApp();
});
