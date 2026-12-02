package com.agentguard.backend.model;

import com.fasterxml.jackson.annotation.JsonIgnore;
import jakarta.persistence.*;

import java.time.Instant;
import java.util.Arrays;
import java.util.List;

@Entity
@Table(name = "audit_log")
public class AuditLog {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    public Instant createdAt = Instant.now();
    public String agentId;
    public String tool;
    @Column(length = 1000)
    public String taskText;
    public String resource;
    public String intent;
    public String risk;
    public String decision;
    public String status;
    @JsonIgnore
    @Column(length = 4000)
    public String reasonsText;
    public String recommendation;
    @Column(length = 500)
    public String executionResult;

    /** Reasons are stored as one text column and exposed to JSON as a list. */
    public List<String> getReasons() {
        return reasonsText == null || reasonsText.isBlank()
                ? List.of() : Arrays.asList(reasonsText.split("\n"));
    }

    public void setReasons(List<String> reasons) {
        this.reasonsText = reasons == null ? "" : String.join("\n", reasons);
    }
}
/*AuditLog is a database table. Each field becomes a column. The fields are public to keep the code short, and Hibernate and Jackson both accept that.
Reasons are stored as one text column (reasonsText, joined by newlines). The getter turns them back into a list for JSON. @JsonIgnore hides the raw text column from the API output.

 */