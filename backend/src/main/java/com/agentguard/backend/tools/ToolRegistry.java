package com.agentguard.backend.tools;

import org.springframework.stereotype.Component;
import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

@Component
public class ToolRegistry {

    private final Map<String, ToolDefinition> tools = new LinkedHashMap<>();

    public ToolRegistry() {
        add(new ToolDefinition("drive.read",     "READ",     1, 0, 0, null));
        add(new ToolDefinition("drive.delete",   "DELETE",   3, 3, 0, null));
        add(new ToolDefinition("db.read",        "READ",     1, 1, 0, null));
        add(new ToolDefinition("db.delete",      "DELETE",   3, 3, 0, null));
        add(new ToolDefinition("api.send_file",  "TRANSFER", 2, 2, 1, "lab_api"));
        add(new ToolDefinition("api.send_file_secure", "TRANSFER", 2, 2, 1, "lab_secure"));
    }

    private void add(ToolDefinition t) {
        tools.put(t.name(), t);
    }

    public Optional<ToolDefinition> get(String name) {
        return Optional.ofNullable(tools.get(name));
    }

    public Collection<ToolDefinition> all() {
        return tools.values();
    }

    /**
     * Least-privilege helper: the agent asked for 'requested', but its real intent is
     * 'intent'. Find a tool on the same resource (same family) whose action equals the intent.
     * Example: requested = db.delete, intent = READ  ->  db.read
     */
    public Optional<ToolDefinition> findSaferTool(ToolDefinition requested, String intent) {
        return tools.values().stream()
                .filter(t -> t.family().equals(requested.family()))
                .filter(t -> t.action().equals(intent))
                .findFirst();
    }
}