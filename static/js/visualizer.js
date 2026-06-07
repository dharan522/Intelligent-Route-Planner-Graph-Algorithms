const PSEUDOCODES = {
  dijkstra: [
    "dist[start] = 0, others = Infinity",
    "insert (0, start) into Priority Queue PQ",
    "while PQ is not empty:",
    "  pop node u with min distance d",
    "  if u is visited skip; else mark u visited",
    "  if u == destination path is found!",
    "  for each neighbor v of u with edge weight w:",
    "    alt = dist[u] + w",
    "    if alt < dist[v]:",
    "      dist[v] = alt, parent[v] = u",
    "      push (alt, v) to PQ"
  ],
  astar: [
    "dist[start] = 0, others = Infinity",
    "f_score[start] = dist[start] + h(start, end)",
    "insert (f_score[start], start) into PQ",
    "while PQ is not empty:",
    "  pop u with min f_score",
    "  if u is visited skip; else mark u visited",
    "  if u == destination path is found!",
    "  for each neighbor v of u with edge weight w:",
    "    g_score = dist[u] + w",
    "    if g_score < dist[v]:",
    "      dist[v] = g_score, parent[v] = u",
    "      f_score[v] = dist[v] + h(v, end)",
    "      push (f_score[v], v) to PQ"
  ],
  bellman_ford: [
    "dist[start] = 0, others = Infinity",
    "for i from 1 to |V| - 1 iterations:",
    "  for each edge u -> v with weight w:",
    "    alt = dist[u] + w",
    "    if alt < dist[v]:",
    "      dist[v] = alt, parent[v] = u",
    "for each edge u -> v with weight w:",
    "  if dist[u] + w < dist[v]:",
    "    error: negative weight cycle detected!"
  ],
  bfs: [
    "dist[start] = 0, others = Infinity",
    "enqueue start into Queue Q, mark visited",
    "while Q is not empty:",
    "  dequeue u from front of Q",
    "  if u == destination path is found!",
    "  for each neighbor v of u:",
    "    if v is not visited:",
    "      mark v visited, set parent[v] = u",
    "      set dist[v] = dist[u] + 1",
    "      enqueue v into Q"
  ],
  dfs: [
    "push (start, path=[start], cost=0) to Stack S",
    "while S is not empty:",
    "  pop u and path from S",
    "  if u is visited skip; else mark visited",
    "  if u == destination path is found!",
    "  for each neighbor v of u:",
    "    if v is not visited:",
    "      set parent[v] = u, dist[v] = dist[u] + w",
    "      push v and updated path to S"
  ]
};

class AlgorithmVisualizer {
  constructor(editor) {
    this.editor = editor;
    this.steps = [];
    this.currentIndex = -1;
    this.isPlaying = false;
    this.speed = 1000; // ms per step
    this.intervalId = null;
    this.algorithm = null;
    this.finalPath = [];
    
    this.setupUIReferences();
    this.setupListeners();
  }
  
  setupUIReferences() {
    this.codeContainer = document.getElementById('code-container');
    this.distancesTable = document.getElementById('distances-table-body');
    this.queueDisplay = document.getElementById('queue-content');
    this.consoleBody = document.getElementById('console-body');
    
    // Playback Buttons
    this.btnPlay = document.getElementById('btn-play');
    this.btnPrev = document.getElementById('btn-prev');
    this.btnNext = document.getElementById('btn-next');
    this.btnReset = document.getElementById('btn-reset');
    this.btnEnd = document.getElementById('btn-end');
    
    this.progressText = document.getElementById('playback-progress');
    this.speedRange = document.getElementById('speed-range');
    
    // Summary values
    this.statDistance = document.getElementById('stat-distance');
    this.statSteps = document.getElementById('stat-steps');
  }
  
  setupListeners() {
    this.btnPlay.addEventListener('click', () => this.togglePlay());
    this.btnPrev.addEventListener('click', () => this.stepBackward());
    this.btnNext.addEventListener('click', () => this.stepForward());
    this.btnReset.addEventListener('click', () => this.reset());
    this.btnEnd.addEventListener('click', () => this.skipToEnd());
    
    this.speedRange.addEventListener('input', (e) => {
      this.speed = parseInt(e.target.value);
      if (this.isPlaying) {
        this.pause();
        this.play();
      }
    });
  }
  
  loadSteps(steps, algorithm, path, distance) {
    this.pause();
    this.steps = steps;
    this.algorithm = algorithm;
    this.finalPath = path;
    this.currentIndex = 0;
    
    this.statDistance.textContent = distance !== undefined ? distance : 'N/A';
    this.statSteps.textContent = steps.length;
    
    this.clearConsole();
    this.renderPseudocode();
    this.renderCurrentStep();
    
    this.logConsole(`Algorithm solved. ${steps.length} simulation steps recorded.`, 'info');
  }
  
  renderPseudocode() {
    this.codeContainer.innerHTML = '';
    const lines = PSEUDOCODES[this.algorithm] || [];
    lines.forEach((lineText, idx) => {
      const lineDiv = document.createElement('div');
      lineDiv.className = 'code-line';
      lineDiv.id = `code-line-${idx + 1}`;
      lineDiv.textContent = `${idx + 1}. ${lineText}`;
      this.codeContainer.appendChild(lineDiv);
    });
  }
  
  togglePlay() {
    if (this.isPlaying) {
      this.pause();
    } else {
      this.play();
    }
  }
  
