let graphEditor = null;
let visualizer = null;

// Modal management helpers
function openModal(modalId) {
  document.getElementById(modalId).classList.add('active');
}

function closeModal(modalId) {
  document.getElementById(modalId).classList.remove('active');
}

document.addEventListener('DOMContentLoaded', () => {
  // 1. Initialize core models
  graphEditor = new GraphEditor('graph-svg', 'canvas-container');
  visualizer = new AlgorithmVisualizer(graphEditor);
  
  // Register callback to update dropdown nodes lists on graph modification
  graphEditor.onGraphChanged = () => {
    updateNodeSelectors();
  };
  
  // 2. Setup Mode Toolbars
  const toolButtons = document.querySelectorAll('.tool-btn');
  toolButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      toolButtons.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      graphEditor.setTool(btn.dataset.tool);
    });
  });
  
  // 3. Bind Modals Events
  document.getElementById('node-options-close').addEventListener('click', () => closeModal('node-options-modal'));
  document.getElementById('node-options-cancel').addEventListener('click', () => closeModal('node-options-modal'));
  
  document.getElementById('btn-save-node-options').addEventListener('click', () => {
    const label = document.getElementById('edit-node-label').value;
    const role = document.getElementById('edit-node-role').value;
    graphEditor.confirmNodeEdit(label, role);
  });
  
  document.getElementById('edge-weight-close').addEventListener('click', () => {
    closeModal('edge-weight-modal');
    graphEditor.edgeFromNodeId = null;
    graphEditor.draw();
  });
  
  document.getElementById('edge-weight-cancel').addEventListener('click', () => {
    closeModal('edge-weight-modal');
    graphEditor.edgeFromNodeId = null;
    graphEditor.draw();
  });
  
  document.getElementById('btn-confirm-edge-add').addEventListener('click', () => {
    const weight = parseFloat(document.getElementById('edge-weight-input').value) || 1.0;
    const directed = document.getElementById('edge-directed-input').checked;
    graphEditor.confirmEdgeAdd(weight, directed);
  });
  
  // Save Graph Modal
  document.getElementById('btn-open-save-modal').addEventListener('click', () => {
    document.getElementById('save-graph-name').value = '';
    openModal('save-graph-modal');
  });
  document.getElementById('save-graph-close').addEventListener('click', () => closeModal('save-graph-modal'));
  document.getElementById('save-graph-cancel').addEventListener('click', () => closeModal('save-graph-modal'));
  document.getElementById('btn-confirm-save-graph').addEventListener('click', () => {
    const name = document.getElementById('save-graph-name').value.trim() || 'Custom Network';
    saveGraphToServer(name);
  });

  // Action Buttons
  document.getElementById('btn-clear-canvas').addEventListener('click', () => {
    visualizer.pause();
    graphEditor.clear();
    visualizer.clearConsole();
    visualizer.logConsole("Canvas cleared.", "info");
  });
  
  document.getElementById('btn-solve').addEventListener('click', () => {
    solveRoute();
  });
  
  // 4. Load presets and custom lists
  loadPresets();
  loadCustomGraphs();
  
  // Set default tool
  graphEditor.setTool('select');
});

// Dropdowns syncing
function updateNodeSelectors() {
  const sourceSel = document.getElementById('source-select');
  const destSel = document.getElementById('dest-select');
  
  const oldSourceVal = sourceSel.value;
  const oldDestVal = destSel.value;
  
  sourceSel.innerHTML = '';
  destSel.innerHTML = '';
  
  const nodeIds = Object.keys(graphEditor.nodes).sort();
  
  if (nodeIds.length === 0) {
    const opt = document.createElement('option');
    opt.textContent = '-- No Nodes --';
    sourceSel.appendChild(opt.cloneNode(true));
    destSel.appendChild(opt);
    return;
  }
  
  nodeIds.forEach(id => {
    const label = graphEditor.nodes[id].label;
    const opt = document.createElement('option');
    opt.value = id;
    opt.textContent = `${label} (${id})`;
    
    sourceSel.appendChild(opt.cloneNode(true));
    destSel.appendChild(opt);
  });
  
  // Attempt restore values
  if (graphEditor.startNodeId && nodeIds.includes(graphEditor.startNodeId)) {
    sourceSel.value = graphEditor.startNodeId;
  } else if (nodeIds.includes(oldSourceVal)) {
    sourceSel.value = oldSourceVal;
    graphEditor.startNodeId = oldSourceVal;
  }
  
  if (graphEditor.targetNodeId && nodeIds.includes(graphEditor.targetNodeId)) {
    destSel.value = graphEditor.targetNodeId;
  } else if (nodeIds.includes(oldDestVal)) {
    destSel.value = oldDestVal;
    graphEditor.targetNodeId = oldDestVal;
  }
  
  // Listeners to update start/target properties in editor
  sourceSel.onchange = () => {
    graphEditor.startNodeId = sourceSel.value;
    graphEditor.draw();
  };
  
  destSel.onchange = () => {
    graphEditor.targetNodeId = destSel.value;
    graphEditor.draw();
  };
}

