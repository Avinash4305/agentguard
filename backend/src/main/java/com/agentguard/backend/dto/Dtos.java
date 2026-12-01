package com.agentguard.backend.dto;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;
import java.util.Map;

public final class Dtos {
    private Dtos() {}

    // ---------- ML service ----------
    public record IntentRequest(@JsonProperty("task_text") String taskText) {}

    @JsonIgnoreProperties(ignoreUnknown = true)
    public record IntentResponse(String intent, double confidence) {}

    public record RiskRequest(
            String intent,
            @JsonProperty("tool_privilege") int toolPrivilege,
            @JsonProperty("data_sensitivity") int dataSensitivity,
            @JsonProperty("action_impact") int actionImpact,
            @JsonProperty("api_risk") double apiRisk,
            @JsonProperty("external_destination") int externalDestination,
            @JsonProperty("prior_denials") int priorDenials,
            @JsonProperty("lower_privilege_alt_exists") int lowerPrivilegeAltExists) {}

    @JsonIgnoreProperties(ignoreUnknown = true)
    public record RiskResponse(
            String risk,
            Map<String, Double> probs,
            @JsonProperty("top_factors") List<String> topFactors) {}

    // ---------- Scanner service ----------
    @JsonIgnoreProperties(ignoreUnknown = true)
    public record ApiProfile(
            @JsonProperty("api_id") String apiId,
            @JsonProperty("auth_required") boolean authRequired,
            boolean https,
            @JsonProperty("cors_misconfigured") boolean corsMisconfigured,
            @JsonProperty("missing_headers") int missingHeaders,
            @JsonProperty("pii_found") List<String> piiFound,
            @JsonProperty("secrets_found") int secretsFound,
            @JsonProperty("anomaly_score") double anomalyScore,
            @JsonProperty("api_risk") double apiRisk) {}

    // ---------- Our own backend API ----------
    public record ActionRequestDto(String agentId, String tool, String taskText, String resource) {}

    public record DecisionResponse(
            Long requestId,
            String decision,
            String risk,
            String intent,
            String status,
            List<String> reasons,
            String recommendation) {}
}