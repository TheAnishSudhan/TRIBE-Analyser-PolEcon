// TRIBEv2 Neural Analyser - Immersive HUD
let scene, camera, renderer, brain, controls, raycaster, mouse;
const ROI_POINTS = {};
const COLORS = [0x00d2ff, 0xf222ff, 0x9d50bb, 0xffff00, 0x00ff00, 0xff4e00, 0xffffff, 0x00ff7f];

const LOCATIONS = {
    "Amygdala": { x: 0.8, y: -0.4, z: 0.6 },
    "Thalamus": { x: 0.35, y: 0.2, z: 0.2 },
    "Hippocampus": { x: 0.6, y: -0.5, z: 0.1 },
    "Caudate": { x: 0.45, y: 0.6, z: 0.4 },
    "Putamen": { x: 0.8, y: 0.1, z: 0.4 },
    "Brain-Stem": { x: 0, y: -1.2, z: -0.4 }
};

function init3D() {
    const container = document.getElementById('canvas-container');
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.set(0, 0, 7);
    
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    container.appendChild(renderer.domElement);

    controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.5;

    raycaster = new THREE.Raycaster();
    mouse = new THREE.Vector2();

    setupLights();
    createSystem();
    animate();
    
    window.onresize = () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    };
    window.onmousemove = onMouseMove;
}

function setupLights() {
    scene.add(new THREE.AmbientLight(0xffffff, 0.3));
    [[10,10,10,0x00d2ff], [-10,-10,10,0xf222ff]].forEach(([x,y,z,c]) => {
        const p = new THREE.PointLight(c, 1.5, 50);
        p.position.set(x,y,z);
        scene.add(p);
    });
}

function createSystem() {
    brain = new THREE.Group();
    const shellGeo = new THREE.IcosahedronGeometry(2.5, 4);
    const pos = shellGeo.attributes.position.array;
    for (let i = 0; i < pos.length; i += 3) {
        const v = new THREE.Vector3(pos[i], pos[i+1], pos[i+2]);
        v.x *= 0.85; v.y *= 1.15; v.z *= 1.45;
        const n = Math.sin(v.x * 5) * Math.cos(v.y * 5) * 0.1;
        v.addScaledVector(v.normalize(), n);
        pos[i] = v.x; pos[i+1] = v.y; pos[i+2] = v.z;
    }
    const shell = new THREE.Mesh(shellGeo, new THREE.MeshPhongMaterial({ color: 0x00d2ff, wireframe: true, transparent: true, opacity: 0.1 }));
    brain.add(shell);

    Object.keys(LOCATIONS).forEach(name => {
        const sides = name === "Brain-Stem" ? [1] : [-1, 1];
        sides.forEach(side => {
            const loc = LOCATIONS[name];
            const g = new THREE.Group();
            g.position.set(loc.x * side, loc.y, loc.z);
            const core = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 16), new THREE.MeshPhongMaterial({ color: 0x9d50bb, emissive: 0x9d50bb, emissiveIntensity: 0.5, transparent: true, opacity: 0.8 }));
            const glow = new THREE.Mesh(new THREE.SphereGeometry(0.25, 16, 16), new THREE.MeshBasicMaterial({ color: 0x00d2ff, transparent: true, opacity: 0.1, blending: THREE.AdditiveBlending }));
            g.add(core); g.add(glow);
            const key = (side < 0 ? "Left " : "Right ") + name;
            g.userData = { name: key, activeWords: [] };
            ROI_POINTS[key] = g;
            brain.add(g);
        });
    });
    scene.add(brain);
}

function onMouseMove(e) {
    mouse.x = (e.clientX / window.innerWidth) * 2 - 1;
    mouse.y = -(e.clientY / window.innerHeight) * 2 + 1;
    raycaster.setFromCamera(mouse, camera);
    const targets = Object.values(ROI_POINTS).map(g => g.children[0]);
    const hits = raycaster.intersectObjects(targets);
    const tip = document.getElementById('hover-tooltip');
    if (hits.length > 0) {
        const obj = hits[0].object.parent;
        if (obj.userData.activeWords.length > 0) {
            tip.classList.remove('hidden');
            tip.style.left = e.clientX + 10 + "px";
            tip.style.top = e.clientY - 15 + "px";
            tip.innerText = `${obj.userData.name}: [${obj.userData.activeWords.join(', ')}]`;
            return;
        }
    }
    tip.classList.add('hidden');
}

function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
}

function highlightPoint(regions, word, colorIdx) {
    const color = COLORS[colorIdx % COLORS.length];
    regions.forEach(r => {
        Object.keys(ROI_POINTS).forEach(key => {
            if (key.includes(r)) {
                const g = ROI_POINTS[key];
                if (!g.userData.activeWords.includes(word)) g.userData.activeWords.push(word);
                g.children[0].material.color.setHex(color);
                g.children[0].material.emissive.setHex(color);
                g.children[0].material.emissiveIntensity = 5.0;
                g.children[1].material.color.setHex(color);
                g.children[1].material.opacity = 0.6;
                g.scale.set(2, 2, 2);
                setTimeout(() => {
                    g.scale.set(1, 1, 1);
                    g.children[0].material.emissiveIntensity = 0.5;
                    g.children[1].material.opacity = 0.1;
                    setTimeout(() => {
                        g.userData.activeWords = g.userData.activeWords.filter(w => w !== word);
                        if (g.userData.activeWords.length === 0) {
                            g.children[0].material.color.setHex(0x9d50bb);
                            g.children[1].material.color.setHex(0x00d2ff);
                        }
                    }, 10000);
                }, 4000);
            }
        });
    });
}

function displayResult(data, idx) {
    const list = document.getElementById('results-list');
    const color = COLORS[idx % COLORS.length];
    const colorHex = `#${color.toString(16).padStart(6, '0')}`;
    const card = document.createElement('div');
    card.className = 'result-card';
    card.style.borderLeftColor = colorHex;
    card.onclick = () => card.classList.toggle('minimized');
    card.innerHTML = `
        <h3>NEURAL FREQUENCY: "${data.input}"</h3>
        <div class="emotion" style="color: ${colorHex}">${data.emotion}</div>
        <div class="content-box">
            <p>${data.pattern}</p>
        </div>
    `;
    list.prepend(card);
}

async function analyzeText() {
    const input = document.getElementById('text-input').value;
    if (!input) return;
    const btn = document.getElementById('analyze-btn');
    btn.innerText = "...";
    try {
        const res = await fetch('/analyze', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({text: input})});
        const result = await res.json();
        if (result.status === 'success') {
            result.data.forEach((item, idx) => {
                highlightPoint(item.regions, item.input, idx);
                displayResult(item, idx);
            });
        }
    } finally {
        btn.innerText = "SCAN";
        document.getElementById('text-input').value = "";
    }
}

window.onload = init3D;
document.getElementById('analyze-btn').onclick = analyzeText;
document.getElementById('clear-btn').onclick = () => { document.getElementById('results-list').innerHTML = ''; };
document.getElementById('text-input').onkeypress = (e) => { if(e.key === 'Enter') analyzeText(); };
