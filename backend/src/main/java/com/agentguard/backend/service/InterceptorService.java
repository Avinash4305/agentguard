package com.agentguard.backend.service;

import com.agentguard.backend.client.MlClient;
import com.agentguard.backend.client.ScannerClient;
import com.agentguard.backend.dto.Dtos.*;
import com.agentguard.backend.tools.MockDataStore;
import com.agentguard.backend.tools.ToolDefinition;
import com.agentguard.backend.tools.ToolRegistry;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Service
public class InterceptorService {

    private final ToolRegistry registry;
    private final MockDataStore dataStore;
    private final MlClient mlClient;
    private final ScannerClient scannerClient;

    public InterceptorService(ToolRegistry registry, MockDataStore dataStore,
                              MlClient mlClient, ScannerClient scannerClient) {
        this.registry = registry;
        this.dataStore = dataStore;
        this.mlClient = mlClient;
        this.scannerClient = scannerClient;
    }

    public DecisionResponse handle(ActionRequestDto req) {
        List<String> reasons = new ArrayList<>();

        // 1. Which tool?
        Optional<ToolDefinition> found = registry.get(req.tool());
        if (found.isEmpty()) {
            return new DecisionResponse(null, "REJECT", null, null, "REJECTED",
                    List.of("Unknown tool: " + req.tool()), null);
        }
        ToolDefinition tool = found.get();

        // 2. What does the agent really want? (ML)
        IntentResponse intent = mlClient.predictIntent(req.taskText());

        // 3. Least-privilege check: intent must match what the tool does
        if (!intent.intent().equals(tool.action())) {
            String recommendation = registry.findSaferTool(tool, intent.intent())
                    .map(ToolDefinition::name).orElse(null);
            reasons.add("Task intent is " + intent.intent() + " but tool '" + tool.name()
                    + "' performs " + tool.action());
            reasons.add("Requested tool has more privilege than the task needs");
            return new DecisionResponse(null, "REJECT", "HIGH", intent.intent(),
                    "REJECTED", reasons, recommendation);
        }

        // 4. How safe is the target API? (Scanner)
        ApiProfile profile = tool.apiId() != null ? scannerClient.getProfile(tool.apiId()) : null;
        double apiRisk = profile != null ? profile.apiRisk() : 0.0;

        // 5. How sensitive is the data?
        int sensitivity = dataStore.sensitivityOf(req.resource());

        // 6. Build the features and ask the ML risk model
        RiskRequest features = new RiskRequest(
                intent.intent(), tool.privilege(), sensitivity, tool.impact(),
                apiRisk, tool.external(), 0 /* prior denials: Day 3 */, 0);
        RiskResponse risk = mlClient.predictRisk(features);

        // 7. Reasons (Day 3: this moves into PolicyEngine)
        if (sensitivity >= 3) reasons.add("Confidential customer data (sensitivity 3)");
        else if (sensitivity == 2) reasons.add("Moderately sensitive data (sensitivity 2)");
        if (tool.external() == 1) reasons.add("External transmission");
        if (profile != null && !profile.authRequired()) reasons.add("Target API has no authentication");
        if (profile != null && profile.piiFound() != null && !profile.piiFound().isEmpty())
            reasons.add("Target API exposes PII: " + profile.piiFound());
        if (tool.privilege() >= 3) reasons.add("High-privilege tool (" + tool.name() + ")");
        if (risk.topFactors() != null) reasons.add("Top risk factors: " + risk.topFactors());

        // 8. TEMPORARY decision mapping (Day 3: replaced by PolicyEngine with guardrails)
        String decision = switch (risk.risk()) {
            case "LOW" -> "ALLOW";
            case "MEDIUM" -> "RESTRICT";
            case "HIGH" -> "ASK_HUMAN";
            default -> "BLOCK";
        };
        String status = switch (decision) {
            case "ALLOW", "RESTRICT" -> "EXECUTED";
            case "ASK_HUMAN" -> "PENDING";
            default -> "BLOCKED";
        };

        return new DecisionResponse(null, decision, risk.risk(), intent.intent(),
                status, reasons, null);
    }
}