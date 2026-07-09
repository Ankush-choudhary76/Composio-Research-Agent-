import csv
import json
import os
import pandas as pd
from agent import ResearchAgent

def load_apps(csv_file):
    df = pd.read_csv(csv_file)
    return df.to_dict('records')

def run_pipeline():
    print("Initializing Research Agent...")
    agent = ResearchAgent()
    
    apps = load_apps("data/apps.csv")
    results = []
    
    for app in apps:
        app_name = app['App Name']
        hint = app['Website / hint']
        category = app.get('Category', 'Unknown')
        
        res = agent.research_app(app_name, hint)
        if res:
            res['category'] = category  # Ensure category is set correctly
            results.append(res)
            
            # Save intermediate results
            with open("data/results.json", "w") as f:
                json.dump(results, f, indent=2)
                
    # Convert to CSV
    df = pd.DataFrame(results)
    df.to_csv("data/results.csv", index=False)
    print("Research complete. Saved to data/results.json and data/results.csv")

if __name__ == "__main__":
    run_pipeline()
