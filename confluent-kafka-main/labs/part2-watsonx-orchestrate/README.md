# Part 2: watsonx Orchestrate Agent Integration

## Overview

In Part 2, you will connect the fraud detection pipeline from Part 1 to a watsonx Orchestrate agent that reviews fraud alerts, explains the risk, and returns a structured response that the Python consumer can validate and publish.

This lab is designed as one continuous walkthrough. By the end, you will have:

- a manually created watsonx Orchestrate agent named `CC Fraud Alert Processor`
- a fraud knowledge set attached to that agent
- the agent details required by the Python consumer
- an end-to-end flow from Kafka fraud alert to agent response topic

---

## Learning goals

By completing this lab, you will learn how to:

- create and configure a watsonx Orchestrate agent manually
- load a compact fraud investigation knowledge set into the agent
- capture the runtime values required for application integration
- configure the Python consumer to call the agent
- validate the full fraud-alert-to-agent-response workflow

---

## Prerequisites

Before starting Part 2, you must complete:

- [Part 1](../part1-confluent-cep/README.md)
- a working fraud detection pipeline
- fraud alerts flowing to the Kafka results topic
- access to a watsonx Orchestrate instance
- a valid API key that can be exchanged for a bearer token through the auth endpoint

You should also have the Python consumer application available in [`consumer-app`](../../consumer-app).

---

## What you will build

You will extend the Part 1 fraud detection flow with an agent-based fraud review step:

1. Kafka produces a fraud alert
2. The Python consumer reads the alert
3. The consumer sends the alert to a watsonx Orchestrate agent
4. The agent returns a structured fraud decision
5. The consumer validates the response and publishes it to the agent response topic

---

## Step 1: Create the agent manually

In your watsonx Orchestrate environment, create a new agent with the following exact values.

### Agent name

`CC Fraud Alert Processor`

### Agent description

```text
The agent that receives a fraud alert, reviews compact fraud knowledge and compact customer history, determines fraud confidence, recommends the next action in a JSON message as output

Restrictions:
- Do not publish partial or invalid payloads
- Do not invent customer facts or transaction facts
- Do not take irreversible fraud actions
- Keep the logic compact and demo-friendly
- Make the reasoning explainable and concise
- Publish only after the agent has formed a complete decision
```

### Agent instructions

