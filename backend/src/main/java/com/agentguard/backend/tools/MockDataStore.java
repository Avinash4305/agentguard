package com.agentguard.backend.tools;

import org.springframework.stereotype.Component;
import java.util.Map;

@Component
public class MockDataStore {

    private static final Map<String, Integer> SENSITIVITY = Map.of(
            "project_report.pdf", 1,   // internal
            "*",                  2,   // all Drive files
            "customers.csv",      3,   // customer PII
            "customers",          3    // customers table
    );

    public int sensitivityOf(String resource) {
        if (resource == null) return 2;
        return SENSITIVITY.getOrDefault(resource.toLowerCase(), 2);
    }
}

/*
 * This maps a resource name to a sensitivity level (1 internal, 2 medium, 3 customer PII). 
 * Unknown resources default to 2, so the system errs on the cautious side instead of treating unknown data as harmless.*/
