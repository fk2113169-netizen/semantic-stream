import re
from typing import Tuple

_TAG_RULES = [
    # Actions (First, to match desired tag ordering)
    (re.compile(r"\b(?:make|create|build|write|implement|generate)\b", re.IGNORECASE), "[act:gen]"),
    (re.compile(r"\b(?:fix|find bugs|debug|find)\b", re.IGNORECASE), "[act:debug]"),
    (re.compile(r"\b(?:make faster|optimize|optimized)\b", re.IGNORECASE), "[act:opt]"),
    (re.compile(r"\b(?:explain|analyze)\b", re.IGNORECASE), "[act:anlyz]"),

    # Languages
    (re.compile(r"\bpython\b", re.IGNORECASE), "[py]"),
    (re.compile(r"\bjava\b", re.IGNORECASE), "[java]"),
    (re.compile(r"\b(?:javascript|js)\b", re.IGNORECASE), "[js]"),
    (re.compile(r"\b(?:typescript|ts)\b", re.IGNORECASE), "[ts]"),
    (re.compile(r"\bc\+\+\b", re.IGNORECASE), "[cpp]"),
    (re.compile(r"\bx86(?:\s+assembly)?\b", re.IGNORECASE), "[x86]"),
    
    # Modifiers
    (re.compile(r"\b(?:memory\s+allocator|memory\s+leaks?|memory\s+allocation)\b", re.IGNORECASE), "[sys:mem]"),
    (re.compile(r"\b(?:security\s+issues?|vulnerabilities|vulnerability|security)\b", re.IGNORECASE), "[sec:audit]"),
    (re.compile(r"\b(?:output[^\w]{1,15}?json|in\s+json\s+format|json\s+output)\b", re.IGNORECASE), "[out:json]"),
]

# Ruthless filler phrases specific to conversational LLMs and context scaffolding
_FILLER_PHRASES = [
    r"hey\s+bud", r"hey\s+there", r"hello", r"hi",
    r"i\s+want\s+to", r"i\s+would\s+like\s+to", r"can\s+you", r"could\s+you", r"would\s+you",
    r"please", r"just", r"simply", r"basically", r"essentially",
    r"software\s+using", r"the\s+software\s+is\s+an?", r"the\s+software\s+is",
    r"backend\s+in", r"frontend\s+in", r"built\s+with", r"written\s+in",
    r"do\s+me\s+a\s+(?:huge\s+)?favor",
    r"if\s+it'?s\s+not\s+too\s+much\s+trouble",
    r"make\s+sure\s+it'?s", r"completely\s+safe\s+from", r"safe\s+from",
    r"thanks\s+so\s+much", r"thanks\s+a\s+lot", r"thank\s+you", r"thanks",
    r"help\s+me", r"let'?s",
]

_STOP_WORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your", "yours", 
    "yourself", "yourselves", "he", "him", "his", "himself", "she", "her", "hers", 
    "herself", "it", "its", "itself", "they", "them", "their", "theirs", "themselves", 
    "what", "which", "who", "whom", "this", "that", "these", "those", "am", "is", "are", 
    "was", "were", "be", "been", "being", "have", "has", "had", "having", "do", "does", 
    "did", "doing", "a", "an", "the", "and", "but", "if", "or", "because", "as", "until", 
    "while", "of", "at", "by", "for", "with", "about", "against", "between", "into", 
    "through", "during", "before", "after", "above", "below", "to", "from", "up", "down", 
    "in", "out", "on", "off", "over", "under", "again", "further", "then", "once", "here", 
    "there", "when", "where", "why", "how", "all", "any", "both", "each", "few", "more", 
    "most", "other", "some", "such", "no", "nor", "not", "only", "own", "same", "so", 
    "than", "too", "very", "s", "t", "can", "will", "just", "don", "should", "now"
}

def compile(prompt: str) -> Tuple[str, list]:
    if not prompt:
        return "", []

    # 1. Preserve explicit code blocks
    code_blocks = []
    def stash_code(match):
        code_blocks.append(match.group(0))
        return f" __CODE_BLOCK_{len(code_blocks)-1}__ "
    
    working_text = re.sub(r"```.*?```", stash_code, prompt, flags=re.DOTALL)
    
    tags_found = []
    
    # STEP 1: EXTRACT ALL TAGS
    for rx, tag in _TAG_RULES:
        if rx.search(working_text):
            if tag not in tags_found:
                tags_found.append(tag)
            working_text = rx.sub(" ", working_text)
            
    # STEP 2: ISOLATE THE TARGET NOUN
    # Strip massive conversational filler phrases
    for phrase in _FILLER_PHRASES:
        working_text = re.sub(r"\b" + phrase + r"\b", " ", working_text, flags=re.IGNORECASE)
        
    # Strip lingering punctuation from sentences we tore apart
    working_text = re.sub(r"[?!.,;]", " ", working_text)
        
    # Tokenize and remove stop words (leaving only bare minimum target nouns)
    words = working_text.split()
    target_nouns = [w for w in words if w.lower() not in _STOP_WORDS and not w.startswith("__CODE_BLOCK_")]
    
    # STEP 3: RECONSTRUCT FROM SCRATCH
    noun_str = " ".join(target_nouns)
    tags_str = " ".join(tags_found)
    
    if tags_str and noun_str:
        compiled_text = f"{tags_str} tgt: {noun_str}"
    elif tags_str:
        compiled_text = tags_str
    elif noun_str:
        compiled_text = f"tgt: {noun_str}"
    else:
        compiled_text = ""
    
    # Re-inject preserved code blocks
    for i, code in enumerate(code_blocks):
        if compiled_text:
            compiled_text += f"\n\n{code}"
        else:
            compiled_text = code
            
    return compiled_text.strip(), tags_found
