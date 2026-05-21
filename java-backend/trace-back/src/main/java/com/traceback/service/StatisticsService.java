package com.traceback.service;

import com.traceback.dto.StatisticsDTO;
import java.time.LocalDate;
import java.util.List;

public interface StatisticsService {

    // Admin services
    StatisticsDTO.UserGrowthDTO getUserGrowth(LocalDate startDate, LocalDate endDate);
    List<StatisticsDTO.TagCountDTO> getGlobalMistakeTags();
    StatisticsDTO.GlobalActivitySummaryDTO getGlobalActivitySummary();

    // User services
    List<StatisticsDTO.TagCountDTO> getMyMistakeTags(String userId);
    StatisticsDTO.UserActivitySummaryDTO getMyActivitySummary(String userId);
}