  play() {
    if (this.steps.length === 0) return;
    if (this.currentIndex >= this.steps.length - 1) {
      this.currentIndex = 0;
    }
    
    this.isPlaying = true;
    this.btnPlay.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="14" y="4" width="4" height="16" rx="1"/><rect x="6" y="4" width="4" height="16" rx="1"/></svg>'; // Pause icon
    
    this.intervalId = setInterval(() => {
      if (!this.stepForward()) {
        this.pause();
      }
    }, this.speed);
  }
  
  pause() {
    this.isPlaying = false;
    this.btnPlay.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><polygon points="6 3 20 12 6 21 6 3"/></svg>'; // Play icon
    if (this.intervalId) {
      clearInterval(this.intervalId);
      this.intervalId = null;
    }
  }
  
  stepForward() {
    if (this.steps.length === 0) return false;
    if (this.currentIndex >= this.steps.length - 1) {
      // Finished all steps, show final path
      this.editor.highlightFinalPath(this.finalPath);
      this.logConsole("Algorithm completed. Shortest path highlighted in green.", "success");
      return false;
    }
    this.currentIndex++;
    this.renderCurrentStep();
    return true;
  }
  
  stepBackward() {
    if (this.steps.length === 0 || this.currentIndex <= 0) return;
    this.currentIndex--;
    this.renderCurrentStep();
  }
  
  reset() {
    this.pause();
    if (this.steps.length > 0) {
      this.currentIndex = 0;
      this.renderCurrentStep();
      this.clearConsole();
      this.logConsole("Visualizer reset to step 0.", "info");
    }
  }
  
  skipToEnd() {
    this.pause();
    if (this.steps.length > 0) {
      this.currentIndex = this.steps.length - 1;
      this.renderCurrentStep();
      this.editor.highlightFinalPath(this.finalPath);
      this.logConsole("Skipped to end. Final path highlighted.", "success");
    }
  }
  
  renderCurrentStep() {
    if (this.steps.length === 0 || this.currentIndex < 0) return;
    
    const step = this.steps[this.currentIndex];
    
    // Update progress text
    this.progressText.textContent = `${this.currentIndex + 1} / ${this.steps.length}`;
    
    // 1. Highlight graph elements
    this.editor.highlightStep(
      step.currentNode,
      step.neighborNode,
      step.visited,
      step.distances,
      step.parent,
      this.algorithm
    );
    
    // 2. Highlight pseudocode line
    const codeLines = this.codeContainer.querySelectorAll('.code-line');
    codeLines.forEach(l => l.classList.remove('active'));
    
    const activeLineDiv = document.getElementById(`code-line-${step.line}`);
    if (activeLineDiv) {
      activeLineDiv.classList.add('active');
      activeLineDiv.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }
    
    // 3. Update Queue/Data structure panel
    let dsTitle = "Priority Queue";
    if (this.algorithm === "bfs") dsTitle = "Queue (FIFO)";
    else if (this.algorithm === "dfs") dsTitle = "Stack (LIFO)";
    else if (this.algorithm === "bellman_ford") dsTitle = "Bellman-Ford Stats";
    
    document.getElementById('ds-title-header').textContent = dsTitle;
    
    if (step.queue && step.queue.length > 0) {
      this.queueDisplay.textContent = step.queue.join('\n');
    } else {
      this.queueDisplay.textContent = "(empty)";
    }
    
    // 4. Update Distances Table
    this.distancesTable.innerHTML = '';
    const sortedNodeIds = Object.keys(step.distances).sort();
    sortedNodeIds.forEach(nid => {
      const tr = document.createElement('div');
      tr.className = 'table-row';
      
      const c1 = document.createElement('div');
      c1.className = 'cell';
      c1.textContent = nid;
      
      const c2 = document.createElement('div');
      c2.className = 'cell dist-cell';
      c2.textContent = step.distances[nid];
      
      const c3 = document.createElement('div');
      c3.className = 'cell';
      c3.textContent = step.parent[nid] || '-';
      
      tr.appendChild(c1);
      tr.appendChild(c2);
      tr.appendChild(c3);
      this.distancesTable.appendChild(tr);
    });
    
    // 5. Append step description to console
    let type = 'info';
    if (step.desc.toLowerCase().includes('success') || step.desc.toLowerCase().includes('shortest path found')) {
      type = 'success';
    } else if (step.desc.toLowerCase().includes('error') || step.desc.toLowerCase().includes('cycle')) {
      type = 'error';
    } else if (step.desc.toLowerCase().includes('update') || step.desc.toLowerCase().includes('relax')) {
      type = 'highlight';
    }
    this.logConsole(step.desc, type);
  }
  
  logConsole(message, type = 'info') {
    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    
    const line = document.createElement('div');
    line.className = 'console-line';
    
    const timeSpan = document.createElement('span');
    timeSpan.className = 'console-timestamp';
    timeSpan.textContent = `[${time}]`;
    
    const textSpan = document.createElement('span');
    textSpan.className = `console-text ${type}`;
    textSpan.textContent = message;
    
    line.appendChild(timeSpan);
    line.appendChild(textSpan);
    
    this.consoleBody.appendChild(line);
    this.consoleBody.scrollTop = this.consoleBody.scrollHeight;
  }
  
  clearConsole() {
    this.consoleBody.innerHTML = '';
  }
}
