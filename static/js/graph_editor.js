class GraphEditor {
  constructor(svgElementId, containerElementId) {
    this.svg = document.getElementById(svgElementId);
    this.container = document.getElementById(containerElementId);
    
    this.nodes = {}; // id -> { id, label, x, y }
    this.edges = []; // array of { id, from, to, weight, directed }
    
    this.activeTool = 'select'; // select, node, edge, delete
    this.selectedNodeId = null;
    this.draggingNodeId = null;
    
    this.startNodeId = null;
    this.targetNodeId = null;
    
    this.edgeFromNodeId = null; // Temp storage during edge creation
    
    this.onGraphChanged = () => {};
    
    this.setupListeners();
    this.initArrowMarker();
  }
  
  setTool(tool) {
    this.activeTool = tool;
    
    // Clear temp states
    this.edgeFromNodeId = null;
    this.selectedNodeId = null;
    
    // Update container classes for cursors
    this.container.className = 'canvas-container';
    this.container.classList.add(`tool-${tool}`);
    
    this.draw();
  }
  
  initArrowMarker() {
    // Check if defs exists, if not create
    let defs = this.svg.querySelector('defs');
    if (!defs) {
      defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
      this.svg.appendChild(defs);
    }
    
    // Create arrow marker for directed edges
    let marker = document.createElementNS('http://www.w3.org/2000/svg', 'marker');
    marker.setAttribute('id', 'arrow');
    marker.setAttribute('viewBox', '0 0 10 10');
    marker.setAttribute('refX', '20'); // distance from node center (radius is 15)
    marker.setAttribute('refY', '5');
    marker.setAttribute('markerWidth', '6');
    marker.setAttribute('markerHeight', '6');
    marker.setAttribute('orient', 'auto-start-reverse');
    
    let path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', 'M 0 0 L 10 5 L 0 10 z');
    path.setAttribute('fill', '#94a3b8');
    
    marker.appendChild(path);
    defs.appendChild(marker);
  }
  
  setupListeners() {
    // Double click to add node
    this.container.addEventListener('dblclick', (e) => {
      if (this.activeTool !== 'node') return;
      
      const rect = this.svg.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      
      const nodeId = this.generateNodeId();
      this.addNode(nodeId, nodeId, x, y);
    });
    
    // Mouse up on window to finish dragging
    window.addEventListener('mouseup', () => {
      if (this.draggingNodeId) {
        this.draggingNodeId = null;
        this.onGraphChanged();
      }
    });
    
    // Mouse move on canvas for dragging
    this.svg.addEventListener('mousemove', (e) => {
      if (!this.draggingNodeId) return;
      
      const rect = this.svg.getBoundingClientRect();
      const x = Math.max(20, Math.min(rect.width - 20, e.clientX - rect.left));
      const y = Math.max(20, Math.min(rect.height - 20, e.clientY - rect.top));
      
      this.nodes[this.draggingNodeId].x = Math.round(x);
      this.nodes[this.draggingNodeId].y = Math.round(y);
      this.draw();
    });
  }
  
  generateNodeId() {
    const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    for (let char of alphabet) {
      if (!this.nodes[char]) return char;
    }
    // Fallback if alphabet exhausted
    let i = 1;
    while (this.nodes[`N${i}`]) {
      i++;
    }
    return `N${i}`;
  }
  
  addNode(id, label, x, y) {
    if (this.nodes[id]) return;
    this.nodes[id] = { id, label, x, y };
    
    // Set default start/target if none exist
    if (!this.startNodeId) this.startNodeId = id;
    else if (!this.targetNodeId && id !== this.startNodeId) this.targetNodeId = id;
    
    this.draw();
    this.onGraphChanged();
  }
  
  addEdge(from, to, weight, directed = false) {
    // Check duplicate
    const exists = this.edges.some(e => 
      (e.from === from && e.to === to) || 
      (!directed && !e.directed && e.from === to && e.to === from)
    );
    if (exists) return;
    
    const edgeId = `e_${from}_${to}_${Date.now()}`;
    this.edges.push({ id: edgeId, from, to, weight: parseFloat(weight), directed });
    this.draw();
    this.onGraphChanged();
  }
  
  deleteNode(nodeId) {
    // Remove connecting edges
    this.edges = this.edges.filter(e => e.from !== nodeId && e.to !== nodeId);
    delete this.nodes[nodeId];
    
    // Clean up start / target ids
    if (this.startNodeId === nodeId) {
      const remainingKeys = Object.keys(this.nodes);
      this.startNodeId = remainingKeys.length > 0 ? remainingKeys[0] : null;
    }
    if (this.targetNodeId === nodeId) {
      const remainingKeys = Object.keys(this.nodes);
      this.targetNodeId = remainingKeys.length > 1 ? remainingKeys[1] : null;
    }
    
    this.draw();
    this.onGraphChanged();
  }
  
  deleteEdge(edgeId) {
    this.edges = this.edges.filter(e => e.id !== edgeId);
    this.draw();
    this.onGraphChanged();
  }
  
  clear() {
    this.nodes = {};
    this.edges = [];
    this.startNodeId = null;
    this.targetNodeId = null;
    this.edgeFromNodeId = null;
    this.selectedNodeId = null;
    this.draw();
    this.onGraphChanged();
  }
  
  loadGraph(graphData) {
    this.nodes = JSON.parse(JSON.stringify(graphData.nodes || {}));
    this.edges = JSON.parse(JSON.stringify(graphData.edges || []));
    
    const nodeIds = Object.keys(this.nodes);
    this.startNodeId = nodeIds.length > 0 ? nodeIds[0] : null;
    // Find a default target different from start if possible
    this.targetNodeId = nodeIds.length > 1 ? nodeIds[1] : null;
    // Scan if there are nodes labeled "Start" or "Target" to map them
    for (let nid in this.nodes) {
      if (this.nodes[nid].label.toLowerCase().includes('start')) {
        this.startNodeId = nid;
      }
      if (this.nodes[nid].label.toLowerCase().includes('end') || this.nodes[nid].label.toLowerCase().includes('target')) {
        this.targetNodeId = nid;
      }
    }
    
    this.draw();
    this.onGraphChanged();
  }
  
  getGraphData() {
    return {
      nodes: this.nodes,
      edges: this.edges
    };
  }
  
  draw() {
    // Clear current contents except defs
    const defs = this.svg.querySelector('defs');
    this.svg.innerHTML = '';
    if (defs) this.svg.appendChild(defs);
    
    // 1. Draw Edges
    this.edges.forEach(edge => {
      const fromNode = this.nodes[edge.from];
      const toNode = this.nodes[edge.to];
      if (!fromNode || !toNode) return;
      
      const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
      line.setAttribute('id', `line-${edge.id}`);
      line.setAttribute('x1', fromNode.x);
      line.setAttribute('y1', fromNode.y);
      line.setAttribute('x2', toNode.x);
      line.setAttribute('y2', toNode.y);
      line.setAttribute('class', 'svg-edge');
      if (edge.directed) {
        line.classList.add('directed');
      }
      
      // Edge delete handler
      line.addEventListener('click', (e) => {
        e.stopPropagation();
        if (this.activeTool === 'delete') {
          this.deleteEdge(edge.id);
        }
      });
      
      this.svg.appendChild(line);
      
      // Draw weight labels
      const midX = (fromNode.x + toNode.x) / 2;
      const midY = (fromNode.y + toNode.y) / 2;
      
      const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
      g.setAttribute('transform', `translate(${midX}, ${midY})`);
      
      const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
      rect.setAttribute('class', 'svg-edge-weight-bg');
      rect.setAttribute('x', '-16');
      rect.setAttribute('y', '-10');
      rect.setAttribute('width', '32');
      rect.setAttribute('height', '20');
      
      const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      text.setAttribute('class', 'svg-edge-weight-text');
      text.textContent = edge.weight;
      
      g.appendChild(rect);
      g.appendChild(text);
      this.svg.appendChild(g);
    });
    
    // 2. Draw Nodes
    for (let id in this.nodes) {
      const node = this.nodes[id];
      
      const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
      g.setAttribute('class', 'svg-node-group');
      g.setAttribute('id', `node-group-${node.id}`);
      g.setAttribute('transform', `translate(${node.x}, ${node.y})`);
      
      // Node invisible shadow for easier clicking
      const shadow = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      shadow.setAttribute('r', '22');
      shadow.setAttribute('class', 'svg-node-shadow');
      
      // Actual circle node
      const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      circle.setAttribute('r', '16');
      circle.setAttribute('id', `node-${node.id}`);
      circle.setAttribute('class', 'svg-node');
      
      if (node.id === this.startNodeId) {
        circle.classList.add('start-node');
      } else if (node.id === this.targetNodeId) {
        circle.classList.add('target-node');
      }
      
      const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      text.setAttribute('class', 'svg-node-text');
      text.textContent = node.label;
      
      g.appendChild(shadow);
      g.appendChild(circle);
      g.appendChild(text);
      
      // Node events
      g.addEventListener('mousedown', (e) => {
        e.stopPropagation();
        if (this.activeTool === 'select') {
          this.draggingNodeId = node.id;
          this.selectedNodeId = node.id;
          this.showNodeOptionsModal(node.id, e.clientX, e.clientY);
        } else if (this.activeTool === 'edge') {
          if (!this.edgeFromNodeId) {
            this.edgeFromNodeId = node.id;
            circle.style.stroke = 'var(--warning)';
          } else {
            if (this.edgeFromNodeId !== node.id) {
              this.showEdgeWeightModal(this.edgeFromNodeId, node.id);
            } else {
              this.edgeFromNodeId = null;
              this.draw();
            }
          }
        } else if (this.activeTool === 'delete') {
          this.deleteNode(node.id);
        }
      });
      
      this.svg.appendChild(g);
    }
  }
  
  showNodeOptionsModal(nodeId, clickX, clickY) {
    // We can show options: Set as Start, Set as Target, Edit Label
    this.selectedNodeId = nodeId;
    const node = this.nodes[nodeId];
    
    // Open a simple html form overlay
    const modal = document.getElementById('node-options-modal');
    document.getElementById('edit-node-label').value = node.label;
    
    // Select dropdown setup
    const roleSelect = document.getElementById('edit-node-role');
    if (this.startNodeId === nodeId) {
      roleSelect.value = 'start';
    } else if (this.targetNodeId === nodeId) {
      roleSelect.value = 'target';
    } else {
      roleSelect.value = 'none';
    }
    
    openModal('node-options-modal');
  }
  
  showEdgeWeightModal(fromId, toId) {
    document.getElementById('edge-from-label').textContent = fromId;
    document.getElementById('edge-to-label').textContent = toId;
    document.getElementById('edge-weight-input').value = '5';
    document.getElementById('edge-directed-input').checked = false;
    
    this.tempEdgeConnection = { from: fromId, to: toId };
    openModal('edge-weight-modal');
  }
  
  confirmNodeEdit(label, role) {
    if (!this.selectedNodeId) return;
    const node = this.nodes[this.selectedNodeId];
    node.label = label.trim() || node.id;
    
    if (role === 'start') {
      if (this.targetNodeId === this.selectedNodeId) this.targetNodeId = null;
      this.startNodeId = this.selectedNodeId;
    } else if (role === 'target') {
      if (this.startNodeId === this.selectedNodeId) this.startNodeId = null;
      this.targetNodeId = this.selectedNodeId;
    } else {
      if (this.startNodeId === this.selectedNodeId) this.startNodeId = null;
      if (this.targetNodeId === this.selectedNodeId) this.targetNodeId = null;
    }
    
    closeModal('node-options-modal');
    this.selectedNodeId = null;
    this.draw();
    this.onGraphChanged();
  }
  
  confirmEdgeAdd(weight, directed) {
    if (!this.tempEdgeConnection) return;
    const { from, to } = this.tempEdgeConnection;
    
    this.addEdge(from, to, weight, directed);
    
    closeModal('edge-weight-modal');
    this.tempEdgeConnection = null;
    this.edgeFromNodeId = null;
    this.draw();
  }
  
  // Highlighting states during algorithm animations
  highlightStep(currentNode, neighborNode, visitedList, distances, parentMap, algorithm) {
    // Reset highlights
    this.draw();
    
    // Highlight Visited Nodes
    if (visitedList && Array.isArray(visitedList)) {
      visitedList.forEach(nodeId => {
        const circle = document.getElementById(`node-${nodeId}`);
        if (circle) circle.classList.add('visited');
      });
    }
    
    // Highlight Parent Edges (Shortest paths discovered so far)
    if (parentMap && typeof parentMap === 'object') {
      for (let childId in parentMap) {
        const parentId = parentMap[childId];
        if (parentId) {
          // Find matching edge
          const edge = this.edges.find(e => 
            (e.from === parentId && e.to === childId) ||
            (!e.directed && e.from === childId && e.to === parentId)
          );
          if (edge) {
            const line = document.getElementById(`line-${edge.id}`);
            if (line) line.classList.add('relaxed');
          }
        }
      }
    }
    
    // Highlight Neighbor / Examining Node
    if (neighborNode) {
      const circle = document.getElementById(`node-${neighborNode}`);
      if (circle) {
        circle.classList.remove('visited');
        circle.classList.add('examining');
      }
      
      // Find edge connecting currentNode and neighborNode to make it dashed animate
      if (currentNode) {
        const edge = this.edges.find(e => 
          (e.from === currentNode && e.to === neighborNode) ||
          (!e.directed && e.from === neighborNode && e.to === currentNode)
        );
        if (edge) {
          const line = document.getElementById(`line-${edge.id}`);
          if (line) line.classList.add('examining');
        }
      }
    }
    
    // Highlight Current Active Node
    if (currentNode) {
      const circle = document.getElementById(`node-${currentNode}`);
      if (circle) {
        circle.classList.remove('visited', 'examining');
        circle.classList.add('examining'); // styled to blink/pulse
      }
    }
  }
  
  // Color the final successful shortest path
  highlightFinalPath(path) {
    this.draw(); // Reset to neutral
    if (!path || path.length < 2) return;
    
    // Highlight path edges and nodes
    for (let i = 0; i < path.length; i++) {
      const u = path[i];
      const circle = document.getElementById(`node-${u}`);
      if (circle) circle.classList.add('active-path');
      
      if (i < path.length - 1) {
        const v = path[i + 1];
        const edge = this.edges.find(e => 
          (e.from === u && e.to === v) ||
          (!e.directed && e.from === v && e.to === u)
        );
        if (edge) {
          const line = document.getElementById(`line-${edge.id}`);
          if (line) line.classList.add('active-path');
        }
      }
    }
  }
}
