"""Restore native FUXA project over the local API; no credentials in files."""
import argparse
import time
import urllib.error
import urllib.request
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:1881')
    args = parser.parse_args()
    endpoint = args.url.rstrip('/') + '/api/project'
    data = (Path(__file__).resolve().parents[1] / 'hmi/conveyor.fuxap').read_bytes()
    for attempt in range(120):
        try:
            with urllib.request.urlopen(endpoint, timeout=2):
                break
        except (OSError, urllib.error.URLError):
            time.sleep(.5)
    else:
        raise SystemExit('FUXA did not become available')
    request = urllib.request.Request(endpoint, data=data, headers={'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(request, timeout=30) as response:
        assert response.status == 200
    print('Native FUXA project restored. Open', args.url)


if __name__ == '__main__':
    main()
