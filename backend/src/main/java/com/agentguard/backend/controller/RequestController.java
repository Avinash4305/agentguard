package com.agentguard.backend.controller;

import com.agentguard.backend.dto.Dtos.*;
import com.agentguard.backend.model.AuditLog;
import com.agentguard.backend.service.InterceptorService;
import com.agentguard.backend.tools.ToolDefinition;
import com.agentguard.backend.tools.ToolRegistry;
import org.springframework.web.bind.annotation.*;

import java.util.Collection;

@RestController
@RequestMapping("/api")
public class RequestController {

    private final InterceptorService interceptor;
    private final ToolRegistry registry;

    public RequestController(InterceptorService interceptor, ToolRegistry registry) {
        this.interceptor = interceptor;
        this.registry = registry;
    }

    @PostMapping("/request")
    public DecisionResponse request(@RequestBody ActionRequestDto body) {
        return interceptor.handle(body);
    }

    @PostMapping("/approve/{id}")
    public AuditLog approve(@PathVariable Long id) {
        return interceptor.approve(id);
    }

    @PostMapping("/deny/{id}")
    public AuditLog deny(@PathVariable Long id) {
        return interceptor.deny(id);
    }

    @GetMapping("/tools")
    public Collection<ToolDefinition> tools() {
        return registry.all();
    }
}