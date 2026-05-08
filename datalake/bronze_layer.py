import json
import datetime
from datalake.hdfs_client import get_hdfs_client

def upload_to_bronze(articles, source_name="batch"):
    """
    Uploads a list of scraped articles (raw JSON) to the Bronze layer in HDFS.
    """
    client = get_hdfs_client()
    directory = "/datalake/bronze"
    
    # Generate a unique filename based on the current timestamp
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{directory}/{source_name}_{timestamp}.json"
    
    # Convert article objects to a JSON string
    articles_dict = [article.to_dict() if hasattr(article, 'to_dict') else article for article in articles]
    json_str = json.dumps(articles_dict, ensure_ascii=False)
    
    try:
        # Check if directory exists
        if not client.status(directory, strict=False):
            client.makedirs(directory)
            
        # Write JSON string directly to HDFS
        with client.write(filename, encoding='utf-8') as writer:
            writer.write(json_str)
            
        print(f"[BRONZE] Successfully uploaded {len(articles)} articles to HDFS at {filename}")
        return True
    except Exception as e:
        print(f"[BRONZE ERROR] Failed to upload to HDFS: {e}")
        return False
