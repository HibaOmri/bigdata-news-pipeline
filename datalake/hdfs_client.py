from hdfs import InsecureClient
import requests
from urllib.parse import urlparse, urlunparse

class LocalDockerHDFSSession(requests.Session):
    """
    A custom session to intercept WebHDFS redirects.
    When the NameNode redirects the client to a DataNode, it uses the DataNode's internal 
    Docker hostname (e.g., 'datanode') or IP. This patches the URL so the host machine 
    can reach it via localhost.
    """
    def send(self, request, **kwargs):
        parsed = urlparse(request.url)
        # The NameNode might return the container ID, IP, or 'datanode'. 
        # We rewrite any request targeting port 9864 (DataNode WebHDFS) to localhost.
        if parsed.port == 9864:
            parsed = parsed._replace(netloc=f"localhost:{parsed.port}")
            request.url = urlunparse(parsed)
            if 'Host' in request.headers:
                request.headers['Host'] = f"localhost:{parsed.port}"
        return super().send(request, **kwargs)

import os

IS_DOCKER = os.path.exists('/.dockerenv')
HDFS_URL = "http://namenode:9870" if IS_DOCKER else "http://localhost:9870"
HDFS_USER = "root"

def get_hdfs_client():
    """
    Returns an InsecureClient to interact with HDFS via WebHDFS.
    """
    if IS_DOCKER:
        # In Docker, native networking resolves DataNodes automatically
        return InsecureClient(HDFS_URL, user=HDFS_USER)
    else:
        # From Windows host, we need the redirect interception
        return InsecureClient(HDFS_URL, user=HDFS_USER, session=LocalDockerHDFSSession())

def setup_hdfs_directories():
    """
    Creates the Medallion Architecture directories (Bronze, Silver, Gold) in HDFS if they don't exist.
    """
    client = get_hdfs_client()
    directories = ["/datalake/bronze", "/datalake/silver", "/datalake/gold"]
    
    for directory in directories:
        try:
            # Check if directory exists, if not, create it
            if not client.status(directory, strict=False):
                client.makedirs(directory)
                print(f"[HDFS] Created Medallion directory: {directory}")
            else:
                print(f"[HDFS] Directory already exists: {directory}")
        except Exception as e:
            print(f"[HDFS Error] {e}")

if __name__ == "__main__":
    setup_hdfs_directories()
