#!/usr/bin/env python3
"""Verify standalone Compose, real artifacts, persistent index and offline operation.

Uses a new, private project and volume; cleanup never targets an existing stack.
Only selected measurements are persisted, never raw Docker metadata or logs.
"""
import argparse
import json
import math
import os
import re
import shutil
import socket
import statistics
import subprocess
import tempfile
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

from check_frontend_build import verify
from check_public_metadata import violations
from prepare_candidate_bundle import candidate_config
from registry_release import registry_images

ROOT = Path(__file__).resolve().parents[2]
SERVICES = ('qdrant', 'vision', 'recipes', 'backend', 'frontend')


def managed_history(history, base_history):
    """Exclude only the verified upstream suffix; retain all project-authored layers."""
    if not base_history or history[-len(base_history):] != base_history:
        raise ValueError('Image history does not match the expected runtime base')
    return [re.sub(r'\b(?:file|dir):[0-9a-f]{32,}\b', '<docker-copy-input>', line)
            if re.search(r'\bCOPY\b', line) else line
            for line in history[:-len(base_history)]]


def command(parts, *, cwd=None, env=None, data=None, success=True):
    result = subprocess.run(parts, cwd=cwd, env=env, input=data, capture_output=True)
    if success and result.returncode:
        error_types = re.findall(r'\b([A-Za-z]+Error):', result.stderr.decode(errors='replace'))
        category = error_types[-1] if error_types else 'exit ' + str(result.returncode)
        raise RuntimeError('Operation failed: ' + ' '.join(parts[:2]) + ' (' + category + '; raw output withheld)')
    return result


def sample_count(value):
    count = int(value)
    if not 1 <= count <= 1000:
        raise argparse.ArgumentTypeError('Samples must be between 1 and 1000')
    return count


def latency_summary(values):
    return {'median_seconds': round(statistics.median(values), 3),
            'max_seconds': round(max(values), 3),
            'p95_seconds': sorted(values)[math.ceil(len(values) * .95) - 1] if len(values) >= 100 else None}


