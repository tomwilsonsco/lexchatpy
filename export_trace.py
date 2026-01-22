import mlflow
from mlflow.tracking import MlflowClient
import json

# local sqlite db
mlflow.set_tracking_uri("sqlite:///mlflow.db")

def export_latest_trace():
    client = MlflowClient()
    
    # list of traces
    experiments = client.search_experiments()
    experiment_ids = [e.experiment_id for e in experiments]
    
    # search_traces returns a list of Trace objects
    traces = client.search_traces(experiment_ids=experiment_ids, max_results=1)
    
    if not traces:
        print("No traces found in mlflow.db")
        return

    latest_trace = traces[0]
    
    # trace object to dict
    
    trace_data = {
        "request_id": latest_trace.info.request_id,
        "timestamp_ms": latest_trace.info.timestamp_ms,
        "status": latest_trace.info.status,
        "spans": []
    }
    
    # making readable
    for span in latest_trace.data.spans:
        span_dict = {
            "name": span.name,
            "span_type": span.span_type,
            "inputs": span.inputs,
            "outputs": span.outputs,
            "attributes": span.attributes,
            "status": span.status.status_code
        }
        trace_data["spans"].append(span_dict)

    # write json
    filename = "trace_dump.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(trace_data, f, indent=2, default=str)
        
    print(f"trace exported to '{filename}'.")
    print("You can now open this file, copy the content, and paste it into the chat.")

if __name__ == "__main__":
    export_latest_trace()