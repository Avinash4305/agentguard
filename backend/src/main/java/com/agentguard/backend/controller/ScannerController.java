package com.agentguard.backend.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;

import java.util.Map;

@RestController
@RequestMapping("/api/scanner")
public class ScannerController {

    private final RestClient quick;   // 3 s read timeout: reading a saved profile
    private final RestClient slow;    // 20 s read timeout: a fresh scan
    private final String scannerUrl;

    public ScannerController(@Value("${scanner.service.url}") String scannerUrl) {
        this.scannerUrl = scannerUrl;
        this.quick = build(3000);
        this.slow = build(20000);
    }

    private static RestClient build(int readMs) {
        SimpleClientHttpRequestFactory f = new SimpleClientHttpRequestFactory();
        f.setConnectTimeout(2000);
        f.setReadTimeout(readMs);
        return RestClient.builder().requestFactory(f).build();
    }

    @GetMapping("/{apiId:[a-z_]+}")
    public ResponseEntity<Object> profile(@PathVariable String apiId) {
        try {
            return ResponseEntity.ok(quick.get().uri(scannerUrl + "/api-profile/" + apiId)
                    .retrieve().body(Map.class));
        } catch (Exception e) {
            return ResponseEntity.status(503).body(Map.of("status", "DOWN"));
        }
    }

    @PostMapping("/{apiId:[a-z_]+}/scan")
    public ResponseEntity<Object> rescan(@PathVariable String apiId) {
        try {
            return ResponseEntity.ok(slow.post().uri(scannerUrl + "/scan/" + apiId)
                    .retrieve().body(Map.class));
        } catch (Exception e) {
            return ResponseEntity.status(503).body(Map.of("status", "DOWN"));
        }
    }
}