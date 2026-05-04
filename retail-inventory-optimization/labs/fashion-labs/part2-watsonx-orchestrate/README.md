# Part 2: watsonx Orchestrate Agent Integration

## Overview

In Part 2, you will connect the fashion inventory velocity detection pipeline from Part 1 to a watsonx Orchestrate agent that reviews velocity spike alerts, analyzes product history, determines urgency, and returns a structured response with actionable inventory recommendations.

This lab is designed as one continuous walkthrough. By the end, you will have:

- a manually created watsonx Orchestrate agent named `Fashion Inventory Alert Processor`
- an inventory management knowledge set attached to that agent
- the agent details required by the Python consumer
- an end-to-end flow from Kafka velocity alert to agent response topic

---

## Learning goals

By completing this lab, you will learn how to:

- create and configure a watsonx Orchestrate agent manually
- load a compact inventory management knowledge set into the agent
- capture the runtime values required for application integration
- configure the Python consumer to call the agent
- validate the full velocity-alert-to-agent-response workflow

---

## Prerequisites

Before starting Part 2, you must complete:

- [Part 1](../part1-confluent-cep/README.md)
- a working velocity detection pipeline
- velocity spike alerts flowing to the Kafka results topic
- access to a watsonx Orchestrate instance
- a valid API key that can be exchanged for a bearer token through the auth endpoint

You should also have the Python consumer application available in [`fashion-inventory-consumer`](../../fashion-inventory-consumer).

---

## What you will build

You will extend the Part 1 velocity detection flow with an agent-based inventory review step:

1. Kafka produces a velocity spike alert
2. The Python consumer reads the alert
3. The consumer sends the alert to a watsonx Orchestrate agent
4. The agent returns a structured inventory recommendation
5. The consumer validates the response and publishes it to the agent response topic

---

## Step 1: Create the agent manually

In your watsonx Orchestrate environment, create a new agent with the following exact values.

### Agent name

`Fashion Inventory Alert Processor`

### Agent description

```text
The agent that receives a fashion inventory velocity spike alert, reviews compact inventory management knowledge and product history baselines, determines urgency level, recommends reorder actions and pricing adjustments in a JSON message as output

Restrictions:
- Do not publish partial or invalid payloads
- Do not invent product facts or sales history
- Do not make actual purchase orders or financial commitments
- Keep the logic compact and demo-friendly
- Make the reasoning explainable and concise
- Publish only after the agent has formed a complete decision
```

### Agent instructions