def run(report_path, compose_path=ROOT / 'compose.yaml', samples=10, pull_registry=False, assistant=False, contract_check=False):
    samples = sample_count(samples)
    project = 'cooklens-release-test-' + uuid4().hex[:12]
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    env = {**os.environ, 'HOST_BIND': '127.0.0.1', 'HOST_PORT': str(port), 'LLM_API_KEY': ''}
    base = f'http://127.0.0.1:{port}'
    with tempfile.TemporaryDirectory(prefix='cooklens-standalone-') as directory:
        directory = Path(directory)
        if pull_registry:
            # Deliberately ignore all Docker credentials from the host/runner.
            public_config = directory / 'public-docker'
            public_config.mkdir()
            (public_config / 'config.json').write_text('{}')
            env['DOCKER_CONFIG'] = str(public_config)
        shutil.copyfile(compose_path, directory / 'compose.yaml')
        compose = ['docker', 'compose', '-p', project, '-f', 'compose.yaml']

        def dc(*parts, success=True):
            return command([*compose, *parts], cwd=directory, env=env, success=success)

        def docker(*parts, data=None, success=True):
            return command(['docker', *parts], env=env, data=data, success=success)

        def identifier(service, all=False):
            parts = ('ps', '-a', '-q', service) if all else ('ps', '-q', service)
            return dc(*parts).stdout.decode().strip()

        def inspect(service):
            return json.loads(docker('inspect', identifier(service, all=True)).stdout)[0]

        def api(path, data=None, expected=200, mime='application/json'):
            request_id = str(uuid4())
            route = re.sub(r'^(/api/assistant/sessions/)[^/]+', r'\1<session>', path)
            try:
                response = urlopen(Request(base + path, data=data, headers={
                    'Content-Type': mime, 'X-Request-ID': request_id}), timeout=25)
            except HTTPError as error:
                response = error
            except OSError:
                raise OSError('Gateway request failed: ' + route) from None
            with response:
                value = json.load(response)
                assert response.status == expected, (route, response.status)
                assert value['api_version'] == '1.0.0'
                assert value['request_id'] == response.headers['X-Request-ID'] == request_id
                return value

        def ready():
            deadline = time.monotonic() + 120
            while time.monotonic() < deadline:
                try:
                    api('/api/health')
                    return
                except (OSError, AssertionError, ValueError):
                    time.sleep(.5)
            raise RuntimeError('Release API not ready within startup budget')

        def search(dish):
            return api('/api/recipes/search', json.dumps({'confirmed_dish': dish}).encode())

        def internal_only(service):
            networks = inspect(service)['NetworkSettings']['Networks']
            assert networks
            for name in networks:
                assert json.loads(docker('network', 'inspect', name).stdout)[0]['Internal']

        peaks = {}

        def sample_peaks():
            for service in SERVICES:
                peak = int(docker('exec', identifier(service), 'cat', '/sys/fs/cgroup/memory.peak').stdout)
                peaks[service] = max(peaks.get(service, 0), peak)

        restored_volume = None
        try:
            config = json.loads(dc('config', '--format', 'json').stdout)
            _, candidate_version = candidate_config(config)
            registry_pull_seconds = None
            if pull_registry:
                registry_images(config, allow_final=True)
                images = sorted({service['image'] for service in config['services'].values()})
                for name in ('vision', 'recipes', 'backend', 'frontend'):
                    if docker('image', 'inspect', config['services'][name]['image'], success=False).returncode == 0:
                        raise ValueError('Clean registry verification requires absent application images')
                tick = time.monotonic()
                for image_name in images:
                    docker('pull', image_name)
                    image_info = json.loads(docker('image', 'inspect', image_name).stdout)[0]
                    assert image_info['Architecture'] == 'amd64' and image_info['Os'] == 'linux'
                registry_pull_seconds = round(time.monotonic() - tick, 3)
                # History verification needs the exact upstream runtime, not a rebuilt app image.
                dockerfile = (ROOT / 'frontend/Dockerfile').read_text()
                base_image = [line.split()[1] for line in dockerfile.splitlines() if line.startswith('FROM ')][-1]
                docker('pull', base_image)
            assert set(config['services']) == {*SERVICES, 'recipe-init'}
            for service, settings in config['services'].items():
                assert 'build' not in settings and ':latest' not in settings['image']
                assert all(v['type'] == 'volume' for v in settings.get('volumes', []))
                assert not settings.get('ports') or service == 'frontend'
            assert not json.loads(dc('ps', '-a', '--format', 'json').stdout or b'[]')
            started = time.monotonic()
            dc('up', '-d', '--wait', '--wait-timeout', '240')
            ready()
            cold_start = time.monotonic() - started
            if contract_check:
                schema_path = directory / 'openapi.json'
                schema_path.write_bytes(dc('exec', '-T', 'recipes', 'python', '-c',
                    "from urllib.request import urlopen; import sys; "
                    "sys.stdout.buffer.write(urlopen('http://backend:8080/v3/api-docs', timeout=5).read())").stdout)
                command(['sh', 'deploy/scripts/generate_frontend_contract.sh'], cwd=ROOT,
                        env={**env, 'API_SCHEMA_URL': str(schema_path)})
                command(['git', 'diff', '--exit-code', '--', 'frontend/src/generated/api.d.ts'], cwd=ROOT, env=env)
            expected = json.loads((ROOT / 'deploy/artifacts/manifest.json').read_text())
            health = api('/api/health')
            assert health['dependencies']['vision']['model_version'] == expected['vision_candidate']['model_version']
            assert health['dependencies']['vision']['taxonomy_version'] == expected['taxonomy_version']
            assert health['dependencies']['recipes']['taxonomy_version'] == expected['taxonomy_version']
            assert health['dependencies']['recipes']['corpus_version'] == expected['corpus']['corpus_version']
            assert health['dependencies']['recipes']['embedding_version'] == expected['embedding']['embedding_version']
            init = inspect('recipe-init')
            assert init['State']['ExitCode'] == 0 and not init['State']['Running']
            seed_seconds = (datetime.fromisoformat(init['State']['FinishedAt'].replace('Z', '+00:00')) -
                            datetime.fromisoformat(init['State']['StartedAt'].replace('Z', '+00:00'))).total_seconds()
            for service in SERVICES:
                state = inspect(service)
                assert state['State']['Health']['Status'] == 'healthy'
                assert all(mount['Type'] != 'bind' for mount in state['Mounts'])
                if service != 'frontend':
                    assert not state['HostConfig']['PortBindings']
                    if service == 'backend':
                        attached = state['NetworkSettings']['Networks']
                        assert len(attached) == 2
                        assert sum(not json.loads(docker('network', 'inspect', name).stdout)[0]['Internal'] for name in attached) == 1
                    else:
                        internal_only(service)
                else:
                    bindings = state['HostConfig']['PortBindings']['8080/tcp']
                    assert bindings == [{'HostIp': '127.0.0.1', 'HostPort': str(port)}]
                if service != 'qdrant':
                    assert state['Config']['User'] == '10001:10001'
                    assert state['HostConfig']['ReadonlyRootfs']
                    assert state['HostConfig']['Memory'] > 0
                    # Check project-authored build commands, after the upstream base's WORKDIR.
                    history = docker('history', '--no-trunc', '--format', '{{.CreatedBy}}',
                                     state['Config']['Image']).stdout.decode().splitlines()
                    project_commands = []
                    if service == 'frontend':
                        # Audit project layers against the pinned upstream runtime.
                        dockerfile = (ROOT / 'frontend/Dockerfile').read_text()
                        base_image = [line.split()[1] for line in dockerfile.splitlines()
                                      if line.startswith('FROM ')][-1]
                        base_history = docker('history', '--no-trunc', '--format', '{{.CreatedBy}}',
                                              base_image).stdout.decode().splitlines()
                        project_commands = managed_history(history, base_history)
                    else:
                        for line in history:
                            if re.search(r'\bCOPY\b', line):
                                line = re.sub(r'\b(?:file|dir):[0-9a-f]{32,}\b', '<docker-copy-input>', line)
                            project_commands.append(line)
                            if re.search(r'\bWORKDIR /app(?:\s|$)', line):
                                break
                    kinds = violations('\n'.join(project_commands))
                    assert not kinds, service + ' project image history: ' + ', '.join(sorted(kinds))
            frontend = identifier('frontend')
            static = directory / 'static'
            static.mkdir()
            docker('cp', frontend + ':/usr/share/nginx/html/.', str(static))
            verify(static)
            catalog = api('/api/dishes')['dishes']
            assert len(catalog) == 30
            for dish in catalog:
                results = search(dish['normalized_dish'])['recipes']
                assert 1 <= len(results) <= 3
                assert all(r['normalized_dish'] == dish['normalized_dish'] for r in results)
            image = (ROOT / 'ai/cv/inference/tests/fixtures/food.png').read_bytes()
            boundary = 'CookLensReleaseSmoke'
            body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="food.png"\r\n'
                    'Content-Type: image/png\r\n\r\n').encode() + image + f'\r\n--{boundary}--\r\n'.encode()
            vision_times, search_times = [], []
            api('/api/vision/predict', body, mime='multipart/form-data; boundary=' + boundary)
            for _ in range(samples):
                tick = time.monotonic()
                prediction = api('/api/vision/predict', body, mime='multipart/form-data; boundary=' + boundary)
                vision_times.append(time.monotonic() - tick)
                assert len(prediction['predictions']) == 3
                selected = prediction['predictions'][1]['normalized_dish']
                tick = time.monotonic()
                results = search(selected)['recipes']
                search_times.append(time.monotonic() - tick)
                detail = api('/api/recipes/' + results[0]['id'])['recipe']
                assert detail['normalized_dish'] == selected and detail['ingredients'] and detail['instructions']

            if assistant:
                def post(path, body, status=200):
                    return api(path, json.dumps(body).encode(), expected=status)

                session = post('/api/assistant/sessions', {
                    'recipe_id': detail['id'], 'corpus_version': expected['corpus']['corpus_version'],
                    'operation_id': str(uuid4()),
                })['session']
                session_path = '/api/assistant/sessions/' + session['id']
                action_body = {'action': 'start', 'expected_version': 0, 'operation_id': str(uuid4())}
                started_session = post(session_path + '/actions', action_body)['session']
                assert started_session['id'] == session['id'] and started_session['current_step'] == 1
                assert post(session_path + '/messages', {
                    'text': 'Tôi nên làm gì ở bước này?', 'expected_version': 1, 'operation_id': str(uuid4()),
                }, 503)['code'] == 'ASSISTANT_NOT_CONFIGURED'
                assert api(session_path)['session'] == started_session
                assistant_volume = next(m['Name'] for m in inspect('backend')['Mounts']
                                        if m['Destination'] == '/app/data' and m['Type'] == 'volume')
                dc('restart', 'backend')
                ready()
                assert api(session_path)['session'] == started_session

            # New and repeated init, then a version upgrade and rollback in this private volume.
            dc('run', '--rm', '-T', '--no-deps', 'recipe-init')
            upgrade = '''
import json,os,pathlib,shutil,tempfile
from ai.rag.ingestion.seed import main
with tempfile.TemporaryDirectory() as tmp:
    target=pathlib.Path(tmp)/'bundle'
    shutil.copytree('/opt/cooklens/recipes',target)
    for name in ('manifest.json','vectors.json'):
        path=target/name
        path.chmod(0o600)
        value=json.loads(path.read_text())
        value['corpus_version']='cooklens-recipes-upgrade-check'
        path.write_text(json.dumps(value))
    os.environ['RECIPES_BUNDLE_DIR']=str(target)
    main()
'''
            dc('run', '--rm', '-T', '--no-deps', 'recipe-init', 'python', '-c', upgrade)
            time.sleep(1.2)
            api('/api/health', expected=503)
            dc('run', '--rm', '-T', '--no-deps', 'recipe-init')
            ready()
            corrupt = upgrade.replace("value['corpus_version']='cooklens-recipes-upgrade-check'",
                                      "value['corpus_version']='invalid version'")
            assert dc('run', '--rm', '-T', '--no-deps', 'recipe-init', 'python', '-c',
                      corrupt, success=False).returncode != 0
            ready()
            volume = next(m['Name'] for m in inspect('qdrant')['Mounts'] if m['Destination'] == '/qdrant/storage')
            sample_peaks()
            dc('down')
            dc('up', '-d', '--wait', '--wait-timeout', '240')
            ready()
            assert next(m['Name'] for m in inspect('qdrant')['Mounts'] if m['Destination'] == '/qdrant/storage') == volume
            assert search(selected)['recipes'][0]['id'] == results[0]['id']
            if assistant:
                assert next(m['Name'] for m in inspect('backend')['Mounts'] if m['Destination'] == '/app/data') == assistant_volume
                assert post(session_path + '/actions', action_body)['session'] == started_session

                # Restore into a fresh volume while leaving the original test volume intact.
                scratch_compose = directory / 'compose.yaml'
                original_compose = scratch_compose.read_bytes()
                dc('stop', 'backend')
                assert api(session_path, expected=503)['code'] == 'DEPENDENCY_NOT_READY'
                gateway_logs = dc('logs', '--no-color', 'frontend', 'backend')
                assert session['id'].encode() not in gateway_logs.stdout + gateway_logs.stderr, 'Session capability in runtime logs'
                backup = dc('run', '--rm', '--no-deps', '-T', '--entrypoint', 'tar',
                            'backend', '-C', '/app/data', '-cf', '-', '.').stdout
                restored_volume = project + '-assistant-restore'
                docker('volume', 'create', restored_volume)
                docker('run', '--rm', '-i', '--network', 'none', '--read-only', '--user', '10001:10001',
                       '--volume', restored_volume + ':/app/data', '--entrypoint', 'tar',
                       config['services']['backend']['image'], '-C', '/app/data', '--no-same-owner', '-xf', '-', data=backup)
                restored = {**config, 'volumes': {**config['volumes'],
                            'assistant-sessions': {'name': restored_volume, 'external': True}}}
                try:
                    scratch_compose.write_text(json.dumps(restored), encoding='utf-8')
                    dc('up', '-d', '--no-deps', '--force-recreate', 'backend')
                    ready()
                    assert any(m['Name'] == restored_volume for m in inspect('backend')['Mounts'])
                    assert api(session_path)['session'] == started_session
                finally:
                    scratch_compose.write_bytes(original_compose)
                dc('up', '-d', '--no-deps', '--force-recreate', 'backend')
                ready()
                assert api(session_path)['session'] == started_session

            for dependency in ('vision', 'recipes', 'qdrant'):
                try:
                    dc('stop', dependency)
                    time.sleep(1.2)
                    api('/api/health', expected=503)
                finally:
                    dc('start', dependency)
                    ready()

            # Remove both external bridges. Exercise Nginx -> gateway -> both AI APIs.
            frontend = identifier('frontend')
            networks = inspect('frontend')['NetworkSettings']['Networks']
            bridge = next(name for name in networks
                          if not json.loads(docker('network', 'inspect', name).stdout)[0]['Internal'])
            backend_bridge = next(name for name in inspect('backend')['NetworkSettings']['Networks']
                                  if not json.loads(docker('network', 'inspect', name).stdout)[0]['Internal'])
            docker('network', 'disconnect', backend_bridge, identifier('backend'))
            try:
                docker('network', 'disconnect', bridge, frontend)
                internal_only('frontend')
                internal_only('backend')
                assert docker('exec', frontend, 'wget', '-T', '2', '-q', '-O', '/dev/null',
                              'http://1.1.1.1', success=False).returncode != 0
                offline = '''
import json,sys
from urllib.request import Request,urlopen
base='http://frontend:8080'
def call(path,data=None,mime='application/json'):
    with urlopen(Request(base+path,data=data,headers={'Content-Type':mime}),timeout=25) as response:
        return json.load(response)
with urlopen(base,timeout=5) as response:
    assert response.status==200
boundary='CookLensOfflineSmoke'
body=(f'--{boundary}\\r\\nContent-Disposition: form-data; name="file"; filename="food.png"\\r\\nContent-Type: image/png\\r\\n\\r\\n').encode()+sys.stdin.buffer.read()+f'\\r\\n--{boundary}--\\r\\n'.encode()
prediction=call('/api/vision/predict',body,'multipart/form-data; boundary='+boundary)
assert len(prediction['predictions'])==3
dish=prediction['predictions'][1]['normalized_dish']
recipes=call('/api/recipes/search',json.dumps({'confirmed_dish':dish}).encode())['recipes']
detail=call('/api/recipes/'+recipes[0]['id'])['recipe']
assert detail['normalized_dish']==dish and detail['ingredients'] and detail['instructions']
'''
                docker('exec', '-i', identifier('recipes'), 'python', '-c', offline, data=image)
                if assistant:
                    docker('exec', '-i', identifier('recipes'), 'python', '-c', '''
import json, sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen
path=json.load(sys.stdin)['path']
def call(suffix, body=None, expected=200):
    data=None if body is None else json.dumps(body).encode()
    try:
        response=urlopen(Request('http://frontend:8080'+path+suffix, data=data,
                                 headers={'Content-Type':'application/json'}), timeout=25)
    except HTTPError as error:
        response=error
    with response:
        assert response.status==expected
        return json.load(response)
from uuid import uuid4
before=call('')['session']
assert call('/messages', {'text':'Bước này làm gì?', 'expected_version':before['version'],
                         'operation_id':str(uuid4())}, 503)['code']=='ASSISTANT_NOT_CONFIGURED'
assert call('')['session']==before
after=call('/actions', {'action':'repeat', 'expected_version':before['version'],
                        'operation_id':str(uuid4())})['session']
assert after['version']==before['version']+1 and after['current_step']==before['current_step'] and not after['messages']
''', data=json.dumps({'path': session_path}).encode())
                sample_peaks()
            finally:
                docker('network', 'connect', backend_bridge, identifier('backend'))
                # Recreate the web service to restore the published loopback port reliably.
                dc('up', '-d', '--no-deps', '--force-recreate', 'frontend')
                ready()

            resources = {}
            sample_peaks()
            for service in SERVICES:
                state = inspect(service)
                image_info = json.loads(docker('image', 'inspect', state['Config']['Image']).stdout)[0]
                resources[service] = {
                    'image_size_bytes': image_info['Size'],
                    'memory_limit_bytes': state['HostConfig']['Memory'],
                    'cpu_set': state['HostConfig']['CpusetCpus'],
                    'memory_peak_bytes': peaks[service],
                }
            engine = json.loads(docker('info', '--format', '{{json .}}').stdout)
            vision_latency = latency_summary(vision_times)
            search_latency = latency_summary(search_times)
            if samples >= 100:
                assert vision_latency['p95_seconds'] <= 10, 'Vision P95 exceeds the 10-second target'
                assert search_latency['p95_seconds'] <= 3, 'Search P95 exceeds the 3-second target'
            report = {
                'application_candidate': candidate_version, 'public_api_version': '1.0.0',
                'images': {name: settings['image'] for name, settings in config['services'].items()},
                'registry_pull_verified': pull_registry,
                'assistant_without_key_and_offline': assistant,
                'assistant_session_restart_and_recreate': assistant,
                'assistant_volume_backup_restored': assistant,
                'registry_pull_seconds': registry_pull_seconds,
                'artifact_versions_match': True,
                'host': {'logical_cpus': engine['NCPU'], 'memory_bytes': engine['MemTotal'],
                         'architecture': engine['Architecture'], 'os': engine['OSType']},
                'compose_version': docker('compose', 'version', '--short').stdout.decode().strip(),
                'standalone_compose_without_source_mounts': True,
                'fresh_volume_seed': True, 'repeat_seed_and_restart_persisted': True,
                'version_upgrade_and_rollback': True, 'invalid_bundle_rejected': True,
                'catalog_dishes_searched': len(catalog), 'dependency_stop_recovery': True,
                'offline_full_flow_through_frontend': True,
                'only_frontend_published_on_loopback': True,
                'backend_dedicated_llm_egress': True,
                'cold_start_seconds': round(cold_start, 3), 'seed_seconds': round(seed_seconds, 3),
                'warm_sequential_samples': samples,
                'vision_median_seconds': vision_latency['median_seconds'],
                'vision_max_seconds': vision_latency['max_seconds'],
                'vision_p95_seconds': vision_latency['p95_seconds'],
                'search_median_seconds': search_latency['median_seconds'],
                'search_max_seconds': search_latency['max_seconds'],
                'search_p95_seconds': search_latency['p95_seconds'],
                'warm_latency_targets_passed': samples >= 100,
                'services': resources,
                'limitations': 'CI CPU candidate sample, not minimum hardware or full release acceptance. '
                                'P95 is reported only with at least 100 samples; the image is a smoke fixture, not an accuracy dataset. '
                                + ('Images pulled anonymously on a clean runner; final Phase 7 quality acceptance remains open. '
                                   if pull_registry else 'Images available locally; clean registry pull remains deferred. ')
                                +
                                'Memory peaks are per-service maxima across sampled container instances, '
                                'not a simultaneous whole-stack peak.',
            }
            encoded = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
            assert not violations(encoded), 'Report violates metadata policy'
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(encoded, encoding='utf-8')
            print(encoded)
        finally:
            dc('down', '--volumes', success=False)
            if restored_volume:
                docker('volume', 'rm', restored_volume, success=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--compose', type=Path, default=ROOT / 'compose.yaml')
    parser.add_argument('--samples', type=sample_count, default=10)
    parser.add_argument('--pull-registry', action='store_true', help='Require absent app images, then pull anonymously before testing')
    parser.add_argument('--assistant', action='store_true', help='Verify chat degradation, deterministic actions and persistent sessions')
    parser.add_argument('--contract-check', action='store_true', help='Verify generated client types against the packaged backend')
    args = parser.parse_args()
    run(args.report, args.compose, args.samples, args.pull_registry, args.assistant, args.contract_check)
