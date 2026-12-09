package com.cooklens.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import com.cooklens.dto.AssistantModels.Action;
import java.text.Normalizer;
import org.junit.jupiter.api.Test;

/**
 * White-box JUnit 5 test suite for {@link CookingCommands#parse(String)} (CookLens v2.1.0 /
 * ad15482). Each {@code @Test} method maps 1-to-1 to a {@code WB-} case ID: {@code WB-01}..{@code
 * WB-07} cover all 7 basis paths (100% source statement and branch coverage), and {@code
 * WB-08}..{@code WB-12} verify normalization and boundary/exact-match behavior.
 */
class CookingCommandsTest {

    @Test
    void wb01_nullInputReturnsNull() {
        assertNull(CookingCommands.parse(null));
    }

    @Test
    void wb02_startCommandReturnsStartAction() {
        assertEquals(Action.start, CookingCommands.parse("bắt đầu"));
    }

    @Test
    void wb03_nextCommandReturnsNextAction() {
        assertEquals(Action.next, CookingCommands.parse("bước tiếp"));
    }

    @Test
    void wb04_previousCommandReturnsPreviousAction() {
        assertEquals(Action.previous, CookingCommands.parse("bước trước"));
    }

    @Test
    void wb05_repeatCommandReturnsRepeatAction() {
        assertEquals(Action.repeat, CookingCommands.parse("nhắc lại"));
    }

    @Test
    void wb06_finishCommandReturnsFinishAction() {
        assertEquals(Action.finish, CookingCommands.parse("kết thúc"));
    }

    @Test
    void wb07_unknownQuestionHitsDefaultAndReturnsNull() {
        assertNull(CookingCommands.parse("làm sao để ninh xương?"));
    }

    @Test
    void wb08_trimAndUppercaseVietnameseNormalizesToStart() {
        assertEquals(Action.start, CookingCommands.parse("  BẮT ĐẦU  "));
    }

    @Test
    void wb09_nfdDecomposedUnicodeNormalizesToNfcNext() {
        String nfdNext = Normalizer.normalize("bước tiếp", Normalizer.Form.NFD);
        assertEquals(Action.next, CookingCommands.parse(nfdNext));
    }

    @Test
    void wb10_whitespaceOnlyTrimsToEmptyAndReturnsNull() {
        assertNull(CookingCommands.parse("   "));
    }

    @Test
    void wb11_emptyStringHitsDefaultAndReturnsNull() {
        assertNull(CookingCommands.parse(""));
    }

    @Test
    void wb12_commandWithTrailingPunctuationReturnsNull() {
        assertNull(CookingCommands.parse("bắt đầu!"));
    }
}
