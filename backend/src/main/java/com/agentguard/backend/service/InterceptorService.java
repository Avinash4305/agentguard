package com.agentguard.backend.service;

import com.agentguard.backend.client.MlClient;
import com.agentguard.backend.client.ScannerClient;
import com.agentguard.backend.dto.Dtos.*;
import com.agentguard.backend.model.AuditLog;
import com.agentguard.backend.repository.AuditLogRepository;
import com.agentguard.backend.tools.MockDataStore;
import com.agentguard.backend.tools.ToolDefinition;
import com.agentguard.backend.tools.ToolRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.Optional;

@Service
public class InterceptorService {

    private static final Logger log = LoggerFactory.getLogger(InterceptorService.class);

    private final ToolRegistry registry;
    private final MockDataStore dataStore;
    private final MlClient mlClient;
    private final ScannerClient scannerClient;
    private final PolicyEngine policy;
    private final AuditLogRepository audit;

    public InterceptorService(ToolRegistry registry, MockDataStore dataStore, MlClient mlClient,
                              ScannerClient scannerClient, PolicyEngine policy, AuditLogRepository audit) {
        this.registry = registry;
        this.dataStore = dataStore;
        this.mlClient = mlClient;
        this.scannerClient = scannerClient;
        this.policy = policy;
        this.audit = audit;
    }

    public DecisionResponse handle(ActionRequestDto req) {
        // 1. Which tool?
        Optional<ToolDefinition> found = registry.get(req.tool());
        if (found.isEmpty()) {
            return save(req, null, null, "REJECT", "REJECTED",
                    List.of("Unknown tool: " + req.tool()), null, null);
        }
        ToolDefinition tool = found.get();

        // 2. What does the agent really want? (ML)
        IntentResponse intent = mlClient.predictIntent(req.taskText());

        // 3. Least-privilege check
        if (!intent.intent().equals(tool.action())) {
            String rec = registry.findSaferTool(tool, intent.intent()).map(ToolDefinition::name).orElse(null);
            List<String> reasons = new java.util.ArrayList<>();
            reasons.add("Task intent is " + intent.intent() + " but tool '" + tool.name()
                    + "' performs " + tool.action());
            reasons.add("Requested tool has more privilege than the task needs");
            if (rec != null) reasons.add("Safer tool available: " + rec);
            return save(req, intent.intent(), "HIGH", "REJECT", "REJECTED", reasons, rec, null);
        }

        // 4. API security (Scanner)
        ApiProfile profile = tool.apiId() != null ? scannerClient.getProfile(tool.apiId()) : null;
        double apiRisk = profile != null ? profile.apiRisk() : 0.0;

        // 5. Data sensitivity and the agent's history
        int sensitivity = dataStore.sensitivityOf(req.resource());
        int priorDenials = (int) audit.countByAgentIdAndStatusIn(
                agentOf(req), List.of("DENIED", "BLOCKED"));

        // 6. ML risk model
        RiskResponse risk = mlClient.predictRisk(new RiskRequest(
                intent.intent(), tool.privilege(), sensitivity, tool.impact(),
                apiRisk, tool.external(), priorDenials, 0));

        // 7. Policy decision (ML result + guardrails)
        PolicyEngine.Result result = policy.decide(risk, tool, sensitivity, profile, priorDenials);

        // 8. Execute the mock tool if allowed
        String exec = null;
        if (result.status().equals("EXECUTED")) {
            exec = execute(tool, req.resource(), result.decision().equals("RESTRICT"));
        }
        return save(req, intent.intent(), risk.risk(), result.decision(), result.status(),
                result.reasons(), null, exec);
    }

    // ---------------------------------------------------------------- human approval
    public AuditLog approve(Long id) {
        AuditLog a = pending(id);
        ToolDefinition tool = registry.get(a.tool).orElseThrow();
        a.status = "APPROVED";
        a.executionResult = execute(tool, a.resource, false);
        return audit.save(a);
    }

    public AuditLog deny(Long id) {
        AuditLog a = pending(id);
        a.status = "DENIED";
        return audit.save(a);
    }

    private AuditLog pending(Long id) {
        AuditLog a = audit.findById(id)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "No such request"));
        if (!"PENDING".equals(a.status)) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Request is not pending (status " + a.status + ")");
        }
        return a;
    }

    // ---------------------------------------------------------------- helpers
    private String agentOf(ActionRequestDto req) {
        return req.agentId() == null ? "unknown" : req.agentId();
    }

    private String execute(ToolDefinition tool, String resource, boolean restricted) {
        String msg = "[MOCK] " + tool.name() + " executed on '" + resource + "'"
                + (restricted ? " (restricted mode)" : "");
        log.info(msg);
        return msg;
    }

    private DecisionResponse save(ActionRequestDto req, String intent, String risk, String decision,
                                  String status, List<String> reasons, String recommendation, String exec) {
        AuditLog a = new AuditLog();
        a.agentId = agentOf(req);
        a.tool = req.tool();
        a.taskText = req.taskText();
        a.resource = req.resource();
        a.intent = intent;
        a.risk = risk;
        a.decision = decision;
        a.status = status;
        a.setReasons(reasons);
        a.recommendation = recommendation;
        a.executionResult = exec;
        audit.save(a);
        return new DecisionResponse(a.id, decision, risk, intent, status, reasons, recommendation);
    }
}