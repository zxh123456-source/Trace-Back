package com.traceback.dto;

import lombok.Data;
import java.util.List;

// Using a single file for all DTOs for simplicity in this context.
public class PythonApiDtos {

    // Common DTOs
    @Data
    public static class KnowledgePointDTO {
        private String knowledgeId;
        private String title;
        private String content;
        private String source;
    }

    // 1. Chat API DTOs
    @Data
    public static class ChatRequestDTO {
        private String userId;
        private String sessionId;
        private String userInput;
    }

    @Data
    public static class NormalChatResponseDTO {
        private String response;
        private String sessionId;
        private String mode;
        private String status;
        private boolean needConfirmSave;
    }

    @Data
    public static class GuideChatResponseDTO {
        private String response;
        private String sessionId;
        private String mode;
        private String status;
        private boolean needConfirmSave;
        private String originWrongText;
        private List<KnowledgePointDTO> knowledgePoints;
        private List<String> actionButtons;
    }

    @Data
    public static class ConfirmSaveRequestDTO {
        private String userId;
        private String sessionId;
        private boolean confirm;
        private List<KnowledgePointDTO> knowledgePoints;
    }

    @Data
    public static class ConfirmSaveResponseDTO {
        private String status;
        private String message;
    }

    @Data
    public static class ResetRequestDTO {
        private String userId;
        private String sessionId;
    }

    @Data
    public static class ResetResponseDTO {
        private String sessionId;
    }

    // 2. Knowledge API DTOs
    @Data
    public static class KnowledgeSearchRequestDTO {
        private String query;
        private String userId;
        private Integer topK;
    }

    @Data
    public static class KnowledgeSearchResultDTO {
        private String knowledgeId;
        private String title;
        private String content;
        private String chapter;
        private String difficulty;
        private List<String> tags;
        private String source;
        private boolean isPrivate;
        private String userId;
        private double score;
    }
    
    @Data
    public static class KnowledgeSearchResponseDTO {
        private String query;
        private List<KnowledgeSearchResultDTO> results;
    }

    @Data
    public static class KnowledgeDetailDTO {
        private String knowledgeId;
        private String title;
        private String content;
        private String chapter;
        private String difficulty;
        private List<String> tags;
        private String source;
        private boolean isPrivate;
        private String userId;
        private String createdAt;
    }

    @Data
    public static class KnowledgeSubmitRequestDTO {
        private String userId;
        private String filePath;
        private String fileContent;
        private String title;
        private String source;
        private boolean isPrivate;
        private String chapter;
        private String difficulty;
        private List<String> tags;
    }

    @Data
    public static class KnowledgeSubmitResponseDTO {
        private String knowledgeId;
        private String title;
    }
}
