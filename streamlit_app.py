import streamlit as st
import requests
import json
import pandas as pd

st.set_page_config(page_title="Workflow Engine UI", layout="wide")

API_URL = "http://127.0.0.1:8000"

st.title("Workflow Engine Orchestrator")

st.sidebar.header("Navigation")
page = st.sidebar.radio("Go to", ["Run Workflow", "Create Graph"])

if page == "Run Workflow":
    st.header("Run a Workflow")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        graph_id = st.text_input("Graph ID", value="sample-code-review")
        
        default_code = "def hello():\n    print('hello')\n    return True\n\ndef complex_logic():\n    # " + "very long line " * 5 + "\n    pass"
        code_input = st.text_area("Input Code (for 'code' field in state)", value=default_code, height=200)
        
        if st.button("Run Workflow", type="primary"):
            with st.spinner("Running workflow..."):
                try:
                    payload = {
                        "graph_id": graph_id,
                        "initial_state": {"code": code_input}
                    }
                    response = requests.post(f"{API_URL}/graph/run", json=payload)
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state['last_run'] = data
                        st.success(f"Run Completed! ID: {data.get('run_id')}")
                    else:
                        st.error(f"Error: {response.status_code} - {response.text}")
                except requests.exceptions.ConnectionError:
                    st.error("Could not connect to backend. Is FastAPI running?")
                except Exception as e:
                    st.error(f"An error occurred: {e}")

    with col2:
        if 'last_run' in st.session_state:
            data = st.session_state['last_run']
            
            st.subheader("Final State")
            st.json(data.get("final_state"))
            
            st.subheader("Execution Logs")
            logs = data.get("logs", [])
            if logs:
                df = pd.DataFrame(logs)
                st.dataframe(df, use_container_width=True)
                
                # Visual timeline
                st.caption("Execution Flow")
                for log in logs:
                    status_icon = "✅" if log['status'] == 'success' else "❌"
                    st.text(f"{status_icon} Step {log['step_id']}: {log['node_id']}")

elif page == "Create Graph":
    st.header("Create a New Graph")
    
    default_graph = {
        "nodes": [{"id": "step1", "action": "extract_functions"}],
        "edges": [],
        "entry_point": "step1"
    }
    
    graph_def_str = st.text_area("Graph Definition (JSON)", value=json.dumps(default_graph, indent=2), height=300)
    
    if st.button("Create Graph"):
        try:
            graph_def = json.loads(graph_def_str)
            payload = {"graph_def": graph_def}
            
            response = requests.post(f"{API_URL}/graph/create", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                st.success(f"Graph Created! ID: {data.get('graph_id')}")
            else:
                st.error(f"Error: {response.status_code} - {response.text}")
        except json.JSONDecodeError:
            st.error("Invalid JSON format")
        except Exception as e:
            st.error(f"Error: {e}")
