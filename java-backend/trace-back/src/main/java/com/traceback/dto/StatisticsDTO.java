package com.traceback.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

public class StatisticsDTO {

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class UserGrowthDTO {
        private List<String> dates;
        private List<Long> counts;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class TagCountDTO {
        private String name;
        private Long value;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class GlobalActivitySummaryDTO {
        private long totalUsers;
        private long totalMistakes;
        private long activeSessionsToday;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class UserActivitySummaryDTO {
        private long myTotalMistakes;
        private long myTotalSessions;
    }
}
