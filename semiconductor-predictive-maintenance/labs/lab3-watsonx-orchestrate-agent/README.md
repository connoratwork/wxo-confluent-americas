# Lab 3: watsonx Orchestrate Agent

## Objective

In this lab, you will create the watsonx Orchestrate knowledge base and native agent that provides AI-powered maintenance guidance. You'll use Bob (watsonx Orchestrate Agent Architect) to build the agent, connect it to the ADK MCP server, and validate that it returns structured JSON responses.

**Duration:** 45-60 minutes

## What You'll Build

By the end of this lab, you will have:
- Bob connected to the watsonx Orchestrate ADK MCP server
- A knowledge base populated with maintenance documentation
- A native agent that analyzes anomaly alerts and returns structured recommendations
- The agent's runtime UUID for integration with your Python consumer
- Validated agent responses via direct API testing

## Prerequisites

- Completed Lab 1 (Confluent Cloud setup) and Lab 2 (Python consumer setup)
- IBM Cloud account with watsonx Orchestrate instance provisioned
- Bob (watsonx Orchestrate Agent Architect) installed and configured
- watsonx Orchestrate ADK CLI installed
- watsonx Orchestrate API key with appropriate permissions

## Architecture Context

```
Anomaly Alert → Python Consumer → watsonx Orchestrate Agent
                                          ↓
                                   Knowledge Base
                                   (Maintenance Docs)
                                          ↓
                                   Structured Response
```

---

## Step 1: Install and Configure the watsonx Orchestrate ADK

### 1.1 Verify ADK CLI Installation

```bash
orchestrate --version
```

### 1.2 Verify uvx Installation

```bash
uvx --version
```

If not found, install with: `pip install uv`

### 1.3 Find the Absolute Path to uvx

**On macOS/Linux:**
```bash
which uvx
```

Copy this absolute path for the next step.

---

## Step 2: Connect Bob to the watsonx Orchestrate ADK

### 2.1 Edit Bob's MCP Configuration

Open `~/.bob/mcp.json` and add:

```json
{
  "mcpServers": {
    "watsonx-orchestrate": {
      "command": "/Users/your-username/.local/bin/uvx",
      "args": ["ibm-watsonx-orchestrate-mcp-server"],
      "env": {}
    }
  }
}
```

> ⚠️ **Critical:** Replace with your actual uvx absolute path.

### 2.2 Restart Bob

Close and reopen Bob to load the new configuration.

### 2.3 Verify Bob Can Access the ADK

In Bob: "List my watsonx Orchestrate environments"

---

## Step 3: Configure the watsonx Orchestrate Environment

### 3.1 Add the Environment

```bash
orchestrate env add --name semiconductor_demo --url https://your-wxo-instance-url
```

### 3.2 Activate the Environment

```bash
orchestrate env activate semiconductor_demo --api-key YOUR_WXO_API_KEY
```

### 3.3 Verify

```bash
orchestrate env list
```

---

## Step 4: Create the Knowledge Base

### 4.1 Create via Bob

In Bob: "Create a new knowledge base named 'maintenance_alert_knowledge'"

### 4.2 Upload Knowledge Files

Upload these six files from `semiconductor-predictive-maintenance/knowledge/`:
- agent-guardrails.txt
- decision-rules.txt
- maintenance-playbook.txt
- tool-baselines.csv
- service-history-summary.txt
- troubleshooting-examples.txt

---

## Step 5: Create the Native Agent

### 5.1 Check Available Models

In Bob: "What models are available in my watsonx Orchestrate instance?"

### 5.2 Create the Agent

In Bob: "Create a new native agent named 'Semiconductor_Maintenance_Alert_Processor' with model groq/openai/gpt-oss-120b, knowledge base maintenance_alert_knowledge, and instructions to analyze anomaly alerts and return structured JSON responses"

### 5.3 Retrieve the Agent UUID

In Bob: "What is the UUID of the Semiconductor_Maintenance_Alert_Processor agent?"

**Save this UUID for Lab 4.**

---

## Step 6: Test the Agent

### 6.1 Test via Bob

In Bob: "Test the Semiconductor_Maintenance_Alert_Processor agent with a vibration spike anomaly alert"

### 6.2 Validate Response

Verify the response includes:
- Valid JSON
- Maintenance analysis
- Urgency assessment
- Recommended actions

---

## Validation Checklist

- [ ] Bob connected to ADK MCP server
- [ ] Environment configured and activated
- [ ] Knowledge base created with 6 files
- [ ] Agent created and attached to knowledge base
- [ ] Agent UUID retrieved
- [ ] Agent test returns valid JSON

---

## Troubleshooting

### Bob Cannot Find uvx
**Error:** `spawn uvx ENOENT`
**Solution:** Update `.bob/mcp.json` with absolute uvx path and restart Bob

### Agent Runtime Error
**Error:** `targets,0,provider`
**Solution:** Recreate agent with a valid model from your instance

---

## Next Steps

**Proceed to [Lab 4: End-to-End Validation](../lab4-end-to-end-validation/README.md)**
