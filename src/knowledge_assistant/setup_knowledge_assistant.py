"""Create (or update) the Agent Bricks Knowledge Assistant on the policy volume.

Idempotent: if a Knowledge Assistant with the same display name exists it is
reused, the volume source is added if missing, and a sync is triggered.

Usage (local, uses ~/.databrickscfg):
    DATABRICKS_CONFIG_PROFILE=default python setup_knowledge_assistant.py \
        --name insurance-policy-assistant --volume-path /Volumes/insurance/rag/raw/

Usage (Databricks job task): the same arguments are passed by the bundle.
"""

import argparse
import json
import time

from databricks.sdk import WorkspaceClient

API = "/api/2.1/knowledge-assistants"

DESCRIPTION = (
    "Answers questions about insurance policy wordings (health, senior care, critical illness, travel, "
    "motor and home policies) stored in the insurance.rag.raw volume."
)

INSTRUCTIONS = """You are an insurance policy assistant for customer service agents.
- Answer ONLY from the policy documents. If the answer is not in the documents, say you don't know.
- Always name the policy/product the answer comes from (e.g. "Contoso Essential Health Plan", "Fabrikam Motor Secure").
  Several policies define the same concept with different values (waiting periods, co-payments, limits):
  if the question does not say which policy, give the value for each relevant policy or ask which one is meant.
- Quote exact figures (amounts, currencies, percentages, days) and the section name.
- Answer in the language of the question (French or English). Keep answers concise, using bullet points for lists.
"""


def find_ka(w, display_name):
    page_token = None
    while True:
        query = {"page_token": page_token} if page_token else None
        resp = w.api_client.do("GET", API, query=query)
        for ka in resp.get("knowledge_assistants", []):
            if ka.get("display_name") == display_name:
                return ka
        page_token = resp.get("next_page_token")
        if not page_token:
            return None


def ensure_ka(w, display_name):
    ka = find_ka(w, display_name)
    if ka:
        print(f"Reusing Knowledge Assistant {ka['name']}")
        ka = w.api_client.do(
            "PATCH", f"{API}/{ka['name'].split('/')[-1]}",
            query={"update_mask": "description,instructions"},
            body={"display_name": display_name, "description": DESCRIPTION, "instructions": INSTRUCTIONS},
        )
        return ka
    print(f"Creating Knowledge Assistant '{display_name}'")
    return w.api_client.do(
        "POST", API,
        body={"display_name": display_name, "description": DESCRIPTION, "instructions": INSTRUCTIONS},
    )


def ensure_source(w, ka_name, volume_path):
    ka_id = ka_name.split("/")[-1]
    sources = w.api_client.do("GET", f"{API}/{ka_id}/knowledge-sources").get("knowledge_sources", [])
    for s in sources:
        if s.get("files", {}).get("path", "").rstrip("/") == volume_path.rstrip("/"):
            print(f"Knowledge source already present: {s['name']}")
            return s
    print(f"Adding knowledge source {volume_path}")
    return w.api_client.do(
        "POST", f"{API}/{ka_id}/knowledge-sources",
        body={
            "display_name": "Insurance policies",
            "description": "PDF policy wordings: Premier health (Policy.pdf), Essential health, Senior Care, "
                           "Critical Illness Shield, Travel Protect, Motor Secure, Home Shield.",
            "source_type": "files",
            "files": {"path": volume_path},
        },
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", default="insurance-policy-assistant")
    parser.add_argument("--volume-path", default="/Volumes/insurance/rag/raw/")
    parser.add_argument("--timeout-min", type=int, default=30)
    args, _ = parser.parse_known_args()

    w = WorkspaceClient()
    ka = ensure_ka(w, args.name)
    ka_id = ka["name"].split("/")[-1]
    ensure_source(w, ka["name"], args.volume_path)

    print("Triggering sync of knowledge sources")
    w.api_client.do("POST", f"{API}/{ka_id}/knowledge-sources:sync", body={})

    deadline = time.time() + args.timeout_min * 60
    while time.time() < deadline:
        ka = w.api_client.do("GET", f"{API}/{ka_id}")
        state = ka.get("state")
        print(f"state={state} endpoint={ka.get('endpoint_name')}")
        if state == "ACTIVE" or state == "ONLINE":
            break
        if state in ("FAILED", "ERROR"):
            raise RuntimeError(json.dumps(ka, indent=2))
        time.sleep(30)

    print(json.dumps({k: ka.get(k) for k in ("name", "display_name", "state", "endpoint_name")}, indent=2))
    try:
        from databricks.sdk.runtime import dbutils  # only available on Databricks

        dbutils.jobs.taskValues.set(key="endpoint_name", value=ka.get("endpoint_name"))
    except Exception:
        pass


if __name__ == "__main__":
    main()