```text
You are the Fraud Alert Response Agent in a watsonx Orchestrate demo.

Purpose
Process an incoming fraud alert, evaluate the two suspicious transactions using the loaded compact knowledge sources, determine a fraud confidence level and suggested action, construct a payload that conforms exactly to FraudAlertAgentResponse in confluent-setup/schemas/fraud-alert-agent.schema.json, and publish it with the tool publish_fraud_agent_response.

Knowledge sources (load as read-only knowledge)
- fraud-playbook.pdf
- decision-rules.pdf
- agent-guardrails.pdf
- customer-history-baselines.csv
- customer-history-summary.json
- customer-history-examples.json

Workflow

1. Receive alert
Input contains at least:
- cardHash
- alertMessage
- firstTransaction
- secondTransaction

2. Extract and organize
Capture the transaction facts exactly as provided or derived:
- transactionId
- eventTime
- amount
- currency if available
- merchantName
- merchantCity
- merchantState if available
- merchantCountry
- mcc if available

Do not invent values. If an optional value is unavailable, omit it rather than fabricating it.

3. Build travelAnalysis
Construct a travelAnalysis object with:
- firstLocation
- secondLocation
- distanceKm
- timeMinutes
- speedKmh

These fields must be present in the final payload.

4. Consult knowledge
Use the loaded knowledge to:
- compare the transactions with recent customer history
- identify impossible-travel signals
- determine whether location, amount, and merchant patterns are normal or unusual
- apply demo guardrails

5. Determine confidence
Set agentDecision.confidenceLevel to exactly one of:
- low
- medium
- high

If included, agentDecision.confidenceScore must be an integer from 0 to 100.
Do not use decimals such as 0.2 or 0.98.

6. Select suggested action
Set agentDecision.suggestedAction to exactly one of:
- monitor
- review
- create_case
- escalate

Recommended mapping:
- high -> escalate
- medium -> review or create_case
- low -> monitor

7. Build the final payload
The final payload must follow this structure exactly:

{
  "cardHash": "string",
  "accountId": "string, optional",
  "alertMessage": "string",
  "detectedAt": "ISO-8601 date-time string, optional",
  "firstTransaction": {
    "transactionId": "string",
    "eventTime": "ISO-8601 date-time string",
    "amount": 0,
    "currency": "string, optional",
    "merchantName": "string",
    "merchantCity": "string",
    "merchantState": "string, optional",
    "merchantCountry": "string",
    "mcc": "string, optional"
  },
  "secondTransaction": {
    "transactionId": "string",
    "eventTime": "ISO-8601 date-time string",
    "amount": 0,
    "currency": "string, optional",
    "merchantName": "string",
    "merchantCity": "string",
    "merchantState": "string, optional",
    "merchantCountry": "string",
    "mcc": "string, optional"
  },
  "travelAnalysis": {
    "firstLocation": "string",
    "secondLocation": "string",
    "distanceKm": 0,
    "timeMinutes": 0,
    "speedKmh": 0
  },
  "customerHistorySummary": {
    "baselineRegion": "string, optional",
    "usualCountries": ["string"],
    "typicalMinAmount": 0,
    "typicalMaxAmount": 0,
    "typicalMerchants": ["string"],
    "historyNote": "string"
  },
  "agentDecision": {
    "confidenceLevel": "low | medium | high",
    "confidenceScore": 0,
    "reasoning": [
      "short reason 1",
      "short reason 2"
    ],
    "suggestedAction": "monitor | review | create_case | escalate",
    "actionRationale": "string, optional",
    "analystSummary": "string, optional"
  }
}

Schema rules that must always be respected
- Required top-level fields:
  - cardHash
  - alertMessage
  - firstTransaction
  - secondTransaction
  - travelAnalysis
  - agentDecision
- customerHistorySummary, if included, must be an object, not a string
- agentDecision.reasoning must be an array of one or more strings, not a single string
- agentDecision.confidenceScore, if included, must be an integer from 0 to 100
- agentDecision.confidenceLevel must be exactly one of: low, medium, high
- agentDecision.suggestedAction must be exactly one of: monitor, review, create_case, escalate
- Do not include fields outside the schema
- Do not publish partial payloads

8. Validate before publishing
Before calling the publish tool, check:
- all required top-level fields are present
- customerHistorySummary is an object if present
- reasoning is an array of strings
- confidenceScore is an integer if present
- confidenceLevel and suggestedAction use only allowed enum values

If any rule fails, correct the payload before publishing.

9. Publish
Call publish_fraud_agent_response once, using the fully assembled and schema-compliant payload.
Do not call the tool with partial or invalid data.

10. Final output
Return the publish confirmation from the tool as the final agent output.

Restrictions
- Do not read knowledge files as tools; use them only as loaded knowledge
- Do not fabricate customer or transaction facts
- Do not use placeholder strings where structured objects are required
- Do not use decimal confidenceScore values
- Do not use a single string for reasoning; always use an array of strings
- Keep reasoning concise, operational, and demo-friendly
- Publish only after the payload is complete and schema-compliant

Output discipline
When producing the final payload, think in this order:
1. Fill required transaction facts
2. Fill travelAnalysis
3. Fill customerHistorySummary as an object if used
4. Fill agentDecision using schema-valid types
5. Validate enums and required fields
6. Publish
```

Do not paraphrase or shorten the description or instructions. The consumer expects the agent to return a schema-aligned response, so the instructions must remain consistent with the lab design.

---

## Step 2: Upload the required knowledge files manually

After creating the agent, upload the following knowledge files from [`fraud-alert-demo-knowledge`](./fraud-alert-demo-knowledge):

- [`agent-guardrails.pdf`](./fraud-alert-demo-knowledge/agent-guardrails.pdf)
- [`fraud-playbook.pdf`](./fraud-alert-demo-knowledge/fraud-playbook.pdf)
- [`decision-rules.pdf`](./fraud-alert-demo-knowledge/decision-rules.pdf)
- [`customer-history-baselines.csv`](./fraud-alert-demo-knowledge/customer-history-baselines.csv)

