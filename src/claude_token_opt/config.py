"""Configuration and defaults."""

from dataclasses import dataclass, field

TIKTOKEN_ENCODING = "cl100k_base"

FILLER_WORDS = [
    "please",
    "kindly",
    "just",
    "simply",
    "basically",
    "actually",
    "really",
    "very",
    "quite",
    "perhaps",
    "maybe",
    "probably",
    "essentially",
    "certainly",
    "definitely",
    "obviously",
    "clearly",
    "honestly",
    "frankly",
    "literally",
]

REDUNDANT_PHRASES = {
    "in order to": "to",
    "due to the fact that": "because",
    "at this point in time": "now",
    "in the event that": "if",
    "for the purpose of": "to",
    "with regard to": "about",
    "with respect to": "about",
    "on the basis of": "based on",
    "in spite of the fact that": "although",
    "it is important to note that": "",
    "it should be noted that": "",
    "as a matter of fact": "",
    "needless to say": "",
    "it goes without saying": "",
    "at the end of the day": "",
    "when all is said and done": "",
    "the fact of the matter is": "",
    "as you can see": "",
    "as mentioned earlier": "",
    "as previously stated": "",
    "as noted above": "",
}


@dataclass
class CompressorConfig:
    strip_whitespace: bool = True
    remove_filler_words: bool = True
    collapse_redundant_phrases: bool = True
    minify_code_blocks: bool = False
    strip_code_comments: bool = False
    filler_words: list[str] = field(default_factory=lambda: list(FILLER_WORDS))
    redundant_phrases: dict[str, str] = field(default_factory=lambda: dict(REDUNDANT_PHRASES))