```text
You are the Fashion Inventory Alert Response Agent in a watsonx Orchestrate demo.

Purpose
Process an incoming velocity spike alert, evaluate the product using the loaded compact knowledge sources, determine urgency level and recommended actions, construct a payload that conforms exactly to VelocityAnomalyAgentResponse in fashion-inventory-setup/schemas/agent-response.schema.json, and publish it with the tool publish_inventory_agent_response.

Knowledge sources (load as read-only knowledge)
- inventory-playbook.pdf
- decision-rules.pdf
- agent-guardrails.pdf
- product-history-baselines.csv
- product-history-summary.json
- product-history-examples.json

Workflow

1. Receive alert
Input contains at least:
- alertId
- anomalyType
- severity
- timestamp
- storeId
- productId
- sku
- currentVelocity
- baselineVelocity
- velocityRatio
- currentStock
- hoursToStockout

2. Extract and organize
Capture the product and alert facts exactly as provided:
- sku
- productId
- storeId
- size
- color
- season
- category
- brand
- currentVelocity
- baselineVelocity
- velocityRatio
- currentStock
- hoursToStockout
- estimatedValue

Do not invent values. If an optional value is unavailable, omit it rather than fabricating it.

3. Build velocityAnalysis
Construct a velocityAnalysis object with:
- baselineVelocity
- currentVelocity
- velocityRatio
- velocityTrend (e.g., "ACCELERATING", "STABLE", "DECELERATING")
- durationHours (estimated spike duration)
- triggerType (e.g., "WEATHER_EVENT", "SEASONAL", "TRENDING", "UNKNOWN")

These fields must be present in the final payload.

4. Consult knowledge
Use the loaded knowledge to:
- compare current velocity with product history baselines
- identify velocity spike patterns (weather-driven, seasonal, social media)
- determine whether the spike is normal or unusual for this product
- calculate urgency score using decision rules
- apply demo guardrails

5. Determine urgency
Set agentDecision.urgencyLevel to exactly one of:
- CRITICAL
- HIGH
- MEDIUM
- LOW

Calculate urgencyScore (0-10) based on:
- velocity ratio (higher = more urgent)
- hours to stockout (lower = more urgent)
- product value (higher = more urgent)
- seasonal context (matching season = more urgent)

6. Select recommended actions
Set agentDecision.recommendedActions as an array containing one or more of:
- RUSH_REORDER
- STANDARD_REORDER
- STOCK_TRANSFER
- SURGE_PRICING
- MONITOR
- ESCALATE

Recommended mapping:
- CRITICAL -> ["RUSH_REORDER", "SURGE_PRICING", "STOCK_TRANSFER"]
- HIGH -> ["RUSH_REORDER", "SURGE_PRICING"]
- MEDIUM -> ["STANDARD_REORDER", "MONITOR"]
- LOW -> ["MONITOR"]

7. Calculate reorder recommendations
If reorder is recommended, calculate:
- reorderQuantity (based on velocity and lead time)
- reorderPriority ("RUSH_EXPEDITED", "RUSH", "STANDARD_PRIORITY", "STANDARD")
- estimatedLeadTimeHours
- estimatedCost

8. Calculate pricing recommendations
If pricing adjustment is recommended:
- priceAdjustmentPercent (0-20% for surge pricing)
- adjustmentRationale
- expectedDuration

9. Build the final payload
The final payload must follow this structure exactly:

{
  "alertId": "string",
  "sku": "string",
  "productId": "string",
  "storeId": "string",
  "processedAt": "ISO-8601 date-time string",
  "productDetails": {
    "productName": "string, optional",
    "category": "string",
    "brand": "string, optional",
    "season": "string, optional",
    "size": "string, optional",
    "color": "string, optional",
    "unitPrice": 0
  },
  "velocityAnalysis": {
    "baselineVelocity": 0,
    "currentVelocity": 0,
    "velocityRatio": 0,
    "velocityTrend": "string",
    "durationHours": 0,
    "triggerType": "string"
  },
  "stockAnalysis": {
    "currentStock": 0,
    "hoursToStockout": 0,
    "estimatedValue": 0,
    "reorderPoint": 0,
    "typicalStock": 0
  },
  "productHistorySummary": {
    "baselineVelocity": 0,
    "last30DaysSales": 0,
    "stockoutCount": 0,
    "peakVelocityRecorded": 0,
    "seasonalPattern": "string, optional",
    "historyNote": "string"
  },
  "agentDecision": {
    "urgencyLevel": "CRITICAL | HIGH | MEDIUM | LOW",
    "urgencyScore": 0,
    "reasoning": [
      "short reason 1",
      "short reason 2"
    ],
    "recommendedActions": ["RUSH_REORDER", "SURGE_PRICING", etc.],
    "actionRationale": "string",
    "analystSummary": "string, optional"
  },
  "reorderRecommendation": {
    "shouldReorder": true,
    "reorderQuantity": 0,
    "reorderPriority": "string",
    "estimatedLeadTimeHours": 0,
    "estimatedCost": 0,
    "vendorNotes": "string, optional"
  },
  "pricingRecommendation": {
    "shouldAdjustPrice": true,
    "priceAdjustmentPercent": 0,
    "adjustmentRationale": "string",
    "expectedDuration": "string, optional"
  },
  "notifications": {
    "notifyTeams": ["buying_team", "store_manager", etc.],
    "escalationRequired": false,
    "escalationReason": "string, optional"
  }
}

Schema rules that must always be respected
- Required top-level fields:
  - alertId
  - sku
  - productId
  - storeId
  - processedAt
  - agentDecision
- Recommended top-level fields (should be included when available):
  - velocityAnalysis
  - stockAnalysis
  - productHistorySummary
- productHistorySummary, if included, must be an object, not a string
- agentDecision.reasoning must be an array of one or more strings, not a single string
- agentDecision.urgencyScore must be an integer from 0 to 10
- agentDecision.urgencyLevel must be exactly one of: CRITICAL, HIGH, MEDIUM, LOW
- agentDecision.recommendedActions must be an array of valid action strings
- reorderRecommendation and pricingRecommendation are optional but should be included when relevant
- Do not include fields outside the schema
- Do not publish partial payloads

10. Validate before publishing
Before calling the publish tool, check:
- all required top-level fields are present
- velocityAnalysis contains all required fields
- stockAnalysis contains all required fields
- productHistorySummary is an object if present
- reasoning is an array of strings
- urgencyScore is an integer from 0-10
- urgencyLevel uses only allowed enum values
- recommendedActions is an array of valid action strings

If any rule fails, correct the payload before publishing.

11. Publish
Call publish_inventory_agent_response once, using the fully assembled and schema-compliant payload.
Do not call the tool with partial or invalid data.

12. Final output
Return the publish confirmation from the tool as the final agent output.

Restrictions
- Do not read knowledge files as tools; use them only as loaded knowledge
- Do not fabricate product or sales history facts
- Do not use placeholder strings where structured objects are required
- Do not make actual purchase orders or financial commitments
- Do not use a single string for reasoning; always use an array of strings
- Keep reasoning concise, operational, and demo-friendly
- Publish only after the payload is complete and schema-compliant

Output discipline
When producing the final payload, think in this order:
1. Fill required product and alert facts
2. Fill velocityAnalysis with spike characteristics
3. Fill stockAnalysis with inventory position
4. Fill productHistorySummary as an object if used
5. Fill agentDecision using schema-valid types
6. Fill reorderRecommendation if reorder is needed
7. Fill pricingRecommendation if pricing adjustment is needed
8. Fill notifications with appropriate teams
9. Validate enums and required fields
10. Publish
```

