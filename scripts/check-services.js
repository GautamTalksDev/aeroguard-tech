/**
 * Check if required services are running before tests
 */
const http = require('http');

console.log('========================================');
console.log('Checking Services...');
console.log('========================================\n');

async function checkService(name, url) {
    return new Promise((resolve) => {
        const request = http.get(url, (res) => {
            if (res.statusCode === 200) {
                console.log(`✓ ${name} is running`);
                resolve(true);
            } else {
                console.log(`✗ ${name} returned status ${res.statusCode}`);
                resolve(false);
            }
        });

        request.on('error', () => {
            console.log(`✗ ${name} is not running`);
            resolve(false);
        });

        request.setTimeout(2000, () => {
            request.destroy();
            console.log(`✗ ${name} connection timeout`);
            resolve(false);
        });
    });
}

async function main() {
    const apiRunning = await checkService('API Server', 'http://127.0.0.1:8000/health');

    console.log('\n========================================');

    if (!apiRunning) {
        console.log('ERROR: API server is not running!');
        console.log('\nTo start the API server:');
        console.log('  cd packages/api');
        console.log('  .venv\\Scripts\\activate  # Windows');
        console.log('  uvicorn main:app --host 127.0.0.1 --port 8000');
        console.log('========================================\n');
        process.exit(1);
    }

    console.log('All services are running!');
    console.log('========================================\n');
}

main();
