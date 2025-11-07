import os
from urllib.parse import urlsplit, parse_qs

def fmt(uri: str):
    u = urlsplit(uri or "")
    qs = parse_qs(u.query)
    return {
        "uri": uri,
        "host_port": f"{u.hostname}:{u.port}" if u.hostname else None,
        "sslmode": qs.get("sslmode", [None])[0],
    }

def main():
    env_uri = os.environ.get("SUPABASE_DB_URI", "")
    env_info = fmt(env_uri)
    print("ENV SUPABASE_DB_URI:", env_info["uri"]) 
    print("ENV host:port:", env_info["host_port"]) 
    print("ENV sslmode:", env_info["sslmode"]) 

    try:
        from src.core.config import settings
        app_uri = settings.supabase_db_uri
        app_info = fmt(app_uri)
        print("APP settings.supabase_db_uri:", app_info["uri"]) 
        print("APP host:port:", app_info["host_port"]) 
        print("APP sslmode:", app_info["sslmode"]) 
    except Exception as e:
        print("Error loading app settings:", e)

if __name__ == "__main__":
    main()