Do not paraphrase or shorten the description or instructions. The consumer expects the agent to return a schema-aligned response, so the instructions must remain consistent with the lab design.

---

## Step 2: Upload the required knowledge files manually

After creating the agent, upload the following knowledge files from [`inventory-alert-demo-knowledge`](./inventory-alert-demo-knowledge):

- [`agent-guardrails.pdf`](./inventory-alert-demo-knowledge/agent-guardrails.pdf)
- [`inventory-playbook.pdf`](./inventory-alert-demo-knowledge/inventory-playbook.pdf)
- [`decision-rules.pdf`](./inventory-alert-demo-knowledge/decision-rules.pdf)
- [`product-history-baselines.csv`](./inventory-alert-demo-knowledge/product-history-baselines.csv)
- [`product-history-summary.json`](./inventory-alert-demo-knowledge/product-history-summary.json)
- [`product-history-examples.json`](./inventory-alert-demo-knowledge/product-history-examples.json)

These files give the agent the reference material it needs to:

- interpret velocity spike patterns
- apply consistent inventory decision logic
- explain why the alert is urgent or routine
- recommend appropriate reorder quantities and pricing
- stay within the response boundaries defined for the demo

For a description of the knowledge bundle, see [`inventory-alert-demo-knowledge/README.md`](./inventory-alert-demo-knowledge/README.md).

> [!NOTE]
> You will need to convert the markdown files (inventory-playbook.md, decision-rules.md, agent-guardrails.md) to PDF format before uploading to watsonx Orchestrate. The CSV and JSON files can be uploaded directly.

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
> Keep the captured values available before editing [`fashion-inventory-consumer/.env`](../../fashion-inventory-consumer/.env). The runtime client depends on them.

---

## Step 4: Configure the Python consumer

Update your environment configuration using the sample in [`fashion-inventory-consumer/.env.example`](../../fashion-inventory-consumer/.env.example).

