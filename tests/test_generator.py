import datetime
import random
import unittest

from scripts.generate_book import (
    NUM_PAGES,
    PAGE_HEIGHT,
    PAGE_WIDTH,
    draw_fallback_page,
    get_daily_concept,
)


class ColoringBookTests(unittest.TestCase):
    def test_daily_concept_is_reproducible(self):
        day = datetime.date(2026, 12, 15)
        first = get_daily_concept(day)
        second = get_daily_concept(day)
        self.assertEqual(first, second)
        self.assertEqual(len(first["prompts"]), NUM_PAGES)
        self.assertEqual(len(first["keywords"]), 7)

    def test_fallback_page_has_print_dimensions(self):
        page = draw_fallback_page(1, "2026-12-15", random.Random(1))
        self.assertEqual(page.size, (PAGE_WIDTH, PAGE_HEIGHT))
        self.assertEqual(page.mode, "RGB")


if __name__ == "__main__":
    unittest.main()
