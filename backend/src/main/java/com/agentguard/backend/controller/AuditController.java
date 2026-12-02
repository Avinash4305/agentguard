package com.agentguard.backend.controller;

import com.agentguard.backend.model.AuditLog;
import com.agentguard.backend.repository.AuditLogRepository;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api")
public class AuditController {

    private final AuditLogRepository repo;

    public AuditController(AuditLogRepository repo) {
        this.repo = repo;
    }

    @GetMapping("/audit")
    public List<AuditLog> audit() {
        return repo.findAllByOrderByIdDesc();
    }

    /** Wipes history. Use before each demo so earlier denials don't raise risk scores. */
    @DeleteMapping("/audit")
    public Map<String, String> reset() {
        repo.deleteAll();
        return Map.of("status", "audit log cleared");
    }

    @GetMapping("/stats")
    public Map<String, Map<String, Long>> stats() {
        List<AuditLog> all = repo.findAll();
        return Map.of(
                "byDecision", all.stream().collect(
                        Collectors.groupingBy(a -> Objects.toString(a.decision, "NONE"), Collectors.counting())),
                "byRisk", all.stream().collect(
                        Collectors.groupingBy(a -> Objects.toString(a.risk, "NONE"), Collectors.counting())));
    }
}