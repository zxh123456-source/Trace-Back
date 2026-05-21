package com.traceback.dto;

import lombok.Data;

@Data
public class MistakeStatisticsDTO {
    private long total;
    private long pendingReview;
    private long mastered;
}
