package com.agentguard.backend.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestClient;

import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/api")
public class SystemController {

    private final RestClient rest;
    private final String mlUrl;
    private final String scannerUrl;

    public SystemController(RestClient rest,
                            @Value("${ml.service.url}") String mlUrl,
                            @Value("${scanner.service.url}") String scannerUrl) {
        this.rest = rest;
        this.mlUrl = mlUrl;
        this.scannerUrl = scannerUrl;
    }

    @GetMapping("/system")
    public Map<String, Object> system() {
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("backend", "UP");
        out.put("ml", probe(mlUrl + "/health"));
        out.put("scanner", probe(scannerUrl + "/health"));
        return out;
    }

    private Object probe(String url) {
        try {
            Map<?, ?> body = rest.get().uri(url).retrieve().body(Map.class);
            return body != null ? body : Map.of("status", "DOWN");
        } catch (Exception e) {
            return Map.of("status", "DOWN");
        }
    }
}
