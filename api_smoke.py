"""Exercise all four APIs using isolated local server processes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
SERVICES = [('cloudscope', 8000), ('pulsegrid', 8001),
            ('docatlas', 8002), ('eventflow', 8003)]


def request(port, path, method='GET', payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(f'http://127.0.0.1:{port}{path}', method=method,
                  data=data, headers={'Content-Type': 'application/json'})
    with urlopen(req, timeout=20) as response:
        if 'text/html' in response.headers.get('Content-Type', ''):
            return response.read().decode()
        return json.load(response)


def wait_for_server(process, name, port):
    for _ in range(100):
        if process.poll() is not None:
            raise RuntimeError(f'{name} exited during startup')
        try:
            if '<html' in request(port, '/'):
                return
        except (URLError, OSError):
            pass
        time.sleep(.2)
    raise RuntimeError(f'{name} did not start')


def verify(name, port):
    if name == 'cloudscope':
        result = request(port, '/api/detect')
        assert result['boxes'] and result['metrics']['recall'] >= .75
        assert len(request(port, '/api/benchmark')) == 3
    elif name == 'pulsegrid':
        assert request(port, '/api/check', 'POST')['ok']
        assert all(m['checks'][0]['ok'] for m in request(port, '/api/monitors'))
    elif name == 'docatlas':
        result = request(port, '/api/search', 'POST', {'question': 'Kafka consumer offsets'})
        assert result['passages'][0]['id'] == 'streaming'
        assert len(request(port, '/api/evaluate')) == 3
    elif name == 'eventflow':
        assert request(port, '/api/ingest?n=1000', 'POST')['accepted'] == 1000
        assert request(port, '/api/summary')['events'] >= 1000
        assert len(request(port, '/api/benchmark')) == 3


def main():
    results = []
    # Use copies so test ingestion cannot alter existing local databases.
    with tempfile.TemporaryDirectory() as tmp:
        processes = []
        try:
            for name, port in SERVICES:
                directory = Path(tmp) / name
                shutil.copytree(ROOT / name, directory, ignore=shutil.ignore_patterns(
                    '__pycache__', '*.db', '*.db-*', '.venv'))
                process = subprocess.Popen(
                    [sys.executable, '-m', 'uvicorn', 'app:app',
                     '--host', '127.0.0.1', '--port', str(port)],
                    cwd=directory, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                processes.append(process)
                wait_for_server(process, name, port)
                verify(name, port)
                results.append({'project': name, 'http_and_api': 'passed'})
        finally:
            for process in processes:
                if process.poll() is None:
                    process.terminate()
            for process in processes:
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
