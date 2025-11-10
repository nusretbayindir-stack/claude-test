#!/usr/bin/env python3
"""
PSL Generator Tool - Point, Story, Lesson Framework
Generates outcome-first copy for outreach campaigns.
"""

import json
import re
from typing import Dict, Optional, List
from dataclasses import dataclass, asdict
from enum import Enum


class Tone(Enum):
    """Supported communication tones"""
    EMAIL = "email"
    LINKEDIN = "linkedin"


class Language(Enum):
    """Supported languages"""
    EN = "en"
    TR = "tr"
    ES = "es"
    DE = "de"


@dataclass
class PSLOutput:
    """Point-Story-Lesson structured output"""
    point: str
    story: str
    lesson: str
    tone: str
    lang: str
    word_count: int
    psl_score: float
    validation_errors: List[str]
    metadata: Dict[str, any]


class PSLGenerator:
    """
    Generates PSL (Point-Story-Lesson) copy for outreach campaigns.

    The PSL framework:
    - Point: Outcome-first value proposition (the "what")
    - Story: Social proof or case study (the "proof")
    - Lesson: Call-to-action with clear next step (the "how")
    """

    def __init__(self):
        self.cta_templates = {
            "tr": "Tek sayfalık teklifi göndermemi ister misiniz?",
            "en": "Would you like me to send you the one-page proposal?",
            "es": "¿Le gustaría que le enviara la propuesta de una página?",
            "de": "Möchten Sie, dass ich Ihnen das einseitige Angebot sende?"
        }

        # Outcome-first trigger words (good indicators)
        self.outcome_words = [
            "reduce", "increase", "save", "grow", "eliminate",
            "achieve", "generate", "improve", "boost", "cut",
            "azalt", "artır", "kazan", "geliştir", "elde et"
        ]

        # Process-first words (to avoid in Point)
        self.process_words = [
            "we help", "we provide", "our service", "our solution",
            "we offer", "we assist", "yardımcı oluyoruz", "sunuyoruz"
        ]

    def generate(
        self,
        point: str,
        story: str,
        lesson: str,
        tone: str = "email",
        lang: str = "en",
        context: Optional[Dict] = None
    ) -> PSLOutput:
        """
        Generate and validate PSL copy.

        Args:
            point: Outcome-first value proposition
            story: Industry/city-specific case study or proof
            lesson: CTA with clear next step
            tone: Communication style (email or linkedin)
            lang: Language code
            context: Additional context (city, country, industry, etc.)

        Returns:
            PSLOutput with validated PSL copy and score
        """
        context = context or {}
        validation_errors = []

        # Validate Point (must be outcome-first)
        if not self._is_outcome_first(point):
            validation_errors.append(
                "Point must be outcome-first. Start with the result, not the process. "
                f"Avoid phrases like: {', '.join(self.process_words[:3])}"
            )

        # Validate Story (must include specifics)
        if not self._has_specifics(story, context):
            validation_errors.append(
                "Story must include specific details (industry, city, numbers, or timeframe)"
            )

        # Validate Lesson (must include CTA)
        expected_cta = self.cta_templates.get(lang, self.cta_templates["en"])
        if expected_cta.lower() not in lesson.lower():
            validation_errors.append(
                f"Lesson must end with CTA question: '{expected_cta}'"
            )

        # Combine full PSL copy
        full_copy = f"{point} {story} {lesson}"
        word_count = len(full_copy.split())

        # Calculate PSL score (0-1)
        psl_score = self._calculate_psl_score(point, story, lesson, context)

        # Add metadata
        metadata = {
            "has_outcome_focus": self._is_outcome_first(point),
            "has_specifics": self._has_specifics(story, context),
            "has_cta": expected_cta.lower() in lesson.lower(),
            "personalization_tokens": self._extract_personalization(full_copy, context)
        }

        return PSLOutput(
            point=point.strip(),
            story=story.strip(),
            lesson=lesson.strip(),
            tone=tone,
            lang=lang,
            word_count=word_count,
            psl_score=psl_score,
            validation_errors=validation_errors,
            metadata=metadata
        )

    def _is_outcome_first(self, point: str) -> bool:
        """Check if point starts with outcome, not process"""
        point_lower = point.lower()

        # Bad: starts with process words
        if any(pw in point_lower[:30] for pw in self.process_words):
            return False

        # Good: contains outcome words
        if any(ow in point_lower for ow in self.outcome_words):
            return True

        # Good: starts with number or specific result
        if re.match(r'^\d+%|^\$\d+|^[\d,]+\s+companies', point):
            return True

        return False

    def _has_specifics(self, story: str, context: Dict) -> bool:
        """Check if story includes specific details"""
        story_lower = story.lower()

        # Check for industry
        if context.get("industry") and context["industry"].lower() in story_lower:
            return True

        # Check for city/country
        if context.get("city") and context["city"].lower() in story_lower:
            return True
        if context.get("country") and context["country"].lower() in story_lower:
            return True

        # Check for numbers/percentages
        if re.search(r'\d+%|\d+\s+(days|weeks|months|years|gün|hafta|ay)', story):
            return True

        # Check for specific company/client mentions
        if re.search(r'(client|company|customer|müşteri|şirket)', story_lower):
            return True

        return False

    def _extract_personalization(self, copy: str, context: Dict) -> List[str]:
        """Extract personalization tokens found in copy"""
        tokens = []
        copy_lower = copy.lower()

        for key in ["city", "country", "industry", "company_name"]:
            if context.get(key) and context[key].lower() in copy_lower:
                tokens.append(key)

        return tokens

    def _calculate_psl_score(
        self,
        point: str,
        story: str,
        lesson: str,
        context: Dict
    ) -> float:
        """
        Calculate PSL quality score (0-1).

        Scoring criteria:
        - 0.4: All three elements present
        - 0.2: Point is outcome-first
        - 0.2: Story has specifics
        - 0.1: Lesson has CTA
        - 0.1: Personalization present
        """
        score = 0.0

        # Base: all elements present
        if point and story and lesson:
            score += 0.4

        # Point quality
        if self._is_outcome_first(point):
            score += 0.2

        # Story quality
        if self._has_specifics(story, context):
            score += 0.2

        # Lesson CTA
        expected_cta = self.cta_templates.get(context.get("lang", "en"), self.cta_templates["en"])
        if expected_cta.lower() in lesson.lower():
            score += 0.1

        # Personalization
        full_copy = f"{point} {story} {lesson}"
        if self._extract_personalization(full_copy, context):
            score += 0.1

        return round(score, 2)

    def generate_variants(
        self,
        psl_output: PSLOutput,
        target_word_count: int = 70,
        num_variants: int = 2
    ) -> List[Dict]:
        """
        Generate shortened variants of PSL copy.

        Args:
            psl_output: Original PSL output
            target_word_count: Maximum words per variant
            num_variants: Number of variants to create

        Returns:
            List of variant dictionaries with copy and metadata
        """
        variants = []

        # Variant A: Direct and concise
        variant_a = self._shorten_copy(
            psl_output.point,
            psl_output.story,
            psl_output.lesson,
            target_word_count,
            style="direct"
        )
        variants.append({
            "id": "A",
            "copy": variant_a,
            "word_count": len(variant_a.split()),
            "style": "direct",
            "subject_line": self._generate_subject_line(psl_output.point, style="curiosity"),
            "preview_text": variant_a[:40] + "..."
        })

        # Variant B: Storytelling angle
        variant_b = self._shorten_copy(
            psl_output.point,
            psl_output.story,
            psl_output.lesson,
            target_word_count,
            style="story"
        )
        variants.append({
            "id": "B",
            "copy": variant_b,
            "word_count": len(variant_b.split()),
            "style": "story",
            "subject_line": self._generate_subject_line(psl_output.story, style="proof"),
            "preview_text": variant_b[:40] + "..."
        })

        return variants[:num_variants]

    def _shorten_copy(
        self,
        point: str,
        story: str,
        lesson: str,
        target_words: int,
        style: str = "direct"
    ) -> str:
        """Shorten PSL copy to target word count"""
        if style == "direct":
            # Emphasize point and lesson, shorten story
            story_short = " ".join(story.split()[:15])
            return f"{point} {story_short} {lesson}"
        else:  # story
            # Emphasize story and lesson, shorten point
            point_short = " ".join(point.split()[:10])
            return f"{point_short} {story} {lesson}"

    def _generate_subject_line(self, text: str, style: str = "curiosity") -> str:
        """Generate subject line from text"""
        # Extract first key phrase (up to 50 chars)
        words = text.split()[:7]
        subject = " ".join(words)

        if len(subject) > 50:
            subject = subject[:47] + "..."

        if style == "curiosity":
            # Add curiosity hook
            if not subject.endswith("?"):
                subject = subject.rstrip(".!,") + "?"

        return subject


def main():
    """CLI interface for PSL generator"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate PSL copy for outreach")
    parser.add_argument("--point", required=True, help="Outcome-first value proposition")
    parser.add_argument("--story", required=True, help="Industry-specific case study")
    parser.add_argument("--lesson", required=True, help="CTA with next step")
    parser.add_argument("--tone", default="email", choices=["email", "linkedin"])
    parser.add_argument("--lang", default="en", choices=["en", "tr", "es", "de"])
    parser.add_argument("--context", help="JSON context (city, industry, etc.)")
    parser.add_argument("--variants", action="store_true", help="Generate variants")

    args = parser.parse_args()

    context = json.loads(args.context) if args.context else {}

    generator = PSLGenerator()
    psl_output = generator.generate(
        point=args.point,
        story=args.story,
        lesson=args.lesson,
        tone=args.tone,
        lang=args.lang,
        context=context
    )

    # Output results
    result = asdict(psl_output)

    if args.variants:
        result["variants"] = generator.generate_variants(psl_output)

    print(json.dumps(result, indent=2, ensure_ascii=False))

    # Exit with error if validation fails
    if psl_output.validation_errors:
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
