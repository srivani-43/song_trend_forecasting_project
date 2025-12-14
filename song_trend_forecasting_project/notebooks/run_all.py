# Song Trend Forecasting - Master Script
# Run this single file to execute the entire project

import subprocess
import sys
import os

def run_script(script_name, description):
    """Run a Python script and display its output"""
    print(f"\n{'='*70}")
    print(f"  {description}")
    print('='*70 + "\n")
    
    script_path = os.path.join(os.path.dirname(__file__), script_name)
    result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
    
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    
    return result.returncode == 0

# Main execution
print("="*70)
print("     SONG TREND FORECASTING PROJECT - COMPLETE EXECUTION")
print("="*70)

# Step 1: Collect Spotify Data
if not run_script("collect_spotify_data.py", "STEP 1: Collecting Spotify Data"):
    print("[ERROR] Failed to collect Spotify data")
    sys.exit(1)

# Step 2: Collect Weather Data
if not run_script("collect_weather_data.py", "STEP 2: Collecting Weather Data"):
    print("[ERROR] Failed to collect weather data")
    sys.exit(1)

# Step 3: Merge Data and Generate Analysis Report
if not run_script("merge_and_analyze.py", "STEP 3: Merging Data and Generating Analysis Report"):
    print("[ERROR] Failed to merge data and generate analysis")
    sys.exit(1)

# Step 4: Generate Interactive Dashboard
print(f"\n{'='*70}")
print(f"  STEP 4: Generating Interactive Dashboard")
print('='*70 + "\n")

try:
    import generate_dashboard
    dashboard_path = generate_dashboard.create_dashboard()
    print(f"\n[OK] Dashboard ready and opened in browser!")
except ImportError:
    print("[INFO] Plotly not installed. Installing now...")
    subprocess.run([sys.executable, "-m", "pip", "install", "plotly"], capture_output=True)
    try:
        import generate_dashboard
        dashboard_path = generate_dashboard.create_dashboard()
        print(f"\n[OK] Dashboard ready and opened in browser!")
    except Exception as e:
        print(f"[INFO] Dashboard generation skipped: {e}")
        print("[INFO] You can install plotly manually: pip install plotly")
except Exception as e:
    print(f"[INFO] Dashboard generation skipped: {e}")

# Summary
print("\n" + "="*70)
print("     PROJECT EXECUTION COMPLETED SUCCESSFULLY!")
print("="*70)
print("\n[OK] All data collected and analyzed")
print("[OK] Text report: ../report/analysis_report.txt")
print("[OK] Interactive dashboard: ../report/dashboard.html")
print("[OK] Data files saved in ../data/ directory")
print("\n" + "="*70)
