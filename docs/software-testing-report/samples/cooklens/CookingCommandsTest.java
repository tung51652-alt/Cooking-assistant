package com.cooklens.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import com.cooklens.dto.AssistantModels.Action;
import java.text.Normalizer;
import org.junit.jupiter.api.Test;

/**
 * Sample JUnit 5 white-box test suite for {@link CookingCommands#parse(String)}.
 * Covers all 7 basis paths (100% statement and branch coverage) plus normalization edge cases.
 */
class CookingCommandsTest {

    @Test
    void wb01_nullInputReturnsNull() {
        assertNull(CookingCommands.parse(null));
    }

    @Test
    void wb02_to_wb06_exactCommandsMapToActions() {
        assertEquals(Action.start, CookingCommands.parse("bắt đầu"));
        assertEquals(Action.next, CookingCommands.parse("bước tiếp"));
        assertEquals(Action.previous, CookingCommands.parse("bước trước"));
        assertEquals(Action.repeat, CookingCommands.parse("nhắc lại"));
        assertEquals(Action.finish, CookingCommands.parse("kết thúc"));
    }

    @Test
    void wb07_unknownQuestionReturnsNull() {
        assertNull(CookingCommands.parse("làm sao để ninh xương?"));
    }

    @Test
    void wb08_trimAndCaseInsensitiveNormalization() {
        assertEquals(Action.start, CookingCommands.parse("  BẮT ĐẦU  "));
    }

    @Test
    void wb09_nfdUnicodeNormalizesToNfc() {
        String nfdNext = Normalizer.normalize("bước tiếp", Normalizer.Form.NFD);
        assertEquals(Action.next, CookingCommands.parse(nfdNext));
    }

    @Test
    void wb10_blankInputHitsDefaultAndReturnsNull() {
        assertNull(CookingCommands.parse("   "));
    }
}
