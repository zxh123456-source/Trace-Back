package com.traceback.controller;

import com.traceback.dto.PythonApiDtos.*;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
@Tag(name = "Python Backend APIs (for Documentation)", description = "Note: These endpoints are implemented in the Python (FastAPI) service. They are listed here to provide a unified API document.")
public class PythonApiDocController {

    //region 2.1 Dialogue Core APIs
    @PostMapping("/chat/normal-chat")
    @Operation(summary = "Normal Chat (Sync)", description = "Standard Q&A mode, directly answers user questions.")
    public NormalChatResponseDTO normalChat(@RequestBody ChatRequestDTO request) {
        return null; // Mock implementation for documentation
    }

    @PostMapping("/chat/normal-chat-async")
    @Operation(summary = "Normal Chat (Async)", description = "Asynchronous version of Normal Chat for better performance. Recommended for production.")
    public NormalChatResponseDTO normalChatAsync(@RequestBody ChatRequestDTO request) {
        return null; // Mock implementation for documentation
    }

    @PostMapping("/chat/normal-chat-stream")
    @Operation(summary = "Normal Chat (Stream)", description = "Streams the response for a real-time experience.")
    public void normalChatStream(@RequestBody ChatRequestDTO request) {
        // SSE (Server-Sent Events) stream. No return body.
    }

    @PostMapping("/chat/guide-chat")
    @Operation(summary = "Guide Chat (Sync)", description = "Socratic guiding mode, leads the user to think by asking questions.")
    public GuideChatResponseDTO guideChat(@RequestBody ChatRequestDTO request) {
        return null; // Mock implementation for documentation
    }

    @PostMapping("/chat/guide-chat-async")
    @Operation(summary = "Guide Chat (Async)", description = "Asynchronous version of Guide Chat. Recommended for production.")
    public GuideChatResponseDTO guideChatAsync(@RequestBody ChatRequestDTO request) {
        return null; // Mock implementation for documentation
    }

    @PostMapping("/chat/guide-chat-stream")
    @Operation(summary = "Guide Chat (Stream)", description = "Streams the guided conversation.")
    public void guideChatStream(@RequestBody ChatRequestDTO request) {
        // SSE (Server-Sent Events) stream. No return body.
    }

    @PostMapping("/chat/confirm-save")
    @Operation(summary = "Confirm and Save Mistake (Sync)", description = "User confirms to save the current conversation as a mistake record.")
    public ConfirmSaveResponseDTO confirmSave(@RequestBody ConfirmSaveRequestDTO request) {
        return null; // Mock implementation for documentation
    }
    
    @PostMapping("/chat/confirm-save-async")
    @Operation(summary = "Confirm and Save Mistake (Async)", description = "Asynchronous version of Confirm and Save Mistake. Recommended for production.")
    public ConfirmSaveResponseDTO confirmSaveAsync(@RequestBody ConfirmSaveRequestDTO request) {
        return null; // Mock implementation for documentation
    }

    @PostMapping("/chat/reset")
    @Operation(summary = "Reset Session", description = "Force ends the current process and clears the session state.")
    public ResetResponseDTO reset(@RequestBody ResetRequestDTO request) {
        return null; // Mock implementation for documentation
    }
    //endregion

    //region 2.2 Knowledge Related APIs
    @PostMapping("/knowledge/search")
    @Operation(summary = "Search Knowledge (Sync)", description = "Searches both private and public knowledge bases.")
    public KnowledgeSearchResponseDTO searchKnowledge(@RequestBody KnowledgeSearchRequestDTO request) {
        return null; // Mock implementation for documentation
    }

    @PostMapping("/knowledge/search-async")
    @Operation(summary = "Search Knowledge (Async)", description = "Asynchronous version of Search Knowledge. Recommended for production.")
    public KnowledgeSearchResponseDTO searchKnowledgeAsync(@RequestBody KnowledgeSearchRequestDTO request) {
        return null; // Mock implementation for documentation
    }

    @GetMapping("/knowledge/{knowledge_id}")
    @Operation(summary = "Get Knowledge Detail (Sync)", description = "Retrieves detailed information for a specific knowledge point.")
    public KnowledgeDetailDTO getKnowledgeDetail(
        @Parameter(description = "ID of the knowledge point to retrieve") @PathVariable String knowledge_id,
        @Parameter(description = "User ID for permission validation") @RequestParam String user_id) {
        return null; // Mock implementation for documentation
    }
    
    @GetMapping("/knowledge/{knowledge_id}/async")
    @Operation(summary = "Get Knowledge Detail (Async)", description = "Asynchronous version of Get Knowledge Detail. Recommended for production.")
    public KnowledgeDetailDTO getKnowledgeDetailAsync(
        @Parameter(description = "ID of the knowledge point to retrieve") @PathVariable String knowledge_id,
        @Parameter(description = "User ID for permission validation") @RequestParam String user_id) {
        return null; // Mock implementation for documentation
    }

    @PostMapping("/knowledge/submit")
    @Operation(summary = "Submit Knowledge Material (Sync)", description = "Submits knowledge material for vector processing.")
    public KnowledgeSubmitResponseDTO submitKnowledge(@RequestBody KnowledgeSubmitRequestDTO request) {
        return null; // Mock implementation for documentation
    }
    
    @PostMapping("/knowledge/submit-async")
    @Operation(summary = "Submit Knowledge Material (Async)", description = "Asynchronous version of Submit Knowledge Material. Recommended for production.")
    public KnowledgeSubmitResponseDTO submitKnowledgeAsync(@RequestBody KnowledgeSubmitRequestDTO request) {
        return null; // Mock implementation for documentation
    }
    //endregion
}
