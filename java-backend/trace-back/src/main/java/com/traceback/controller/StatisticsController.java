package com.traceback.controller;

import com.traceback.dto.StatisticsDTO;
import com.traceback.service.StatisticsService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDate;
import java.util.List;

@RestController
@RequestMapping("/api")
public class StatisticsController {

    @Autowired
    private StatisticsService statisticsService;

    // ================== Admin Endpoints ==================

    @GetMapping("/admin/statistics/user-growth")
    @PreAuthorize("hasAuthority('ADMIN')")
    public ResponseEntity<StatisticsDTO.UserGrowthDTO> getUserGrowth(
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate startDate,
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate endDate) {
        return ResponseEntity.ok(statisticsService.getUserGrowth(startDate, endDate));
    }

    @GetMapping("/admin/statistics/mistake-tags")
    @PreAuthorize("hasAuthority('ADMIN')")
    public ResponseEntity<List<StatisticsDTO.TagCountDTO>> getGlobalMistakeTags() {
        return ResponseEntity.ok(statisticsService.getGlobalMistakeTags());
    }

    @GetMapping("/admin/statistics/activity-summary")
    @PreAuthorize("hasAuthority('ADMIN')")
    public ResponseEntity<StatisticsDTO.GlobalActivitySummaryDTO> getGlobalActivitySummary() {
        return ResponseEntity.ok(statisticsService.getGlobalActivitySummary());
    }


    // ================== User Endpoints ==================

    @GetMapping("/statistics/my-mistake-tags")
    public ResponseEntity<List<StatisticsDTO.TagCountDTO>> getMyMistakeTags(@RequestParam String user_id) {
        return ResponseEntity.ok(statisticsService.getMyMistakeTags(user_id));
    }

    @GetMapping("/statistics/my-activity-summary")
    public ResponseEntity<StatisticsDTO.UserActivitySummaryDTO> getMyActivitySummary(@RequestParam String user_id) {
        return ResponseEntity.ok(statisticsService.getMyActivitySummary(user_id));
    }
}
