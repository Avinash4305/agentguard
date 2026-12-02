package com.agentguard.backend.repository;

import com.agentguard.backend.model.AuditLog;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;

public interface AuditLogRepository extends JpaRepository<AuditLog, Long> {
    List<AuditLog> findAllByOrderByIdDesc();
    long countByAgentIdAndStatusIn(String agentId, Collection<String> statuses);
}

/**AuditLogRepository needs no implementation. Spring writes the SQL from the method names:
findAllByOrderByIdDesc() returns newest first, for the dashboard.
countByAgentIdAndStatusIn(...) counts an agent's earlier DENIED and BLOCKED requests. The risk model uses this for repeat offenders.
*/