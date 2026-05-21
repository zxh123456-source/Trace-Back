package com.traceback.service.impl;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.traceback.dto.StatisticsDTO;
import com.traceback.entity.Mistake;
import com.traceback.entity.User;
import com.traceback.mapper.MistakeMapper;
import com.traceback.mapper.SessionMapper;
import com.traceback.mapper.UserMapper;
import com.traceback.service.StatisticsService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
public class StatisticsServiceImpl implements StatisticsService {

    @Autowired
    private UserMapper userMapper;

    @Autowired
    private MistakeMapper mistakeMapper;

    @Autowired
    private SessionMapper sessionMapper;

    private final ObjectMapper objectMapper = new ObjectMapper();

    @Override
    public StatisticsDTO.UserGrowthDTO getUserGrowth(LocalDate startDate, LocalDate endDate) {
        List<User> users = userMapper.selectList(null);
        Map<LocalDate, Long> counts = users.stream()
                .map(user -> user.getCreatedAt().toLocalDate())
                .filter(date -> !date.isBefore(startDate) && !date.isAfter(endDate))
                .collect(Collectors.groupingBy(Function.identity(), Collectors.counting()));

        List<String> dates = new ArrayList<>();
        List<Long> dateCounts = new ArrayList<>();
        for (LocalDate date = startDate; !date.isAfter(endDate); date = date.plusDays(1)) {
            dates.add(date.format(DateTimeFormatter.ISO_LOCAL_DATE));
            dateCounts.add(counts.getOrDefault(date, 0L));
        }

        return new StatisticsDTO.UserGrowthDTO(dates, dateCounts);
    }

    @Override
    public List<StatisticsDTO.TagCountDTO> getGlobalMistakeTags() {
        List<Mistake> mistakes = mistakeMapper.selectList(null);
        return calculateTagCounts(mistakes);
    }

    @Override
    public StatisticsDTO.GlobalActivitySummaryDTO getGlobalActivitySummary() {
        long totalUsers = userMapper.selectCount(null);
        long totalMistakes = mistakeMapper.selectCount(null);
        long activeSessionsToday = sessionMapper.countActiveSessionsSince(LocalDateTime.now().toLocalDate().atStartOfDay());
        return new StatisticsDTO.GlobalActivitySummaryDTO(totalUsers, totalMistakes, activeSessionsToday);
    }

    @Override
    public List<StatisticsDTO.TagCountDTO> getMyMistakeTags(String userId) {
        List<Mistake> mistakes = mistakeMapper.selectList(null).stream()
            .filter(m -> m.getUserId().equals(userId))
            .collect(Collectors.toList());
        return calculateTagCounts(mistakes);
    }

    @Override
    public StatisticsDTO.UserActivitySummaryDTO getMyActivitySummary(String userId) {
        long myTotalMistakes = mistakeMapper.selectList(null).stream()
                .filter(m -> m.getUserId().equals(userId))
                .count();
        long myTotalSessions = sessionMapper.selectList(null).stream()
                .filter(s -> s.getUserId().equals(userId))
                .count();
        return new StatisticsDTO.UserActivitySummaryDTO(myTotalMistakes, myTotalSessions);
    }

    private List<StatisticsDTO.TagCountDTO> calculateTagCounts(List<Mistake> mistakes) {
        Map<String, Long> tagCounts = mistakes.stream()
                .filter(mistake -> mistake.getTags() != null && !mistake.getTags().isEmpty())
                .flatMap(mistake -> {
                    try {
                        List<String> tags = objectMapper.readValue(mistake.getTags(), new TypeReference<List<String>>() {});
                        return tags.stream();
                    } catch (Exception e) {
                        return Collections.<String>emptyList().stream();
                    }
                })
                .collect(Collectors.groupingBy(Function.identity(), Collectors.counting()));

        return tagCounts.entrySet().stream()
                .map(entry -> new StatisticsDTO.TagCountDTO(entry.getKey(), entry.getValue()))
                .collect(Collectors.toList());
    }
}
