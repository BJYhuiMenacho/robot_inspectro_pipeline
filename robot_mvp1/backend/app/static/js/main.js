const wsUri = `ws://${window.location.host}/ws/telemetry`;
const websocket = new WebSocket(wsUri);

let scene, camera, renderer, robotPrism;
let laserState = false;

// 1. INICIALIZACIÓN DEL ENTORNO GRÁFICO 3D (Three.js)
function init3D() {
    const container = document.getElementById("canvas-container");
    const width = container.clientWidth;
    const height = container.clientHeight || 200;

    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
    camera.position.set(0, 3, 5);
    camera.lookAt(0, 0, 0);

    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(width, height);
    container.appendChild(renderer.domElement);

    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);
    const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
    dirLight.position.set(5, 10, 7);
    scene.add(dirLight);

    // Geometría del Prisma Rectangular (Largo en Z: 3, Alto en Y: 1, Ancho en X: 1.5)
    const geometry = new THREE.BoxGeometry(1.5, 1.0, 3.0);
    
    // Frente del robot en Verde Neón para representar la orientación angular de avance
    const materials = [
        new THREE.MeshStandardMaterial({ color: 0x33334d }), // Derecha
        new THREE.MeshStandardMaterial({ color: 0x33334d }), // Izquierda
        new THREE.MeshStandardMaterial({ color: 0x252538 }), // Arriba
        new THREE.MeshStandardMaterial({ color: 0x1c1c2b }), // Abajo
        new THREE.MeshStandardMaterial({ color: 0x33334d }), // Atrás
        new THREE.MeshStandardMaterial({ color: 0x00ffcc })  // Frente
    ];

    robotPrism = new THREE.Mesh(geometry, materials);
    scene.add(robotPrism);

    const gridHelper = new THREE.GridHelper(10, 10, 0x00ffcc, 0x444455);
    gridHelper.position.y = -0.5;
    scene.add(gridHelper);

    animate();
}

function animate() {
    requestAnimationFrame(animate);
    renderer.render(scene, camera);
}

// Redimensionamiento adaptativo del canvas WebGL
window.addEventListener('resize', () => {
    const container = document.getElementById("canvas-container");
    if (!container || !renderer) return;
    const width = container.clientWidth;
    const height = container.clientHeight;
    
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height);
});

// 2. PROCESAMIENTO ASÍNCRONO DE TELEMETRÍA E IMU
websocket.onmessage = function(event) {
    const trama = JSON.parse(event.data);
    const now = Date.now();

    document.getElementById("val-v").innerText = trama.voltage_v.toFixed(2);
    document.getElementById("val-a").innerText = trama.current_a.toFixed(3);
    document.getElementById("val-w").innerText = trama.power_w.toFixed(3);
    document.getElementById("val-t").innerText = trama.cpu_temp_c.toFixed(1);

    const timestamp_ms = trama.timestamp * 1000;
    const red_latency = Math.abs(now - timestamp_ms);
    document.getElementById("val-lat").innerText = red_latency.toFixed(1);

    // Mapeo directo de las variables angulares de actitud (Inclinación espacial)
    const yaw = trama.yaw || 0.0;
    const pitch = trama.pitch || 0.0;
    const roll = trama.roll || 0.0;

    // Modificación matricial exclusiva de las rotaciones de Euler en radianes
    if (robotPrism) {
        robotPrism.rotation.y = THREE.MathUtils.degToRad(yaw);
        robotPrism.rotation.x = THREE.MathUtils.degToRad(pitch);
        robotPrism.rotation.z = THREE.MathUtils.degToRad(roll);
    }
};

// 3. INTERFAZ DE CONTROL DEL LÁSER
function toggleLaser() {
    laserState = !laserState;
    const btn = document.getElementById("btn-laser");
    
    const stateStr = laserState ? "on" : "off";
    const intensityVal = laserState ? 1.0 : 0.0;

    if (laserState) {
        btn.innerText = "Apagar Láser";
        btn.classList.add("active");
    } else {
        btn.innerText = "Encender Láser";
        btn.classList.remove("active");
    }

    fetch('/api/control/laser', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({state: stateStr, intensity: intensityVal})
    });
}

document.addEventListener("DOMContentLoaded", () => {
    init3D();
});