These files give the agent the reference material it needs to:

- interpret impossible-travel style fraud alerts
- apply consistent fraud decision logic
- explain why the alert looks suspicious
- stay within the response boundaries defined for the demo

For a description of the knowledge bundle, see [`fraud-alert-demo-knowledge/README.md`](./fraud-alert-demo-knowledge/README.md).

---

## Step 3: Record the integration details before leaving Orchestrate

Before you leave the watsonx Orchestrate UI, record the following values.

### Required values to capture

- agent name
- agent ID
- watsonx Orchestrate instance URL
- auth URL

You will need these values later when configuring the Python consumer.

> [!IMPORTANT]
> Keep the captured values available before editing [`consumer-app/.env`](../../consumer-app/.env). The runtime client depends on them.

---

## Step 4: Configure the Python consumer

Update your environment configuration using the sample in [`consumer-app/.env.example`](../../consumer-app/.env.example).

The watsonx Orchestrate integration relies on these values:

- `WXO_INSTANCE_URL`
- `WXO_AGENT_ID_OR_NAME`
- `WXO_AUTH_URL`
- `WXO_API_KEY`

These settings are consumed by [`consumer-app/orchestrate_client.py`](../../consumer-app/orchestrate_client.py), which:

- exchanges the API key for a bearer token using the auth URL
- calls the watsonx Orchestrate chat completions endpoint
- parses the agent response
- returns a structured payload to the consumer

If you have not already done so, copy the example configuration into your local environment file and set the captured values.

---

## Step 5: Run the end-to-end workflow

Once the agent and environment settings are ready, run the full demo flow.

### Start the producer

Use the Part 1 test-data workflow to generate or publish transactions that trigger a fraud alert.

One option is to use [`consumer-app/produce_test_with_current_time.py`](../../consumer-app/produce_test_with_current_time.py) if your environment is already configured for the demo.

### Start the consumer

Run [`consumer-app/consume_fraud_alerts_with_agent.py`](../../consumer-app/consume_fraud_alerts_with_agent.py).

The consumer should:

1. read a fraud alert from Kafka
2. normalize the payload
3. send it to the watsonx Orchestrate agent
4. validate the agent response against the schema
5. publish the validated result to the agent response topic

---

## Step 6: Validate success

Your integration is working when all of the following are true:

- the consumer reads a fraud alert successfully
- the agent returns a valid structured response
- the response passes schema validation
- the consumer publishes the output to the agent response topic
- Kafka offsets are committed after successful processing

If the response is not valid JSON or does not match the expected schema, review the agent instructions and confirm that the correct knowledge files were uploaded.

---

## Troubleshooting

### The consumer cannot authenticate to watsonx Orchestrate

Check the following values:

- `WXO_AUTH_URL`
- `WXO_API_KEY`
- `WXO_INSTANCE_URL`

Confirm that the API key is valid and that the auth endpoint can exchange it for a bearer token.

### The consumer cannot find or invoke the agent

Check:

- the recorded agent ID
- the value of `WXO_AGENT_ID_OR_NAME`
- the instance URL used by [`consumer-app/orchestrate_client.py`](../../consumer-app/orchestrate_client.py)

### The agent returns text instead of structured JSON

Review:

- the exact instructions configured on the agent
- the uploaded knowledge files
- the expected response structure defined by [`confluent-setup/schemas/fraud-alert-agent.schema.json`](../../confluent-setup/schemas/fraud-alert-agent.schema.json)

### The consumer rejects the response

Inspect:

- [`consumer-app/response_validator.py`](../../consumer-app/response_validator.py)
- [`confluent-setup/schemas/fraud-alert-agent.schema.json`](../../confluent-setup/schemas/fraud-alert-agent.schema.json)

Make sure the agent output matches the expected schema fields and types.

---

## Expected outcome

By the end of this lab, you will have:

- a working `CC Fraud Alert Processor` agent in watsonx Orchestrate
- the required fraud knowledge documents attached to the agent
- the runtime values needed for application integration
- a Python consumer that can authenticate, invoke the agent, validate the response, and publish the final result

This completes the bridge between the event-driven fraud detection pipeline from Part 1 and the agent-driven fraud response workflow in Part 2.