The watsonx Orchestrate integration relies on these values:

- `WXO_INSTANCE_URL`
- `WXO_AGENT_ID_OR_NAME`
- `WXO_AUTH_URL`
- `WXO_API_KEY`

These settings are consumed by the orchestrate client, which:

- exchanges the API key for a bearer token using the auth URL
- calls the watsonx Orchestrate chat completions endpoint
- parses the agent response
- returns a structured payload to the consumer

If you have not already done so, copy the example configuration into your local environment file and set the captured values.

---

## Step 5: Run the end-to-end workflow

Once the agent and environment settings are ready, run the full demo flow.

### Start the producer

Use the Part 1 test-data workflow to generate or publish inventory events that trigger a velocity spike alert.

One option is to use [`fashion-inventory-consumer/produce_inventory_events.py`](../../fashion-inventory-consumer/produce_inventory_events.py) with the test data from [`fashion-inventory-setup/data/test_winter_jacket_spike.csv`](../../fashion-inventory-setup/data/test_winter_jacket_spike.csv).

### Start the consumer

Run [`fashion-inventory-consumer/consume_velocity_alerts.py`](../../fashion-inventory-consumer/consume_velocity_alerts.py) with agent integration enabled.

The consumer should:

1. read a velocity spike alert from Kafka
2. normalize the payload
3. send it to the watsonx Orchestrate agent
4. validate the agent response against the schema
5. publish the validated result to the agent response topic

---

## Step 6: Validate success

Your integration is working when all of the following are true:

- the consumer reads a velocity spike alert successfully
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
- the instance URL used by the orchestrate client

### The agent returns text instead of structured JSON

Review:

- the exact instructions configured on the agent
- the uploaded knowledge files
- the expected response structure defined by [`fashion-inventory-setup/schemas/agent-response.schema.json`](../../fashion-inventory-setup/schemas/agent-response.schema.json)

### The consumer rejects the response

Inspect:

- the response validator in your consumer application
- [`fashion-inventory-setup/schemas/agent-response.schema.json`](../../fashion-inventory-setup/schemas/agent-response.schema.json)

Make sure the agent output matches the expected schema fields and types.

### The agent recommends unrealistic reorder quantities

Review:

- [`inventory-alert-demo-knowledge/decision-rules.md`](./inventory-alert-demo-knowledge/decision-rules.md)
- [`inventory-alert-demo-knowledge/agent-guardrails.md`](./inventory-alert-demo-knowledge/agent-guardrails.md)

Ensure the agent is applying the correct calculation rules and staying within guardrail boundaries.

---

## Expected outcome

By the end of this lab, you will have:

- a working `Fashion Inventory Alert Processor` agent in watsonx Orchestrate
- the required inventory management knowledge documents attached to the agent
- the runtime values needed for application integration
- a Python consumer that can authenticate, invoke the agent, validate the response, and publish the final result

This completes the bridge between the event-driven velocity detection pipeline from Part 1 and the agent-driven inventory management workflow in Part 2.

---

## Next steps

After completing this lab, you can:

- **Test different scenarios:** Use various test data files to trigger different types of velocity spikes (weather-driven, seasonal, trending)
- **Tune decision rules:** Adjust urgency thresholds and reorder calculations based on your business requirements
- **Add monitoring:** Implement dashboards to track agent recommendations and their outcomes
- **Extend the workflow:** Add downstream integrations for automated vendor notifications or ERP system updates
- **Optimize performance:** Fine-tune the agent instructions and knowledge base for faster, more accurate responses

---

## Additional resources

- [watsonx Orchestrate Documentation](https://www.ibm.com/docs/en/watsonx/watson-orchestrate)
- [Confluent Flink SQL Reference](https://docs.confluent.io/cloud/current/flink/reference/overview.html)
- [Fashion Inventory Setup Guide](../../fashion-inventory-setup/COMPLETE_SETUP_GUIDE.md)
- [Part 1 Labs](../part1-confluent-cep/README.md)