package com.agentguard.backend.client;

import com.agentguard.backend.dto.Dtos.ApiProfile;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

import java.util.List;

@Service
public class ScannerClient {

    private static final Logger log = LoggerFactory.getLogger(ScannerClient.class);

    private final RestClient rest;
    private final String baseUrl;

    public ScannerClient(RestClient rest, @Value("${scanner.service.url}") String baseUrl) {
        this.rest = rest;
        this.baseUrl = baseUrl;
    }

    public ApiProfile getProfile(String apiId) {
        try {
            ApiProfile p = rest.get()
                    .uri(baseUrl + "/api-profile/" + apiId)
                    .retrieve()
                    .body(ApiProfile.class);
            if (p != null) return p;
        } catch (Exception e) {
            log.warn("Scanner unavailable for '{}' ({}), using fallback profile", apiId, e.getMessage());
        }
        return fallbackProfile(apiId);
    }

    /** Pessimistic default: if we cannot verify an API, treat it as risky. */
    private ApiProfile fallbackProfile(String apiId) {
        return new ApiProfile(apiId, false, false, true, 3,
                List.of("email", "phone"), 1, 0.72, 0.81);
    }
}