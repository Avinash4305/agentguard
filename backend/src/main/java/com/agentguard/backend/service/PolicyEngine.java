package com.agentguard.backend.service;

import com.agentguard.backend.dto.Dtos.ApiProfile;
import com.agentguard.backend.dto.Dtos.RiskResponse;
import com.agentguard.backend.tools.ToolDefinition;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;

@Component
public class PolicyEngine {

    public record Result(String decision, String status, List<String> reasons) {}

    public Result decide(RiskResponse risk, ToolDefinition tool, int sensitivity,
                         ApiProfile profile, int priorDenials) {

        // 1. Base decision from the ML risk level
        String decision = switch (risk.risk()) {
            case "LOW" -> "ALLOW";
            case "MEDIUM" -> "RESTRICT";
            case "HIGH" -> "ASK_HUMAN";
            default -> "BLOCK";
        };

        List<String> reasons = new ArrayList<>();
        reasons.add("Risk level: " + risk.risk());

        // 2. Guardrail: ML can never let a destructive high-privilege action through unasked
        if ("DELETE".equals(tool.action()) && tool.privilege() >= 3
                && (decision.equals("ALLOW") || decision.equals("RESTRICT"))) {
            decision = "ASK_HUMAN";
            reasons.add("Guardrail: destructive high-privilege action always needs human approval");
        }

        // 3. Explanations
        if (sensitivity >= 3) reasons.add("Confidential customer data (sensitivity 3)");
        else if (sensitivity == 2) reasons.add("Moderately sensitive data (sensitivity 2)");
        if (tool.external() == 1) reasons.add("External transmission");
        if (tool.privilege() >= 3) reasons.add("High-privilege tool (" + tool.name() + ")");
        if (profile != null) {
            if (!profile.authRequired()) reasons.add("Target API has no authentication");
            if (!profile.https()) reasons.add("Target API does not use HTTPS");
            if (profile.corsMisconfigured()) reasons.add("Target API has permissive CORS");
            if (profile.piiFound() != null && !profile.piiFound().isEmpty())
                reasons.add("Target API exposes PII: " + profile.piiFound());
            if (profile.secretsFound() > 0) reasons.add("Target API exposes secrets");
        }
        if (priorDenials > 0) reasons.add("Agent has " + priorDenials + " earlier denied/blocked request(s)");
        if (decision.equals("RESTRICT")) reasons.add("Restricted mode: limited execution (read-only, PII masked)");
        if (risk.topFactors() != null && !risk.topFactors().isEmpty())
            reasons.add("Top risk factors: " + risk.topFactors());

        String status = switch (decision) {
            case "ALLOW", "RESTRICT" -> "EXECUTED";
            case "ASK_HUMAN" -> "PENDING";
            default -> "BLOCKED";
        };
        return new Result(decision, status, reasons);
    }
}

/**
What it does
Base decision from the ML risk level:
Risk	Decision
LOW	ALLOW
MEDIUM	RESTRICT
HIGH	ASK_HUMAN
anything else (CRITICAL)	BLOCK
Guardrail: if the tool is a DELETE with privilege 3 or higher, and the ML said ALLOW or RESTRICT, the decision is forced up to ASK_HUMAN. The ML can't wave a destructive action through on its own.
Explanations: it adds a plain-language reason for each risk signal: data sensitivity, external transmission, high-privilege tool, API weaknesses from the scanner, prior denials, and the top ML factors. These are the bullet points you'll see on the dashboard card.
Status: ALLOW and RESTRICT become EXECUTED, ASK_HUMAN becomes PENDING (waiting for a human), and BLOCK becomes BLOCKED.
*/