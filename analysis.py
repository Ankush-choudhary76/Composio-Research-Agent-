import json
import pandas as pd
from collections import Counter

def load_data():
    with open('data/results.json', 'r') as f:
        return json.load(f)

def generate_analysis():
    data = load_data()
    
    # 1. Auth Distribution
    auth_list = [d.get('auth_method', 'Unknown') for d in data]
    auth_counts = {"OAuth2": 0, "API Key": 0, "Bearer Token": 0, "Basic Auth": 0, "JWT": 0, "Other": 0}
    
    for auth in auth_list:
        auth_lower = auth.lower()
        if "oauth2" in auth_lower:
            auth_counts["OAuth2"] += 1
        if "api key" in auth_lower or "api token" in auth_lower or "pat" in auth_lower:
            auth_counts["API Key"] += 1
        if "bearer" in auth_lower:
            auth_counts["Bearer Token"] += 1
        if "basic" in auth_lower:
            auth_counts["Basic Auth"] += 1
        if "jwt" in auth_lower:
            auth_counts["JWT"] += 1
            
    # 2. Self-Serve vs Gated
    gated_list = [d.get('self_serve_or_gated', 'Unknown') for d in data]
    gated_counts = Counter(gated_list)
    
    # 3. API Types
    api_list = [d.get('api_type', 'REST') for d in data]
    api_counts = {"REST": 0, "GraphQL": 0, "Hybrid": 0, "No Public API": 0}
    
    for api in api_list:
        if "none" in api.lower():
            api_counts["No Public API"] += 1
        elif "graphql" in api.lower() and "rest" in api.lower():
            api_counts["Hybrid"] += 1
        elif "graphql" in api.lower():
            api_counts["GraphQL"] += 1
        else:
            api_counts["REST"] += 1
            
    # 4. Categories
    cat_list = [d.get('category', 'Unknown') for d in data]
    cat_counts = Counter(cat_list)
    
    # 5. Buildability
    build_list = [d.get('buildability_verdict', 'Easy') for d in data]
    build_counts = Counter(build_list)

    analysis_result = {
        "auth_distribution": auth_counts,
        "gated_distribution": dict(gated_counts),
        "api_types": api_counts,
        "categories": dict(cat_counts),
        "buildability": dict(build_counts)
    }
    
    with open('data/analysis.json', 'w') as f:
        json.dump(analysis_result, f, indent=2)
        
    print("Analysis generated at data/analysis.json")

if __name__ == "__main__":
    generate_analysis()
