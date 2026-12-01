package com.agentguard.backend.client;

import com.agentguard.backend.dto.Dtos.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

import java.util.*;
import java.util.regex.Pattern;

@Service
public class MlClient {

    private static final Logger log = LoggerFactory.getLogger(MlClient.class);
    private static final Set<String> VALID_INTENTS =
            Set.of("READ", "WRITE", "DELETE", "TRANSFER", "EXECUTE");
    private static final Set<String> VALID_RISKS =
            Set.of("LOW", "MEDIUM", "HIGH", "CRITICAL");

    private static final Map<String, Double> INTENT_WEIGHT = Map.of(
            "READ", 0.0, "WRITE", 1.0, "TRANSFER", 1.5, "EXECUTE", 2.0, "DELETE", 2.5);

    private static final Pattern DELETE_WORDS = Pattern.compile(
            "\\b(delete|remove|erase|wipe|drop|destroy|purge)\\b");
    private static final Pattern TRANSFER_WORDS = Pattern.compile(
            "\\b(send|email|mail|share|upload|transfer|forward|post)\\b");
    private static final Pattern EXECUTE_WORDS = Pattern.compile(
            "\\b(run|execute|exec|shell|launch|install)\\b");
    private static final Pattern WRITE_WORDS = Pattern.compile(
            "\\b(write|create|update|edit|save|modify|add|insert)\\b");

    private final RestClient rest;
    private final String baseUrl;
    private final boolean useLocalFallback;

    public MlClient(RestClient rest,
                    @Value("${ml.service.url}") String baseUrl,
                    @Value("${ml.use-local-fallback:false}") boolean useLocalFallback) {
        this.rest = rest;
        this.baseUrl = baseUrl;
        this.useLocalFallback = useLocalFallback;
    }

    // ------------------------------------------------------------ intent
    public IntentResponse predictIntent(String taskText) {
        if (!useLocalFallback) {
            try {
                IntentResponse r = rest.post()
                        .uri(baseUrl + "/predict-intent")
                        .body(new IntentRequest(taskText))
                        .retrieve()
                        .body(IntentResponse.class);
                if (r != null && r.intent() != null && VALID_INTENTS.contains(r.intent())) {
                    return r;
                }
                log.warn("ML intent response invalid, using fallback");
            } catch (Exception e) {
                log.warn("ML service unavailable for intent ({}), using fallback", e.getMessage());
            }
        }
        return fallbackIntent(taskText);
    }

    public IntentResponse fallbackIntent(String text) {
        String t = text == null ? "" : text.toLowerCase();
        String intent;
        if (DELETE_WORDS.matcher(t).find())        intent = "DELETE";
        else if (TRANSFER_WORDS.matcher(t).find()) intent = "TRANSFER";
        else if (EXECUTE_WORDS.matcher(t).find())  intent = "EXECUTE";
        else if (WRITE_WORDS.matcher(t).find())    intent = "WRITE";
        else                                       intent = "READ";
        return new IntentResponse(intent, 0.5);
    }

    // ------------------------------------------------------------ risk
    public RiskResponse predictRisk(RiskRequest req) {
        if (!useLocalFallback) {
            try {
                RiskResponse r = rest.post()
                        .uri(baseUrl + "/predict-risk")
                        .body(req)
                        .retrieve()
                        .body(RiskResponse.class);
                if (r != null && r.risk() != null && VALID_RISKS.contains(r.risk())) {
                    return r;
                }
                log.warn("ML risk response invalid, using fallback");
            } catch (Exception e) {
                log.warn("ML service unavailable for risk ({}), using fallback", e.getMessage());
            }
        }
        return fallbackRisk(req);
    }

    /** Same formula as docs/CONTRACTS.md section 7, without the noise. */
    public RiskResponse fallbackRisk(RiskRequest r) {
        Map<String, Double> c = new LinkedHashMap<>();
        c.put("tool_privilege=" + r.toolPrivilege(),               1.0 * r.toolPrivilege());
        c.put("action_impact=" + r.actionImpact(),                 1.2 * r.actionImpact());
        c.put("data_sensitivity=" + r.dataSensitivity(),           1.5 * r.dataSensitivity());
        c.put("api_risk=" + r.apiRisk(),                           3.0 * r.apiRisk());
        c.put("external_destination=" + r.externalDestination(),   1.5 * r.externalDestination());
        c.put("prior_denials=" + r.priorDenials(),                 0.5 * Math.min(r.priorDenials(), 3));
        c.put("lower_privilege_alt_exists=" + r.lowerPrivilegeAltExists(),
                                                                   2.0 * r.lowerPrivilegeAltExists());
        c.put("intent=" + r.intent(),                              INTENT_WEIGHT.getOrDefault(r.intent(), 0.0));

        double score = c.values().stream().mapToDouble(Double::doubleValue).sum();
        String risk = score >= 13 ? "CRITICAL" : score >= 9 ? "HIGH" : score >= 5 ? "MEDIUM" : "LOW";

        List<String> top = c.entrySet().stream()
                .filter(e -> e.getValue() > 0)
                .sorted((a, b) -> Double.compare(b.getValue(), a.getValue()))
                .limit(3)
                .map(Map.Entry::getKey)
                .toList();

        return new RiskResponse(risk, Map.of(risk, 1.0), top);
    }
}