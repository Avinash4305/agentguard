package com.agentguard.backend.tools;

public record ToolDefinition(
        String name,      // e.g. "drive.delete"
        String action,    // READ / WRITE / DELETE / TRANSFER / EXECUTE
        int privilege,    // 0-3
        int impact,       // 0-3
        int external,     // 0 or 1
        String apiId) {   // null if the tool uses no API

    /** "drive.delete" -> "drive". Tools in the same family act on the same resource. */
    public String family() {
        return name.substring(0, name.indexOf('.'));
    }
}

/**
 * This describes one tool the agent can ask to use. The family() helper is what lets us say "db.delete and db.read both work on the database", which powers the least-privilege recommendation.
One thing to watch: /api/tools will serialize this record to JSON, and Jackson will include family as a field too, because it's a getter-style method. Wait, it won't: family() is not a getFamily() bean getter, so Jackson ignores it. The JSON will show only the six record fields, which is what you want.

 */