// REST Requests
async function loadPresets() {
  try {
    const res = await fetch('/api/presets');
    const presets = await res.json();
    
    const presetSelect = document.getElementById('preset-select');
    presetSelect.innerHTML = '<option value="">-- Load a Preset Graph --</option>';
    
    for (let key in presets) {
      const opt = document.createElement('option');
      opt.value = key;
      opt.textContent = presets[key].name;
      presetSelect.appendChild(opt);
    }
    
    presetSelect.onchange = () => {
      const key = presetSelect.value;
      if (key && presets[key]) {
        visualizer.pause();
        graphEditor.loadGraph(presets[key]);
        visualizer.clearConsole();
        visualizer.logConsole(`Loaded preset: ${presets[key].name}`, 'info');
      }
    };
    
    // Auto load standard preset first time
    if (presets['standard']) {
      graphEditor.loadGraph(presets['standard']);
      presetSelect.value = 'standard';
    }
  } catch (err) {
    console.error("Failed to load presets:", err);
  }
}

async function loadCustomGraphs() {
  try {
    const res = await fetch('/api/graphs');
    const list = await res.json();
    
    const customListDiv = document.getElementById('custom-graphs-list');
    customListDiv.innerHTML = '';
    
    if (list.length === 0) {
      customListDiv.innerHTML = '<div style="color:var(--text-dark); font-size:0.8rem; text-align:center; padding: 10px;">No saved networks.</div>';
      return;
    }
    
    list.forEach(g => {
      const row = document.createElement('div');
      row.className = 'stat-item';
      row.style.padding = '8px';
      
      const label = document.createElement('span');
      label.textContent = g.name;
      label.style.cursor = 'pointer';
      label.style.fontSize = '0.85rem';
      label.addEventListener('click', () => {
        visualizer.pause();
        graphEditor.loadGraph(g.data);
        visualizer.clearConsole();
        visualizer.logConsole(`Loaded custom graph: ${g.name}`, 'info');
      });
      
      const btnDel = document.createElement('button');
      btnDel.className = 'tool-btn';
      btnDel.style.width = '24px';
      btnDel.style.height = '24px';
      btnDel.style.color = 'var(--error)';
      btnDel.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></svg>';
      btnDel.addEventListener('click', (e) => {
        e.stopPropagation();
        deleteGraphFromServer(g.id, g.name);
      });
      
      row.appendChild(label);
      row.appendChild(btnDel);
      customListDiv.appendChild(row);
    });
  } catch (err) {
    console.error("Failed to load custom graphs:", err);
  }
}

async function saveGraphToServer(name) {
  const payload = {
    name: name,
    graph: graphEditor.getGraphData()
  };
  
  try {
    const res = await fetch('/api/graphs', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const result = await res.json();
    if (result.success) {
      closeModal('save-graph-modal');
      loadCustomGraphs();
      visualizer.logConsole(`Graph '${name}' saved to backend SQLite.`, 'success');
    }
  } catch (err) {
    console.error("Failed to save graph:", err);
  }
}

async function deleteGraphFromServer(id, name) {
  if (!confirm(`Are you sure you want to delete '${name}'?`)) return;
  try {
    const res = await fetch(`/api/graphs/${id}`, { method: 'DELETE' });
    const result = await res.json();
    if (result.success) {
      loadCustomGraphs();
      visualizer.logConsole(`Deleted graph '${name}' from server.`, 'warning');
    }
  } catch (err) {
    console.error("Failed to delete graph:", err);
  }
}

async function solveRoute() {
  const algo = document.getElementById('algorithm-select').value;
  const source = document.getElementById('source-select').value;
  const destination = document.getElementById('dest-select').value;
  
  if (!source || !destination || source.includes('--') || destination.includes('--')) {
    visualizer.logConsole("Error: Please select or add source and destination nodes first.", "error");
    return;
  }
  
  if (source === destination) {
    visualizer.logConsole("Error: Source and Destination nodes cannot be the same.", "error");
    return;
  }
  
  const payload = {
    graph: graphEditor.getGraphData(),
    source,
    destination,
    algorithm: algo
  };
  
  visualizer.logConsole(`Solving path from ${source} to ${destination} using ${algo.toUpperCase()}...`, 'info');
  
  try {
    const res = await fetch('/api/solve', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    
    if (res.status !== 200) {
      const errData = await res.json();
      visualizer.logConsole(`Server Error: ${errData.error}`, 'error');
      return;
    }
    
    const result = await res.json();
    visualizer.loadSteps(result.steps, algo, result.path, result.distance);
    
  } catch (err) {
    visualizer.logConsole(`Failed to query API: ${err.message}`, 'error');
  }
}
